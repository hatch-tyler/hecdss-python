"""Tests for catalog module (no shared library needed)."""

from hecdss.catalog import CatalogEntry, parse_pathname, form_pathname


def test_parse_pathname():
    parts = parse_pathname("/BASIN/LOCATION/FLOW/01JAN2020/1HOUR/OBS/")
    assert parts["A"] == "BASIN"
    assert parts["B"] == "LOCATION"
    assert parts["C"] == "FLOW"
    assert parts["D"] == "01JAN2020"
    assert parts["E"] == "1HOUR"
    assert parts["F"] == "OBS"


def test_parse_pathname_empty_parts():
    parts = parse_pathname("/A/B/C///F/")
    assert parts["A"] == "A"
    assert parts["B"] == "B"
    assert parts["C"] == "C"
    assert parts["D"] == ""
    assert parts["E"] == ""
    assert parts["F"] == "F"


def test_form_pathname():
    path = form_pathname("BASIN", "LOC", "FLOW", "01JAN2020", "1HOUR", "OBS")
    assert path == "/BASIN/LOC/FLOW/01JAN2020/1HOUR/OBS/"


def test_form_pathname_empty_parts():
    path = form_pathname("A", "B", "C", f="F")
    assert path == "/A/B/C///F/"


def test_catalog_entry_str():
    entry = CatalogEntry(pathname="/A/B/FLOW///OBS/", record_type=100)
    s = str(entry)
    assert "/A/B/FLOW///OBS/" in s
    assert "Regular-interval Time Series" in s


def test_catalog_entry_parts():
    entry = CatalogEntry(pathname="/BASIN/LOC/FLOW/01JAN2020/1HOUR/OBS/", record_type=100)
    parts = entry.parts
    assert parts["A"] == "BASIN"
    assert parts["C"] == "FLOW"


def test_catalog_entry_record_type_name():
    entry = CatalogEntry(pathname="/A/B/C/D/E/F/", record_type=200)
    assert entry.record_type_name == "Paired Data"

    entry_unknown = CatalogEntry(pathname="/A/B/C/D/E/F/", record_type=999)
    assert "Unknown" in entry_unknown.record_type_name


def test_catalog_entry_frozen():
    """CatalogEntry should be immutable."""
    entry = CatalogEntry(pathname="/A/B/C/D/E/F/", record_type=100)
    try:
        entry.pathname = "changed"
        assert False, "Should not be able to modify frozen dataclass"
    except AttributeError:
        pass
