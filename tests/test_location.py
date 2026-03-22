"""Tests for location read/write."""

import pytest

from hecdss import DssFile, LocationInfo


class TestLocation:
    """Integration tests for location data."""

    def test_write_read_roundtrip(self, requires_library, tmp_dss_path):
        """Write location then read back and verify."""
        pathname = "/BASIN/LOC/FLOW/01JAN2020/1HOUR/OBS/"

        with DssFile(tmp_dss_path) as dss:
            # Must have a record first - write some TS data
            import numpy as np
            dss.write_ts(
                pathname, np.array([1.0, 2.0]),
                start_date="01JAN2020", start_time="01:00",
                units="CFS", data_type="INST-VAL",
            )

            dss.write_location(
                pathname,
                x=-121.5, y=38.5, z=100.0,
                coordinate_system=2,
                horizontal_datum=1,
                timezone="PST",
                supplemental="Test location info",
            )

        with DssFile(tmp_dss_path) as dss:
            loc = dss.read_location(pathname)

        assert isinstance(loc, LocationInfo)
        assert abs(loc.x - (-121.5)) < 0.001
        assert abs(loc.y - 38.5) < 0.001
        assert abs(loc.z - 100.0) < 0.001
        assert loc.coordinate_system == 2
        assert loc.horizontal_datum == 1

    def test_write_read_with_supplemental(self, requires_library, tmp_dss_path):
        """Location supplemental info should round-trip."""
        pathname = "/BASIN/LOC/STAGE/01JAN2020/1HOUR/OBS/"

        with DssFile(tmp_dss_path) as dss:
            import numpy as np
            dss.write_ts(
                pathname, np.array([1.0]),
                start_date="01JAN2020", start_time="01:00",
                units="FT", data_type="INST-VAL",
            )
            dss.write_location(
                pathname,
                x=-120.0, y=37.0,
                supplemental="key:value;another:data",
            )

        with DssFile(tmp_dss_path) as dss:
            loc = dss.read_location(pathname)

        assert "key:value" in loc.supplemental

    def test_location_str(self):
        """LocationInfo __str__ should include coordinates."""
        loc = LocationInfo(
            x=-121.5, y=38.5, z=0.0,
            coordinate_system=0, coordinate_id=0,
            horizontal_units=0, horizontal_datum=0,
            vertical_units=0, vertical_datum=0,
            timezone="PST", supplemental="",
        )
        s = str(loc)
        assert "-121.5" in s
        assert "38.5" in s
        assert "PST" in s
