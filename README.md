# Insurance Claims Analytics (Python + SQL)

An end-to-end data analysis project that loads insurance policy and claims data, validates and cleans it,
analyses it with SQL (CTEs and window functions), and produces summary tables and charts.

> **Note:** All data is **synthetic**, generated with a fixed random seed (`src/generate_data.py`). It contains no real
> customer information. A few bad rows (negative amounts, orphan policy IDs, duplicates) are injected on purpose so the
> data-quality step has real issues to catch. Trends in the charts reflect how the data was generated, not real-world behaviour.

## What it does

1. **Generate** 5,000 policies and about 1,300 claims across four products (Motor, Health, Home, Travel).
2. **Validate** the claims table: negative or zero amounts, claims with no matching policy, and duplicate claim IDs.
3. **Clean** by dropping rows that fail those checks (13 of 1,325 rows removed in the default run).
4. **Analyse** with four SQL queries run on an in-memory SQLite database:

| Query | Question answered | SQL features |
|---|---|---|
| `01_loss_ratio_by_product.sql` | Which products pay out more than they earn in premium? | CTEs, joins, aggregation |
| `02_monthly_trend.sql` | How is claim volume changing month to month? | `LAG`, rolling `AVG` window |
| `03_top_claims_per_region.sql` | What are the 3 largest claims in each region? | `RANK() OVER (PARTITION BY ...)` |
| `04_settlement_time.sql` | Which products settle claims slowest? | CTEs, `CROSS JOIN`, `CASE` |

5. **Visualise** results as PNG charts in `outputs/`.

## Sample results (default run)

- Data quality: 4 non-positive amounts, 4 orphan policy IDs and 5 duplicate claim IDs were found and removed.
- Loss ratio by product: Home 1.26, Motor 0.78, Health 0.77, Travel 0.44 (a value above 1 means claims paid exceeded premium).

![Loss ratio](outputs/loss_ratio_by_product.png)
![Monthly claims](outputs/monthly_claims_trend.png)

## Run it

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m src.generate_data     # creates data/policies.csv and data/claims.csv
python -m src.pipeline          # validates, cleans, runs SQL, saves outputs/
python -m unittest discover -s tests -t .   # run the validation tests
```

## Project structure

```
src/generate_data.py   synthetic data generator (seeded)
src/validation.py      data-quality checks and cleaning rules
src/pipeline.py        load -> validate -> clean -> SQL -> charts
sql/                   analysis queries
tests/                 unit tests for the validation logic
data/                  generated CSV files
outputs/               result tables and charts
```

## Skills demonstrated

Python (pandas, NumPy, matplotlib), SQL (CTEs, window functions, joins), data validation and cleaning,
unit testing, reproducible pipelines, and communicating results with tables and charts.

## Ideas to extend

- Replace the synthetic data with a public dataset and re-run the same checks.
- Build a Power BI or Tableau dashboard on top of the `outputs/` tables.
- Add a simple model (for example, claim severity with scikit-learn).
