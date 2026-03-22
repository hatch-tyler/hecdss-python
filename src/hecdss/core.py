"""Core DssFile class providing the main interface to HEC-DSS files."""

from __future__ import annotations

import os
from typing import Optional, Union

import numpy as np

from . import _ffi
from ._constants import (
    MAX_PATHNAME_SIZE,
    STRING_BUFFER_SIZE,
    MINUTE_GRANULARITY,
    record_type_name,
)
from ._errors import (
    DssError,
    DssFileNotFoundError,
    DssInvalidVersionError,
    check_status,
)
from .catalog import CatalogEntry
from .timeseries import TimeSeriesResult
from .paired_data import PairedDataResult
from .location import LocationInfo
from .spatial import GridResult


def _np_to_cffi_double(arr: np.ndarray):
    """Copy a numpy float64 array into a cffi double buffer."""
    n = len(arr)
    c = _ffi.ffi.new(f"double[{n}]")
    _ffi.ffi.buffer(c)[:] = arr.astype(np.float64).tobytes()
    return c

def _np_to_cffi_int(arr: np.ndarray):
    """Copy a numpy int32 array into a cffi int buffer."""
    n = len(arr)
    c = _ffi.ffi.new(f"int[{n}]")
    _ffi.ffi.buffer(c)[:] = arr.astype(np.int32).tobytes()
    return c

def _np_to_cffi_float(arr: np.ndarray):
    """Copy a numpy float32 array into a cffi float buffer."""
    n = len(arr)
    c = _ffi.ffi.new(f"float[{n}]")
    _ffi.ffi.buffer(c)[:] = arr.astype(np.float32).tobytes()
    return c


