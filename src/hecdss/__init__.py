"""hecdss - Python interface for HEC-DSS (Data Storage System) version 7 files.

Basic usage::

    from hecdss import DssFile

    with DssFile("example.dss") as dss:
        for entry in dss.catalog():
            print(entry.pathname, entry.record_type_name)
"""

from .core import DssFile
from .catalog import CatalogEntry, form_pathname, parse_pathname
from .timeseries import TimeSeriesResult
from .paired_data import PairedDataResult
from .location import LocationInfo
from .spatial import GridResult
from ._constants import (
    MAX_PATHNAME_LENGTH,
    MAX_PATHNAME_SIZE,
    MINUTE_GRANULARITY,
    SECOND_GRANULARITY,
    record_type_name,
    is_time_series,
    is_regular_time_series,
    is_irregular_time_series,
    is_paired_data,
    is_grid,
    is_text,
)
from ._errors import (
    DssError,
    DssBufferTooSmallError,
    DssCorruptFileError,
    DssDataError,
    DssFileAccessError,
    DssFileNotFoundError,
    DssInvalidArgumentError,
    DssInvalidPathnameError,
    DssInvalidVersionError,
    DssLockError,
    DssMemoryError,
    DssPermissionError,
    DssRecordNotFoundError,
)

__version__ = "0.1.0"

__all__ = [
    # Core
    "DssFile",
    # Data types
    "TimeSeriesResult",
    "PairedDataResult",
    "LocationInfo",
    "GridResult",
    # Catalog
    "CatalogEntry",
    "form_pathname",
    "parse_pathname",
    # Constants
    "MAX_PATHNAME_LENGTH",
    "MAX_PATHNAME_SIZE",
    "MINUTE_GRANULARITY",
    "SECOND_GRANULARITY",
    "record_type_name",
    "is_time_series",
    "is_regular_time_series",
    "is_irregular_time_series",
    "is_paired_data",
    "is_grid",
    "is_text",
    # Errors
    "DssError",
    "DssBufferTooSmallError",
    "DssCorruptFileError",
    "DssDataError",
    "DssFileAccessError",
    "DssFileNotFoundError",
    "DssInvalidArgumentError",
    "DssInvalidPathnameError",
    "DssInvalidVersionError",
    "DssLockError",
    "DssMemoryError",
    "DssPermissionError",
    "DssRecordNotFoundError",
]
