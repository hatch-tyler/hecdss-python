"""Tests for paired data read/write with round-trip verification."""

import numpy as np
import pytest

from hecdss import DssFile, PairedDataResult


class TestPairedData:
    """Integration tests for paired data."""

    def test_write_read_single_curve(self, requires_library, tmp_dss_path):
        """Write paired data with one curve and read back."""
        pathname = "/BASIN/LOC/FREQ-FLOW///SINGLE/"
        ordinates = np.array([1.0, 5.0, 10.0, 25.0, 50.0, 100.0])
        values = np.array([500.0, 1000.0, 2000.0, 5000.0, 10000.0, 20000.0])

        with DssFile(tmp_dss_path) as dss:
            dss.write_pd(
                pathname, ordinates, values,
                units_independent="PERCENT",
                units_dependent="CFS",
                type_independent="FREQ",
                type_dependent="FLOW",
            )
            result = dss.read_pd(pathname)

        assert isinstance(result, PairedDataResult)
        assert result.number_ordinates == 6
        assert result.number_curves == 1
        np.testing.assert_array_almost_equal(result.ordinates, ordinates)
        np.testing.assert_array_almost_equal(result.values.flatten(), values)
        assert result.units_independent == "PERCENT"
        assert result.units_dependent == "CFS"

    def test_write_read_multi_curve(self, requires_library, tmp_dss_path):
        """Write paired data with multiple curves and read back."""
        pathname = "/BASIN/LOC/FREQ-FLOW///MULTI/"
        ordinates = np.array([1.0, 5.0, 10.0, 50.0])
        values = np.array([
            [100.0, 200.0, 300.0],
            [500.0, 600.0, 700.0],
            [1000.0, 1200.0, 1400.0],
            [5000.0, 6000.0, 7000.0],
        ], dtype=np.float64)

        with DssFile(tmp_dss_path) as dss:
            dss.write_pd(
                pathname, ordinates, values,
                units_independent="PERCENT",
                units_dependent="CFS",
            )
            result = dss.read_pd(pathname)

        assert result.number_ordinates == 4
        assert result.number_curves == 3
        np.testing.assert_array_almost_equal(result.ordinates, ordinates)
        np.testing.assert_array_almost_equal(result.values, values)

    def test_write_read_with_labels(self, requires_library, tmp_dss_path):
        """Write paired data with curve labels."""
        pathname = "/BASIN/LOC/FREQ-FLOW///LABELED/"
        ordinates = np.array([1.0, 10.0, 100.0])
        values = np.array([
            [100.0, 200.0],
            [1000.0, 2000.0],
            [10000.0, 20000.0],
        ], dtype=np.float64)
        labels = ["Low", "High"]

        with DssFile(tmp_dss_path) as dss:
            dss.write_pd(
                pathname, ordinates, values,
                units_independent="PERCENT",
                units_dependent="CFS",
                labels=labels,
            )
            result = dss.read_pd(pathname)

        assert result.number_curves == 2
        # Labels may have trailing whitespace from DSS storage
        read_labels = [l.strip() for l in result.labels[:2]]
        assert "Low" in read_labels
        assert "High" in read_labels

    def test_to_dataframe(self, requires_library, tmp_dss_path):
        """PairedDataResult.to_dataframe should produce valid DataFrame."""
        pytest.importorskip("pandas")
        import pandas as pd

        pathname = "/BASIN/LOC/FREQ-FLOW///DFTEST/"
        ordinates = np.array([1.0, 10.0, 100.0])
        values = np.array([500.0, 5000.0, 50000.0])

        with DssFile(tmp_dss_path) as dss:
            dss.write_pd(
                pathname, ordinates, values,
                units_independent="PERCENT",
                units_dependent="CFS",
            )
            result = dss.read_pd(pathname)

        df = result.to_dataframe()
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 3

    def test_catalog_shows_paired_data(self, requires_library, tmp_dss_path):
        """Written paired data should appear in catalog."""
        pathname = "/BASIN/LOC/FREQ-FLOW///CAT/"
        ordinates = np.array([1.0, 10.0])
        values = np.array([100.0, 1000.0])

        with DssFile(tmp_dss_path) as dss:
            dss.write_pd(pathname, ordinates, values)
            entries = dss.catalog()

        assert len(entries) >= 1
        assert any("FREQ-FLOW" in e.pathname for e in entries)
