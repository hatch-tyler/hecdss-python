"""Tests for grid/spatial read/write."""

import numpy as np
import pytest

from hecdss import DssFile, GridResult


class TestGridData:
    """Integration tests for grid/spatial data."""

    def test_write_read_simple_grid(self, requires_library, tmp_dss_path):
        """Write a simple grid and read back."""
        pathname = "/SHG/BASIN/PRECIP/01JAN2020:0600/01JAN2020:1200/SIM/"
        data = np.array([
            [1.0, 2.0, 3.0, 4.0],
            [5.0, 6.0, 7.0, 8.0],
            [9.0, 10.0, 11.0, 12.0],
        ], dtype=np.float32)

        with DssFile(tmp_dss_path) as dss:
            dss.write_grid(
                pathname, data,
                grid_type=430,  # SHG
                data_units="MM",
                cell_size=2000.0,
            )

        with DssFile(tmp_dss_path) as dss:
            result = dss.read_grid(pathname)

        assert isinstance(result, GridResult)
        assert result.number_cells_x == 4
        assert result.number_cells_y == 3
        assert result.shape == (3, 4)
        assert result.data_units == "MM"
        np.testing.assert_array_almost_equal(result.data, data)

    def test_read_metadata_only(self, requires_library, tmp_dss_path):
        """Read grid metadata without data."""
        pathname = "/SHG/BASIN/PRECIP/01JAN2020:0600/01JAN2020:1200/META/"
        data = np.ones((5, 10), dtype=np.float32) * 3.14

        with DssFile(tmp_dss_path) as dss:
            dss.write_grid(pathname, data, data_units="IN")

        with DssFile(tmp_dss_path) as dss:
            result = dss.read_grid(pathname, retrieve_data=False)

        assert result.number_cells_x == 10
        assert result.number_cells_y == 5
        assert result.data.size == 0  # no data retrieved

    def test_grid_statistics(self, requires_library, tmp_dss_path):
        """Grid min/max/mean should be computed on write."""
        pathname = "/SHG/BASIN/TEMP/01JAN2020:0600/01JAN2020:1200/SIM/"
        data = np.array([[10.0, 20.0], [30.0, 40.0]], dtype=np.float32)

        with DssFile(tmp_dss_path) as dss:
            dss.write_grid(pathname, data, data_units="DEG-C")

        with DssFile(tmp_dss_path) as dss:
            result = dss.read_grid(pathname)

        assert abs(result.min_value - 10.0) < 0.01
        assert abs(result.max_value - 40.0) < 0.01
        assert abs(result.mean_value - 25.0) < 0.01

    def test_write_invalid_1d_raises(self, requires_library, tmp_dss_path):
        """1D data should raise an error."""
        from hecdss import DssError
        pathname = "/SHG/BASIN/PRECIP/01JAN2020:0600/01JAN2020:1200/BAD/"

        with DssFile(tmp_dss_path) as dss:
            with pytest.raises(DssError, match="2D"):
                dss.write_grid(pathname, np.array([1.0, 2.0, 3.0]))

    def test_catalog_shows_grid(self, requires_library, tmp_dss_path):
        """Written grid should appear in catalog."""
        pathname = "/SHG/BASIN/PRECIP/01JAN2020:0600/01JAN2020:1200/CATGRID/"
        data = np.ones((2, 2), dtype=np.float32)

        with DssFile(tmp_dss_path) as dss:
            dss.write_grid(pathname, data)
            entries = dss.catalog()

        assert len(entries) >= 1
        assert any("PRECIP" in e.pathname for e in entries)
