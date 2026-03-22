"""Location data types for HEC-DSS."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class LocationInfo:
    """Location information associated with a DSS record.

    Attributes:
        x: X coordinate (e.g., longitude or easting).
        y: Y coordinate (e.g., latitude or northing).
        z: Z coordinate (elevation).
        coordinate_system: Coordinate system ID.
        coordinate_id: Coordinate ID.
        horizontal_units: Horizontal units code.
        horizontal_datum: Horizontal datum code.
        vertical_units: Vertical units code.
        vertical_datum: Vertical datum code.
        timezone: Time zone name.
        supplemental: Supplemental information string.
    """

    x: float
    y: float
    z: float
    coordinate_system: int
    coordinate_id: int
    horizontal_units: int
    horizontal_datum: int
    vertical_units: int
    vertical_datum: int
    timezone: str
    supplemental: str

    def __str__(self) -> str:
        return (
            f"LocationInfo(x={self.x}, y={self.y}, z={self.z}, "
            f"tz={self.timezone!r})"
        )
