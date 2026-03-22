"""Exception hierarchy for HEC-DSS errors."""


class DssError(Exception):
    """Base exception for all DSS errors.

    Attributes:
        message: Human-readable error description.
        error_code: Integer error code from the C library.
        pathname: DSS pathname associated with the error, if any.
    """

    def __init__(self, message: str, error_code: int = -1, pathname: str = ""):
        self.error_code = error_code
        self.pathname = pathname
        if pathname:
            super().__init__(f"{message} [code={error_code}, path={pathname}]")
        elif error_code >= 0:
            super().__init__(f"{message} [code={error_code}]")
        else:
            super().__init__(message)


class DssFileNotFoundError(DssError):
    """DSS file does not exist."""


class DssFileAccessError(DssError):
    """Unable to access or open DSS file."""


class DssPermissionError(DssError):
    """No permission to access or write to DSS file."""


class DssCorruptFileError(DssError):
    """DSS file is damaged or corrupt."""


class DssBufferTooSmallError(DssError):
    """Buffer provided was too small for the data."""


class DssRecordNotFoundError(DssError):
    """Requested record does not exist in the DSS file."""


class DssInvalidPathnameError(DssError):
    """Pathname is invalid."""


class DssInvalidVersionError(DssError):
    """DSS file version is incompatible."""


class DssLockError(DssError):
    """Unable to acquire lock on DSS file."""


class DssMemoryError(DssError):
    """Memory allocation failed."""


class DssInvalidArgumentError(DssError):
    """Invalid argument passed to DSS function."""


class DssDataError(DssError):
    """Error related to data values (missing data, wrong type, etc.)."""


# Map C error codes (from zerrorCodes.h) to Python exception classes.
# Error codes are sequential 0-66.
_ERROR_CODE_MAP = {
    # 0: STATUS_OK - not an error
    1: DssInvalidVersionError,       # INVALID_FILE_VERSION
    2: DssInvalidVersionError,       # INCOMPATIBLE_VERSION
    3: DssInvalidVersionError,       # INCOMPATIBLE_VERSION_6
    4: DssFileNotFoundError,         # INVALID_FILE_NAME
    5: DssFileAccessError,           # NO_EXCLUSIVE_ACCESS
    6: DssFileAccessError,           # UNABLE_TO_ACCESS_FILE
    7: DssPermissionError,           # UNABLE_TO_WRITE_FILE
    8: DssFileAccessError,           # UNABLE_TO_CREATE_FILE
    9: DssPermissionError,           # NO_WRITE_PERMISSION
    10: DssPermissionError,          # NO_PERMISSION
    11: DssPermissionError,          # WRITE_ON_READ_ONLY
    12: DssCorruptFileError,         # INVALID_DSS_FILE
    13: DssCorruptFileError,         # INVALID_ADDRESS
    14: DssInvalidArgumentError,     # INVALID_NUMBER_TO_READ
    15: DssInvalidArgumentError,     # INVALID_NUMBER_TO_WRITE
    16: DssError,                    # WRITE_ERROR
    17: DssError,                    # READ_ERROR
    18: DssCorruptFileError,         # READ_BEYOND_EOF
    19: DssCorruptFileError,         # INVALID_FILE_HEADER
    20: DssCorruptFileError,         # TRUNCATED_FILE
    21: DssCorruptFileError,         # INVALID_HEADER_PARAMETER
    22: DssCorruptFileError,         # DAMAGED_FILE
    23: DssFileAccessError,          # CLOSED_FILE
    24: DssDataError,                # EMPTY_FILE
    25: DssCorruptFileError,         # IFLTAB_CORRUPT
    26: DssCorruptFileError,         # KEY_CORRUPT
    27: DssCorruptFileError,         # KEY3_LOCATION
    28: DssCorruptFileError,         # KEY_VALUE
    29: DssLockError,                # CANNOT_LOCK_FILE
    30: DssLockError,                # CANNOT_LOCK_EXCLUSIVE
    31: DssLockError,                # CANNOT_LOCK_MULTI_USER
    32: DssError,                    # CANNOT_SQUEEZE
    33: DssCorruptFileError,         # INVALID_BIN_STATUS
    34: DssMemoryError,              # CANNOT_ALLOCATE_MEMORY
    35: DssInvalidArgumentError,     # INVALID_PARAMETER
    36: DssInvalidArgumentError,     # INVALID_NUMBER
    37: DssInvalidArgumentError,     # INCOMPATIBLE_CALL
    38: DssError,                    # NON_EMPTY_FILE
    39: DssCorruptFileError,         # BIN_SIZE_CONFLICT
    40: DssDataError,                # DIFFERENT_RECORD_TYPE
    41: DssDataError,                # WRONG_RECORD_TYPE
    42: DssError,                    # NO_UNDELETE_WITH_RECLAIM
    43: DssMemoryError,              # ARRAY_SPACE_EXHAUSTED
    44: DssDataError,                # BOTH_NOTE_KINDS_USED
    45: DssDataError,                # NO_DATA_GIVEN
    46: DssDataError,                # NO_DATA_READ
    47: DssInvalidArgumentError,     # NO_TIME_WINDOW
    48: DssInvalidArgumentError,     # INVALID_DATE_TIME
    49: DssInvalidArgumentError,     # INVALID_INTERVAL
    50: DssDataError,                # TIMES_NOT_ASCENDING
    51: DssDataError,                # DIFFERENT_PROFILE_NUMBER
    52: DssRecordNotFoundError,      # RECORD_DOES_NOT_EXIST
    53: DssDataError,                # RECORD_ALREADY_EXISTS
    54: DssInvalidPathnameError,     # INVALID_PATHNAME
    55: DssCorruptFileError,         # INVALID_RECORD_HEADER
    56: DssBufferTooSmallError,      # ARRAY_TOO_SMALL
    57: DssFileAccessError,          # NOT_OPENED
    58: DssFileNotFoundError,        # FILE_DOES_NOT_EXIST
    59: DssError,                    # FILE_EXISTS
    60: DssInvalidArgumentError,     # NULL_FILENAME
    61: DssInvalidPathnameError,     # NULL_PATHNAME
    62: DssInvalidArgumentError,     # NULL_ARGUMENT
    63: DssInvalidArgumentError,     # NULL_ARRAY
    64: DssDataError,                # VERTICAL_DATUM_ERROR
    65: DssInvalidPathnameError,     # INVALID_F_PART_TAGS
    66: DssError,                    # UNDEFINED_ERROR
}

