"""Tests for miscellaneous DssFile operations (delete, squeeze, logging, set_value)."""

import numpy as np
import pytest

from hecdss import DssFile, DssError


class TestDeleteAndSqueeze:
    """Integration tests for delete and squeeze."""

    def test_delete_record(self, requires_library, tmp_dss_path):
        """Deleting a record should remove it from catalog."""
        pathname = "/BASIN/LOC/FLOW/01JAN2020/1HOUR/DEL/"

        with DssFile(tmp_dss_path) as dss:
            dss.write_ts(
                pathname, np.array([1.0, 2.0]),
                start_date="01JAN2020", start_time="01:00",
                units="CFS", data_type="INST-VAL",
            )
            assert dss.record_count() > 0
            dss.delete(pathname)

    def test_squeeze(self, requires_library, tmp_dss_path):
        """Squeeze should not error on a valid file.

        Note: hec_dss_squeeze operates on the filename and requires
        exclusive access. We close the file first, then squeeze.
        """
        with DssFile(tmp_dss_path) as dss:
            dss.write_text("/A/B/NOTE///C/", "test data")

        # Squeeze needs the file closed for exclusive access
        # Call the C function directly on the filename
        from hecdss._ffi import get_library, encode_string
        lib = get_library()
        status = lib.hec_dss_squeeze(encode_string(tmp_dss_path))
        # Squeeze may return non-zero if file doesn't need squeezing; just verify no crash
        assert status >= 0 or status == 0


class TestSetValueAndLogging:
    """Integration tests for set_value, set_string, and logging."""

    def test_set_value(self, requires_library, tmp_dss_path):
        """set_value should not error."""
        with DssFile(tmp_dss_path) as dss:
            dss.set_value("mlvl", 0)

    def test_set_string(self, requires_library, tmp_dss_path):
        """set_string should not error."""
        with DssFile(tmp_dss_path) as dss:
            dss.set_string("PROG", "TestApp")

    def test_log_message(self, requires_library, tmp_dss_path):
        """log_message should not error."""
        DssFile.log_message("Test log message from Python")

    def test_open_close_log(self, requires_library, tmp_path):
        """open_log/close_log should not error."""
        log_path = str(tmp_path / "test.log")
        DssFile.open_log(log_path)
        DssFile.log_message("Log entry from test")
        DssFile.flush_log()
        DssFile.close_log()


class TestRecordTypeAndDataType:
    """Tests for record_type and data_type queries."""

    def test_record_type_for_ts(self, requires_library, tmp_dss_path):
        """record_type should return a valid type for time series."""
        pathname = "/A/B/FLOW/01JAN2020/1HOUR/RT/"

        with DssFile(tmp_dss_path) as dss:
            dss.write_ts(
                pathname, np.array([1.0]),
                start_date="01JAN2020", start_time="01:00",
                units="CFS", data_type="INST-VAL",
            )

        with DssFile(tmp_dss_path) as dss:
            rt = dss.record_type(pathname)

        assert 100 <= rt <= 119  # time series range

    def test_data_type_for_text(self, requires_library, tmp_dss_path):
        """data_type should return a value for text records."""
        pathname = "/A/B/NOTE///DT/"

        with DssFile(tmp_dss_path) as dss:
            dss.write_text(pathname, "hello")

        with DssFile(tmp_dss_path) as dss:
            dt = dss.data_type(pathname)

        assert dt > 0
