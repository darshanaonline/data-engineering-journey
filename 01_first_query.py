"""
First exploration of NYC Yellow Taxi trip data.
Loads one month of data from the public NYC TLC trip records,
then prints summary statistics.
"""

import pandas as pd

# NYC Taxi & Limousine Commission publishes monthly Parquet files publicly.
# This URL is the January 2024 Yellow Taxi data (~3M trips, ~50MB).
URL = "https://d37ci6vzurychx.cloudfront.net/trip-data/yellow_tripdata_2024-01.parquet"

print("Downloading NYC Yellow Taxi data for January 2024...")
print("(This is about 50 MB — first run takes ~30 seconds)\n")

# pandas can read Parquet directly from a URL. No manual download needed.
df = pd.read_parquet(URL)

print("=" * 60)
print("DATASET OVERVIEW")
print("=" * 60)

# Shape: how many rows and columns?
rows, cols = df.shape
print(f"Rows:    {rows:,}")
print(f"Columns: {cols}")

# Columns and their data types
print("\nColumn names and types:")
print(df.dtypes)

# First 5 rows
print("\n" + "=" * 60)
print("FIRST 5 ROWS")
print("=" * 60)
print(df.head())

# Summary statistics on numeric columns
print("\n" + "=" * 60)
print("SUMMARY STATISTICS (numeric columns)")
print("=" * 60)
print(df.describe())

# A first real question: what's the average trip distance and fare?
print("\n" + "=" * 60)
print("QUICK INSIGHTS")
print("=" * 60)
avg_distance = df['trip_distance'].mean()
avg_fare = df['fare_amount'].mean()
print(f"Average trip distance: {avg_distance:.2f} miles")
print(f"Average fare:          ${avg_fare:.2f}")

# How many trips by payment type?
print("\nTrips by payment type:")
print(df['payment_type'].value_counts())