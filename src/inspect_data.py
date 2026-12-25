
import pandas as pd
from pathlib import Path

# Project folder location
BASE_DIR = Path(__file__).resolve().parents[1]

# Dataset folder
DATA_DIR = BASE_DIR / "data" / "raw"

# CSV files
csv_files = list(DATA_DIR.glob("*.csv"))

print("=" * 60)
print("ZIPPT0 - DATASET INSPECTION")
print("=" * 60)

for file in csv_files:

    print(f"\nFILE NAME: {file.name}")
    print("-" * 60)

    # Load dataset
    df = pd.read_csv(file)

    # Dataset shape
    print("Total Rows:", df.shape[0])
    print("Total Columns:", df.shape[1])

    # Column information
    print("\nColumn Names:")
    print(df.columns.tolist())

    # Data types
    print("\nData Types:")
    print(df.dtypes)

    # Missing values
    print("\nMissing Values:")
    print(df.isnull().sum())

    # Duplicate records
    print("\nDuplicate Rows:", df.duplicated().sum())

    # Unique values
    print("\nUnique Values:")
    print(df.nunique())

    # First five records
    print("\nFirst 5 Records:")
    print(df.head())

    print("=" * 60)

print("\nDATASET INSPECTION COMPLETED!")
