"""Time series data types and operations for HEC-DSS."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

import numpy as np


@dataclass(frozen=True)
class TimeSeriesResult:
    """Result from reading a time series record from DSS.

    Attributes:
        pathname: The DSS pathname of the record.
        values: Array of data values (float64).
        times: Array of time offsets (int32). For regular TS, these are
            offsets from julian_base_date in units of time_granularity_seconds.
            For irregular TS, these are minutes or seconds from julian_base_date.
        quality: Optional array of quality flags (int32).
        units: Data units string (e.g., "CFS", "MM").
        data_type: Type string (e.g., "PER-AVER", "INST-VAL").
        timezone: Time zone name.
        julian_base_date: Julian base date for time offset calculations.
        time_granularity_seconds: Seconds per unit in times array (60 for minutes, 1 for seconds).
        number_values: Actual number of values read.
        interval_seconds: Time interval in seconds (0 for irregular).
    """

    pathname: str
    values: np.ndarray
    times: np.ndarray
    quality: Optional[np.ndarray]
    units: str
    data_type: str
    timezone: str
    julian_base_date: int
    time_granularity_seconds: int
    number_values: int
    interval_seconds: int = 0

    def to_dataframe(self):
        """Convert to a pandas DataFrame with DatetimeIndex.

        Returns:
            pandas.DataFrame with columns 'value' and optionally 'quality',
            indexed by datetime.

        Raises:
            ImportError: If pandas is not installed.
        """
        import pandas as pd

        datetimes = self._compute_datetimes()
        data = {"value": self.values[:self.number_values]}
        if self.quality is not None and len(self.quality) > 0:
            data["quality"] = self.quality[:self.number_values]

        index = pd.DatetimeIndex(datetimes, name="datetime")
        return pd.DataFrame(data, index=index)

    def to_series(self):
        """Convert to a pandas Series with DatetimeIndex.

        Returns:
            pandas.Series of values indexed by datetime.

        Raises:
            ImportError: If pandas is not installed.
        """
        import pandas as pd

        datetimes = self._compute_datetimes()
        index = pd.DatetimeIndex(datetimes, name="datetime")
        return pd.Series(
            self.values[:self.number_values],
            index=index,
            name=self.units,
        )

    def _compute_datetimes(self) -> list:
        """Convert DSS Julian date + time offsets to Python datetimes."""
        from datetime import datetime, timedelta

        # DSS Julian date epoch: January 1, 4713 BC in the Julian calendar
        # But HEC-DSS uses a modified Julian where day 0 = 01Jan1900
        # The base date is a Julian day number; convert to Python datetime
        # HEC uses: julian 0 = 31Dec1899 (effectively 01Jan1900 - 1)
        base = _julian_to_datetime(self.julian_base_date)
        gran = self.time_granularity_seconds

        datetimes = []
        for i in range(self.number_values):
            t = int(self.times[i])
            dt = base + timedelta(seconds=t * gran)
            datetimes.append(dt)
        return datetimes


def _julian_to_datetime(julian: int):
    """Convert an HEC-DSS Julian date to a Python datetime.

    HEC-DSS Julian dates use 01Jan1900 as day 0 (approximately).
    The exact epoch is determined by the C library's dateToYearMonthDay.
    We use a simplified conversion here; for precise conversion, use
    the C library's date functions via DssFile.julian_to_ymd().
    """
    from datetime import datetime, timedelta

    # HEC-DSS Julian date: days since 31Dec1899
    # Julian 0 = 31 Dec 1899, Julian 1 = 01 Jan 1900
    epoch = datetime(1899, 12, 31)
    return epoch + timedelta(days=julian)
