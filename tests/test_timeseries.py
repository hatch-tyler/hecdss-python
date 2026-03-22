"""Tests for time series read/write with round-trip verification."""

import numpy as np
import pytest

from hecdss import DssFile, TimeSeriesResult


class TestRegularTimeSeries:
    """Integration tests for regular time series."""

    def test_write_read_roundtrip(self, requires_library, tmp_dss_path):
        """Write regular TS then read it back and verify values match."""
        pathname = "/BASIN/LOC/FLOW/01JAN2020/1HOUR/TEST/"
        values = np.array([100.0, 200.0, 300.0, 400.0, 500.0], dtype=np.float64)

        with DssFile(tmp_dss_path) as dss:
            dss.write_ts(
                pathname, values,
                start_date="01JAN2020", start_time="01:00",
                units="CFS", data_type="INST-VAL",
            )

            result = dss.read_ts(
                pathname,
                start_date="01JAN2020", start_time="01:00",
                end_date="01JAN2020", end_time="05:00",
            )

        assert isinstance(result, TimeSeriesResult)
        assert result.number_values == 5
        assert result.units == "CFS"
        assert result.data_type == "INST-VAL"
        np.testing.assert_array_almost_equal(result.values, values)

    def test_write_read_float_storage(self, requires_library, tmp_dss_path):
        """Write TS with save_as_float and verify values round-trip."""
        pathname = "/BASIN/LOC/FLOW/01JAN2020/1HOUR/FLOAT/"
        values = np.array([1.5, 2.5, 3.5], dtype=np.float64)

        with DssFile(tmp_dss_path) as dss:
            dss.write_ts(
                pathname, values,
                start_date="01JAN2020", start_time="01:00",
                units="CFS", data_type="PER-AVER",
                save_as_float=True,
            )

            result = dss.read_ts(
                pathname,
                start_date="01JAN2020", start_time="01:00",
                end_date="01JAN2020", end_time="03:00",
            )

        assert result.number_values == 3
        np.testing.assert_array_almost_equal(result.values, values, decimal=5)

    def test_write_with_quality(self, requires_library, tmp_dss_path):
        """Write TS with quality flags and verify they round-trip."""
        pathname = "/BASIN/LOC/FLOW/01JAN2020/1HOUR/QUAL/"
        values = np.array([10.0, 20.0, 30.0], dtype=np.float64)
        quality = np.array([0, 1, 2], dtype=np.int32)

        # Write
        with DssFile(tmp_dss_path) as dss:
            dss.write_ts(
                pathname, values,
                start_date="01JAN2020", start_time="01:00",
                units="CFS", data_type="INST-VAL",
                quality=quality,
            )

        # Reopen and read (quality metadata now visible)
        with DssFile(tmp_dss_path) as dss:
            result = dss.read_ts(
                pathname,
                start_date="01JAN2020", start_time="01:00",
                end_date="01JAN2020", end_time="03:00",
            )

        assert result.number_values == 3
        assert result.quality is not None
        np.testing.assert_array_equal(result.quality[:3], quality)

    def test_catalog_after_write(self, requires_library, tmp_dss_path):
        """Catalog should contain written record."""
        pathname = "/BASIN/LOC/FLOW/01JAN2020/1HOUR/OBS/"
        values = np.array([1.0, 2.0, 3.0])

        with DssFile(tmp_dss_path) as dss:
            dss.write_ts(
                pathname, values,
                start_date="01JAN2020", start_time="01:00",
                units="CFS", data_type="INST-VAL",
            )
            entries = dss.catalog()

        assert len(entries) >= 1
        paths = [e.pathname for e in entries]
        assert any("FLOW" in p and "OBS" in p for p in paths)

    def test_to_dataframe(self, requires_library, tmp_dss_path):
        """TimeSeriesResult.to_dataframe should produce a valid DataFrame."""
        pytest.importorskip("pandas")
        import pandas as pd

        pathname = "/BASIN/LOC/FLOW/01JAN2020/1HOUR/DF/"
        values = np.array([10.0, 20.0, 30.0])

        with DssFile(tmp_dss_path) as dss:
            dss.write_ts(
                pathname, values,
                start_date="01JAN2020", start_time="01:00",
                units="CFS", data_type="INST-VAL",
            )
            result = dss.read_ts(
                pathname,
                start_date="01JAN2020", start_time="01:00",
                end_date="01JAN2020", end_time="03:00",
            )

        df = result.to_dataframe()
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 3
        assert "value" in df.columns
        assert isinstance(df.index, pd.DatetimeIndex)

    def test_to_series(self, requires_library, tmp_dss_path):
        """TimeSeriesResult.to_series should produce a valid Series."""
        pytest.importorskip("pandas")
        import pandas as pd

        pathname = "/BASIN/LOC/FLOW/01JAN2020/1HOUR/SER/"
        values = np.array([5.0, 10.0])

        with DssFile(tmp_dss_path) as dss:
            dss.write_ts(
                pathname, values,
                start_date="01JAN2020", start_time="01:00",
                units="CFS", data_type="INST-VAL",
            )
            result = dss.read_ts(
                pathname,
                start_date="01JAN2020", start_time="01:00",
                end_date="01JAN2020", end_time="02:00",
            )

        s = result.to_series()
        assert isinstance(s, pd.Series)
        assert len(s) == 2

    def test_ts_get_date_time_range(self, requires_library, tmp_dss_path):
        """ts_get_date_time_range should return valid range after write."""
        pathname = "/BASIN/LOC/FLOW/01JAN2020/1HOUR/RNG/"
        values = np.array([1.0, 2.0, 3.0, 4.0, 5.0])

        with DssFile(tmp_dss_path) as dss:
            dss.write_ts(
                pathname, values,
                start_date="01JAN2020", start_time="01:00",
                units="CFS", data_type="INST-VAL",
            )
            fj, fs, lj, ls = dss.ts_get_date_time_range(pathname)

        assert fj > 0
        assert lj >= fj

    def test_large_timeseries(self, requires_library, tmp_dss_path):
        """Write and read a larger time series (1000 values).

        Note: Regular TS may pad to block boundaries, so we verify
        the first 1000 values match what was written.
        """
        pathname = "/BASIN/LOC/FLOW/01JAN2020/1HOUR/LARGE/"
        values = np.arange(1000, dtype=np.float64)

        with DssFile(tmp_dss_path) as dss:
            dss.write_ts(
                pathname, values,
                start_date="01JAN2020", start_time="01:00",
                units="CFS", data_type="INST-VAL",
            )
            result = dss.read_ts(
                pathname,
                start_date="01JAN2020", start_time="01:00",
                end_date="12FEB2020", end_time="16:00",
            )

        # Regular TS may return more values (padded to block boundaries)
        assert result.number_values >= 1000
        np.testing.assert_array_almost_equal(result.values[:1000], values)
