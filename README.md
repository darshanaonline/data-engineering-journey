# Data Engineering Journey

My journey from data analyst to data engineer. Projects, notes, and progress.

## Project: NYC Taxi Data Exploration

A first pandas exploration of NYC Yellow Taxi trip data from the public TLC trip records dataset (~3M rows for January 2024).

**What it demonstrates:**
- Loading Parquet files directly from a URL with pandas
- Quick exploratory data analysis (shape, dtypes, describe, value_counts)

**Run it:**
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python 01_first_query.py
```

## What's next
- Month 1: Python + dimensional modeling
- Month 2: Microsoft Fabric pipelines
- Month 3: Azure Data Factory + dbt