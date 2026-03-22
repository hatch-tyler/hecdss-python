"""Catalog support for HEC-DSS files."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from ._constants import MAX_PATHNAME_SIZE, RECORD_TYPE_NAMES, record_type_name


@dataclass(frozen=True)
class CatalogEntry:
    """A single entry in a DSS file catalog.

    Attributes:
        pathname: The full DSS pathname (e.g., "/BASIN/LOC/FLOW/01JAN2020/1HOUR/OBS/").
        record_type: Integer record type code.
    """

    pathname: str
    record_type: int

    @property
    def record_type_name(self) -> str:
        """Human-readable name for the record type."""
        return record_type_name(self.record_type)

    @property
    def parts(self) -> dict[str, str]:
        """Parse the pathname into A-F parts.

        Returns:
            Dictionary with keys 'A' through 'F'.
        """
        return parse_pathname(self.pathname)

    def __str__(self) -> str:
        return f"{self.pathname}  [{self.record_type_name}]"


def parse_pathname(pathname: str) -> dict[str, str]:
    """Parse a DSS pathname into its A-F parts.

    A DSS pathname has the format: /A/B/C/D/E/F/

    Args:
        pathname: Full DSS pathname string.

    Returns:
        Dictionary with keys 'A', 'B', 'C', 'D', 'E', 'F'.
    """
    parts_list = pathname.strip("/").split("/")
    labels = ["A", "B", "C", "D", "E", "F"]
    result = {}
    for i, label in enumerate(labels):
        result[label] = parts_list[i] if i < len(parts_list) else ""
    return result


def form_pathname(
    a: str = "", b: str = "", c: str = "",
    d: str = "", e: str = "", f: str = "",
) -> str:
    """Form a DSS pathname from its A-F parts.

    Args:
        a: A part (project/basin).
        b: B part (location).
        c: C part (parameter).
        d: D part (date).
        e: E part (interval).
        f: F part (version).

    Returns:
        Formatted DSS pathname string.
    """
    return f"/{a}/{b}/{c}/{d}/{e}/{f}/"
