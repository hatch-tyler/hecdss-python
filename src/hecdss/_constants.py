"""Constants for HEC-DSS record types, error codes, and other enumerations."""

# Maximum pathname size (including null terminator)
MAX_PATHNAME_SIZE = 394
MAX_PATHNAME_LENGTH = 393
MAX_PART_SIZE = 129
MAX_FILENAME_LENGTH = 1024

# Buffer size for string fields (units, type, timezone, etc.)
STRING_BUFFER_SIZE = 256

# hecdss API error code
BUFFER_TOO_SMALL = -17

# --- Record Types ---

RECORD_TYPE_RTS = 100          # Regular-interval time series (floats)
RECORD_TYPE_RTPA = 101         # Regular-interval TS pattern
RECORD_TYPE_RTPR = 102         # Regular-interval TS profile
RECORD_TYPE_RTD = 105          # Regular-interval TS (doubles)
RECORD_TYPE_RTPD = 107         # Regular-interval TS double profile
RECORD_TYPE_ITS = 110          # Irregular-interval time series (floats)
RECORD_TYPE_ITPA = 111         # Irregular-interval TS pattern
RECORD_TYPE_ITPR = 112         # Irregular-interval TS profile
RECORD_TYPE_ITD = 115          # Irregular-interval TS (doubles)
RECORD_TYPE_ITPD = 117         # Irregular-interval TS double profile
RECORD_TYPE_PD = 200           # Paired data (floats)
RECORD_TYPE_PDD = 205          # Paired data (doubles)
RECORD_TYPE_TXT = 300          # Text data
RECORD_TYPE_TXTT = 310         # Text table
RECORD_TYPE_GRID_UNDEF_T = 400   # Gridded - undefined with time
RECORD_TYPE_GRID_UNDEF = 401     # Gridded - undefined
RECORD_TYPE_GRID_HRAP_T = 410    # Gridded - HRAP with time
RECORD_TYPE_GRID_HRAP = 411      # Gridded - HRAP
RECORD_TYPE_GRID_ALBERS_T = 420  # Gridded - Albers with time
RECORD_TYPE_GRID_ALBERS = 421    # Gridded - Albers
RECORD_TYPE_GRID_SHG_T = 430     # Gridded - SHG with time
RECORD_TYPE_GRID_SHG = 431       # Gridded - SHG
RECORD_TYPE_TIN = 450          # Spatial TIN
RECORD_TYPE_ARRAY = 90         # Generic array
RECORD_TYPE_INT_ARRAY = 91     # Integer array
RECORD_TYPE_FLOAT_ARRAY = 92   # Float array
RECORD_TYPE_DOUBLE_ARRAY = 93  # Double array
RECORD_TYPE_LOCATION = 20      # Location data
RECORD_TYPE_FILE = 600         # Stored file
RECORD_TYPE_IMAGE = 610        # Stored image

RECORD_TYPE_NAMES = {
    100: "Regular-interval Time Series",
    101: "Regular-interval Time Series Pattern",
    102: "Regular-interval Time Series Profile",
    105: "Regular-interval Time Series (doubles)",
    107: "Regular-interval Time Series Double Profile",
    110: "Irregular-interval Time Series",
    111: "Irregular-interval Time Series Pattern",
    112: "Irregular-interval Time Series Profile",
    115: "Irregular-interval Time Series (doubles)",
    117: "Irregular-interval Time Series Double Profile",
    200: "Paired Data",
    205: "Paired Data (doubles)",
    300: "Text Data",
    310: "Text Table",
    400: "Gridded - Undefined with time",
    401: "Gridded - Undefined",
    410: "Gridded - HRAP with time",
    411: "Gridded - HRAP",
    420: "Gridded - Albers with time",
    421: "Gridded - Albers",
    430: "Gridded - SHG with time",
    431: "Gridded - SHG",
    450: "Spatial TIN",
    90: "Array",
    91: "Integer Array",
    92: "Float Array",
    93: "Double Array",
    20: "Location",
    600: "File",
    610: "Image",
}


def record_type_name(record_type: int) -> str:
    """Return human-readable name for a record type code."""
    return RECORD_TYPE_NAMES.get(record_type, f"Unknown ({record_type})")


def is_time_series(record_type: int) -> bool:
    """Return True if the record type is a time series type."""
    return 100 <= record_type <= 119


def is_regular_time_series(record_type: int) -> bool:
    """Return True if the record type is a regular-interval time series."""
    return 100 <= record_type <= 109


def is_irregular_time_series(record_type: int) -> bool:
    """Return True if the record type is an irregular-interval time series."""
    return 110 <= record_type <= 119


def is_paired_data(record_type: int) -> bool:
    """Return True if the record type is paired data."""
    return record_type in (200, 205)


def is_grid(record_type: int) -> bool:
    """Return True if the record type is a grid/spatial type."""
    return 400 <= record_type <= 450


def is_text(record_type: int) -> bool:
    """Return True if the record type is text data."""
    return record_type in (300, 310)


# --- Time Series Storage Flags ---

# Regular time series storage flags
TS_REPLACE_ALL = 0
TS_REPLACE_MISSING_ONLY = 1
TS_WRITE_EVEN_IF_ALL_MISSING = 2
TS_DELETE_IF_ALL_MISSING = 3
TS_REPLACE_WITH_NON_MISSING = 4

# Irregular time series storage flags
ITS_MERGE = 0
ITS_DELETE_INSERT = 1

# --- Time Granularity ---
MINUTE_GRANULARITY = 60
SECOND_GRANULARITY = 1
