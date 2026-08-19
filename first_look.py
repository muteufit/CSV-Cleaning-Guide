import pandas as pd
import numpy as np

def inspect_csv(filepath):
    """
    First-pass inspection for any CSV dataset.
    Run this before any cleaning.
    """
    print("=" * 60)
    print("FIRST-PASS INSPECTION")
    print("=" * 60)

    # Load the data
    df = pd.read_csv(filepath)

    # 1. Shape
    print(f"\n📊 SHAPE: {df.shape[0]} rows × {df.shape[1]} columns")

    # 2. Column names
    print(f"\n📋 COLUMNS ({len(df.columns)}):")
    for i, col in enumerate(df.columns, 1):
        print(f"   {i}. '{col}'")

    # 3. Data types
    print(f"\n🔢 DATA TYPES:")
    print(df.dtypes)

    # 4. First rows
    print(f"\n👆 FIRST 5 ROWS:")
    print(df.head())

    # 5. Last rows
    print(f"\n👇 LAST 5 ROWS:")
    print(df.tail())

    # 6. Missing values
    print(f"\n❓ MISSING VALUES:")
    missing = df.isnull().sum()
    missing_pct = (missing / len(df) * 100).round(2)
    missing_df = pd.DataFrame({
        'Missing Count': missing,
        'Missing %': missing_pct
    })
    print(missing_df[missing_df['Missing Count'] > 0].sort_values('Missing %', ascending=False))

    # 7. Duplicate rows
    dupes = df.duplicated().sum()
    print(f"\n🔁 DUPLICATE ROWS: {dupes} ({(dupes/len(df)*100):.2f}%)")

    # 8. Unique values for categorical columns (low cardinality)
    print(f"\n🎲 UNIQUE VALUES (categorical columns with ≤ 20 unique values):")
    for col in df.select_dtypes(include=['object']).columns:
        n_unique = df[col].nunique(dropna=False)
        if n_unique <= 20:
            print(f"   '{col}': {n_unique} unique values")
            print(f"      {df[col].value_counts(dropna=False).head(10).to_dict()}")

    # 9. Basic numerical statistics
    print(f"\n📈 NUMERICAL SUMMARY:")
    print(df.describe())

    # 10. Memory usage
    print(f"\n💾 MEMORY USAGE: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")

    print("=" * 60)
    print("END OF INSPECTION")
    print("=" * 60)

    return df

# Usage:
# df = inspect_csv("my_data.csv")