class DssFile:
    """Context manager for reading and writing HEC-DSS version 7 files.

    Usage::

        with DssFile("example.dss") as dss:
            for entry in dss.catalog():
                print(entry.pathname)

    Args:
        filename: Path to the DSS file. Created if it does not exist.
    """

    def __init__(self, filename: str):
        self._filename = os.path.abspath(filename)
        self._dss = None
        self._dss_ptr = None
        self._open()

    def _open(self) -> None:
        """Open the DSS file."""
        lib = _ffi.get_library()
        self._dss_ptr = _ffi.ffi.new("dss_file**")
        status = lib.hec_dss_open(
            _ffi.encode_string(self._filename), self._dss_ptr
        )
        if status != 0:
            self._dss_ptr = None
            raise DssError(
                f"Failed to open DSS file: {self._filename}",
                error_code=status,
            )
        self._dss = self._dss_ptr[0]

    def close(self) -> None:
        """Close the DSS file and release resources.

        Safe to call multiple times.
        """
        if self._dss is not None:
            lib = _ffi.get_library()
            lib.hec_dss_close(self._dss)
            self._dss = None
            self._dss_ptr = None

    @property
    def filename(self) -> str:
        """The absolute path of the DSS file."""
        return self._filename

    @property
    def is_open(self) -> bool:
        """Whether the file is currently open."""
        return self._dss is not None

    def _check_open(self) -> None:
        if self._dss is None:
            raise DssError("DSS file is not open")

    def __enter__(self) -> DssFile:
        return self

    def __exit__(self, exc_type, exc_val, exc_tb) -> None:
        self.close()

    def __del__(self) -> None:
        self.close()

    def __repr__(self) -> str:
        state = "open" if self.is_open else "closed"
        return f"DssFile({self._filename!r}, {state})"

    # --- File info ---

    def version(self) -> int:
        """Return the DSS version number of the open file (e.g., 7)."""
        self._check_open()
        lib = _ffi.get_library()
        return lib.hec_dss_getVersion(self._dss)

    @staticmethod
    def file_version(filename: str) -> int:
        """Return the DSS version of a file without opening it.

        Returns:
            7: DSS version 7 file
            6: DSS version 6 file
            0: File does not exist
            -1: Not a DSS file (but file exists)
            -2: Invalid file name
        """
        lib = _ffi.get_library()
        return lib.hec_dss_getFileVersion(_ffi.encode_string(filename))

    @staticmethod
    def api_version() -> str:
        """Return the hecdss API version string."""
        lib = _ffi.get_library()
        return _ffi.ffi.string(lib.hec_dss_api_version()).decode("utf-8")

    def set_value(self, name: str, value: int) -> None:
        """Set an internal DSS numeric parameter.

        Example: ``dss.set_value("mlvl", 10)`` sets message level to 10.
        """
        self._check_open()
        lib = _ffi.get_library()
        lib.hec_dss_set_value(_ffi.encode_string(name), value)

    def set_string(self, name: str, value: str) -> None:
        """Set an internal DSS string parameter.

        Example: ``dss.set_string("PROG", "MyApp")`` sets program name.
        """
        self._check_open()
        lib = _ffi.get_library()
        lib.hec_dss_set_string(
            _ffi.encode_string(name), _ffi.encode_string(value)
        )

    # --- Catalog ---

    def record_count(self) -> int:
        """Return the number of records in the DSS file (includes aliases)."""
        self._check_open()
        lib = _ffi.get_library()
        return lib.hec_dss_record_count(self._dss)

    def catalog(self, path_filter: Optional[str] = None) -> list[CatalogEntry]:
        """Return the catalog of records in the DSS file.

        Args:
            path_filter: Optional filter string with wildcards.
                Use ``*`` for wildcard matching in pathname parts.
                Example: ``"/BASIN/*/FLOW///*/"``.
                ``None`` returns all records.

        Returns:
            List of CatalogEntry objects.
        """
        self._check_open()
        lib = _ffi.get_library()

        count = self.record_count()
        if count <= 0:
            return []

        item_size = MAX_PATHNAME_SIZE
        path_buffer = _ffi.ffi.new(f"char[{count * item_size}]")
        record_types = _ffi.ffi.new(f"int[{count}]")

        filter_bytes = _ffi.encode_string(path_filter) if path_filter else _ffi.ffi.NULL

        num_found = lib.hec_dss_catalog(
            self._dss, path_buffer, record_types, filter_bytes, count, item_size
        )
        # hec_dss_catalog returns number of pathnames found (>=0), or negative on error
        if num_found < 0:
            check_status(num_found, context="catalog")

        entries = []
        for i in range(min(num_found, count)):
            offset = i * item_size
            raw = _ffi.ffi.string(path_buffer + offset, item_size)
            pathname = raw.decode("utf-8", errors="replace").rstrip("\x00").rstrip()
            if not pathname:
                continue
            entries.append(CatalogEntry(
                pathname=pathname,
                record_type=record_types[i],
            ))
        return entries

    def data_type(self, pathname: str) -> int:
        """Return the DSS data type code for a pathname."""
        self._check_open()
        lib = _ffi.get_library()
        return lib.hec_dss_dataType(self._dss, _ffi.encode_string(pathname))

    def record_type(self, pathname: str) -> int:
        """Return the record type code for a pathname."""
        self._check_open()
        lib = _ffi.get_library()
        return lib.hec_dss_recordType(self._dss, _ffi.encode_string(pathname))

    # --- Delete and Squeeze ---

    def delete(self, pathname: str) -> None:
        """Delete a record from the DSS file.

        Args:
            pathname: Full DSS pathname of the record to delete.
        """
        self._check_open()
        lib = _ffi.get_library()
        status = lib.hec_dss_delete(self._dss, _ffi.encode_string(pathname))
        check_status(status, pathname=pathname, context="delete")

    def squeeze(self) -> None:
        """Squeeze (compact) the DSS file to reclaim space from deleted records."""
        self._check_open()
        lib = _ffi.get_library()
        status = lib.hec_dss_squeeze(_ffi.encode_string(self._filename))
        check_status(status, context="squeeze")

    # --- Logging ---

    @staticmethod
    def open_log(filename: str) -> None:
        """Open a log file. Messages will be written to this file until closed."""
        lib = _ffi.get_library()
        lib.hec_dss_open_log_file(_ffi.encode_string(filename))

    @staticmethod
    def close_log() -> None:
        """Close the current log file and switch logging to stdout."""
        lib = _ffi.get_library()
        lib.hec_dss_close_log_file()

    @staticmethod
    def flush_log() -> None:
        """Flush the log file."""
        lib = _ffi.get_library()
        lib.hec_dss_flush_log_file()

    @staticmethod
    def log_message(message: str) -> None:
        """Write a message to the DSS log."""
        lib = _ffi.get_library()
        lib.hec_dss_log_message(_ffi.encode_string(message))

    # --- Date utilities ---

    @staticmethod
    def date_to_julian(date: str) -> int:
        """Convert a date string to a Julian date integer.

        Args:
            date: Date string (e.g., "01JAN2020").

        Returns:
            Julian date as integer.
        """
        lib = _ffi.get_library()
        return lib.hec_dss_dateToJulian(_ffi.encode_string(date))

    @staticmethod
    def julian_to_ymd(julian: int) -> tuple[int, int, int]:
        """Convert a Julian date to year, month, day.

        Args:
            julian: Julian date integer.

        Returns:
            Tuple of (year, month, day).
        """
        lib = _ffi.get_library()
        year = _ffi.new_int()
        month = _ffi.new_int()
        day = _ffi.new_int()
        lib.hec_dss_julianToYearMonthDay(julian, year, month, day)
        return (year[0], month[0], day[0])

    @staticmethod
    def date_to_ymd(date: str) -> tuple[int, int, int]:
        """Convert a date string to year, month, day.

        Args:
            date: Date string (e.g., "01JAN2020").

        Returns:
            Tuple of (year, month, day).
        """
        lib = _ffi.get_library()
        year = _ffi.new_int()
        month = _ffi.new_int()
        day = _ffi.new_int()
        status = lib.hec_dss_dateToYearMonthDay(
            _ffi.encode_string(date), year, month, day
        )
        check_status(status, context="date_to_ymd")
        return (year[0], month[0], day[0])

    # --- Time Series (Phase 2 stubs) ---

    def ts_get_sizes(
        self, pathname: str, start_date: str, start_time: str,
        end_date: str, end_time: str,
    ) -> tuple[int, int]:
        """Query the size of a time series record for pre-allocation.

        Args:
            pathname: DSS pathname.
            start_date: Start date string (e.g., "01JAN2020").
            start_time: Start time string (e.g., "00:00").
            end_date: End date string.
            end_time: End time string.

        Returns:
            Tuple of (number_values, quality_element_size).
        """
        self._check_open()
        lib = _ffi.get_library()
        num_values = _ffi.new_int()
        qual_size = _ffi.new_int()
        status = lib.hec_dss_tsGetSizes(
            self._dss, _ffi.encode_string(pathname),
            _ffi.encode_string(start_date), _ffi.encode_string(start_time),
            _ffi.encode_string(end_date), _ffi.encode_string(end_time),
            num_values, qual_size,
        )
        check_status(status, pathname=pathname, context="ts_get_sizes")
        return (num_values[0], qual_size[0])

    def ts_get_date_time_range(
        self, pathname: str, full_set: bool = True,
    ) -> tuple[int, int, int, int]:
        """Get the date/time range of a time series record.

        Args:
            pathname: DSS pathname.
            full_set: If True, return range of entire dataset across records.

        Returns:
            Tuple of (first_julian, first_seconds, last_julian, last_seconds).
        """
        self._check_open()
        lib = _ffi.get_library()
        fj = _ffi.new_int()
        fs = _ffi.new_int()
        lj = _ffi.new_int()
        ls = _ffi.new_int()
        status = lib.hec_dss_tsGetDateTimeRange(
            self._dss, _ffi.encode_string(pathname),
            1 if full_set else 0, fj, fs, lj, ls,
        )
        check_status(status, pathname=pathname, context="ts_get_date_time_range")
        return (fj[0], fs[0], lj[0], ls[0])

    def read_ts(
        self,
        pathname: str,
        start_date: str = "",
        start_time: str = "",
        end_date: str = "",
        end_time: str = "",
    ) -> TimeSeriesResult:
        """Read a time series record from the DSS file.

        For regular time series, provide a time window. For irregular time
        series, the full record is returned if no window is specified.

        Args:
            pathname: DSS pathname.
            start_date: Start date (e.g., "01JAN2020").
            start_time: Start time (e.g., "00:00").
            end_date: End date (e.g., "31JAN2020").
            end_time: End time (e.g., "24:00").

        Returns:
            TimeSeriesResult with values, times, quality, units, etc.
        """
        self._check_open()
        lib = _ffi.get_library()

        # Get sizes first for pre-allocation
        num_values, qual_elem_size = self.ts_get_sizes(
            pathname, start_date, start_time, end_date, end_time
        )
        if num_values <= 0:
            num_values = 1  # allocate at least 1 to avoid zero-size arrays

        # Allocate cffi buffers (avoids GC issues with numpy ctypes pointers)
        # Always request quality (width=1). The C library NULL-checks tss->quality
        # after our Bug C fix, so this is safe even if no quality was stored.
        qual_width = max(qual_elem_size, 1)
        c_times = _ffi.ffi.new(f"int[{num_values}]")
        c_values = _ffi.ffi.new(f"double[{num_values}]")
        c_quality = _ffi.ffi.new(f"int[{max(num_values * max(qual_width, 1), 1)}]")

        # String buffers
        units_buf = _ffi.new_string_buffer(STRING_BUFFER_SIZE)
        type_buf = _ffi.new_string_buffer(STRING_BUFFER_SIZE)
        tz_buf = _ffi.new_string_buffer(STRING_BUFFER_SIZE)
        num_read = _ffi.new_int()
        julian_base = _ffi.new_int()
        granularity = _ffi.new_int()

        status = lib.hec_dss_tsRetrieve(
            self._dss, _ffi.encode_string(pathname),
            _ffi.encode_string(start_date), _ffi.encode_string(start_time),
            _ffi.encode_string(end_date), _ffi.encode_string(end_time),
            c_times, c_values, num_values,
            num_read, c_quality, qual_width,
            julian_base, granularity,
            units_buf, STRING_BUFFER_SIZE,
            type_buf, STRING_BUFFER_SIZE,
            tz_buf, STRING_BUFFER_SIZE,
        )
        check_status(status, pathname=pathname, context="read_ts")

        n = num_read[0]
        # Copy from cffi buffers to numpy arrays
        value_array = np.frombuffer(_ffi.ffi.buffer(c_values, num_values * 8), dtype=np.float64)[:n].copy()
        time_array = np.frombuffer(_ffi.ffi.buffer(c_times, num_values * 4), dtype=np.int32)[:n].copy()
        qual_raw = np.frombuffer(_ffi.ffi.buffer(c_quality, num_values * qual_width * 4), dtype=np.int32)[:n * qual_width].copy()
        # Return quality if any values were actually retrieved (non-zero or explicitly stored)
        qual_out = qual_raw if (qual_elem_size > 0 or np.any(qual_raw != 0)) else None

        return TimeSeriesResult(
            pathname=pathname,
            values=value_array,
            times=time_array,
            quality=qual_out,
            units=_ffi.decode_buffer(units_buf, STRING_BUFFER_SIZE),
            data_type=_ffi.decode_buffer(type_buf, STRING_BUFFER_SIZE),
            timezone=_ffi.decode_buffer(tz_buf, STRING_BUFFER_SIZE),
            julian_base_date=julian_base[0],
            time_granularity_seconds=granularity[0],
            number_values=n,
        )

    def write_ts(
        self,
        pathname: str,
        values: Union[np.ndarray, list],
        start_date: str,
        start_time: str = "00:00",
        units: str = "",
        data_type: str = "INST-VAL",
        timezone: str = "",
        quality: Optional[Union[np.ndarray, list]] = None,
        save_as_float: bool = False,
        storage_flag: int = 0,
    ) -> None:
        """Write a regular time series record to the DSS file.

        Args:
            pathname: DSS pathname (must include interval in E part).
            values: Array of data values.
            start_date: Start date (e.g., "01JAN2020").
            start_time: Start time (e.g., "00:00").
            units: Data units (e.g., "CFS", "MM").
            data_type: Data type (e.g., "PER-AVER", "INST-VAL").
            timezone: Time zone name.
            quality: Optional quality flags array (int32).
            save_as_float: If True, store as float (4 bytes) instead of double (8 bytes).
            storage_flag: Storage flag (0=replace all, 1=replace missing only, etc.).
        """
        self._check_open()
        lib = _ffi.get_library()

        values_arr = np.asarray(values, dtype=np.float64)
        n = len(values_arr)

        c_values = _np_to_cffi_double(values_arr)

        if quality is not None:
            qual_arr = np.asarray(quality, dtype=np.int32)
            qual_size = len(qual_arr)
            c_quality = _np_to_cffi_int(qual_arr)
        else:
            c_quality = _ffi.ffi.NULL
            qual_size = 0

        status = lib.hec_dss_tsStoreRegular(
            self._dss, _ffi.encode_string(pathname),
            _ffi.encode_string(start_date), _ffi.encode_string(start_time),
            c_values, n,
            c_quality, qual_size,
            1 if save_as_float else 0,
            _ffi.encode_string(units),
            _ffi.encode_string(data_type),
            _ffi.encode_string(timezone),
            storage_flag,
        )
        check_status(status, pathname=pathname, context="write_ts")

    def write_ts_irregular(
        self,
        pathname: str,
        times: Union[np.ndarray, list],
        values: Union[np.ndarray, list],
        time_granularity_seconds: int = MINUTE_GRANULARITY,
        start_date_base: str = "",
        units: str = "",
        data_type: str = "INST-VAL",
        timezone: str = "",
        quality: Optional[Union[np.ndarray, list]] = None,
        save_as_float: bool = False,
        storage_flag: int = 0,
    ) -> None:
        """Write an irregular time series record to the DSS file.

        Args:
            pathname: DSS pathname.
            times: Array of time offsets (int32) from start_date_base,
                in units of time_granularity_seconds.
            values: Array of data values (same length as times).
            time_granularity_seconds: Seconds per unit in times array
                (60 for minutes, 1 for seconds).
            start_date_base: Base date for time offsets (e.g., "01JAN1990").
            units: Data units.
            data_type: Data type string.
            timezone: Time zone name.
            quality: Optional quality flags array.
            save_as_float: If True, store as float.
            storage_flag: 0=merge, 1=delete and insert.
        """
        self._check_open()
        lib = _ffi.get_library()

        values_arr = np.asarray(values, dtype=np.float64)
        times_arr = np.asarray(times, dtype=np.int32)
        n = len(values_arr)

        c_values = _np_to_cffi_double(values_arr)
        c_times = _np_to_cffi_int(times_arr)

        if quality is not None:
            qual_arr = np.asarray(quality, dtype=np.int32)
            qual_size = len(qual_arr)
            c_quality = _np_to_cffi_int(qual_arr)
        else:
            c_quality = _ffi.ffi.NULL
            qual_size = 0

        status = lib.hec_dss_tsStoreIregular(
            self._dss, _ffi.encode_string(pathname),
            _ffi.encode_string(start_date_base),
            c_times, time_granularity_seconds,
            c_values, n,
            c_quality, qual_size,
            1 if save_as_float else 0,
            _ffi.encode_string(units),
            _ffi.encode_string(data_type),
            _ffi.encode_string(timezone),
            storage_flag,
        )
        check_status(status, pathname=pathname, context="write_ts_irregular")

    # --- Paired Data ---

    def read_pd(self, pathname: str) -> PairedDataResult:
        """Read a paired data record from the DSS file.

        Args:
            pathname: DSS pathname.

        Returns:
            PairedDataResult with ordinates, values, labels, units.
        """
        self._check_open()
        lib = _ffi.get_library()

        # Get sizes first
        n_ord = _ffi.new_int()
        n_curves = _ffi.new_int()
        labels_len = _ffi.new_int()
        ui_buf = _ffi.new_string_buffer(STRING_BUFFER_SIZE)
        ud_buf = _ffi.new_string_buffer(STRING_BUFFER_SIZE)
        ti_buf = _ffi.new_string_buffer(STRING_BUFFER_SIZE)
        td_buf = _ffi.new_string_buffer(STRING_BUFFER_SIZE)

        status = lib.hec_dss_pdRetrieveInfo(
            self._dss, _ffi.encode_string(pathname),
            n_ord, n_curves,
            ui_buf, STRING_BUFFER_SIZE,
            ud_buf, STRING_BUFFER_SIZE,
            ti_buf, STRING_BUFFER_SIZE,
            td_buf, STRING_BUFFER_SIZE,
            labels_len,
        )
        check_status(status, pathname=pathname, context="read_pd (info)")

        num_ord = n_ord[0]
        num_curves = n_curves[0]
        lab_len = max(labels_len[0], 1)

        # Allocate cffi buffers and retrieve
        c_ord = _ffi.ffi.new(f"double[{max(num_ord, 1)}]")
        c_val = _ffi.ffi.new(f"double[{max(num_ord * num_curves, 1)}]")
        labels_buf = _ffi.ffi.new(f"char[{lab_len}]")
        n_ord2 = _ffi.new_int()
        n_curves2 = _ffi.new_int()
        ui2 = _ffi.new_string_buffer(STRING_BUFFER_SIZE)
        ti2 = _ffi.new_string_buffer(STRING_BUFFER_SIZE)
        ud2 = _ffi.new_string_buffer(STRING_BUFFER_SIZE)
        td2 = _ffi.new_string_buffer(STRING_BUFFER_SIZE)
        tz_buf = _ffi.new_string_buffer(STRING_BUFFER_SIZE)

        status = lib.hec_dss_pdRetrieve(
            self._dss, _ffi.encode_string(pathname),
            c_ord, num_ord,
            c_val, num_ord * num_curves,
            n_ord2, n_curves2,
            ui2, STRING_BUFFER_SIZE,
            ti2, STRING_BUFFER_SIZE,
            ud2, STRING_BUFFER_SIZE,
            td2, STRING_BUFFER_SIZE,
            labels_buf, lab_len,
            tz_buf, STRING_BUFFER_SIZE,
        )
        check_status(status, pathname=pathname, context="read_pd")

        # Copy from cffi to numpy
        ordinates = np.frombuffer(_ffi.ffi.buffer(c_ord, num_ord * 8), dtype=np.float64).copy()
        values_flat = np.frombuffer(_ffi.ffi.buffer(c_val, num_ord * num_curves * 8), dtype=np.float64).copy()

        # Parse labels (null-separated)
        raw_labels = _ffi.ffi.buffer(labels_buf, lab_len)[:]
        labels = [
            s for s in raw_labels.decode("utf-8", errors="replace").split("\x00")
            if s.strip()
        ]

        return PairedDataResult(
            pathname=pathname,
            ordinates=ordinates,
            values=values_flat.reshape(num_ord, num_curves) if num_curves > 0 else values_flat,
            labels=labels,
            units_independent=_ffi.decode_buffer(ui2, STRING_BUFFER_SIZE),
            units_dependent=_ffi.decode_buffer(ud2, STRING_BUFFER_SIZE),
            type_independent=_ffi.decode_buffer(ti2, STRING_BUFFER_SIZE),
            type_dependent=_ffi.decode_buffer(td2, STRING_BUFFER_SIZE),
        )

    def write_pd(
        self,
        pathname: str,
        ordinates: Union[np.ndarray, list],
        values: Union[np.ndarray, list],
        units_independent: str = "",
        type_independent: str = "",
        units_dependent: str = "",
        type_dependent: str = "",
        labels: Optional[list[str]] = None,
        timezone: str = "",
    ) -> None:
        """Write a paired data record to the DSS file.

        Args:
            pathname: DSS pathname.
            ordinates: Array of independent variable values (float64).
            values: 2D array of dependent values, shape (n_ordinates, n_curves).
                Or 1D array for a single curve.
            units_independent: Units for independent variable.
            type_independent: Type for independent variable.
            units_dependent: Units for dependent variable.
            type_dependent: Type for dependent variable.
            labels: Optional list of curve label strings.
            timezone: Time zone name.
        """
        self._check_open()
        lib = _ffi.get_library()

        ord_arr = np.asarray(ordinates, dtype=np.float64)
        val_arr = np.asarray(values, dtype=np.float64)

        num_ord = len(ord_arr)
        if val_arr.ndim == 1:
            num_curves = 1
            val_arr = val_arr.reshape(num_ord, 1)
        else:
            num_curves = val_arr.shape[1]

        # Build null-separated labels string
        if labels:
            labels_str = "\x00".join(labels) + "\x00"
            labels_bytes = labels_str.encode("utf-8")
            labels_len = len(labels_bytes)
        else:
            labels_bytes = b""
            labels_len = 0

        # Copy to cffi buffers
        c_ord = _np_to_cffi_double(ord_arr)
        val_flat = np.ascontiguousarray(val_arr.flatten(), dtype=np.float64)
        c_val = _np_to_cffi_double(val_flat)

        status = lib.hec_dss_pdStore(
            self._dss, _ffi.encode_string(pathname),
            c_ord, num_ord,
            c_val, num_ord * num_curves,
            num_ord, num_curves,
            _ffi.encode_string(units_independent),
            _ffi.encode_string(type_independent),
            _ffi.encode_string(units_dependent),
            _ffi.encode_string(type_dependent),
            labels_bytes if labels_bytes else _ffi.ffi.NULL,
            labels_len,
            _ffi.encode_string(timezone),
        )
        check_status(status, pathname=pathname, context="write_pd")

    # --- Text Records ---

    def read_text(self, pathname: str, buffer_size: int = 32768) -> str:
        """Read a text record from the DSS file.

        Args:
            pathname: DSS pathname.
            buffer_size: Maximum buffer size for text. Increase if text is large.

        Returns:
            Text content as string.
        """
        self._check_open()
        lib = _ffi.get_library()

        buf = _ffi.ffi.new(f"char[{buffer_size}]")
        status = lib.hec_dss_textRetrieve(
            self._dss, _ffi.encode_string(pathname), buf, buffer_size
        )
        check_status(status, pathname=pathname, context="read_text")
        return _ffi.decode_buffer(buf, buffer_size)

    def write_text(self, pathname: str, text: str) -> None:
        """Write a text record to the DSS file.

        Args:
            pathname: DSS pathname.
            text: Text content to store.
        """
        self._check_open()
        lib = _ffi.get_library()

        text_bytes = text.encode("utf-8")
        status = lib.hec_dss_textStore(
            self._dss, _ffi.encode_string(pathname),
            text_bytes, len(text_bytes),
        )
        check_status(status, pathname=pathname, context="write_text")

    # --- Array Records ---

    def read_array(self, pathname: str) -> dict:
        """Read an array record from the DSS file.

        Args:
            pathname: DSS pathname.

        Returns:
            Dictionary with keys 'int_values', 'float_values', 'double_values',
            each containing a numpy array (may be empty).
        """
        self._check_open()
        lib = _ffi.get_library()

        # Get sizes
        n_int = _ffi.new_int()
        n_float = _ffi.new_int()
        n_double = _ffi.new_int()
        status = lib.hec_dss_arrayRetrieveInfo(
            self._dss, _ffi.encode_string(pathname),
            n_int, n_float, n_double,
        )
        check_status(status, pathname=pathname, context="read_array (info)")

        ni, nf, nd = n_int[0], n_float[0], n_double[0]

        c_int = _ffi.ffi.new(f"int[{max(ni, 1)}]")
        c_float = _ffi.ffi.new(f"float[{max(nf, 1)}]")
        c_double = _ffi.ffi.new(f"double[{max(nd, 1)}]")

        status = lib.hec_dss_arrayRetrieve(
            self._dss, _ffi.encode_string(pathname),
            c_int, ni, c_float, nf, c_double, nd,
        )
        check_status(status, pathname=pathname, context="read_array")

        return {
            "int_values": np.frombuffer(_ffi.ffi.buffer(c_int, ni * 4), dtype=np.int32).copy() if ni > 0 else np.array([], dtype=np.int32),
            "float_values": np.frombuffer(_ffi.ffi.buffer(c_float, nf * 4), dtype=np.float32).copy() if nf > 0 else np.array([], dtype=np.float32),
            "double_values": np.frombuffer(_ffi.ffi.buffer(c_double, nd * 8), dtype=np.float64).copy() if nd > 0 else np.array([], dtype=np.float64),
        }

    def write_array(
        self,
        pathname: str,
        int_values: Optional[Union[np.ndarray, list]] = None,
        float_values: Optional[Union[np.ndarray, list]] = None,
        double_values: Optional[Union[np.ndarray, list]] = None,
    ) -> None:
        """Write an array record to the DSS file.

        At least one of int_values, float_values, or double_values must be provided.

        Args:
            pathname: DSS pathname.
            int_values: Optional integer array.
            float_values: Optional float array.
            double_values: Optional double array.
        """
        self._check_open()
        lib = _ffi.get_library()

        if int_values is not None:
            ia = np.asarray(int_values, dtype=np.int32)
            ip = _np_to_cffi_int(ia)
            il = len(ia)
        else:
            ip = _ffi.ffi.NULL
            il = 0

        if float_values is not None:
            fa = np.asarray(float_values, dtype=np.float32)
            fp = _np_to_cffi_float(fa)
            fl = len(fa)
        else:
            fp = _ffi.ffi.NULL
            fl = 0

        if double_values is not None:
            da = np.asarray(double_values, dtype=np.float64)
            dp = _np_to_cffi_double(da)
            dl = len(da)
        else:
            dp = _ffi.ffi.NULL
            dl = 0

        status = lib.hec_dss_arrayStore(
            self._dss, _ffi.encode_string(pathname),
            ip, il, fp, fl, dp, dl,
        )
        check_status(status, pathname=pathname, context="write_array")

    # --- Location ---

    def read_location(self, pathname: str) -> LocationInfo:
        """Read location information for a DSS pathname.

        Args:
            pathname: DSS pathname.

        Returns:
            LocationInfo with coordinates, datum, timezone, supplemental info.
        """
        self._check_open()
        lib = _ffi.get_library()

        x = _ffi.new_double()
        y = _ffi.new_double()
        z = _ffi.new_double()
        coord_sys = _ffi.new_int()
        coord_id = _ffi.new_int()
        h_units = _ffi.new_int()
        h_datum = _ffi.new_int()
        v_units = _ffi.new_int()
        v_datum = _ffi.new_int()
        tz_buf = _ffi.new_string_buffer(STRING_BUFFER_SIZE)
        supp_buf = _ffi.new_string_buffer(4096)

        status = lib.hec_dss_locationRetrieve(
            self._dss, _ffi.encode_string(pathname),
            x, y, z,
            coord_sys, coord_id,
            h_units, h_datum,
            v_units, v_datum,
            tz_buf, STRING_BUFFER_SIZE,
            supp_buf, 4096,
        )
        check_status(status, pathname=pathname, context="read_location")

        return LocationInfo(
            x=x[0], y=y[0], z=z[0],
            coordinate_system=coord_sys[0],
            coordinate_id=coord_id[0],
            horizontal_units=h_units[0],
            horizontal_datum=h_datum[0],
            vertical_units=v_units[0],
            vertical_datum=v_datum[0],
            timezone=_ffi.decode_buffer(tz_buf, STRING_BUFFER_SIZE),
            supplemental=_ffi.decode_buffer(supp_buf, 4096),
        )

    def write_location(
        self,
        pathname: str,
        x: float = 0.0,
        y: float = 0.0,
        z: float = 0.0,
        coordinate_system: int = 0,
        coordinate_id: int = 0,
        horizontal_units: int = 0,
        horizontal_datum: int = 0,
        vertical_units: int = 0,
        vertical_datum: int = 0,
        timezone: str = "",
        supplemental: str = "",
        replace: bool = True,
    ) -> None:
        """Write location information for a DSS pathname.

        Args:
            pathname: DSS pathname.
            x: X coordinate (longitude/easting).
            y: Y coordinate (latitude/northing).
            z: Z coordinate (elevation).
            coordinate_system: Coordinate system code.
            coordinate_id: Coordinate ID.
            horizontal_units: Horizontal units code.
            horizontal_datum: Horizontal datum code.
            vertical_units: Vertical units code.
            vertical_datum: Vertical datum code.
            timezone: Time zone name.
            supplemental: Supplemental info string.
            replace: If True, overwrite existing location data.
        """
        self._check_open()
        lib = _ffi.get_library()

        status = lib.hec_dss_locationStore(
            self._dss, _ffi.encode_string(pathname),
            x, y, z,
            coordinate_system, coordinate_id,
            horizontal_units, horizontal_datum,
            vertical_units, vertical_datum,
            _ffi.encode_string(timezone),
            _ffi.encode_string(supplemental),
            1 if replace else 0,
        )
        check_status(status, pathname=pathname, context="write_location")

    # --- Grid / Spatial ---

    def read_grid(self, pathname: str, retrieve_data: bool = True) -> GridResult:
        """Read a gridded/spatial record from the DSS file.

        Args:
            pathname: DSS pathname.
            retrieve_data: If True, retrieve the actual grid data array.
                If False, only retrieve metadata.

        Returns:
            GridResult with grid data and metadata.
        """
        self._check_open()
        lib = _ffi.get_library()

        # First retrieve metadata only to get dimensions
        grid_type = _ffi.new_int()
        data_type = _ffi.new_int()
        llx = _ffi.new_int()
        lly = _ffi.new_int()
        ncx = _ffi.new_int()
        ncy = _ffi.new_int()
        n_ranges = _ffi.new_int()
        srs_def_type = _ffi.new_int()
        tz_offset = _ffi.new_int()
        is_interval = _ffi.new_int()
        is_timestamped = _ffi.new_int()

        units_buf = _ffi.new_string_buffer(STRING_BUFFER_SIZE)
        source_buf = _ffi.new_string_buffer(STRING_BUFFER_SIZE)
        srs_name_buf = _ffi.new_string_buffer(STRING_BUFFER_SIZE)
        srs_def_buf = _ffi.new_string_buffer(4096)
        tz_buf = _ffi.new_string_buffer(STRING_BUFFER_SIZE)

        cell_size = _ffi.ffi.new("float*")
        x_zero = _ffi.ffi.new("float*")
        y_zero = _ffi.ffi.new("float*")
        null_val = _ffi.ffi.new("float*")
        max_val = _ffi.ffi.new("float*")
        min_val = _ffi.ffi.new("float*")
        mean_val = _ffi.ffi.new("float*")

        # First call without data to get dimensions
        status = lib.hec_dss_gridRetrieve(
            self._dss, _ffi.encode_string(pathname), 0,
            grid_type, data_type, llx, lly, ncx, ncy,
            n_ranges, srs_def_type, tz_offset, is_interval, is_timestamped,
            units_buf, STRING_BUFFER_SIZE,
            source_buf, STRING_BUFFER_SIZE,
            srs_name_buf, STRING_BUFFER_SIZE,
            srs_def_buf, 4096,
            tz_buf, STRING_BUFFER_SIZE,
            cell_size, x_zero, y_zero, null_val,
            max_val, min_val, mean_val,
            _ffi.ffi.NULL, 0,
            _ffi.ffi.NULL,
            _ffi.ffi.NULL, 0,
        )
        check_status(status, pathname=pathname, context="read_grid (info)")

        nx = ncx[0]
        ny = ncy[0]
        data_len = nx * ny

        if retrieve_data and data_len > 0:
            # Second call with data buffer
            c_data = _ffi.ffi.new(f"float[{data_len}]")
            nr = max(n_ranges[0], 1)
            c_range = _ffi.ffi.new(f"float[{nr}]")
            c_exceed = _ffi.ffi.new(f"int[{nr}]")

            status = lib.hec_dss_gridRetrieve(
                self._dss, _ffi.encode_string(pathname), 1,
                grid_type, data_type, llx, lly, ncx, ncy,
                n_ranges, srs_def_type, tz_offset, is_interval, is_timestamped,
                units_buf, STRING_BUFFER_SIZE,
                source_buf, STRING_BUFFER_SIZE,
                srs_name_buf, STRING_BUFFER_SIZE,
                srs_def_buf, 4096,
                tz_buf, STRING_BUFFER_SIZE,
                cell_size, x_zero, y_zero, null_val,
                max_val, min_val, mean_val,
                c_range, nr,
                c_exceed,
                c_data, data_len,
            )
            check_status(status, pathname=pathname, context="read_grid")
            data = np.frombuffer(
                _ffi.ffi.buffer(c_data, data_len * 4), dtype=np.float32
            ).copy().reshape(ny, nx)
        else:
            data = np.empty((0, 0), dtype=np.float32)

        return GridResult(
            pathname=pathname,
            data=data,
            grid_type=grid_type[0],
            data_type=data_type[0],
            lower_left_x=llx[0],
            lower_left_y=lly[0],
            number_cells_x=nx,
            number_cells_y=ny,
            cell_size=cell_size[0],
            x_coord_of_grid_cell_zero=x_zero[0],
            y_coord_of_grid_cell_zero=y_zero[0],
            srs_name=_ffi.decode_buffer(srs_name_buf, STRING_BUFFER_SIZE),
            srs_definition=_ffi.decode_buffer(srs_def_buf, 4096),
            srs_definition_type=srs_def_type[0],
            data_units=_ffi.decode_buffer(units_buf, STRING_BUFFER_SIZE),
            data_source=_ffi.decode_buffer(source_buf, STRING_BUFFER_SIZE),
            timezone_id=_ffi.decode_buffer(tz_buf, STRING_BUFFER_SIZE),
            timezone_raw_offset=tz_offset[0],
            is_interval=bool(is_interval[0]),
            is_time_stamped=bool(is_timestamped[0]),
            null_value=null_val[0],
            min_value=min_val[0],
            max_value=max_val[0],
            mean_value=mean_val[0],
            number_of_ranges=n_ranges[0],
        )

    def write_grid(
        self,
        pathname: str,
        data: Union[np.ndarray, list],
        grid_type: int = 430,
        data_type: int = 0,
        lower_left_x: int = 0,
        lower_left_y: int = 0,
        srs_definition_type: int = 0,
        timezone_raw_offset: int = 0,
        is_interval: int = 0,
        is_time_stamped: int = 0,
        data_units: str = "",
        data_source: str = "",
        srs_name: str = "",
        srs_definition: str = "",
        timezone_id: str = "",
        cell_size: float = 0.0,
        x_coord_of_grid_cell_zero: float = 0.0,
        y_coord_of_grid_cell_zero: float = 0.0,
        null_value: float = -3.4028235e+38,
        compression_size: int = 0,
    ) -> None:
        """Write a gridded/spatial record to the DSS file.

        Args:
            pathname: DSS pathname.
            data: 2D numpy array (ny, nx) of float32 grid values.
            grid_type: Grid type code (430=SHG, 410=HRAP, 420=Albers).
            data_type: Data type code.
            lower_left_x: Lower-left cell X index.
            lower_left_y: Lower-left cell Y index.
            srs_definition_type: SRS definition type code.
            timezone_raw_offset: Time zone raw offset.
            is_interval: Whether data is an interval.
            is_time_stamped: Whether data is time-stamped.
            data_units: Units string.
            data_source: Source string.
            srs_name: SRS name.
            srs_definition: SRS definition string.
            timezone_id: Time zone ID.
            cell_size: Cell size.
            x_coord_of_grid_cell_zero: X coordinate of cell zero.
            y_coord_of_grid_cell_zero: Y coordinate of cell zero.
            null_value: Null/no-data value.
            compression_size: Pre-compressed size (0 for no pre-compression).
        """
        self._check_open()
        lib = _ffi.get_library()

        data_arr = np.asarray(data, dtype=np.float32)
        if data_arr.ndim != 2:
            raise DssError("Grid data must be 2D array")

        ny, nx = data_arr.shape
        flat = np.ascontiguousarray(data_arr.flatten())
        c_data = _np_to_cffi_float(flat)

        max_v = float(np.nanmax(data_arr[data_arr != null_value])) if np.any(data_arr != null_value) else 0.0
        min_v = float(np.nanmin(data_arr[data_arr != null_value])) if np.any(data_arr != null_value) else 0.0
        mean_v = float(np.nanmean(data_arr[data_arr != null_value])) if np.any(data_arr != null_value) else 0.0

        status = lib.hec_dss_gridStore(
            self._dss, _ffi.encode_string(pathname),
            grid_type, data_type,
            lower_left_x, lower_left_y,
            nx, ny,
            0, srs_definition_type,
            timezone_raw_offset, is_interval, is_time_stamped,
            compression_size,
            _ffi.encode_string(data_units),
            _ffi.encode_string(data_source),
            _ffi.encode_string(srs_name),
            _ffi.encode_string(srs_definition),
            _ffi.encode_string(timezone_id),
            cell_size, x_coord_of_grid_cell_zero,
            y_coord_of_grid_cell_zero, null_value,
            max_v, min_v, mean_v,
            _ffi.ffi.NULL,
            _ffi.ffi.NULL,
            c_data,
        )
        check_status(status, pathname=pathname, context="write_grid")
