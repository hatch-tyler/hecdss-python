"""Tests targeting remaining coverage gaps."""

import numpy as np
import pytest

from hecdss import DssFile, DssError, PairedDataResult, GridResult
from hecdss._ffi import new_double, new_float, decode_buffer, ffi
from hecdss.timeseries import _julian_to_datetime


class TestIrregularTimeSeries:
    """Tests for irregular time series write."""

    def test_write_read_irregular(self, requires_library, tmp_dss_path):
        """Write irregular TS and read back."""
        pathname = "/BASIN/LOC/STAGE//IR-MONTH/OBS/"
        # Times in minutes from base date
        times = np.array([60, 120, 240, 480], dtype=np.int32)
        values = np.array([10.0, 20.0, 15.0, 25.0], dtype=np.float64)

        with DssFile(tmp_dss_path) as dss:
            dss.write_ts_irregular(
                pathname, times, values,
                time_granularity_seconds=60,
                start_date_base="01JAN2020",
                units="FT", data_type="INST-VAL",
            )

        with DssFile(tmp_dss_path) as dss:
            result = dss.read_ts(pathname,
                                 start_date="01JAN2020", start_time="00:00",
                                 end_date="01JAN2020", end_time="24:00")

        assert result.number_values >= 4
        assert result.units == "FT"

    def test_write_irregular_with_quality(self, requires_library, tmp_dss_path):
        """Write irregular TS with quality flags."""
        pathname = "/BASIN/LOC/STAGE//IR-MONTH/QUAL/"
        times = np.array([60, 120], dtype=np.int32)
        values = np.array([5.0, 10.0], dtype=np.float64)
        quality = np.array([0, 3], dtype=np.int32)

        with DssFile(tmp_dss_path) as dss:
            dss.write_ts_irregular(
                pathname, times, values,
                time_granularity_seconds=60,
                start_date_base="01JAN2020",
                units="FT", data_type="INST-VAL",
                quality=quality,
            )

        with DssFile(tmp_dss_path) as dss:
            result = dss.read_ts(pathname,
                                 start_date="01JAN2020", start_time="00:00",
                                 end_date="01JAN2020", end_time="24:00")

        assert result.number_values >= 2


class TestPairedDataEdgeCases:
    """Tests for PairedDataResult edge cases."""

    def test_to_dataframe_no_labels(self, requires_library, tmp_dss_path):
        """to_dataframe should use numbered columns when no labels."""
        pytest.importorskip("pandas")

        pathname = "/BASIN/LOC/FREQ-FLOW///NOLABEL/"
        ordinates = np.array([1.0, 10.0])
        values = np.array([[100.0, 200.0], [1000.0, 2000.0]], dtype=np.float64)

        with DssFile(tmp_dss_path) as dss:
            dss.write_pd(pathname, ordinates, values)
            result = dss.read_pd(pathname)

        # Clear labels to test fallback
        result_no_labels = PairedDataResult(
            pathname=result.pathname,
            ordinates=result.ordinates,
            values=result.values,
            labels=[],
            units_independent=result.units_independent,
            units_dependent=result.units_dependent,
            type_independent=result.type_independent,
            type_dependent=result.type_dependent,
        )
        df = result_no_labels.to_dataframe()
        assert "curve_0" in df.columns
        assert "curve_1" in df.columns

    def test_number_curves_1d(self):
        """number_curves should be 1 for 1D values."""
        pd = PairedDataResult(
            pathname="/A/B/C///F/",
            ordinates=np.array([1.0, 2.0]),
            values=np.array([10.0, 20.0]),
            labels=[],
            units_independent="", units_dependent="",
            type_independent="", type_dependent="",
        )
        assert pd.number_curves == 1
        assert pd.number_ordinates == 2


class TestGridEdgeCases:
    """Tests for GridResult edge cases."""

    def test_to_dataframe(self, requires_library, tmp_dss_path):
        """GridResult.to_dataframe should produce valid DataFrame."""
        pytest.importorskip("pandas")
        import pandas as pd

        pathname = "/SHG/BASIN/PRECIP/01JAN2020:0600/01JAN2020:1200/GDFTEST/"
        data = np.array([[1.0, 2.0], [3.0, 4.0]], dtype=np.float32)

        with DssFile(tmp_dss_path) as dss:
            dss.write_grid(pathname, data, data_units="MM")

        with DssFile(tmp_dss_path) as dss:
            result = dss.read_grid(pathname)

        df = result.to_dataframe()
        assert isinstance(df, pd.DataFrame)
        assert df.shape == (2, 2)


class TestFfiHelpers:
    """Tests for _ffi helper functions."""

    def test_new_double(self):
        d = new_double()
        d[0] = 3.14
        assert abs(d[0] - 3.14) < 1e-10

    def test_new_float(self):
        f = new_float()
        f[0] = 2.5
        assert abs(f[0] - 2.5) < 0.001

    def test_decode_buffer_null(self):
        assert decode_buffer(ffi.NULL) == ""

    def test_decode_buffer_with_trailing_spaces(self):
        buf = ffi.new("char[20]", b"hello   ")
        result = decode_buffer(buf, 20)
        assert result == "hello"


class TestJulianDateConversion:
    """Tests for Julian date conversion helper."""

    def test_julian_to_datetime_epoch(self):
        """Julian 0 should be 31 Dec 1899."""
        from datetime import datetime
        dt = _julian_to_datetime(0)
        assert dt.year == 1899
        assert dt.month == 12
        assert dt.day == 31

    def test_julian_to_datetime_day1(self):
        """Julian 1 should be 01 Jan 1900."""
        from datetime import datetime
        dt = _julian_to_datetime(1)
        assert dt.year == 1900
        assert dt.month == 1
        assert dt.day == 1
