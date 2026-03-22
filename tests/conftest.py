"""Shared test fixtures for hecdss tests."""

import os
import tempfile

import pytest


@pytest.fixture
def tmp_dss_path(tmp_path):
    """Return a path for a temporary DSS file (not yet created)."""
    return str(tmp_path / "test.dss")


@pytest.fixture
def requires_library():
    """Skip test if hecdss shared library is not available."""
    try:
        from hecdss._ffi import get_library
        get_library()
    except OSError:
        pytest.skip(
            "hecdss shared library not available. "
            "Set HECDSS_LIBRARY env var or build the library first."
        )