# Human-readable names for error codes
_ERROR_CODE_NAMES = {
    0: "STATUS_OK",
    1: "INVALID_FILE_VERSION",
    2: "INCOMPATIBLE_VERSION",
    3: "INCOMPATIBLE_VERSION_6",
    4: "INVALID_FILE_NAME",
    5: "NO_EXCLUSIVE_ACCESS",
    6: "UNABLE_TO_ACCESS_FILE",
    7: "UNABLE_TO_WRITE_FILE",
    8: "UNABLE_TO_CREATE_FILE",
    9: "NO_WRITE_PERMISSION",
    10: "NO_PERMISSION",
    11: "WRITE_ON_READ_ONLY",
    12: "INVALID_DSS_FILE",
    13: "INVALID_ADDRESS",
    14: "INVALID_NUMBER_TO_READ",
    15: "INVALID_NUMBER_TO_WRITE",
    16: "WRITE_ERROR",
    17: "READ_ERROR",
    18: "READ_BEYOND_EOF",
    19: "INVALID_FILE_HEADER",
    20: "TRUNCATED_FILE",
    21: "INVALID_HEADER_PARAMETER",
    22: "DAMAGED_FILE",
    23: "CLOSED_FILE",
    24: "EMPTY_FILE",
    25: "IFLTAB_CORRUPT",
    26: "KEY_CORRUPT",
    27: "KEY3_LOCATION",
    28: "KEY_VALUE",
    29: "CANNOT_LOCK_FILE",
    30: "CANNOT_LOCK_EXCLUSIVE",
    31: "CANNOT_LOCK_MULTI_USER",
    32: "CANNOT_SQUEEZE",
    33: "INVALID_BIN_STATUS",
    34: "CANNOT_ALLOCATE_MEMORY",
    35: "INVALID_PARAMETER",
    36: "INVALID_NUMBER",
    37: "INCOMPATIBLE_CALL",
    38: "NON_EMPTY_FILE",
    39: "BIN_SIZE_CONFLICT",
    40: "DIFFERENT_RECORD_TYPE",
    41: "WRONG_RECORD_TYPE",
    42: "NO_UNDELETE_WITH_RECLAIM",
    43: "ARRAY_SPACE_EXHAUSTED",
    44: "BOTH_NOTE_KINDS_USED",
    45: "NO_DATA_GIVEN",
    46: "NO_DATA_READ",
    47: "NO_TIME_WINDOW",
    48: "INVALID_DATE_TIME",
    49: "INVALID_INTERVAL",
    50: "TIMES_NOT_ASCENDING",
    51: "DIFFERENT_PROFILE_NUMBER",
    52: "RECORD_DOES_NOT_EXIST",
    53: "RECORD_ALREADY_EXISTS",
    54: "INVALID_PATHNAME",
    55: "INVALID_RECORD_HEADER",
    56: "ARRAY_TOO_SMALL",
    57: "NOT_OPENED",
    58: "FILE_DOES_NOT_EXIST",
    59: "FILE_EXISTS",
    60: "NULL_FILENAME",
    61: "NULL_PATHNAME",
    62: "NULL_ARGUMENT",
    63: "NULL_ARRAY",
    64: "VERTICAL_DATUM_ERROR",
    65: "INVALID_F_PART_TAGS",
    66: "UNDEFINED_ERROR",
}


def check_status(status: int, pathname: str = "", context: str = "") -> None:
    """Check a status code returned by a C function and raise if non-zero.

    Args:
        status: Integer return code from hecdss C function.
        pathname: DSS pathname for context in error message.
        context: Additional context string (e.g., function name).

    Raises:
        Appropriate DssError subclass if status indicates an error.
    """
    if status == 0:
        return

    # Special case: hecdss API-level error
    if status == -17:
        raise DssBufferTooSmallError(
            "Buffer too small for data", error_code=-17, pathname=pathname
        )

    # Negative status from hec_dss_open means various open failures
    if status < 0:
        code_name = _ERROR_CODE_NAMES.get(abs(status), f"ERROR_{abs(status)}")
        raise DssError(
            f"{context}: operation failed ({code_name})",
            error_code=status,
            pathname=pathname,
        )

    # Positive codes map to zerrorCodes.h
    exc_class = _ERROR_CODE_MAP.get(status, DssError)
    code_name = _ERROR_CODE_NAMES.get(status, f"ERROR_{status}")
    msg = f"{context}: {code_name}" if context else code_name
    raise exc_class(msg, error_code=status, pathname=pathname)
