"""Tests for text record read/write."""

import pytest

from hecdss import DssFile


class TestTextRecords:
    """Integration tests for text records."""

    def test_write_read_roundtrip(self, requires_library, tmp_dss_path):
        """Write text then read it back."""
        pathname = "/PROJECT/LOC/NOTE///COMMENT/"
        text = "This is a test note for the DSS file."

        with DssFile(tmp_dss_path) as dss:
            dss.write_text(pathname, text)
            result = dss.read_text(pathname)

        assert result == text

    def test_write_read_multiline(self, requires_library, tmp_dss_path):
        """Write multiline text and read back."""
        pathname = "/PROJECT/LOC/NOTE///MULTI/"
        text = "Line 1\nLine 2\nLine 3"

        with DssFile(tmp_dss_path) as dss:
            dss.write_text(pathname, text)
            result = dss.read_text(pathname)

        assert result == text

    def test_write_empty_raises(self, requires_library, tmp_dss_path):
        """Writing empty text should raise (C library rejects empty data)."""
        from hecdss import DssError
        pathname = "/PROJECT/LOC/NOTE///EMPTY/"

        with DssFile(tmp_dss_path) as dss:
            with pytest.raises(DssError):
                dss.write_text(pathname, "")

    def test_write_read_long_text(self, requires_library, tmp_dss_path):
        """Write and read a longer text block."""
        pathname = "/PROJECT/LOC/NOTE///LONG/"
        text = "A" * 5000

        with DssFile(tmp_dss_path) as dss:
            dss.write_text(pathname, text)
            result = dss.read_text(pathname, buffer_size=8192)

        assert result == text

    def test_catalog_shows_text(self, requires_library, tmp_dss_path):
        """Text record should appear in catalog."""
        pathname = "/PROJECT/LOC/NOTE///CATTEXT/"

        with DssFile(tmp_dss_path) as dss:
            dss.write_text(pathname, "hello")
            entries = dss.catalog()

        assert len(entries) >= 1
        assert any("NOTE" in e.pathname for e in entries)
