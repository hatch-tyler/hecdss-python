"""Paired data types for HEC-DSS."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

import numpy as np


@dataclass(frozen=True)
class PairedDataResult:
    """Result from reading a paired data record from DSS.

    Attributes:
        pathname: The DSS pathname of the record.
        ordinates: Array of independent variable values (float64), shape (n_ordinates,).
        values: Array of dependent variable values (float64), shape (n_ordinates, n_curves).
        labels: List of curve label strings.
        units_independent: Units for the independent variable (e.g., "PERCENT").
        units_dependent: Units for the dependent variable (e.g., "CFS").
        type_independent: Type for the independent variable.
        type_dependent: Type for the dependent variable.
    """

    pathname: str
    ordinates: np.ndarray
    values: np.ndarray
    labels: list
    units_independent: str
    units_dependent: str
    type_independent: str
    type_dependent: str

    @property
    def number_ordinates(self) -> int:
        """Number of ordinates (rows)."""
        return len(self.ordinates)

    @property
    def number_curves(self) -> int:
        """Number of curves (columns)."""
        if self.values.ndim == 1:
            return 1
        return self.values.shape[1]

    def to_dataframe(self):
        """Convert to a pandas DataFrame.

        The index is the ordinates, and columns are labeled by curve labels
        (or numbered if no labels are available).

        Returns:
            pandas.DataFrame

        Raises:
            ImportError: If pandas is not installed.
        """
        import pandas as pd

        if self.labels and len(self.labels) >= self.number_curves:
            columns = self.labels[:self.number_curves]
        else:
            columns = [f"curve_{i}" for i in range(self.number_curves)]

        if self.values.ndim == 1:
            data = self.values.reshape(-1, 1)
        else:
            data = self.values

        return pd.DataFrame(
            data,
            index=pd.Index(self.ordinates, name=self.units_independent or "ordinate"),
            columns=columns,
        )
