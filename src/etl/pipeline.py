"""This file extracts penguins data, transforms it by performing calculations, and loads it into another CSV file."""

import argparse
import time
from pathlib import Path

import pandas as pd

needed_columns = ["species", "island", "body_mass_g"]

def extract(path):
    """This function reads the penguins CSV and check that the needed columns exist."""
    penguins_df = pd.read_csv(path)
    missing = [c for c in needed_columns if c not in penguins_df.columns]
    if missing:
        raise ValueError(f"Missing required columns: {missing}")
    return penguins_df


def transform(penguins_df):
    """This function cleans the data and summarizes it by converting body mass to be numeric, droping rows with missing or
    non-positive mass, converting grams to kilograms, then averaging by species and islands.

    It returns (summary: a data frame, and metrics: a dictionary).
    """
    penguins_df = penguins_df.copy()
    penguins_df["body_mass_g"] = pd.to_numeric(penguins_df["body_mass_g"], errors="coerce")

    valid = penguins_df.dropna(subset=needed_columns)
    valid = valid[valid["body_mass_g"] > 0]
    rejected = len(penguins_df) - len(valid)

    valid = valid.assign(body_mass_kg=valid["body_mass_g"] / 1000)
    summary = valid.groupby(["species", "island"], as_index=False).agg(
        penguin_count=("body_mass_kg", "size"),
        avg_body_mass_kg=("body_mass_kg", "mean"),
    )
    summary["avg_body_mass_kg"] = summary["avg_body_mass_kg"].round(2)

    metrics = {
        "rows_read": len(penguins_df),
        "rows_rejected": rejected,
        "rows_written": len(summary),
    }
    return summary, metrics


def load(summary, out_path):
    """This function writes the summary to a CSV file, and creates the folder to hold it if needed."""
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    summary.to_csv(out_path, index=False)
    return out_path


def main():
    parser = argparse.ArgumentParser(description="A penguins ETL pipeline")
    parser.add_argument("--input", default="data/penguins_sample.csv")
    parser.add_argument("--output", default="output/summary.csv")
    args = parser.parse_args()

    start = time.time()
    penguins_df = extract(args.input)
    summary, metrics = transform(penguins_df)
    out = load(summary, args.output)
    elapsed = time.time() - start

    print(
        f"Read {metrics['rows_read']} rows, rejected {metrics['rows_rejected']}, "
        f"wrote {metrics['rows_written']} rows to {out} in {elapsed:.2f}s"
    )


if __name__ == "__main__":
    main()
