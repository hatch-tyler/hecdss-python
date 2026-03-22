"""Spatial/grid data types for HEC-DSS."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class GridResult:
    """Result from reading a gridded/spatial record from DSS.

    Attributes:
        pathname: The DSS pathname.
        data: 2D numpy array of grid values (float32), shape (ny, nx).
        grid_type: Grid type code (400=undefined, 410=HRAP, 420=Albers, 430=SHG).
        data_type: Data type code.
        lower_left_x: Lower-left cell X index.
        lower_left_y: Lower-left cell Y index.
        number_cells_x: Number of cells in X direction.
        number_cells_y: Number of cells in Y direction.
        cell_size: Cell size.
        x_coord_of_grid_cell_zero: X coordinate of grid cell zero.
        y_coord_of_grid_cell_zero: Y coordinate of grid cell zero.
        srs_name: Spatial reference system name.
        srs_definition: SRS definition string.
        srs_definition_type: SRS definition type code.
        data_units: Data units string.
        data_source: Data source string.
        timezone_id: Time zone ID string.
        timezone_raw_offset: Time zone raw offset.
        is_interval: Whether data represents an interval.
        is_time_stamped: Whether data is time-stamped.
        null_value: Value representing null/no-data.
        min_value: Minimum data value.
        max_value: Maximum data value.
        mean_value: Mean data value.
        number_of_ranges: Number of range categories.
    """

    pathname: str
    data: np.ndarray
    grid_type: int
    data_type: int
    lower_left_x: int
    lower_left_y: int
    number_cells_x: int
    number_cells_y: int
    cell_size: float
    x_coord_of_grid_cell_zero: float
    y_coord_of_grid_cell_zero: float
    srs_name: str
    srs_definition: str
    srs_definition_type: int
    data_units: str
    data_source: str
    timezone_id: str
    timezone_raw_offset: int
    is_interval: bool
    is_time_stamped: bool
    null_value: float
    min_value: float
    max_value: float
    mean_value: float
    number_of_ranges: int

    @property
    def shape(self) -> tuple[int, int]:
        """Grid shape as (ny, nx)."""
        return (self.number_cells_y, self.number_cells_x)

    def to_dataframe(self):
        """Convert to a pandas DataFrame.

        Returns:
            pandas.DataFrame with cell indices as index/columns.

        Raises:
            ImportError: If pandas is not installed.
        """
        import pandas as pd

        return pd.DataFrame(self.data)
