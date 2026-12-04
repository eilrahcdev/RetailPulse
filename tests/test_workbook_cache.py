"""Parsed-cache hits must preserve source values and follow workbook edits."""

from io import BytesIO
from unittest.mock import patch

import pandas as pd

from src.data_processing import read_workbook


def test_local_cache_preserves_types_and_avoids_reparsing(tmp_path, raw_transactions):
    source = tmp_path / "retail.xlsx"
    raw_transactions.to_excel(source, index=False)
    expected = read_workbook(source)
    with patch("pandas.read_excel", wraps=pd.read_excel) as parse:
        first = read_workbook(source, cache_dir=tmp_path / "cache")
        second = read_workbook(source, cache_dir=tmp_path / "cache")
    assert parse.call_count == 1
    pd.testing.assert_frame_equal(expected, first)
    pd.testing.assert_frame_equal(expected, second)


def test_cache_invalidates_after_source_change(tmp_path, raw_transactions):
    source = tmp_path / "retail.xlsx"
    raw_transactions.to_excel(source, index=False)
    original = read_workbook(source, cache_dir=tmp_path / "cache")
    changed = raw_transactions.copy()
    changed.loc[0, "Quantity"] = 999
    changed.to_excel(source, index=False)
    refreshed = read_workbook(source, cache_dir=tmp_path / "cache")
    assert original.Quantity.iloc[0] != refreshed.Quantity.iloc[0]
    assert refreshed.Quantity.iloc[0] == 999


def test_mixed_source_cell_types_survive_the_cache(tmp_path, raw_transactions):
    source = tmp_path / "retail.xlsx"
    raw = raw_transactions.astype(object).copy()
    raw.loc[0, "Description"] = 123
    raw.loc[1, "Quantity"] = "malformed"
    raw.to_excel(source, index=False)
    expected = read_workbook(source)
    read_workbook(source, cache_dir=tmp_path / "cache")
    with patch("pandas.read_excel", side_effect=AssertionError("Cache must avoid Excel parsing")):
        actual = read_workbook(source, cache_dir=tmp_path / "cache")
    pd.testing.assert_frame_equal(expected, actual)


def test_corrupt_cache_recovers_from_the_workbook(tmp_path, raw_transactions):
    source = tmp_path / "retail.xlsx"
    raw_transactions.to_excel(source, index=False)
    expected = read_workbook(source, cache_dir=tmp_path / "cache")
    next((tmp_path / "cache").glob("*.parquet")).write_bytes(b"invalid parquet")
    recovered = read_workbook(source, cache_dir=tmp_path / "cache")
    pd.testing.assert_frame_equal(expected, recovered)


def test_upload_bytes_are_not_persisted(tmp_path, raw_transactions):
    content = BytesIO()
    raw_transactions.to_excel(content, index=False)
    actual = read_workbook(content.getvalue(), cache_dir=tmp_path / "cache")
    assert len(actual) == len(raw_transactions)
    assert not (tmp_path / "cache").exists()


def test_unwritable_cache_does_not_block_valid_source(tmp_path, raw_transactions):
    source = tmp_path / "retail.xlsx"
    raw_transactions.to_excel(source, index=False)
    cache_file = tmp_path / "not-a-directory"
    cache_file.write_text("occupied")
    actual = read_workbook(source, cache_dir=cache_file)
    pd.testing.assert_frame_equal(read_workbook(source), actual)
