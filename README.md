# Penguins ETL Pipeline

This pipeline reads a CSV of penguin data, removes rows with missing body mass, converts the body mass from grams to kilograms, and groups the penguins by species and island. It saves the number of penguins and their average body mass for each group to `output/summary.csv`. It runs in a Docker container, so anyone with Docker can easily run it.

## Data

The data is the Palmer Penguins dataset. It has measurements (like body mass and flipper length) for 344 penguins from three species living on islands in Antarctica.

- Collected by Dr. Kristen Gorman and the Palmer Station Antarctica LTER.
- CSV from the `palmerpenguins` package by Allison Horst, Alison Hill, and Kristen Gorman was retrieved from https://raw.githubusercontent.com/allisonhorst/palmerpenguins/main/inst/extdata/penguins.csv

The repo includes a small sample, `data/penguins_sample.csv`, with 19 rows. One row has missing values, which the pipeline removes.

## Diagram

![Architecture diagram](assets/ETL_Architecture.png)

## How it works

- **Extract:** reads the CSV file.
- **Transform:** removes rows with missing body mass, converts body mass from grams to kilograms, then finds the count and average mass for each species and island.
- **Load:** saves the results to a CSV file.

## Build

You only need Docker.

```bash
docker build -t penguins-etl .
```

## Run

```bash
docker run --rm -v "$(pwd)/data:/app/data" -v "$(pwd)/output:/app/output" penguins-etl
```

The two `-v` parts connect the `data` and `output` folders on your computer to the container. That way the result stays on your computer after the container stops.

You should see:

```
Read 19 rows, rejected 1, wrote 4 rows to output/summary.csv in 0.01s
```

## Test

```bash
docker run --rm penguins-etl pytest -q
```

There are 5 tests. A passing run ends with `5 passed`.

## Output

The result is saved to `output/summary.csv`. It has these columns: `species`, `island`, `penguin_count`, and `avg_body_mass_kg`.

Expected result for the sample:

```csv
species,island,penguin_count,avg_body_mass_kg
Adelie,Dream,3,3.48
Adelie,Torgersen,9,3.77
Chinstrap,Dream,3,3.68
Gentoo,Biscoe,3,4.88
```

The same result is saved in `expected/summary.csv`.

## Configuration

Nothing needs to be set up. The pipeline reads `data/penguins_sample.csv` and writes `output/summary.csv` by default.

## Credits

- Data: Palmer Penguins dataset (see the Data section above).
- Built with Python, pandas, pytest, uv, and Docker.
- Code is under the MIT License (see `LICENSE`).
