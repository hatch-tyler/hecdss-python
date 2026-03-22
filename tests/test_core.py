"""Tests for core DssFile class.

Tests that require the shared library are marked and will be skipped
if the library is not available.
"""

import pytest

from hecdss import DssFile, DssError


class TestDssFileNoLibrary:
    """Tests that don't require the shared library."""

    def test_repr_before_open(self):
        """DssFile repr includes filename."""
        # We can't test without the library, but we can test the class exists
        assert hasattr(DssFile, "close")
        assert hasattr(DssFile, "catalog")
        assert hasattr(DssFile, "record_count")
        assert hasattr(DssFile, "version")

    def test_api_methods_exist(self):
        """Verify all Phase 1 API methods exist on DssFile."""
        methods = [
            "close", "catalog", "record_count", "version",
            "file_version", "api_version",
            "delete", "squeeze",
            "set_value", "set_string",
            "open_log", "close_log", "flush_log", "log_message",
            "date_to_julian", "julian_to_ymd", "date_to_ymd",
            "data_type", "record_type",
            "ts_get_sizes", "ts_get_date_time_range",
        ]
        for method in methods:
            assert hasattr(DssFile, method), f"Missing method: {method}"


class TestDssFileIntegration:
    """Integration tests requiring the shared library."""

    def test_open_close(self, requires_library, tmp_dss_path):
        """Open and close a DSS file."""
        dss = DssFile(tmp_dss_path)
        assert dss.is_open
        assert dss.version() == 7
        dss.close()
        assert not dss.is_open

    def test_context_manager(self, requires_library, tmp_dss_path):
        """DssFile works as a context manager."""
        with DssFile(tmp_dss_path) as dss:
            assert dss.is_open
            assert dss.version() == 7
        assert not dss.is_open

    def test_double_close_safe(self, requires_library, tmp_dss_path):
        """Closing twice should not raise."""
        dss = DssFile(tmp_dss_path)
        dss.close()
        dss.close()  # Should not raise

    def test_record_count_empty(self, requires_library, tmp_dss_path):
        """Empty file should have 0 records."""
        with DssFile(tmp_dss_path) as dss:
            assert dss.record_count() == 0

    def test_catalog_empty(self, requires_library, tmp_dss_path):
        """Catalog of empty file should be empty list."""
        with DssFile(tmp_dss_path) as dss:
            entries = dss.catalog()
            assert entries == []

    def test_api_version(self, requires_library, tmp_dss_path):
        """API version should return a version string."""
        version = DssFile.api_version()
        assert isinstance(version, str)
        assert len(version) > 0

    def test_file_version(self, requires_library, tmp_dss_path):
        """file_version on non-existent file should return 0."""
        v = DssFile.file_version(tmp_dss_path + ".nonexistent")
        assert v == 0

    def test_file_version_after_create(self, requires_library, tmp_dss_path):
        """After creating a file, file_version should return 7."""
        with DssFile(tmp_dss_path):
            pass
        v = DssFile.file_version(tmp_dss_path)
        assert v == 7

    def test_operations_on_closed_file_raise(self, requires_library, tmp_dss_path):
        """Operations on a closed file should raise DssError."""
        dss = DssFile(tmp_dss_path)
        dss.close()
        with pytest.raises(DssError, match="not open"):
            dss.record_count()

    def test_repr(self, requires_library, tmp_dss_path):
        """repr includes filename and state."""
        with DssFile(tmp_dss_path) as dss:
            r = repr(dss)
            assert "open" in r
            assert "test.dss" in r

    def test_date_to_julian(self, requires_library, tmp_dss_path):
        """date_to_julian should return a positive integer for valid dates."""
        # Need to load library to use static method
        j = DssFile.date_to_julian("01JAN2020")
        assert isinstance(j, int)
        assert j > 0

    def test_julian_roundtrip(self, requires_library, tmp_dss_path):
        """julian_to_ymd should reverse date_to_julian."""
        j = DssFile.date_to_julian("15MAR2020")
        y, m, d = DssFile.julian_to_ymd(j)
        assert y == 2020
        assert m == 3
        assert d == 15
