"""This file holds the tests for the penguins ETL pipeline."""

import pandas as pd
from etl.pipeline import extract, load, transform

SAMPLE_VALUES = "data/penguins_sample.csv"
EXPECTED_VALUES = "expected/summary.csv"
SUMMARY_COLUMNS = ["species", "island", "penguin_count", "avg_body_mass_kg"]


def test_extraction():
    """Input: sample CSV. Expected: 19 records with the key fields."""
    df = extract(SAMPLE_VALUES)

    assert len(df) == 19
    for column in ["species", "island", "body_mass_g"]:
        assert column in df.columns


def test_transformations():
    """Input: two Adelie/Dream penguins, 3000 g and 4000 g.
    Expected: one row, count 2, average 3.5 kg."""
    df = pd.DataFrame(
        {
            "species": ["Adelie", "Adelie"],
            "island": ["Dream", "Dream"],
            "body_mass_g": [3000, 4000],
        }
    )

    summary, metrics = transform(df)

    assert len(summary) == 1
    assert summary.loc[0, "penguin_count"] == 2
    assert summary.loc[0, "avg_body_mass_kg"] == 3.5
    assert metrics["rows_rejected"] == 0


def test_missing_values():
    """Input: two rows, one with a missing body mass.
    Expected: that row is rejected and not counted in the summary."""
    df = pd.DataFrame(
        {
            "species": ["Adelie", "Adelie"],
            "island": ["Dream", "Dream"],
            "body_mass_g": [3000, None],
        }
    )

    summary, metrics = transform(df)

    assert metrics["rows_read"] == 2
    assert metrics["rows_rejected"] == 1
    assert summary.loc[0, "penguin_count"] == 1
    assert summary.loc[0, "avg_body_mass_kg"] == 3.0


def test_load(tmp_path):
    """Input: a one-row summary. Expected: the saved CSV reads back identically."""
    summary = pd.DataFrame(
        {
            "species": ["Gentoo"],
            "island": ["Biscoe"],
            "penguin_count": [3],
            "avg_body_mass_kg": [4.88],
        }
    )
    out_file = tmp_path / "summary.csv"

    load(summary, out_file)
    saved = pd.read_csv(out_file)

    assert list(saved.columns) == SUMMARY_COLUMNS
    pd.testing.assert_frame_equal(saved, summary)


def test_full_pipeline(tmp_path):
    """Input: sample CSV through extract, transform, and load.
    Expected: saved file equals expected/summary.csv (4 groups)."""
    out_file = tmp_path / "summary.csv"

    df = extract(SAMPLE_VALUES)
    summary, metrics = transform(df)
    load(summary, out_file)

    actual = pd.read_csv(out_file)
    expected = pd.read_csv(EXPECTED_VALUES)
    pd.testing.assert_frame_equal(actual, expected)
    assert metrics["rows_rejected"] == 1
