"""Tests for _constants module (no shared library needed)."""

from hecdss._constants import (
    record_type_name,
    is_time_series,
    is_regular_time_series,
    is_irregular_time_series,
    is_paired_data,
    is_grid,
    is_text,
    RECORD_TYPE_RTS,
    RECORD_TYPE_ITS,
    RECORD_TYPE_PD,
    RECORD_TYPE_TXT,
    RECORD_TYPE_GRID_SHG_T,
)


def test_record_type_name_known():
    assert record_type_name(100) == "Regular-interval Time Series"
    assert record_type_name(200) == "Paired Data"
    assert record_type_name(300) == "Text Data"


def test_record_type_name_unknown():
    name = record_type_name(9999)
    assert "9999" in name
    assert "Unknown" in name


def test_is_time_series():
    assert is_time_series(100)
    assert is_time_series(110)
    assert is_time_series(115)
    assert not is_time_series(200)
    assert not is_time_series(300)


def test_is_regular_time_series():
    assert is_regular_time_series(100)
    assert is_regular_time_series(105)
    assert not is_regular_time_series(110)
    assert not is_regular_time_series(200)


def test_is_irregular_time_series():
    assert is_irregular_time_series(110)
    assert is_irregular_time_series(115)
    assert not is_irregular_time_series(100)


def test_is_paired_data():
    assert is_paired_data(200)
    assert is_paired_data(205)
    assert not is_paired_data(100)


def test_is_grid():
    assert is_grid(400)
    assert is_grid(430)
    assert is_grid(450)
    assert not is_grid(200)


def test_is_text():
    assert is_text(300)
    assert is_text(310)
    assert not is_text(100)
