"""Tests for _errors module (no shared library needed)."""

import pytest

from hecdss._errors import (
    DssError,
    DssBufferTooSmallError,
    DssCorruptFileError,
    DssFileNotFoundError,
    DssInvalidPathnameError,
    DssLockError,
    DssMemoryError,
    DssPermissionError,
    DssRecordNotFoundError,
    check_status,
)


def test_check_status_ok():
    """Status 0 should not raise."""
    check_status(0)
    check_status(0, pathname="/A/B/C/D/E/F/")


def test_check_status_buffer_too_small():
    with pytest.raises(DssBufferTooSmallError):
        check_status(-17)


def test_check_status_file_not_found():
    with pytest.raises(DssFileNotFoundError):
        check_status(4)  # INVALID_FILE_NAME


def test_check_status_permission():
    with pytest.raises(DssPermissionError):
        check_status(9)  # NO_WRITE_PERMISSION


def test_check_status_corrupt():
    with pytest.raises(DssCorruptFileError):
        check_status(12)  # INVALID_DSS_FILE


def test_check_status_lock():
    with pytest.raises(DssLockError):
        check_status(29)  # CANNOT_LOCK_FILE


def test_check_status_memory():
    with pytest.raises(DssMemoryError):
        check_status(34)  # CANNOT_ALLOCATE_MEMORY


def test_check_status_record_not_found():
    with pytest.raises(DssRecordNotFoundError):
        check_status(52)  # RECORD_DOES_NOT_EXIST


def test_check_status_invalid_pathname():
    with pytest.raises(DssInvalidPathnameError):
        check_status(54)  # INVALID_PATHNAME


def test_check_status_negative():
    """Negative status codes (other than -17) should raise DssError."""
    with pytest.raises(DssError):
        check_status(-700)


def test_check_status_includes_pathname():
    with pytest.raises(DssError, match="/A/B/C/D/E/F/"):
        check_status(52, pathname="/A/B/C/D/E/F/")


def test_check_status_includes_context():
    with pytest.raises(DssError, match="my_function"):
        check_status(66, context="my_function")


def test_dss_error_attributes():
    err = DssError("test message", error_code=42, pathname="/A/B/C///F/")
    assert err.error_code == 42
    assert err.pathname == "/A/B/C///F/"
    assert "42" in str(err)
    assert "/A/B/C///F/" in str(err)


def test_dss_error_hierarchy():
    """All specific errors should be subclasses of DssError."""
    assert issubclass(DssFileNotFoundError, DssError)
    assert issubclass(DssPermissionError, DssError)
    assert issubclass(DssCorruptFileError, DssError)
    assert issubclass(DssBufferTooSmallError, DssError)
    assert issubclass(DssRecordNotFoundError, DssError)
    assert issubclass(DssInvalidPathnameError, DssError)
    assert issubclass(DssLockError, DssError)
    assert issubclass(DssMemoryError, DssError)
