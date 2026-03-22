"""Tests for array record read/write."""

import numpy as np
import pytest

from hecdss import DssFile


class TestArrayRecords:
    """Integration tests for array records."""

    def test_write_read_double_array(self, requires_library, tmp_dss_path):
        """Write double array and read back."""
        pathname = "/PROJECT/LOC/DATA///DOUBLE/"
        values = np.array([1.1, 2.2, 3.3, 4.4, 5.5], dtype=np.float64)

        with DssFile(tmp_dss_path) as dss:
            dss.write_array(pathname, double_values=values)
            result = dss.read_array(pathname)

        np.testing.assert_array_almost_equal(result["double_values"], values)
        assert len(result["int_values"]) == 0
        assert len(result["float_values"]) == 0

    def test_write_read_int_array(self, requires_library, tmp_dss_path):
        """Write integer array and read back."""
        pathname = "/PROJECT/LOC/DATA///INT/"
        values = np.array([10, 20, 30, 40], dtype=np.int32)

        with DssFile(tmp_dss_path) as dss:
            dss.write_array(pathname, int_values=values)
            result = dss.read_array(pathname)

        np.testing.assert_array_equal(result["int_values"], values)

    def test_write_read_float_array(self, requires_library, tmp_dss_path):
        """Write float array and read back."""
        pathname = "/PROJECT/LOC/DATA///FLOAT/"
        values = np.array([1.5, 2.5, 3.5], dtype=np.float32)

        with DssFile(tmp_dss_path) as dss:
            dss.write_array(pathname, float_values=values)
            result = dss.read_array(pathname)

        np.testing.assert_array_almost_equal(result["float_values"], values, decimal=5)

    def test_write_read_mixed_array(self, requires_library, tmp_dss_path):
        """Write array with multiple types."""
        pathname = "/PROJECT/LOC/DATA///MIXED/"
        int_vals = np.array([1, 2, 3], dtype=np.int32)
        double_vals = np.array([1.1, 2.2], dtype=np.float64)

        with DssFile(tmp_dss_path) as dss:
            dss.write_array(pathname, int_values=int_vals, double_values=double_vals)
            result = dss.read_array(pathname)

        np.testing.assert_array_equal(result["int_values"], int_vals)
        np.testing.assert_array_almost_equal(result["double_values"], double_vals)

    def test_write_from_list(self, requires_library, tmp_dss_path):
        """Write array from Python list (auto-conversion)."""
        pathname = "/PROJECT/LOC/DATA///LIST/"

        with DssFile(tmp_dss_path) as dss:
            dss.write_array(pathname, double_values=[1.0, 2.0, 3.0])
            result = dss.read_array(pathname)

        np.testing.assert_array_almost_equal(
            result["double_values"], [1.0, 2.0, 3.0]
        )
