# The Complete Beginner's Guide to Cleaning Any CSV Dataset with Python and Pandas

> **Your goal:** Learn how a data analyst *thinks*, not just which commands to type.

---

## Table of Contents

1. [The Analyst Mindset](#the-analyst-mindset)
2. [The Workflow](#the-workflow)
3. [How to Think When You Receive a New CSV](#how-to-think-when-you-receive-a-new-csv)
4. [First-Pass Inspection Script](#first-pass-inspection-script)
5. [Detailed Cleaning Topics](#detailed-cleaning-topics)
6. [From Raw CSV to Clean Dataset](#from-raw-csv-to-clean-dataset)
7. [Never Do These Things Automatically](#never-do-these-things-automatically)
8. [Universal CSV Cleaning Checklist](#universal-csv-cleaning-checklist)
9. [Compact One-Page Reference](#compact-one-page-reference)

---

## The Analyst Mindset

Before you write a single line of code, understand this:

**Cleaning data is not about making a dataset look nice. It is about making a dataset *trustworthy*.**

Every row represents something real — a person, a transaction, a measurement, an event. When you change a value, you are making a claim about reality. That claim must be defensible.

A data analyst does not "fix" data blindly. A data analyst:
- **Observes** before acting
- **Questions** before assuming
- **Documents** every decision
- **Validates** every change

---

## The Workflow

```
Understand → Inspect → Identify → Investigate → Decide → Clean → Validate → Save
```

| Stage | What You Do | Key Question |
|-------|-------------|--------------|
| **Understand** | Learn what the dataset is supposed to represent | *What does each row mean?* |
| **Inspect** | Look at structure, shape, types, first impressions | *What am I looking at?* |
| **Identify** | Spot problems: missing values, weird formats, duplicates | *What looks wrong?* |
| **Investigate** | Dig into the root cause of each problem | *Why is this wrong?* |
| **Decide** | Choose the best cleaning strategy for each problem | *What is the least harmful fix?* |
| **Clean** | Apply the chosen fixes with code | *Am I changing only what I intended?* |
| **Validate** | Verify that the cleaning worked and did not break anything | *Is the data now correct and consistent?* |
| **Save** | Preserve the original, save the cleaned version, document everything | *Can someone else reproduce what I did?* |

---

## How to Think When You Receive a New CSV

Before you touch the data, run through this mental checklist:

### Step 1: Understand the Context
- [ ] **What is this dataset about?** (Sales? Patients? Survey responses?)
- [ ] **Where did it come from?** (Database export? Manual entry? Web scrape?)
- [ ] **Who created it?** (A system? A person? Multiple people?)
- [ ] **When was it created?** (Is it a snapshot or accumulated over time?)
- [ ] **What question am I supposed to answer with this data?**

### Step 2: Understand the Structure
- [ ] **What does one row represent?** (One customer? One transaction? One product?)
- [ ] **What is the granularity?** (Daily? Per customer? Per item?)
- [ ] **Is there a unique identifier?** (Should there be one?)
- [ ] **Are there calculated columns?** (Columns derived from other columns?)

### Step 3: Set Expectations
- [ ] **How many rows should there be?** (Ballpark estimate)
- [ ] **What columns should exist?** (Based on the domain)
- [ ] **What data types should each column have?** (Numbers, dates, text, categories)
- [ ] **What ranges are reasonable?** (Age 0-120? Prices positive? Dates in the past?)
- [ ] **What relationships should hold?** (End date after start date? Total = sum of parts?)

### Step 4: Prepare for Surprises
- [ ] **Assume the data is messier than it looks.**
- [ ] **Assume missing values mean something.**
- [ ] **Assume text fields contain invisible characters.**
- [ ] **Assume numbers are stored as text.**
- [ ] **Assume dates are in multiple formats.**
- [ ] **Assume someone made a typo.**

> **Important Principle:** *The first time you look at a dataset, your job is to listen to what the data is telling you — not to tell the data what it should be.*

---

## First-Pass Inspection Script

Run this script on **every** new CSV before you do anything else. It gives you the "lay of the land."

```python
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
```

**Why this script matters:**
- It forces you to look at the *whole* dataset, not just the first few rows.
- It surfaces problems you might not notice if you jump straight into cleaning.
- It gives you a baseline to compare against after cleaning.

---

## Detailed Cleaning Topics

---

### 1. Loading a CSV

**Problem:**
A CSV file might not load correctly. You get encoding errors, columns merged together, or the wrong separator used.

**What to ask:**
- What encoding is this file? (UTF-8? Latin-1? Windows-1252?)
- What delimiter separates columns? (Comma? Semicolon? Tab?)
- Does the file have a header row?
- Are there quoted fields that contain the delimiter?
- Are there comments or metadata lines at the top?

**How to detect it:**
```python
# Try the default first
df = pd.read_csv("data.csv")

# If that fails, try common alternatives
df = pd.read_csv("data.csv", encoding="latin-1")        # Common for European files
df = pd.read_csv("data.csv", encoding="utf-8-sig")      # Handles BOM (Byte Order Mark)
df = pd.read_csv("data.csv", sep=";")                   # European Excel exports often use semicolons
df = pd.read_csv("data.csv", sep="\t")                 # Tab-separated
df = pd.read_csv("data.csv", skiprows=3)                # Skip metadata lines at top
df = pd.read_csv("data.csv", header=None)               # No header row
df = pd.read_csv("data.csv", names=["A", "B", "C"])     # Provide your own headers
```

**How to investigate:**
- Open the raw file in a text editor (VS Code, Notepad++) to see the actual structure.
- Check the file extension — `.csv` does not always mean comma-separated.
- Look for the first few bytes: if you see `ï»¿`, that's a UTF-8 BOM.

**How to fix it:**
- Specify the correct encoding, separator, and header settings.
- If the file is very large, use `nrows=100` to test loading before loading everything.

**How to validate:**
```python
# Check that the shape makes sense
print(df.shape)

# Check that columns look right
print(df.columns.tolist())

# Check first few rows
print(df.head())
```

**Example:**
```
# Before (wrong separator)
Name;Age;City
Alice;30;NYC

# After (correct separator)
   Name  Age City
0  Alice   30  NYC
```

**Beginner mistake:**
Assuming every `.csv` file uses commas and UTF-8 encoding. Many files exported from Excel in non-English locales use semicolons and Latin-1 encoding.

**Important principle:**
*Loading is part of cleaning. If you load the file wrong, every subsequent step will be wrong.*

---

### 2. Understanding the Dataset

**Problem:**
You have a file full of rows and columns, but you do not know what they mean in the real world.

**What to ask:**
- What does one row represent? (One sale? One patient visit? One survey response?)
- What is the time period covered?
- Who collected this data and why?
- Is this a complete dataset or a sample?
- Are there known issues with how this data was collected?

**How to investigate:**
- Read any accompanying documentation (data dictionary, README, email from the sender).
- Ask the person who provided the data.
- Look at column names for clues.
- Look at the range of values to infer meaning.

**How to fix it:**
You do not "fix" understanding — you document it. Create a data dictionary:

```python
# Create a simple data dictionary
data_dict = {
    "customer_id": "Unique identifier for each customer",
    "purchase_date": "Date of purchase (YYYY-MM-DD)",
    "amount": "Purchase amount in USD",
    "category": "Product category (Electronics, Clothing, Food)"
}
```

**How to validate:**
- Cross-check a few rows against what you believe they represent.
- If possible, verify totals against known summaries.

**Beginner mistake:**
Starting to clean before understanding what the data represents. You might "fix" something that is actually correct.

**Important principle:**
*You cannot clean data you do not understand. Understanding comes first, always.*

---

### 3. Inspecting Rows and Columns

**Problem:**
You need to know the size and structure of your dataset to plan your cleaning approach.

**What to ask:**
- How many rows and columns are there?
- Are there more columns than I expected? Fewer?
- Are there empty columns?
- Are there unnamed columns?

**How to detect it:**
```python
# Basic shape
print(df.shape)  # (rows, columns)

# All column names
print(df.columns.tolist())

# Check for completely empty columns
empty_cols = df.columns[df.isnull().all()].tolist()
print(f"Empty columns: {empty_cols}")

# Check for unnamed columns
unnamed = [c for c in df.columns if 'Unnamed' in str(c)]
print(f"Unnamed columns: {unnamed}")
```

**How to fix it:**
```python
# Drop completely empty columns
df = df.dropna(axis=1, how='all')

# Drop unnamed columns
df = df.loc[:, ~df.columns.str.contains('^Unnamed')]
```

**How to validate:**
```python
print(df.shape)
print(df.columns.tolist())
```

**Beginner mistake:**
Ignoring empty or unnamed columns. They often appear when a CSV has trailing commas or was exported from Excel with extra blank columns.

**Important principle:**
*Every column should earn its place in your dataset. If a column contains no information, remove it.*

---

### 4. Checking Dataset Shape

**Problem:**
The number of rows or columns seems wrong — too many, too few, or changed unexpectedly after an operation.

**What to ask:**
- Does the row count match what I expected?
- Did my last operation accidentally drop rows I wanted to keep?
- Did my last operation accidentally create duplicate rows?

**How to detect it:**
```python
print(f"Original shape: {df.shape}")

# After any operation, check shape again
print(f"After cleaning: {df.shape}")
```

**How to investigate:**
- Compare against the raw file row count.
- If rows disappeared, check if your filter or drop operation was too aggressive.
- If rows multiplied, check for unintended merges or joins.

**How to validate:**
```python
# Save the original shape
original_shape = df.shape

# After cleaning
assert df.shape[0] <= original_shape[0], "You gained rows somehow!"
assert df.shape[1] <= original_shape[1] + 5, "You gained way too many columns!"
```

**Beginner mistake:**
Not checking shape after every major operation. A single wrong filter can silently delete half your data.

**Important principle:**
*Your dataset's shape is your canary in the coal mine. If it changes unexpectedly, something went wrong.*

---

### 5. Understanding Column Meanings

**Problem:**
Column names are ambiguous, abbreviated, or unclear. You do not know what `val_01` or `Q3_Score` means.

**What to ask:**
- What does this column measure?
- What are the units?
- Is this a raw measurement or a calculated value?
- Are there business rules that determine what values are valid?

**How to investigate:**
- Look at the data dictionary.
- Ask the data provider.
- Look at the distribution of values for clues.
- Check if column names follow a pattern (e.g., `Q1`, `Q2`, `Q3` might be quarters).

**How to fix it:**
```python
# Rename columns to be descriptive
df = df.rename(columns={
    "cust_id": "customer_id",
    "dt": "transaction_date",
    "amt": "amount_usd"
})
```

**How to validate:**
```python
print(df.columns.tolist())
```

**Beginner mistake:**
Guessing what a column means based on its name. `amt` could be amount in cents, amount in dollars, or something else entirely.

**Important principle:**
*When in doubt, ask. A wrong assumption about a column's meaning leads to wrong analysis.*

---

### 6. Checking Data Types

**Problem:**
Pandas assigns data types when loading, but it often gets them wrong. Numbers become text. Dates become text. Categories become text. Booleans become text.

**What to ask:**
- Should this column be numeric? Is it?
- Should this column be a date? Is it?
- Should this column be categorical? Is it?
- Are there mixed types in a single column?

**How to detect it:**
```python
# Check all data types
print(df.dtypes)

# Check for mixed types in object columns
for col in df.select_dtypes(include='object').columns:
    types = df[col].dropna().apply(type).value_counts()
    if len(types) > 1:
        print(f"Column '{col}' has mixed types: {types.to_dict()}")
```

**How to investigate:**
- Look at sample values from each column.
- Check if numeric columns contain non-numeric strings (like "N/A", "—", "$1,000").

**How to fix it:**
```python
# Convert to numeric (coerce errors to NaN)
df["age"] = pd.to_numeric(df["age"], errors="coerce")

# Convert to datetime
df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")

# Convert to categorical
df["category"] = df["category"].astype("category")

# Convert to boolean
df["is_active"] = df["is_active"].map({"yes": True, "no": False, "Y": True, "N": False})
```

**How to choose:**
- **Numeric:** Use when the column represents a quantity you might sum, average, or compare mathematically.
- **Datetime:** Use when the column represents a point in time and you need to extract years, months, or calculate durations.
- **Categorical:** Use when there are few unique values relative to rows, and the values represent distinct groups.
- **Boolean:** Use when there are only two possible values (yes/no, true/false, 1/0).
- **String (object):** Use when the column contains free text, identifiers, or values with no inherent order.

**How to validate:**
```python
print(df.dtypes)
print(df.head())
```

**Example:**
```
# Before
order_date    object
amount        object
is_member     object

# After
order_date    datetime64[ns]
amount        float64
is_member     bool
```

**Beginner mistake:**
Leaving everything as `object` (text) because "it works." Text columns use more memory, slow down operations, and prevent mathematical analysis.

**Important principle:**
*The right data type unlocks the right operations. Wrong data types hide problems and limit what you can do.*

---

### 7. Checking Missing Values

**Problem:**
Some cells are empty, null, NaN, or contain placeholders like "N/A", "—", "NULL", "unknown", " ".

**What to ask:**
- How many missing values are there per column?
- What percentage of each column is missing?
- Are missing values random, or do they follow a pattern?
- Are missing values represented in multiple ways?

**How to detect it:**
```python
# Count missing values per column
print(df.isnull().sum())

# Percentage missing
print((df.isnull().sum() / len(df) * 100).round(2))

# Visualize missing value patterns
print(df.isnull().sum().sort_values(ascending=False))

# Check for common placeholder strings
placeholders = ["N/A", "NA", "n/a", "null", "NULL", "None", "none", "-", "—", " ", "", "unknown", "UNKNOWN"]
for col in df.select_dtypes(include='object').columns:
    mask = df[col].isin(placeholders)
    if mask.any():
        print(f"Column '{col}' has {mask.sum()} placeholder values: {df[col][mask].unique()}")
```

**How to investigate:**
- Are missing values concentrated in certain rows? (Use `df.isnull().sum(axis=1)` to check row-wise.)
- Are missing values correlated? (If `salary` is missing, is `job_title` also often missing?)
- Do missing values appear after a certain date? (Data collection might have changed.)

**How to fix it:**
First, standardize all missing value representations to actual NaN:
```python
# Replace common placeholders with NaN
df = df.replace(["N/A", "NA", "n/a", "null", "NULL", "None", "none", "-", "—", "unknown", "UNKNOWN"], np.nan)

# Replace empty strings with NaN
df = df.replace(r'^\s*$', np.nan, regex=True)
```

**How to validate:**
```python
print(df.isnull().sum())
```

**Beginner mistake:**
Treating "N/A" (a string) as different from `NaN` (a true missing value). Pandas does not recognize "N/A" as missing unless you tell it to.

**Important principle:**
*A missing value is only missing if Pandas knows it is missing. Strings like "N/A" are data, not absence of data, until you convert them.*

---

### 8. Understanding Why Values Are Missing

**Problem:**
You see missing values, but you do not know why they are missing. The reason matters more than the fact.

**What to ask:**
- Did the data never exist? (e.g., a new customer has no purchase history)
- Was the data lost during transfer?
- Was the question optional on a survey?
- Is the missing value a result of a merge or join?
- Does missingness depend on another variable?

**How to investigate:**
```python
# Check if missing values cluster in certain rows
rows_with_missing = df.isnull().sum(axis=1)
print(rows_with_missing.value_counts().sort_index())

# Check correlation of missingness between columns
missing_corr = df.isnull().corr()
print(missing_corr)

# Check if missingness relates to another column
# Example: Are salaries missing more often for part-time employees?
print(df.groupby("employment_type")["salary"].apply(lambda x: x.isnull().sum()))
```

**How to fix it:**
You do not fix missingness yet — you classify it:

1. **MCAR (Missing Completely at Random):** Missingness has no pattern. Safe to drop or impute.
2. **MAR (Missing at Random):** Missingness depends on observed data. Use informed imputation.
3. **MNAR (Missing Not at Random):** Missingness depends on the missing value itself. Requires domain knowledge.

**How to validate:**
- Document your classification of missingness for each column.
- If you impute, compare distributions before and after.

**Beginner mistake:**
Assuming all missing values are the same. "Salary is missing because the person refused to answer" is very different from "Salary is missing because the system failed to record it."

**Important principle:**
*Why a value is missing determines how you should handle it. Never treat all missing values the same way without investigation.*

---

### 9. Handling Missing Numerical Values

**Problem:**
A numeric column has missing values. You need to decide what to do.

**What to ask:**
- Why are these values missing?
- How many are missing? (1%? 50%?)
- Is this column critical to my analysis?
- What is the distribution of the existing values?
- Will my analysis method handle missing values?

**How to detect it:**
```python
print(df["salary"].isnull().sum())
print(df["salary"].describe())
```

**How to investigate:**
- Look at the histogram or distribution of non-missing values.
- Check if missingness correlates with other variables.

**How to fix it — options:**

**Option A: Delete rows**
```python
df = df.dropna(subset=["salary"])
```
- **When to use:** Missing values are few (< 5%), and you have plenty of data. The missingness is MCAR.
- **Risk:** You lose information. If missingness is not random, you introduce bias.

**Option B: Delete the column**
```python
df = df.drop(columns=["salary"])
```
- **When to use:** Most values are missing (> 50%), or the column is not critical.
- **Risk:** You lose an entire variable.

**Option C: Fill with mean**
```python
df["salary"] = df["salary"].fillna(df["salary"].mean())
```
- **When to use:** Data is roughly symmetric (normal distribution). Missingness is MCAR. You need a simple, unbiased central estimate.
- **Risk:** Reduces variance. Distorts relationships with other variables. Not good for skewed data.

**Option D: Fill with median**
```python
df["salary"] = df["salary"].fillna(df["salary"].median())
```
- **When to use:** Data is skewed (e.g., income, house prices). Median is robust to outliers. This is the most common choice for skewed numerical data.
- **Risk:** Still reduces variance. Does not account for relationships with other columns.

**Option E: Fill with mode**
```python
df["salary"] = df["salary"].fillna(df["salary"].mode()[0])
```
- **When to use:** Discrete numerical data with clear most common value (e.g., number of children, rating scores).
- **Risk:** Can be misleading if the mode is not representative.

**Option F: Forward/backward fill**
```python
df["temperature"] = df["temperature"].fillna(method="ffill")  # or "bfill"
```
- **When to use:** Time-series data where the last known value is the best guess.
- **Risk:** Assumes stability between measurements. Can propagate errors.

**Option G: Interpolation**
```python
df["temperature"] = df["temperature"].interpolate(method="linear")
```
- **When to use:** Time-series with trends. Linear interpolation estimates values between known points.
- **Risk:** Assumes linearity. Can produce unrealistic values.

**Option H: Model-based imputation**
```python
from sklearn.impute import KNNImputer
imputer = KNNImputer(n_neighbors=5)
df[["salary", "age", "experience"]] = imputer.fit_transform(df[["salary", "age", "experience"]])
```
- **When to use:** You have other columns that predict the missing column well. You want to preserve relationships.
- **Risk:** Complex. Can overfit. The imputed values are estimates, not real data.

**Option I: Flag and fill**
```python
df["salary_missing"] = df["salary"].isnull()
df["salary"] = df["salary"].fillna(df["salary"].median())
```
- **When to use:** You want to impute but also preserve the information that the value was missing.
- **Risk:** Adds a column. Some models may be confused by the flag.

**Option J: Leave as missing**
```python
# Do nothing — some algorithms handle NaN
```
- **When to use:** You are using a method that supports missing values (e.g., some tree-based models, or you plan to handle missingness in the analysis stage).
- **Risk:** Many methods cannot handle NaN.

**How to choose:**
| Situation | Recommended Approach |
|-----------|---------------------|
| < 5% missing, MCAR | Delete rows |
| > 50% missing | Delete column or leave as missing |
| Skewed distribution | Median imputation |
| Symmetric distribution | Mean imputation |
| Time-series | Forward fill or interpolation |
| Other columns predict well | Model-based imputation |
| Missingness itself is informative | Flag and fill |

**How to validate:**
```python
# Check that no NaN remains
print(df["salary"].isnull().sum())

# Compare before/after distributions
print("Before:", df_original["salary"].describe())
print("After:", df["salary"].describe())

# Check that imputed values are reasonable
print(df["salary"].min(), df["salary"].max())
```

**Example:**
```
# Before
salary: [50000, 60000, NaN, 55000, NaN, 70000]

# After (median imputation, median = 57500)
salary: [50000, 60000, 57500, 55000, 57500, 70000]
salary_missing: [False, False, True, False, True, False]
```

**Beginner mistake:**
Filling every missing number with zero. Zero is a real value. If you replace missing salaries with zero, you will think your average salary dropped dramatically.

**Important principle:**
*Imputation is a lie you tell your dataset — make it the most honest lie possible. Document what you did and why.*

---

### 10. Handling Missing Categorical Values

**Problem:**
A categorical column (like "department", "country", "status") has missing values.

**What to ask:**
- Why is the category missing?
- Is "missing" itself a meaningful category?
- How many categories are there already?
- Will my analysis break if I add an "Unknown" category?

**How to detect it:**
```python
print(df["department"].isnull().sum())
print(df["department"].value_counts(dropna=False))
```

**How to fix it — options:**

**Option A: Create an "Unknown" category**
```python
df["department"] = df["department"].fillna("Unknown")
```
- **When to use:** Missingness might be informative. You want to preserve the fact that the value was missing.
- **Risk:** Adds a category that might dominate your analysis.

**Option B: Use the mode (most common category)**
```python
df["department"] = df["department"].fillna(df["department"].mode()[0])
```
- **When to use:** One category is very dominant, and missing values are few.
- **Risk:** Can inflate the mode category artificially.

**Option C: Use a conditional mode**
```python
# Fill department based on job title
mode_by_title = df.groupby("job_title")["department"].transform(lambda x: x.mode()[0] if not x.mode().empty else "Unknown")
df["department"] = df["department"].fillna(mode_by_title)
```
- **When to use:** Another column strongly predicts the missing category.
- **Risk:** Assumes the relationship holds for missing values.

**Option D: Delete rows**
```python
df = df.dropna(subset=["department"])
```
- **When to use:** The category is essential and missing values are few.

**How to validate:**
```python
print(df["department"].value_counts(dropna=False))
print(df["department"].isnull().sum())
```

**Example:**
```
# Before
department: ["Sales", "Engineering", NaN, "Sales", NaN]

# After (Option A)
department: ["Sales", "Engineering", "Unknown", "Sales", "Unknown"]
```

**Beginner mistake:**
Deleting all rows with any missing categorical value without checking if "missing" carries meaning. In surveys, "refused to answer" is different from "not applicable."

**Important principle:**
*In categorical data, "Unknown" is often a valid category. Do not rush to eliminate it.*

---

### 11. Detecting Duplicate Rows

**Problem:**
Some rows are exact copies of other rows. This can inflate counts and distort statistics.

**What to ask:**
- Are exact duplicates truly errors, or are they legitimate repeated events?
- If a row is duplicated, should I keep one, keep all, or delete all?
- Do duplicates represent a data entry error or a system bug?

**How to detect it:**
```python
# Count duplicate rows (keeping first occurrence as "original")
duplicates = df.duplicated().sum()
print(f"Duplicate rows: {duplicates}")

# See the actual duplicate rows
print(df[df.duplicated(keep=False)].sort_values(by=df.columns.tolist()))

# Check duplicates in specific columns
print(df.duplicated(subset=["customer_id", "order_date"]).sum())
```

**How to investigate:**
- Look at the duplicate rows. Are they truly identical in every column?
- Check if duplicates cluster around certain dates or IDs.
- Ask: could this be a legitimate repeated transaction?

**How to fix it:**
```python
# Keep the first occurrence, drop subsequent duplicates
df = df.drop_duplicates(keep="first")

# Keep the last occurrence
df = df.drop_duplicates(keep="last")

# Drop all rows that have duplicates (use with caution!)
df = df.drop_duplicates(keep=False)

# Drop duplicates based on specific columns
df = df.drop_duplicates(subset=["customer_id", "order_date"], keep="first")
```

**How to choose:**
- **Keep first:** The first record is the original; later ones are errors.
- **Keep last:** The last record is the most recent/correct.
- **Keep none:** All duplicates are suspicious and should be removed.
- **Subset:** Only certain columns need to be unique; other columns may vary legitimately.

**How to validate:**
```python
print(f"Remaining duplicates: {df.duplicated().sum()}")
print(f"Shape after deduplication: {df.shape}")
```

**Example:**
```
# Before
  customer_id  order_date  amount
0         101  2024-01-15     100
1         102  2024-01-16     200
2         101  2024-01-15     100   <- duplicate
3         103  2024-01-17     150

# After (drop_duplicates)
  customer_id  order_date  amount
0         101  2024-01-15     100
1         102  2024-01-16     200
3         103  2024-01-17     150
```

**Beginner mistake:**
Dropping duplicates without looking at them first. Some "duplicates" are legitimate repeated events (e.g., a customer buying the same item twice on the same day).

**Important principle:**
*A duplicate is only a problem if it should not exist. Understand why it exists before you remove it.*

---

### 12. Detecting Duplicate IDs

**Problem:**
A column that should be unique (like `customer_id`, `employee_id`, `order_id`) contains duplicates.

**What to ask:**
- Should this ID be unique per row, or can one ID appear multiple times?
- If duplicates exist, is it because the ID was reused, or because of a data error?
- Which row should I keep if IDs are duplicated?

**How to detect it:**
```python
# Check for duplicate IDs
duplicate_ids = df["customer_id"][df["customer_id"].duplicated()].unique()
print(f"Duplicate IDs: {duplicate_ids}")

# See all rows with duplicate IDs
print(df[df["customer_id"].isin(duplicate_ids)].sort_values("customer_id"))

# Count occurrences per ID
print(df["customer_id"].value_counts().head(10))
```

**How to investigate:**
- Compare the rows with the same ID. Are they identical or different?
- If different, which one is correct? (Check timestamps, completeness, data source.)
- If the ID should be unique, why are there duplicates? (System bug? Merge artifact?)

**How to fix it:**
```python
# Keep the most recent record per ID
df = df.sort_values("last_updated").drop_duplicates(subset=["customer_id"], keep="last")

# Keep the most complete record per ID (most non-null values)
df["completeness"] = df.notnull().sum(axis=1)
df = df.sort_values("completeness", ascending=False).drop_duplicates(subset=["customer_id"], keep="first")
df = df.drop(columns=["completeness"])

# Flag duplicates for manual review
df["id_duplicate"] = df["customer_id"].duplicated(keep=False)
```

**How to validate:**
```python
print(f"Unique IDs: {df['customer_id'].nunique()}")
print(f"Total rows: {len(df)}")
assert df["customer_id"].nunique() == len(df), "Still have duplicate IDs!"
```

**Example:**
```
# Before
  customer_id  name      email             last_updated
0         101  Alice     alice@email.com   2024-01-10
1         102  Bob       bob@email.com     2024-01-11
2         101  Alice     alice@new.com     2024-01-15   <- duplicate ID, newer email

# After (keep last by last_updated)
  customer_id  name      email             last_updated
1         102  Bob       bob@email.com     2024-01-11
2         101  Alice     alice@new.com     2024-01-15
```

**Beginner mistake:**
Assuming duplicate IDs are always errors and deleting them blindly. In time-series data, the same customer ID should appear multiple times — once per transaction.

**Important principle:**
*An ID is only "duplicate" if it is supposed to be unique. Verify the business rule before enforcing uniqueness.*

---

### 13. Cleaning Column Names

**Problem:**
Column names contain spaces, special characters, mixed cases, or are simply unclear.

**What to ask:**
- Will spaces in column names cause problems when I reference them?
- Are the names descriptive enough?
- Is the naming consistent? (e.g., `customer_id` vs `CustomerID` vs `cust id`)

**How to detect it:**
```python
print(df.columns.tolist())

# Check for spaces
print([c for c in df.columns if ' ' in c])

# Check for special characters
print([c for c in df.columns if not c.isalnum() and '_' not in c])
```

**How to fix it:**
```python
# Standard approach: lowercase, replace spaces with underscores, remove special chars
df.columns = (df.columns
              .str.strip()                    # Remove leading/trailing spaces
              .str.lower()                    # Lowercase
              .str.replace(' ', '_')          # Spaces to underscores
              .str.replace('-', '_')          # Hyphens to underscores
              .str.replace(r'[^\w_]', '', regex=True))  # Remove other special chars

# Or use a more robust library approach
import re
def clean_column_name(col):
    col = str(col).strip()
    col = re.sub(r'[^\w\s]', '', col)  # Remove special chars
    col = re.sub(r'\s+', '_', col)       # Spaces to underscores
    col = col.lower()
    return col

df.columns = [clean_column_name(c) for c in df.columns]
```

**How to validate:**
```python
print(df.columns.tolist())

# Verify no spaces remain
assert not any(' ' in c for c in df.columns), "Spaces still in column names!"
```

**Example:**
```
# Before
['Customer ID', 'First Name', 'Purchase-Date', 'Total ($)', '  Status  ']

# After
['customer_id', 'first_name', 'purchase_date', 'total', 'status']
```

**Beginner mistake:**
Leaving column names with spaces and then struggling with bracket notation: `df["Customer ID"]` instead of `df.customer_id`. It works, but it is error-prone and inconsistent.

**Important principle:**
*Clean column names are the foundation of clean code. Fix them first, before you reference columns anywhere else.*

---

### 14. Cleaning Text

**Problem:**
Text columns contain invisible characters, extra spaces, inconsistent formatting, or mixed languages.

**What to ask:**
- Are there invisible characters (tabs, newlines, non-breaking spaces)?
- Is there extra whitespace within or around text?
- Are there encoding artifacts (e.g., `café` vs `café`)?
- Should this text be standardized to a specific format?

**How to detect it:**
```python
# Check for leading/trailing spaces
for col in df.select_dtypes(include='object').columns:
    has_spaces = df[col].str.contains(r'^\s+|\s+$', na=False).any()
    if has_spaces:
        print(f"Column '{col}' has leading/trailing spaces")

# Check for newlines or tabs
for col in df.select_dtypes(include='object').columns:
    has_special = df[col].str.contains(r'\n|\t', na=False).any()
    if has_special:
        print(f"Column '{col}' has newlines or tabs")

# Check string lengths (unusually long strings might have hidden issues)
print(df["name"].str.len().describe())
```

**How to fix it:**
```python
# Strip whitespace from all string columns
for col in df.select_dtypes(include='object').columns:
    df[col] = df[col].str.strip()

# Remove newlines and tabs
for col in df.select_dtypes(include='object').columns:
    df[col] = df[col].str.replace(r'\n|\t', ' ', regex=True)
    df[col] = df[col].str.replace(r'\s+', ' ', regex=True)  # Multiple spaces to single

# Remove non-breaking spaces (common in web-scraped data)
for col in df.select_dtypes(include='object').columns:
    df[col] = df[col].str.replace('\xa0', ' ', regex=False)
```

**How to validate:**
```python
# Re-check for issues
for col in df.select_dtypes(include='object').columns:
    issues = df[col].str.contains(r'^\s+|\s+$|\n|\t', na=False).sum()
    print(f"Column '{col}': {issues} remaining issues")
```

**Example:**
```
# Before
name: ["  Alice  ", "Bob\nSmith", "Charlie\tJones"]

# After
name: ["Alice", "Bob Smith", "Charlie Jones"]
```

**Beginner mistake:**
Not checking for invisible characters. A value `"Alice "` (with trailing space) and `"Alice"` look the same but are treated as different values.

**Important principle:**
*Text that looks the same is not necessarily the same. Invisible characters are real data problems.*

---

### 15. Removing Leading and Trailing Spaces

**Problem:**
Text values have spaces at the beginning or end, causing values that look identical to be treated as different.

**What to ask:**
- Are spaces part of the data, or are they artifacts?
- Will trailing spaces break my joins, merges, or groupbys?

**How to detect it:**
```python
# Find values with leading/trailing spaces
for col in df.select_dtypes(include='object').columns:
    mask = df[col].str.contains(r'^\s+|\s+$', na=False)
    if mask.any():
        examples = df.loc[mask, col].head(3).tolist()
        print(f"'{col}': {examples}")
```

**How to fix it:**
```python
# Strip all string columns
for col in df.select_dtypes(include='object').columns:
    df[col] = df[col].str.strip()
```

**How to validate:**
```python
# Verify no leading/trailing spaces remain
for col in df.select_dtypes(include='object').columns:
    remaining = df[col].str.contains(r'^\s+|\s+$', na=False).sum()
    assert remaining == 0, f"Column '{col}' still has {remaining} values with spaces!"
```

**Example:**
```
# Before
"NYC", " NYC", "NYC ", " NYC "
# These are 4 different values to Pandas

# After
"NYC", "NYC", "NYC", "NYC"
# Now they are the same
```

**Beginner mistake:**
Forgetting to strip spaces before checking for duplicates or unique values. You might think you have 50 unique cities when you actually have 45.

**Important principle:**
*Strip spaces from every text column, every time, without exception. It is the cheapest cleaning operation with the highest payoff.*

---

### 16. Standardising Capitalization

**Problem:**
The same value appears in multiple cases: `"USA"`, `"usa"`, `"Usa"`, `"uSa"`.

**What to ask:**
- Does case matter for this column?
- Should everything be uppercase, lowercase, or title case?
- Are there acronyms that should stay uppercase?

**How to detect it:**
```python
# Check for case variations
for col in df.select_dtypes(include='object').columns:
    lower_unique = df[col].str.lower().nunique()
    actual_unique = df[col].nunique()
    if lower_unique < actual_unique:
        print(f"'{col}': {actual_unique} unique values, {lower_unique} when lowercased")
```

**How to fix it:**
```python
# Lowercase everything (most common for categorical data)
df["country"] = df["country"].str.lower()

# Title case (for names, titles)
df["full_name"] = df["full_name"].str.title()

# Uppercase (for codes, acronyms)
df["country_code"] = df["country_code"].str.upper()
```

**How to choose:**
- **Lowercase:** Best for categories, tags, emails, URLs. Prevents case-based duplicates.
- **Title case:** Best for personal names, product names, place names.
- **Uppercase:** Best for country codes, state abbreviations, SKU codes.

**How to validate:**
```python
print(df["country"].value_counts())
```

**Example:**
```
# Before
["USA", "usa", "Usa", "United States", "united states"]

# After (lowercase + standardization)
["usa", "usa", "usa", "united states", "united states"]
# (Still need to handle "united states" → "usa" — see next section)
```

**Beginner mistake:**
Standardizing case on columns where case carries meaning. In some datasets, `"Active"` and `"ACTIVE"` might represent different statuses.

**Important principle:**
*Standardize case only after confirming that case does not carry meaning in your domain.*

---

### 17. Standardising Categorical Values

**Problem:**
The same category is represented in multiple ways: `"USA"`, `"United States"`, `"US"`, `"U.S.A."`.

**What to ask:**
- What are the canonical forms for each category?
- Is there an official reference list I should use?
- Who decides what the "correct" form is?

**How to detect it:**
```python
print(df["country"].value_counts())

# Look for similar values
for col in df.select_dtypes(include='object').columns:
    if df[col].nunique() <= 50:
        print(f"\n'{col}' unique values:")
        print(df[col].unique())
```

**How to fix it:**
```python
# Manual mapping (best for small, known variations)
country_mapping = {
    "USA": "United States",
    "US": "United States",
    "U.S.A.": "United States",
    "usa": "United States",
    "United States of America": "United States",
    "UK": "United Kingdom",
    "U.K.": "United Kingdom",
    "Great Britain": "United Kingdom"
}
df["country"] = df["country"].replace(country_mapping)

# Or use fuzzy matching for larger sets
# from fuzzywuzzy import process
# df["country"] = df["country"].apply(lambda x: process.extractOne(x, canonical_list)[0])
```

**How to validate:**
```python
print(df["country"].value_counts())
print(f"Unique countries: {df['country'].nunique()}")
```

**Example:**
```
# Before
["USA", "US", "United States", "UK", "U.K.", "USA"]

# After
["United States", "United States", "United States", "United Kingdom", "United Kingdom", "United States"]
```

**Beginner mistake:**
Using automated fuzzy matching without reviewing the results. `"Mississippi"` and `"Missouri"` are similar strings but different states.

**Important principle:**
*Standardization requires a reference. Never standardize without knowing what the "correct" values should be.*

---

### 18. Handling Abbreviations

**Problem:**
Some values are abbreviations, others are full words, and they represent the same thing: `"St."` vs `"Street"`, `"Dr."` vs `"Doctor"`, `"Jan"` vs `"January"`.

**What to ask:**
- Is there a standard abbreviation scheme I should follow?
- Will abbreviations cause problems in joins or lookups?
- Should I expand abbreviations or contract full words?

**How to detect it:**
```python
# Look for values that might be abbreviations
print(df["address"].value_counts().head(20))

# Check for periods in text (common in abbreviations)
for col in df.select_dtypes(include='object').columns:
    has_abbrev = df[col].str.contains(r'\b[A-Za-z]{1,3}\.', na=False).any()
    if has_abbrev:
        print(f"'{col}' may contain abbreviations")
```

**How to fix it:**
```python
# Expand abbreviations
abbrev_map = {
    "St.": "Street",
    "St": "Street",
    "Ave.": "Avenue",
    "Ave": "Avenue",
    "Dr.": "Doctor",
    "Dr": "Doctor",
    "Jr.": "Junior",
    "Jr": "Junior",
    "Inc.": "Incorporated"
}

# Apply to specific columns
for abbrev, full in abbrev_map.items():
    df["address"] = df["address"].str.replace(rf'\b{re.escape(abbrev)}\b', full, regex=True)
```

**How to choose:**
- **Expand abbreviations** when you need consistency for grouping or matching.
- **Keep abbreviations** when space is limited or when the abbreviated form is the standard (e.g., state codes like "CA", "NY").

**How to validate:**
```python
print(df["address"].value_counts().head(10))
```

**Beginner mistake:**
Replacing abbreviations globally without word boundaries. Replacing `"St."` with `"Street"` will also turn `"St. Louis"` into `"Street Louis"`.

**Important principle:**
*Always use word boundaries (`\b`) when replacing abbreviations. Otherwise, you will create new errors.*

---

### 19. Handling Typos

**Problem:**
Text values contain spelling errors: `"Enginering"` instead of `"Engineering"`, `"Salse"` instead of `"Sales"`.

**What to ask:**
- Are these genuine typos, or could they be valid alternative spellings?
- How many typos are there? (A few? Hundreds?)
- Do I have a reference list of correct spellings?

**How to detect it:**
```python
# Look for low-frequency values that look like typos of high-frequency values
print(df["department"].value_counts())

# Check for values with unusual character patterns
for col in df.select_dtypes(include='object').columns:
    if df[col].nunique() <= 50:
        print(f"\n'{col}' values:")
        for val in sorted(df[col].dropna().unique()):
            print(f"  - '{val}'")
```

**How to investigate:**
- Compare low-frequency values against high-frequency ones. `"Enginering"` looks like `"Engineering"`.
- Use string similarity metrics (Levenshtein distance) to find near-matches.

**How to fix it:**
```python
# Manual correction for known typos
typo_fixes = {
    "Enginering": "Engineering",
    "Salse": "Sales",
    "HR Deparment": "HR Department",
    "Finace": "Finance"
}
df["department"] = df["department"].replace(typo_fixes)
```

**How to choose:**
- **Manual correction:** Best when typos are few and obvious.
- **Fuzzy matching:** Best when you have many values and a reference list.
- **Leave as-is:** Best when typos might be intentional or when you cannot determine the correct spelling.

**How to validate:**
```python
print(df["department"].value_counts())
```

**Beginner mistake:**
Using fuzzy matching to "auto-correct" everything. This can silently change valid but unusual values into common ones, destroying real data.

**Important principle:**
*Typos are easy to spot but dangerous to fix automatically. When in doubt, flag for manual review rather than auto-correct.*

---

### 20. Handling Inconsistent Boolean Values

**Problem:**
Boolean (true/false) columns contain multiple representations: `"Yes"`/`"No"`, `"Y"`/`"N"`, `"1"`/`"0"`, `"True"`/`"False"`, `1`/`0`, and sometimes mixed with `"T"`/`"F"`, `"yes"`/`"no"`.

**What to ask:**
- What are all the possible representations in this column?
- Are there values that are neither true nor false? (e.g., `"Maybe"`, `"N/A"`)
- Should this be a boolean or a categorical column?

**How to detect it:**
```python
print(df["is_active"].value_counts(dropna=False))
print(df["is_active"].unique())
```

**How to fix it:**
```python
# Define all possible "true" and "false" values
true_values = ["yes", "Yes", "YES", "Y", "y", "true", "True", "TRUE", "1", 1, "t", "T"]
false_values = ["no", "No", "NO", "N", "n", "false", "False", "FALSE", "0", 0, "f", "F"]

# Convert to boolean
df["is_active"] = df["is_active"].replace(true_values, True).replace(false_values, False)

# Handle unexpected values
# Option 1: Convert unexpected to NaN
df["is_active"] = df["is_active"].where(df["is_active"].isin([True, False]), np.nan)

# Option 2: Keep as category if there are other meaningful values
df["is_active"] = df["is_active"].astype("category")
```

**How to validate:**
```python
print(df["is_active"].value_counts(dropna=False))
print(df["is_active"].dtype)
```

**Example:**
```
# Before
["Yes", "no", "Y", "N", "1", "0", "true", "FALSE"]

# After
[True, False, True, False, True, False, True, False]
```

**Beginner mistake:**
Converting `"0"` (a string) to boolean directly. In Python, `bool("0")` is `True` because any non-empty string is truthy. You must map the values explicitly.

**Important principle:**
*Boolean conversion requires explicit mapping. Never rely on implicit truthiness for data cleaning.*

---

### 21. Cleaning Numerical Columns Stored as Text

**Problem:**
A column that should be numeric is stored as text (`object` dtype), often because some values contain non-numeric characters.

**What to ask:**
- Why is this column text? What non-numeric values are hiding in it?
- Are the non-numeric values errors, or do they carry meaning?
- Should I convert them to NaN, or extract the numeric part?

**How to detect it:**
```python
# Check dtype
print(df["price"].dtype)

# Try to convert and see what fails
coerced = pd.to_numeric(df["price"], errors="coerce")
failed_mask = coerced.isnull() & df["price"].notnull()
print(f"Failed conversions: {failed_mask.sum()}")
print(df.loc[failed_mask, "price"].unique())
```

**How to investigate:**
- Look at the values that failed conversion. Are they typos? Special codes? Currency symbols?

**How to fix it:**
```python
# Option 1: Coerce errors to NaN (safest)
df["price"] = pd.to_numeric(df["price"], errors="coerce")

# Option 2: Extract numeric part from mixed text
# e.g., "Price: $100" → 100
df["price"] = df["price"].str.extract(r'(\d+\.?\d*)')[0]
df["price"] = pd.to_numeric(df["price"], errors="coerce")

# Option 3: Clean specific known issues first
df["price"] = df["price"].str.replace(",", "")  # Remove thousand separators
df["price"] = df["price"].str.replace("$", "")  # Remove currency symbols
df["price"] = pd.to_numeric(df["price"], errors="coerce")
```

**How to validate:**
```python
print(df["price"].dtype)
print(df["price"].describe())
print(f"NaN after conversion: {df['price'].isnull().sum()}")
```

**Example:**
```
# Before
["100", "200", "N/A", "$300", "1,000", "invalid"]

# After (coerce to NaN)
[100.0, 200.0, NaN, NaN, NaN, NaN]

# After (clean then convert)
[100.0, 200.0, NaN, 300.0, 1000.0, NaN]
```

**Beginner mistake:**
Forcing conversion without checking what fails. You might silently turn `"1,000"` into `1.0` (if commas are treated as decimals in some locales) or `"$100"` into `NaN`.

**Important principle:**
*Before converting text to numbers, inspect the failures. They tell you what cleaning is needed.*

---

### 22. Removing Currency Symbols and Separators

**Problem:**
Numeric values include currency symbols (`$`, `€`, `£`), thousand separators (`,`, `.`), or negative signs in parentheses.

**What to ask:**
- What currency is this? Does it matter for my analysis?
- Are thousand separators commas or periods? (US vs European convention)
- Are negative numbers represented with a minus sign or parentheses?

**How to detect it:**
```python
# Check for currency symbols
for col in df.select_dtypes(include='object').columns:
    has_currency = df[col].str.contains(r'[$€£¥]', na=False).any()
    if has_currency:
        print(f"'{col}' contains currency symbols")
        print(df[col].dropna().head(3).tolist())

# Check for thousand separators
for col in df.select_dtypes(include='object').columns:
    has_commas = df[col].str.contains(r'\d,\d{3}', na=False).any()
    if has_commas:
        print(f"'{col}' contains comma thousand separators")
```

**How to fix it:**
```python
# Remove currency symbols
df["price"] = df["price"].str.replace(r'[$€£¥]', '', regex=True)

# Remove thousand separators (US format: 1,000.00)
df["price"] = df["price"].str.replace(',', '', regex=False)

# Handle European format (1.000,00 → remove dots, replace comma with dot)
# df["price"] = df["price"].str.replace('.', '', regex=False).str.replace(',', '.', regex=False)

# Handle parentheses for negatives (accounting format)
df["price"] = df["price"].str.replace(r'\((\d+\.?\d*)\)', r'-\1', regex=True)

# Convert to numeric
df["price"] = pd.to_numeric(df["price"], errors="coerce")
```

**How to validate:**
```python
print(df["price"].dtype)
print(df["price"].describe())
```

**Example:**
```
# Before
["$1,000.00", "$2,500.50", "($500.00)", "$0.00"]

# After
[1000.0, 2500.5, -500.0, 0.0]
```

**Beginner mistake:**
Removing commas without checking if they are decimal separators. In many countries, `"1.000"` means one thousand, and `"0,5"` means half.

**Important principle:**
*Know your locale. A comma can be a thousand separator or a decimal point depending on where the data came from.*

---

### 23. Converting Strings to Numbers

**Problem:**
You have cleaned the text, but the column is still stored as `object` (text) instead of a numeric type.

**What to ask:**
- Have I removed all non-numeric characters?
- Are there any remaining values that cannot be converted?
- Should this be integer or float?

**How to detect it:**
```python
print(df["quantity"].dtype)
print(df["quantity"].head(10))
```

**How to fix it:**
```python
# Convert to float (handles decimals and NaN)
df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")

# Convert to integer (only if no NaN and no decimals)
# df["quantity"] = df["quantity"].astype("Int64")  # Nullable integer
```

**How to choose:**
- **Float:** Use when the column can have decimals or missing values.
- **Integer:** Use when the column represents counts or whole numbers and has no missing values.
- **Nullable Integer (`Int64`):** Use when the column should be integer but may have missing values.

**How to validate:**
```python
print(df["quantity"].dtype)
print(df["quantity"].describe())
```

**Beginner mistake:**
Trying to convert a column with NaN values to regular `int`. Pandas regular `int` cannot handle NaN. Use `Int64` (capital I) or float instead.

**Important principle:**
*The numeric type you choose must match the nature of the data and handle missing values appropriately.*

---

### 24. Detecting Impossible Numerical Values

**Problem:**
A numeric column contains values that are mathematically possible but logically impossible in the real world.

**What to ask:**
- What is the realistic range for this variable?
- Are negative values possible? (e.g., age cannot be negative)
- Are there upper limits? (e.g., age > 150 is suspicious)
- Are there business rules that constrain values?

**How to detect it:**
```python
# Basic range check
print(df["age"].describe())

# Check for impossible values
impossible_age = df[(df["age"] < 0) | (df["age"] > 150)]
print(f"Impossible ages: {len(impossible_age)}")

# Check for negative values in columns that should be positive
for col in ["salary", "price", "quantity"]:
    if col in df.columns:
        negative = (df[col] < 0).sum()
        if negative > 0:
            print(f"'{col}' has {negative} negative values")
```

**How to investigate:**
- Are negative values data entry errors (e.g., typo: `-25` instead of `25`)?
- Are they legitimate representations (e.g., refunds, returns)?
- Are extreme values typos (e.g., `1200` instead of `12.00`)?

**How to fix it:**
```python
# Option 1: Flag for review
df["age_flag"] = (df["age"] < 0) | (df["age"] > 150)

# Option 2: Set to NaN
df.loc[(df["age"] < 0) | (df["age"] > 150), "age"] = np.nan

# Option 3: Correct obvious typos (e.g., 1200 → 12.00 if salary is in thousands)
# Only do this if you have strong evidence!
```

**How to validate:**
```python
print(df["age"].describe())
print(f"Flagged records: {df['age_flag'].sum()}")
```

**Example:**
```
# Before
age: [25, 30, -5, 45, 200, 35]

# After (flag + NaN)
age: [25, 30, NaN, 45, NaN, 35]
age_flag: [False, False, True, False, True, False]
```

**Beginner mistake:**
Deleting rows with impossible values without investigating. A negative age might be a typo (`-25` → `25`), not a reason to delete the entire row.

**Important principle:**
*An impossible value is a signal, not just a problem. It tells you something about how the data was collected or entered.*

---

### 25. Detecting Outliers

**Problem:**
A numeric column contains values that are far from the rest of the distribution. They might be errors, or they might be legitimate extreme values.

**What to ask:**
- Is this value truly impossible, or just unusual?
- Could this be a data entry error (e.g., extra zero)?
- Could this be a legitimate extreme case (e.g., a CEO's salary)?
- Does the outlier appear in other columns too?

**How to detect it:**
```python
# Statistical methods

# 1. Z-score (values > 3 standard deviations from mean)
from scipy import stats
z_scores = np.abs(stats.zscore(df["salary"].dropna()))
outliers_z = df["salary"].dropna()[z_scores > 3]

# 2. IQR method (Interquartile Range)
Q1 = df["salary"].quantile(0.25)
Q3 = df["salary"].quantile(0.75)
IQR = Q3 - Q1
lower_bound = Q1 - 1.5 * IQR
upper_bound = Q3 + 1.5 * IQR
outliers_iqr = df[(df["salary"] < lower_bound) | (df["salary"] > upper_bound)]

# 3. Visual inspection
import matplotlib.pyplot as plt
df["salary"].plot(kind="box")
plt.show()

# 4. Simple range check based on domain knowledge
suspicious = df[(df["salary"] < 1000) | (df["salary"] > 1000000)]
```

**How to investigate:**
- Look at the outlier row. Are other values in that row also unusual?
- Check if the outlier is a known special case (e.g., a test account, a celebrity).
- See if the outlier follows a pattern (e.g., all outliers are from the same date or source).

**How to fix it:**
```python
# Option 1: Flag outliers
df["salary_outlier"] = (df["salary"] < lower_bound) | (df["salary"] > upper_bound)

# Option 2: Cap (winsorize) outliers
# df["salary"] = df["salary"].clip(lower=lower_bound, upper=upper_bound)

# Option 3: Set to NaN for review
df.loc[(df["salary"] < lower_bound) | (df["salary"] > upper_bound), "salary"] = np.nan

# Option 4: Leave as-is (if legitimate)
# Do nothing — document why they are valid
```

**How to choose:**
- **Flag:** When you want to keep the outlier but mark it for special handling in analysis.
- **Cap:** When extreme values would distort your model but you do not want to lose the rows.
- **NaN:** When you believe the outlier is an error and want to impute later.
- **Leave:** When the outlier is legitimate and removing it would bias your results.

**How to validate:**
```python
print(df["salary"].describe())
print(f"Outliers flagged: {df['salary_outlier'].sum()}")
```

**Example:**
```
# Before
salary: [50000, 55000, 52000, 5000000, 48000, 51000]
# 5,000,000 is either a CEO or a typo (extra zero)

# After (flag)
salary: [50000, 55000, 52000, 5000000, 48000, 51000]
salary_outlier: [False, False, False, True, False, False]
```

**Beginner mistake:**
Automatically removing every statistical outlier. Many outliers are legitimate and contain important information. A hospital dataset with one patient who is 105 years old is not an error — it is a valuable data point.

**Important principle:**
*An outlier is not automatically wrong. It is a value that demands your attention. Investigate before you act.*

---

### 26. Understanding When an Outlier is Valid

**Problem:**
You have detected an outlier, but you are not sure whether to keep it, modify it, or remove it.

**What to ask:**
- Can I verify this value from another source?
- Does this outlier appear consistently across related columns?
- Is there a business reason for this extreme value?
- Would removing this outlier make my analysis less accurate?

**How to investigate:**
```python
# Look at the full row containing the outlier
outlier_row = df[df["salary"] == 5000000]
print(outlier_row)

# Check related columns
# If salary is 5M, is the job title "CEO"? Is the department "Executive"?
print(df[df["salary"] > 1000000][["name", "job_title", "department", "years_experience"]])

# Check if the outlier is an isolated event or part of a pattern
print(df["salary"].value_counts().tail(10))
```

**How to decide:**

| Situation | Action |
|-----------|--------|
| Verified from source | Keep it |
| Consistent with other columns (e.g., CEO title + high salary) | Keep it |
| Obvious data entry error (e.g., 5000000 for a junior employee) | Flag or set to NaN |
| Cannot verify | Flag it and note the uncertainty |
| Would severely distort a specific analysis | Consider capping or using robust statistics |

**How to validate:**
- Document your decision and reasoning for each outlier.
- If you removed or modified outliers, report how many and why.

**Example:**
```
# Scenario A: Junior employee with salary 5,000,000
# → Likely typo. Flag or set to NaN.

# Scenario B: CEO with salary 5,000,000
# → Legitimate. Keep it. Use median instead of mean for summary statistics.
```

**Beginner mistake:**
Using the IQR rule as a hard cutoff and deleting everything outside it. The IQR rule is a heuristic, not a law. Real data often has legitimate heavy tails.

**Important principle:**
*The question is not "Is this value statistically unusual?" The question is "Is this value wrong?" Statistics can detect unusualness; domain knowledge determines wrongness.*

---

### 27. Cleaning Dates

**Problem:**
Date columns are stored as text, in multiple formats, or contain invalid dates.

**What to ask:**
- What format are the dates in? (YYYY-MM-DD? DD/MM/YYYY? MM-DD-YY?)
- Are there multiple formats in the same column?
- Are there time components? Time zones?
- What should I do with ambiguous dates like "01/02/2024"?

**How to detect it:**
```python
print(df["order_date"].dtype)
print(df["order_date"].head(20))

# Check for multiple formats by looking at string lengths and patterns
print(df["order_date"].str.len().value_counts())
```

**How to fix it:**
```python
# Standard conversion (tries to infer format)
df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")

# If you know the format
# df["order_date"] = pd.to_datetime(df["order_date"], format="%Y-%m-%d", errors="coerce")
# df["order_date"] = pd.to_datetime(df["order_date"], format="%d/%m/%Y", errors="coerce")

# Handle multiple formats
from datetime import datetime

def parse_date(date_str):
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%Y%m%d", "%d-%m-%Y"):
        try:
            return datetime.strptime(str(date_str), fmt)
        except (ValueError, TypeError):
            continue
    return pd.NaT

df["order_date"] = df["order_date"].apply(parse_date)
```

**How to validate:**
```python
print(df["order_date"].dtype)
print(df["order_date"].describe())
print(f"Failed conversions (NaT): {df['order_date'].isnull().sum()}")
```

**Example:**
```
# Before
["2024-01-15", "15/01/2024", "01-15-2024", "invalid", "2024-13-45"]

# After
[2024-01-15, 2024-01-15, 2024-01-15, NaT, NaT]
```

**Beginner mistake:**
Assuming all dates are in ISO format (`YYYY-MM-DD`). US exports often use `MM/DD/YYYY`, European exports use `DD/MM/YYYY`, and Japanese exports use `YYYY/MM/DD`.

**Important principle:**
*Never parse dates without knowing the format. "01/02/2024" is January 2nd in the US and February 1st in Europe.*

---

### 28. Detecting Invalid Dates

**Problem:**
Some date strings cannot be parsed into real dates: `"2024-13-01"` (month 13), `"2024-02-30"` (February has no 30th), `"not a date"`.

**What to ask:**
- Are invalid dates typos, or do they represent something else?
- Should invalid dates become NaN, or can they be corrected?

**How to detect it:**
```python
# After attempting conversion, check for NaT (Not a Time)
df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
invalid_dates = df["order_date"].isnull().sum()
print(f"Invalid dates: {invalid_dates}")

# See the original values that failed
failed_mask = df["order_date"].isnull() & df["order_date_original"].notnull()
print(df.loc[failed_mask, "order_date_original"].unique())
```

**How to investigate:**
- Look at the original strings that failed. Are they typos (e.g., `2024-13-01` → `2024-12-01`)?
- Are they placeholders (e.g., `"TBD"`, `"pending"`)?

**How to fix it:**
```python
# Option 1: Leave as NaT
df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")

# Option 2: Flag for review
df["date_invalid"] = df["order_date"].isnull() & df["order_date_original"].notnull()

# Option 3: Correct obvious typos (with caution!)
# df["order_date"] = df["order_date"].str.replace("2024-13-", "2024-12-")
```

**How to validate:**
```python
print(f"Remaining invalid dates: {df['order_date'].isnull().sum()}")
```

**Example:**
```
# Before
["2024-01-15", "2024-13-01", "2024-02-30", "TBD"]

# After
[2024-01-15, NaT, NaT, NaT]
```

**Beginner mistake:**
Trying to "fix" invalid dates by guessing. `"2024-13-01"` could be a typo for December or January — you cannot know without checking the source.

**Important principle:**
*An invalid date is better than a wrong date. When you cannot determine the correct date, NaT is the safest choice.*

---

### 29. Checking Date Ranges

**Problem:**
Dates fall outside the expected range: future dates when all dates should be in the past, dates from 1900 when the company was founded in 2010, or dates before the Big Bang.

**What to ask:**
- What is the earliest possible date? (Company founding? Study start?)
- What is the latest possible date? (Today? End of study?)
- Are there default values that look like dates but are not? (e.g., `1970-01-01` as a Unix epoch default)

**How to detect it:**
```python
print(df["order_date"].min())
print(df["order_date"].max())

# Check for future dates
future_dates = df[df["order_date"] > pd.Timestamp.now()]
print(f"Future dates: {len(future_dates)}")

# Check for unreasonably old dates
old_dates = df[df["order_date"] < "2000-01-01"]
print(f"Dates before 2000: {len(old_dates)}")
```

**How to investigate:**
- Are future dates pre-orders or scheduled events?
- Are old dates system defaults (e.g., `1970-01-01`, `1900-01-01`)?
- Do the dates match the known data collection period?

**How to fix it:**
```python
# Define valid range
min_date = "2010-01-01"
max_date = pd.Timestamp.now()

# Flag out-of-range dates
df["date_out_of_range"] = (df["order_date"] < min_date) | (df["order_date"] > max_date)

# Set to NaT
df.loc[df["date_out_of_range"], "order_date"] = pd.NaT
```

**How to validate:**
```python
print(f"Date range: {df['order_date'].min()} to {df['order_date'].max()}")
print(f"Out of range: {df['date_out_of_range'].sum()}")
```

**Example:**
```
# Before
["2024-01-15", "2025-06-01", "1970-01-01", "2015-03-10"]

# After (valid range: 2010 to today)
["2024-01-15", NaT, NaT, "2015-03-10"]
```

**Beginner mistake:**
Treating `1970-01-01` or `1900-01-01` as real dates. These are common system defaults that represent "no date set."

**Important principle:**
*Every date must pass the "does this make sense?" test. A date from before the data existed is not a date — it is a placeholder.*

---

### 30. Checking Relationships Between Dates

**Problem:**
Two date columns have a logical relationship that should always hold, but some rows violate it.

**What to ask:**
- Should the end date always be after the start date?
- Should the delivery date be after the order date?
- Should the birth date be before the hire date?

**How to detect it:**
```python
# End date before start date
invalid = df[df["end_date"] < df["start_date"]]
print(f"End before start: {len(invalid)}")

# Delivery before order
invalid = df[df["delivery_date"] < df["order_date"]]
print(f"Delivery before order: {len(invalid)}")

# Negative durations
df["duration"] = df["end_date"] - df["start_date"]
negative_duration = df[df["duration"] < pd.Timedelta(0)]
print(f"Negative durations: {len(negative_duration)}")
```

**How to investigate:**
- Are the swapped dates typos, or are they legitimate (e.g., a return processed before the original order was recorded)?
- Which column is more likely to be wrong?

**How to fix it:**
```python
# Flag contradictory dates
df["date_contradiction"] = df["end_date"] < df["start_date"]

# Option 1: Swap them (if you are sure they are swapped)
# mask = df["end_date"] < df["start_date"]
# df.loc[mask, ["start_date", "end_date"]] = df.loc[mask, ["end_date", "start_date"]].values

# Option 2: Set both to NaT (safest if unsure)
# mask = df["end_date"] < df["start_date"]
# df.loc[mask, ["start_date", "end_date"]] = pd.NaT
```

**How to validate:**
```python
print(f"Remaining contradictions: {(df['end_date'] < df['start_date']).sum()}")
```

**Example:**
```
# Before
start_date: ["2024-01-01", "2024-02-01", "2024-03-01"]
end_date:   ["2024-01-15", "2024-01-15", "2024-03-15"]
# Row 1: end_date (Jan 15) is before start_date (Feb 1) — contradiction

# After (flag)
start_date: ["2024-01-01", "2024-02-01", "2024-03-01"]
end_date:   ["2024-01-15", "2024-01-15", "2024-03-15"]
date_contradiction: [False, True, False]
```

**Beginner mistake:**
Automatically swapping dates that appear reversed. You might be swapping a correct date with an incorrect one, making both wrong.

**Important principle:**
*When two dates contradict each other, you cannot know which one is wrong without external information. Flag, do not guess.*

---

### 31. Checking Identifiers

**Problem:**
Identifier columns (IDs, codes, serial numbers) contain values that do not match the expected format.

**What to ask:**
- What is the expected format? (Length? Prefix? Pattern?)
- Should all IDs be numeric? Alphanumeric?
- Are there placeholder IDs like "999999" or "TEST"?

**How to detect it:**
```python
# Check ID format
print(df["customer_id"].head(20))
print(df["customer_id"].str.len().value_counts())

# Check for non-numeric IDs in a numeric ID column
non_numeric = df["customer_id"].astype(str).str.contains(r'[^0-9]', na=False).sum()
print(f"Non-numeric IDs: {non_numeric}")

# Check for placeholder values
placeholders = ["999999", "TEST", "test", "N/A", "000000"]
for p in placeholders:
    count = (df["customer_id"] == p).sum()
    if count > 0:
        print(f"Placeholder '{p}': {count} occurrences")
```

**How to fix it:**
```python
# Flag invalid formats
df["id_invalid"] = df["customer_id"].astype(str).str.contains(r'[^0-9]', na=False)

# Remove placeholder IDs
df = df[~df["customer_id"].isin(["999999", "TEST", "test", "N/A", "000000"])]
```

**How to validate:**
```python
print(f"Invalid IDs remaining: {df['id_invalid'].sum()}")
print(df["customer_id"].head(10))
```

**Example:**
```
# Before
["101", "102", "ABC", "999999", "103", "TEST"]

# After (remove invalid and placeholders)
["101", "102", "103"]
```

**Beginner mistake:**
Treating IDs as numbers and performing math on them. IDs are labels, not quantities. The average of customer IDs is meaningless.

**Important principle:**
*IDs are identifiers, not numbers. Their only job is to be unique and consistent. Never calculate statistics on IDs.*

---

### 32. Preserving Leading Zeros in IDs

**Problem:**
When you load a CSV, IDs with leading zeros (like `"00123"`) become numbers (`123`), losing the zeros. When you save them back, they stay as `123`.

**What to ask:**
- Do these IDs need leading zeros for matching with other systems?
- Will losing the zeros break joins with other datasets?

**How to detect it:**
```python
# Check if IDs look like they should have leading zeros
# (e.g., all IDs are 5 digits but some are shorter)
print(df["zip_code"].astype(str).str.len().value_counts())
```

**How to fix it:**
```python
# Load with dtype=str to preserve leading zeros
df = pd.read_csv("data.csv", dtype={"zip_code": str, "customer_id": str})

# Or convert after loading and pad with zeros
df["zip_code"] = df["zip_code"].astype(str).str.zfill(5)
```

**How to validate:**
```python
print(df["zip_code"].head(10))
print(df["zip_code"].str.len().value_counts())
```

**Example:**
```
# Before (loaded as numbers)
[123, 4567, 89012]

# After (preserved as 5-digit strings)
["00123", "04567", "89012"]
```

**Beginner mistake:**
Loading ZIP codes, phone numbers, or account numbers as integers. These are codes, not quantities, and leading zeros carry meaning.

**Important principle:**
*If a column contains codes, not counts, load it as text. Leading zeros are data, not formatting.*

---

### 33. Checking Unique Values

**Problem:**
A column should have unique values (like IDs), but it does not. Or a categorical column has more unique values than expected.

**What to ask:**
- Should this column be unique?
- If not unique, how many duplicates are acceptable?
- If categorical, do I have too many categories (high cardinality)?

**How to detect it:**
```python
# Check uniqueness
print(f"Total rows: {len(df)}")
print(f"Unique values: {df['customer_id'].nunique()}")
print(f"Duplicates: {len(df) - df['customer_id'].nunique()}")

# Check cardinality of categorical columns
for col in df.select_dtypes(include='object').columns:
    n_unique = df[col].nunique()
    print(f"'{col}': {n_unique} unique values ({n_unique/len(df)*100:.1f}%)")
```

**How to investigate:**
- If IDs are duplicated, see Section 12 (Detecting Duplicate IDs).
- If a categorical column has too many values, check for typos causing artificial inflation.

**How to fix it:**
```python
# For high-cardinality text columns, consider whether they should be free text
# If they should be categorical, standardize values (see Section 17)

# For IDs that should be unique, deduplicate (see Section 12)
```

**How to validate:**
```python
print(df["customer_id"].nunique() == len(df))  # Should be True if unique
```

**Beginner mistake:**
Assuming a column is unique without checking. Always verify uniqueness claims.

**Important principle:**
*Uniqueness is a business rule, not a data type. Verify it explicitly.*

---

### 34. Checking Units

**Problem:**
A numeric column represents a physical quantity, but the units are unclear or inconsistent.

**What to ask:**
- What unit is this column in? (Meters? Feet? Kilograms? Pounds?)
- Are all values in the same unit?
- Is there a separate unit column?

**How to detect it:**
```python
# Check column names for unit hints
print(df.columns.tolist())

# Check for values that suggest different units
# e.g., weights around 70 (kg) vs 150 (lbs)
print(df["weight"].describe())

# Look for unit indicators in the data
has_kg = df["weight"].astype(str).str.contains("kg", case=False, na=False).any()
has_lbs = df["weight"].astype(str).str.contains("lb", case=False, na=False).any()
print(f"Has 'kg': {has_kg}, Has 'lb': {has_lbs}")
```

**How to fix it:**
```python
# If units are mixed, standardize to one unit
# Extract numeric part and unit, then convert

def parse_weight(val):
    if pd.isna(val):
        return np.nan
    val = str(val).lower().strip()
    num = float(re.search(r'[0-9]+\.?[0-9]*', val).group())
    if 'lb' in val or 'pound' in val:
        return num * 0.453592  # Convert lbs to kg
    return num  # Assume kg if no unit

df["weight_kg"] = df["weight"].apply(parse_weight)
```

**How to validate:**
```python
print(df["weight_kg"].describe())
# Check that all values are in a reasonable range for kg
```

**Example:**
```
# Before
["70kg", "150lb", "65", "80kg", "140 pounds"]

# After (all in kg)
[70.0, 68.04, 65.0, 80.0, 63.5]
```

**Beginner mistake:**
Assuming all values in a column share the same unit without checking. A dataset merged from multiple sources might have weights in both kilograms and pounds.

**Important principle:**
*A number without a unit is ambiguous. Always confirm the unit before interpreting a numeric column.*

---

### 35. Detecting Inconsistent Units

**Problem:**
Different rows in the same column use different units, or the column name implies one unit but the data uses another.

**What to ask:**
- Did this data come from multiple sources with different conventions?
- Are there columns that indicate the unit per row?
- Can I detect the unit from the value magnitude?

**How to detect it:**
```python
# Look for bimodal distributions (suggests two units)
df["height"].plot(kind="hist", bins=50)
# If you see two peaks around 1.7 and 170, you have meters and centimeters mixed

# Check for unit strings embedded in values
unit_indicators = df["height"].astype(str).str.extract(r'([a-zA-Z]+)')[0].value_counts()
print(unit_indicators)
```

**How to investigate:**
- Plot histograms. Bimodal distributions often indicate mixed units.
- Check if there is a separate unit column.
- Look at the data source documentation.

**How to fix it:**
```python
# Strategy 1: If values > 100, assume cm; else assume meters
df["height_m"] = df["height"].apply(lambda x: x/100 if x > 100 else x)

# Strategy 2: If there is a unit column
# df["height_m"] = df.apply(lambda row: row["height"] * 0.3048 if row["unit"] == "ft" else row["height"], axis=1)
```

**How to validate:**
```python
print(df["height_m"].describe())
# All values should now be in a reasonable range for meters (0.5 to 2.5)
```

**Example:**
```
# Before (mixed meters and centimeters)
[1.75, 180, 1.68, 165, 1.80]

# After (all in meters)
[1.75, 1.80, 1.68, 1.65, 1.80]
```

**Beginner mistake:**
Converting all values using the same formula without checking if they need conversion. Converting 1.75 meters to centimeters gives 175 cm, which is wrong if the value was already in meters.

**Important principle:**
*When units are mixed, the magnitude of the value is often your only clue. Use domain knowledge to set sensible thresholds.*

---

### 36. Checking Logical Consistency Between Columns

**Problem:**
Two or more columns have values that contradict each other logically.

**What to ask:**
- Should a person's age match their birth year?
- Should a customer's country match their phone number prefix?
- Should a product's price be greater than its cost?

**How to detect it:**
```python
# Age vs birth year
from datetime import datetime
current_year = datetime.now().year
df["age_from_birth"] = current_year - df["birth_year"]
inconsistent_age = df[abs(df["age"] - df["age_from_birth"]) > 1]
print(f"Age/birth year inconsistencies: {len(inconsistent_age)}")

# Price vs cost
loss_leaders = df[df["price"] < df["cost"]]
print(f"Price < cost: {len(loss_leaders)}")

# Employment status vs salary
unemployed_with_salary = df[(df["employment_status"] == "Unemployed") & (df["salary"] > 0)]
print(f"Unemployed with salary: {len(unemployed_with_salary)}")
```

**How to investigate:**
- Which column is more reliable? (Usually the one closer to the source.)
- Are the contradictions systematic (e.g., all from one data source) or random?

**How to fix it:**
```python
# Flag inconsistencies
df["age_birth_inconsistent"] = abs(df["age"] - df["age_from_birth"]) > 1

# Do not auto-fix unless you know which column is wrong
# Instead, flag and review
```

**How to validate:**
```python
print(f"Remaining inconsistencies: {df['age_birth_inconsistent'].sum()}")
```

**Example:**
```
# Before
birth_year: [1990, 1985, 2000]
age:        [34, 40, 25]
# Row 1: born 1985, age 40 → 2025 - 1985 = 40 ✓
# Row 2: born 2000, age 25 → 2025 - 2000 = 25 ✓

# But if age was 30 for birth_year 2000:
# → Inconsistency detected
```

**Beginner mistake:**
Automatically "correcting" one column based on another without knowing which is right. You might be propagating an error.

**Important principle:**
*Logical consistency checks reveal data quality issues. They do not tell you how to fix them. Flag and investigate.*

---

### 37. Detecting Contradictory Records

**Problem:**
Two rows describe the same entity but contain conflicting information.

**What to ask:**
- Can the same person have two different birth dates in the dataset?
- Can the same product have two different prices?
- Which record is more recent? More complete? From a more reliable source?

**How to detect it:**
```python
# Group by ID and check if columns have multiple unique values
for col in ["birth_date", "salary", "department"]:
    multi_value = df.groupby("employee_id")[col].nunique()
    contradictions = multi_value[multi_value > 1]
    if len(contradictions) > 0:
        print(f"'{col}' has contradictions for {len(contradictions)} employees")
        print(contradictions.head())
```

**How to investigate:**
- Look at the contradictory rows side by side.
- Check timestamps to see which is more recent.
- Check data source to see which is more reliable.

**How to fix it:**
```python
# Keep the most recent record per employee
df = df.sort_values("last_updated").drop_duplicates(subset=["employee_id"], keep="last")

# Or merge records (take the most complete information)
# This is complex and often requires domain-specific rules
```

**How to validate:**
```python
# Verify no contradictions remain
for col in ["birth_date", "salary", "department"]:
    multi_value = df.groupby("employee_id")[col].nunique()
    assert (multi_value <= 1).all(), f"Still have contradictions in {col}"
```

**Example:**
```
# Before
employee_id  name    birth_date    salary
101          Alice   1990-05-15    50000
101          Alice   1990-05-15    55000   <- same person, different salary
102          Bob     1988-03-20    60000

# After (keep most recent)
employee_id  name    birth_date    salary
101          Alice   1990-05-15    55000
102          Bob     1988-03-20    60000
```

**Beginner mistake:**
Keeping all contradictory records and letting them cancel each other out in averages. Two records for the same person with salaries 50k and 60k will produce an average of 55k for that person — but the person only has one salary.

**Important principle:**
*One entity should have one record (or one record per time point). Contradictory records mean your data is not at the right granularity.*

---

### 38. Validating Calculated Columns

**Problem:**
A column is supposed to be calculated from other columns (e.g., `total = price * quantity`), but some rows have wrong values.

**What to ask:**
- What is the formula for this calculated column?
- Is the formula applied consistently?
- Are rounding errors acceptable?

**How to detect it:**
```python
# Recalculate and compare
df["total_calculated"] = df["price"] * df["quantity"]
df["total_diff"] = abs(df["total"] - df["total_calculated"])
wrong_totals = df[df["total_diff"] > 0.01]  # Allow small rounding differences
print(f"Wrong totals: {len(wrong_totals)}")

# Check percentage calculations
df["discount_pct_calculated"] = df["discount_amount"] / df["original_price"] * 100
df["pct_diff"] = abs(df["discount_pct"] - df["discount_pct_calculated"])
wrong_pct = df[df["pct_diff"] > 0.1]
print(f"Wrong percentages: {len(wrong_pct)}")
```

**How to investigate:**
- Are the differences due to rounding, tax, shipping, or genuine errors?
- Is the formula the same for all rows, or does it vary by category?

**How to fix it:**
```python
# Option 1: Recalculate the column
df["total"] = df["price"] * df["quantity"]

# Option 2: Flag discrepancies for review
df["total_mismatch"] = abs(df["total"] - df["price"] * df["quantity"]) > 0.01
```

**How to validate:**
```python
assert (abs(df["total"] - df["price"] * df["quantity"]) < 0.01).all(), "Totals still wrong!"
```

**Example:**
```
# Before
price: [10, 20, 15]
quantity: [2, 3, 4]
total: [20, 65, 60]   <- Row 1: 20*3=60, not 65

# After (recalculate)
total: [20, 60, 60]
```

**Beginner mistake:**
Trusting calculated columns without verifying them. Calculated columns are often the first to become stale or wrong when source data changes.

**Important principle:**
*Never trust a calculated column until you have verified it. Recalculate and compare.*

---

### 39. Checking Categorical Distributions

**Problem:**
The distribution of categories looks suspicious — one category dominates unexpectedly, or a category appears that should not exist.

**What to ask:**
- Does the distribution match what I expect from domain knowledge?
- Are there categories with very few records? (Possible typos?)
- Did a category disappear that should exist?

**How to detect it:**
```python
print(df["department"].value_counts(normalize=True) * 100)

# Check for rare categories
rare = df["department"].value_counts()
rare_categories = rare[rare < 5]
print(f"Rare categories (< 5 occurrences): {len(rare_categories)}")
print(rare_categories)
```

**How to investigate:**
- Are rare categories typos of common ones?
- Is the dominance of one category expected (e.g., "Sales" is the biggest department)?

**How to fix it:**
```python
# Group rare categories into "Other" (if appropriate)
rare_threshold = 10
counts = df["department"].value_counts()
rare_depts = counts[counts < rare_threshold].index
df["department"] = df["department"].replace(rare_depts, "Other")
```

**How to validate:**
```python
print(df["department"].value_counts())
```

**Example:**
```
# Before
Engineering: 500
Sales: 450
Marketing: 300
Enginering: 3    <- typo
Salse: 2         <- typo

# After (fix typos + group rare)
Engineering: 503
Sales: 452
Marketing: 300
```

**Beginner mistake:**
Grouping rare categories without checking if they are typos first. You might hide real but small categories.

**Important principle:**
*The distribution of categories is a fingerprint of your data. Unexpected patterns are clues to data quality issues.*

---

### 40. Checking Numerical Distributions

**Problem:**
The distribution of a numeric column looks wrong — too skewed, too uniform, or with unexpected gaps.

**What to ask:**
- Does the mean/median make sense for this variable?
- Is the distribution bimodal? (Could indicate mixed populations or units.)
- Are there unexpected gaps or spikes?

**How to detect it:**
```python
print(df["salary"].describe())

# Histogram
df["salary"].plot(kind="hist", bins=50)

# Check for spikes at round numbers (common with estimated/rounded data)
print(df["salary"].value_counts().head(10))
```

**How to investigate:**
- A spike at exactly 50000 might mean many salaries were rounded or capped.
- A bimodal distribution might mean you have two groups (e.g., part-time and full-time).

**How to fix it:**
- Distributions usually do not need "fixing" — they need understanding.
- Document any unusual patterns and account for them in your analysis.

**How to validate:**
- Compare the distribution before and after cleaning to ensure your cleaning did not distort it.

**Example:**
```
# Salary distribution shows a huge spike at 100,000
# → Possible explanation: salaries above 100k were capped at 100k for privacy
# → Action: Document this censoring. Do not "fix" the spike.
```

**Beginner mistake:**
Trying to "fix" a distribution to look more normal. Real data is often skewed, and forcing normality destroys information.

**Important principle:**
*Distributions describe reality. Your job is to understand them, not to force them into a shape you find convenient.*

---

### 41. Rechecking the Dataset After Cleaning

**Problem:**
You have applied many cleaning operations, and you need to verify that the dataset is now in good shape.

**What to ask:**
- Did any cleaning operation have unintended side effects?
- Are there new problems that my cleaning created?
- Does the dataset still make sense as a whole?

**How to detect it:**
```python
# Re-run the first-pass inspection script
# Compare key metrics before and after

print("BEFORE vs AFTER COMPARISON")
print("=" * 50)
print(f"Shape: {df_original.shape} → {df.shape}")
print(f"Missing values: {df_original.isnull().sum().sum()} → {df.isnull().sum().sum()}")
print(f"Duplicate rows: {df_original.duplicated().sum()} → {df.duplicated().sum()}")

# Check that no new impossible values were introduced
print(f"Negative ages: {(df['age'] < 0).sum()}")
print(f"Future dates: {(df['order_date'] > pd.Timestamp.now()).sum()}")
```

**How to investigate:**
- Spot-check random rows. Do they look correct?
- Check summary statistics. Did means/medians shift unexpectedly?
- Verify that relationships between columns still hold.

**How to validate:**
```python
# Run all your validation checks again
assert df["age"].min() >= 0, "Negative age found!"
assert df["age"].max() <= 150, "Impossible age found!"
assert (df["end_date"] >= df["start_date"]).all(), "Date contradictions found!"
```

**Beginner mistake:**
Assuming that because each individual cleaning step looked correct, the whole dataset is correct. Cleaning operations can interact in unexpected ways.

**Important principle:**
*Cleaning is a chain. The strength of the chain is determined by the weakest link — and by how the links interact. Always verify the whole chain.*

---

### 42. Creating Validation Checks

**Problem:**
You want to ensure that your cleaned dataset meets a set of quality standards that you can check automatically.

**What to ask:**
- What must always be true about this dataset?
- What should never happen?
- Can I write code that checks these rules?

**How to create them:**
```python
def validate_dataset(df):
    """Run all validation checks on the cleaned dataset."""
    errors = []

    # Check 1: No negative ages
    if (df["age"] < 0).any():
        errors.append("Negative ages found")

    # Check 2: End date after start date
    if (df["end_date"] < df["start_date"]).any():
        errors.append("End dates before start dates found")

    # Check 3: No duplicate IDs
    if df["customer_id"].duplicated().any():
        errors.append("Duplicate customer IDs found")

    # Check 4: Prices are positive
    if (df["price"] < 0).any():
        errors.append("Negative prices found")

    # Check 5: All dates are valid
    if df["order_date"].isnull().any():
        errors.append("Invalid dates found")

    # Check 6: Categories are from allowed list
    allowed_categories = ["Electronics", "Clothing", "Food", "Books"]
    invalid_cats = set(df["category"].unique()) - set(allowed_categories)
    if invalid_cats:
        errors.append(f"Invalid categories: {invalid_cats}")

    if errors:
        print("VALIDATION FAILED:")
        for e in errors:
            print(f"  ❌ {e}")
        return False
    else:
        print("✅ All validation checks passed!")
        return True

# Run validation
validate_dataset(df)
```

**How to validate:**
- Run the validation function after every cleaning session.
- Add new checks as you discover new business rules.

**Beginner mistake:**
Not creating validation checks because "I will remember to check." You will not. Code your checks.

**Important principle:**
*Validation checks are your safety net. They catch mistakes you make today and prevent mistakes you might make tomorrow.*

---

### 43. Recording Cleaning Decisions

**Problem:**
You cleaned the dataset, but two weeks later you cannot remember why you made certain decisions. Or your colleague cannot reproduce your work.

**What to ask:**
- What did I change?
- Why did I change it?
- What alternatives did I consider?
- Can someone else understand and reproduce my work?

**How to do it:**
```python
# Create a cleaning log
cleaning_log = []

def log_decision(step, description, reason, rows_affected):
    cleaning_log.append({
        "step": step,
        "description": description,
        "reason": reason,
        "rows_affected": rows_affected,
        "timestamp": pd.Timestamp.now()
    })

# Example usage
log_decision(
    step="Missing values",
    description="Filled missing salaries with median",
    reason="Only 3% missing, MCAR, skewed distribution",
    rows_affected=df["salary"].isnull().sum()
)

# Save the log
pd.DataFrame(cleaning_log).to_csv("cleaning_log.csv", index=False)
```

**What to record:**
- Every operation you performed
- The reason for each operation
- How many rows/columns were affected
- What alternatives you considered
- Any assumptions you made

**Beginner mistake:**
Cleaning data in a Jupyter notebook without comments or documentation, then closing the notebook and forgetting what you did.

**Important principle:**
*Cleaning without documentation is cleaning that did not happen. If you cannot explain what you did, your data is not clean — it is just mysteriously different.*

---

### 44. Comparing the Dataset Before and After Cleaning

**Problem:**
You need to show stakeholders (or your future self) what changed during cleaning.

**What to ask:**
- How many rows were removed?
- How many values were changed?
- Did the distributions shift?
- Are the changes defensible?

**How to do it:**
```python
# Keep a copy of the original before cleaning
df_original = pd.read_csv("raw_data.csv")

# After cleaning, compare
print(f"Rows: {len(df_original)} → {len(df)} ({len(df_original) - len(df)} removed)")
print(f"Columns: {len(df_original.columns)} → {len(df.columns)}")

# Compare distributions for key columns
for col in ["salary", "age", "price"]:
    if col in df.columns and col in df_original.columns:
        print(f"\n{col}:")
        print(f"  Before: mean={df_original[col].mean():.2f}, median={df_original[col].median():.2f}")
        print(f"  After:  mean={df[col].mean():.2f}, median={df[col].median():.2f}")

# Count changed values
changed = (df != df_original).sum().sum()
print(f"\nTotal changed values: {changed}")
```

**How to validate:**
- Ensure that the changes you see match what you intended.
- If distributions shifted dramatically, investigate why.

**Beginner mistake:**
Not keeping the original dataset for comparison. Once you overwrite it, you cannot verify what changed.

**Important principle:**
*You cannot validate cleaning without the original. Always preserve the raw data.*

---

### 45. Saving the Cleaned Dataset

**Problem:**
You need to save your cleaned dataset in a way that preserves the cleaning and allows others to use it.

**What to ask:**
- What format should I save in? (CSV? Parquet? Excel?)
- Should I include the cleaning log?
- How do I preserve data types?

**How to do it:**
```python
# Save as CSV (universal but loses data types)
df.to_csv("cleaned_data.csv", index=False)

# Save as Parquet (preserves data types, smaller, faster)
df.to_parquet("cleaned_data.parquet", index=False)

# Save as Excel (for non-technical stakeholders)
df.to_excel("cleaned_data.xlsx", index=False)

# Save multiple sheets: data + cleaning log
with pd.ExcelWriter("cleaned_data_package.xlsx") as writer:
    df.to_excel(writer, sheet_name="Data", index=False)
    pd.DataFrame(cleaning_log).to_excel(writer, sheet_name="Cleaning Log", index=False)
```

**How to choose:**
- **CSV:** Best for sharing with anyone, anywhere. Loses data types and datetime precision.
- **Parquet:** Best for preserving types and saving space. Not human-readable.
- **Excel:** Best for non-technical reviewers. Has row limits (~1M rows).

**How to validate:**
```python
# Reload and verify
df_check = pd.read_csv("cleaned_data.csv")
print(df_check.dtypes)
print(df_check.head())
```

**Beginner mistake:**
Saving with `index=True` (the default in some versions), which adds an unwanted index column that gets interpreted as data next time you load.

**Important principle:**
*How you save is as important as how you clean. A perfectly cleaned dataset saved poorly becomes a messy dataset again.*

---

### 46. Preserving the Original Dataset

**Problem:**
You are tempted to overwrite the original CSV with the cleaned version.

**What to ask:**
- Will I ever need to refer back to the original?
- What if I made a mistake in cleaning?
- What if someone questions my cleaning decisions?

**How to do it:**
```python
# NEVER do this:
# df.to_csv("original_data.csv", index=False)  # ❌ DESTROYS ORIGINAL

# ALWAYS do this:
# 1. Load original
# 2. Make a copy for cleaning
# 3. Save cleaned version with a new name

df_original = pd.read_csv("original_data.csv")
df = df_original.copy()  # Work on a copy

# ... cleaning operations ...

df.to_csv("cleaned_data_2024-01-15.csv", index=False)
```

**Best practices:**
- Keep the original file in a `raw/` folder.
- Save cleaned files in a `cleaned/` folder with version dates.
- Never modify the original.
- Use version control (Git) for your cleaning scripts.

**Beginner mistake:**
Overwriting the original file. Once it is gone, it is gone. If you later discover a cleaning error, you cannot go back.

**Important principle:**
*The original dataset is sacred. It is your ground truth. Protect it at all costs.*

---

## From Raw CSV to Clean Dataset

Here is a reusable Pandas cleaning template. **Not every dataset needs every step.** Read the comments to decide which sections apply to your data.

```python
import pandas as pd
import numpy as np
import re

# ============================================================
# REUSABLE CSV CLEANING TEMPLATE
# ============================================================
# Instructions:
# 1. Copy this template for each new dataset.
# 2. Uncomment and modify sections as needed.
# 3. Run sections one at a time and validate after each.
# 4. Document every decision in the cleaning log.
# ============================================================

# -----------------------------------------------------------
# 0. CONFIGURATION
# -----------------------------------------------------------
INPUT_FILE = "raw_data.csv"
OUTPUT_FILE = "cleaned_data.csv"
CLEANING_LOG = []

# -----------------------------------------------------------
# 1. LOAD
# -----------------------------------------------------------
# Adjust parameters based on your file's format
df = pd.read_csv(
    INPUT_FILE,
    # encoding="utf-8",      # or "latin-1", "utf-8-sig"
    # sep=",",               # or ";", "\t"
    # skiprows=0,            # Skip metadata lines
    # header=0,              # Row number to use as column names
    # dtype={"zip_code": str, "customer_id": str},  # Preserve leading zeros
)

# Keep original for comparison
df_original = df.copy()

# -----------------------------------------------------------
# 2. INSPECT
# -----------------------------------------------------------
print("SHAPE:", df.shape)
print("COLUMNS:", df.columns.tolist())
print("DTYPES:")
print(df.dtypes)
print("\nFIRST 5 ROWS:")
print(df.head())
print("\nMISSING VALUES:")
print(df.isnull().sum())
print("\nDUPLICATE ROWS:", df.duplicated().sum())

# -----------------------------------------------------------
# 3. STANDARDISE COLUMN NAMES
# -----------------------------------------------------------
# [USE IF: column names have spaces, special chars, or inconsistent case]
df.columns = (df.columns
              .str.strip()
              .str.lower()
              .str.replace(' ', '_')
              .str.replace('-', '_')
              .str.replace(r'[^\w_]', '', regex=True))

# -----------------------------------------------------------
# 4. CLEAN TEXT
# -----------------------------------------------------------
# [USE IF: text columns have extra spaces, newlines, or invisible chars]
for col in df.select_dtypes(include='object').columns:
    df[col] = df[col].astype(str).str.strip()
    df[col] = df[col].str.replace(r'\n|\t', ' ', regex=True)
    df[col] = df[col].str.replace(r'\s+', ' ', regex=True)
    df[col] = df[col].replace('nan', np.nan)  # Convert string "nan" to real NaN

# -----------------------------------------------------------
# 5. HANDLE MISSING VALUES
# -----------------------------------------------------------
# [USE IF: missing values exist]

# Step 5a: Standardize missing value representations
missing_placeholders = ["N/A", "NA", "n/a", "null", "NULL", "None", "none", 
                        "-", "—", "unknown", "UNKNOWN", " ", ""]
df = df.replace(missing_placeholders, np.nan)
df = df.replace(r'^\s*$', np.nan, regex=True)

# Step 5b: Handle missing numerical values
# [CHOOSE APPROPRIATE STRATEGY PER COLUMN]
# df["salary"] = df["salary"].fillna(df["salary"].median())  # Skewed data
# df["temperature"] = df["temperature"].fillna(df["temperature"].mean())  # Symmetric data
# df["age"] = df["age"].fillna(df["age"].mode()[0])  # Discrete data
# df = df.dropna(subset=["critical_column"])  # Delete rows if few missing

# Step 5c: Handle missing categorical values
# df["department"] = df["department"].fillna("Unknown")
# df["department"] = df["department"].fillna(df["department"].mode()[0])

# -----------------------------------------------------------
# 6. CLEAN CATEGORICAL DATA
# -----------------------------------------------------------
# [USE IF: categorical columns have inconsistencies]

# Standardize case
# df["country"] = df["country"].str.lower()
# df["country_code"] = df["country_code"].str.upper()

# Standardize values
# category_mapping = {"usa": "united states", "us": "united states"}
# df["country"] = df["country"].replace(category_mapping)

# Fix typos
# typo_fixes = {"enginering": "engineering", "salse": "sales"}
# df["department"] = df["department"].replace(typo_fixes)

# Convert to boolean
# true_vals = ["yes", "y", "true", "1"]
# false_vals = ["no", "n", "false", "0"]
# df["is_active"] = df["is_active"].replace(true_vals, True).replace(false_vals, False)

# -----------------------------------------------------------
# 7. CLEAN NUMERICAL DATA
# -----------------------------------------------------------
# [USE IF: numeric columns are stored as text or contain formatting]

# Remove currency symbols and separators
# df["price"] = df["price"].str.replace(r'[$€£,]', '', regex=True)
# df["price"] = pd.to_numeric(df["price"], errors="coerce")

# Convert strings to numbers
# df["quantity"] = pd.to_numeric(df["quantity"], errors="coerce")

# Detect and flag impossible values
# df.loc[(df["age"] < 0) | (df["age"] > 150), "age"] = np.nan

# Detect outliers (investigate before acting!)
# Q1 = df["salary"].quantile(0.25)
# Q3 = df["salary"].quantile(0.75)
# IQR = Q3 - Q1
# df["salary_outlier"] = (df["salary"] < Q1 - 1.5*IQR) | (df["salary"] > Q3 + 1.5*IQR)

# -----------------------------------------------------------
# 8. CLEAN DATES
# -----------------------------------------------------------
# [USE IF: date columns are text or contain invalid dates]

# Convert to datetime
# df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")

# Check date ranges
# df.loc[df["order_date"] > pd.Timestamp.now(), "order_date"] = pd.NaT

# Check relationships
# df["date_contradiction"] = df["end_date"] < df["start_date"]

# -----------------------------------------------------------
# 9. HANDLE DUPLICATES
# -----------------------------------------------------------
# [USE IF: duplicate rows or IDs exist]

# Remove duplicate rows
# df = df.drop_duplicates(keep="first")

# Remove duplicate IDs (keep most recent)
# df = df.sort_values("last_updated").drop_duplicates(subset=["customer_id"], keep="last")

# -----------------------------------------------------------
# 10. VALIDATE RELATIONSHIPS
# -----------------------------------------------------------
# [USE IF: columns have logical relationships]

# Check calculated columns
# df["total_check"] = df["price"] * df["quantity"]
# df["total_mismatch"] = abs(df["total"] - df["total_check"]) > 0.01

# Check logical consistency
# df["age_birth_inconsistent"] = abs(df["age"] - (2024 - df["birth_year"])) > 1

# -----------------------------------------------------------
# 11. FINAL VALIDATION
# -----------------------------------------------------------
print("\nFINAL VALIDATION")
print("=" * 50)
print(f"Shape: {df.shape}")
print(f"Missing values: {df.isnull().sum().sum()}")
print(f"Duplicate rows: {df.duplicated().sum()}")
print("\nData types:")
print(df.dtypes)

# Run custom validation checks here
# assert (df["age"] >= 0).all(), "Negative ages found!"

# -----------------------------------------------------------
# 12. SAVE
# -----------------------------------------------------------
# Save cleaned dataset
df.to_csv(OUTPUT_FILE, index=False)

# Save cleaning log
# pd.DataFrame(CLEANING_LOG).to_csv("cleaning_log.csv", index=False)

print(f"\n✅ Cleaned dataset saved to: {OUTPUT_FILE}")
```

---

## Never Do These Things Automatically

### 1. Never delete all rows with missing values without investigating.
**Why:** You might delete 50% of your data. Missingness might not be random. You might destroy the very patterns you are trying to study.

### 2. Never replace every missing number with zero.
**Why:** Zero is a real value. Missing salary → 0 implies the person works for free, not that the salary is unknown.

### 3. Never remove every outlier.
**Why:** Outliers are often the most interesting data points. A 105-year-old patient is not an error — it is a remarkable data point.

### 4. Never assume duplicate IDs are duplicate records.
**Why:** In time-series data, the same customer ID should appear many times. One ID per row would mean one transaction per customer ever.

### 5. Never standardise values without understanding their meaning.
**Why:** `"Mississippi"` and `"Missouri"` look similar but are different states. Auto-standardization destroys real information.

### 6. Never overwrite the original dataset.
**Why:** The original is your ground truth. If you make a mistake in cleaning, you need it to start over. If someone questions your work, you need it to defend your decisions.

### 7. Never change data simply because it looks unusual.
**Why:** Unusual is not wrong. A salary of $1,000,000 might be a CEO. A temperature of -40°C might be a real measurement from Antarctica.

### 8. Never assume correlation or statistical patterns are valid before cleaning.
**Why:** Dirty data produces spurious correlations. A "strong correlation" between two columns might disappear once you fix the duplicates and missing values.

### 9. Never clean data without documenting what you did.
**Why:** If you cannot explain your cleaning steps, your analysis is not reproducible. If you cannot reproduce it, it is not science.

### 10. Never use `inplace=True` in production code.
**Why:** It makes debugging harder and can lead to silent failures. Always assign results explicitly: `df = df.dropna()` not `df.dropna(inplace=True)`.

---

## Universal CSV Cleaning Checklist

Copy this checklist and use it for every new dataset.

### Pre-Cleaning
- [ ] I understand what the dataset represents.
- [ ] I know what one row represents.
- [ ] I have read any accompanying documentation.
- [ ] I have saved a copy of the original file.
- [ ] I have run the first-pass inspection script.

### Loading
- [ ] The file loaded without errors.
- [ ] The encoding is correct.
- [ ] The delimiter is correct.
- [ ] The header row is recognized.
- [ ] The shape matches expectations.

### Structure
- [ ] Column names are clean (no spaces, special chars).
- [ ] Empty columns are removed.
- [ ] Unnamed columns are removed.
- [ ] Data types are correct.
- [ ] IDs are loaded as strings (to preserve leading zeros).

### Missing Values
- [ ] I have identified all missing values.
- [ ] I have standardized missing value representations ("N/A" → NaN).
- [ ] I have investigated why values are missing.
- [ ] I have chosen an appropriate handling strategy per column.
- [ ] I have documented my missing value decisions.

### Duplicates
- [ ] I have checked for duplicate rows.
- [ ] I have checked for duplicate IDs.
- [ ] I have investigated why duplicates exist.
- [ ] I have decided whether to keep, merge, or remove duplicates.

### Text Cleaning
- [ ] All text columns are stripped of leading/trailing spaces.
- [ ] Invisible characters (tabs, newlines) are removed.
- [ ] Capitalization is standardized where appropriate.
- [ ] Categorical values are standardized.
- [ ] Typos are identified and corrected (with caution).
- [ ] Boolean values are standardized.

### Numerical Cleaning
- [ ] Numeric columns are stored as numbers, not text.
- [ ] Currency symbols and separators are removed.
- [ ] Impossible values are flagged or removed.
- [ ] Outliers are investigated (not automatically removed).
- [ ] Units are confirmed and standardized.

### Date Cleaning
- [ ] Date columns are parsed correctly.
- [ ] Invalid dates are identified.
- [ ] Dates are within the expected range.
- [ ] Relationships between dates are consistent.

### Validation
- [ ] Logical consistency between columns is checked.
- [ ] Calculated columns are verified.
- [ ] Categorical distributions look reasonable.
- [ ] Numerical distributions look reasonable.
- [ ] All validation checks pass.

### Documentation & Saving
- [ ] I have recorded all cleaning decisions.
- [ ] I have compared before/after statistics.
- [ ] The original dataset is preserved.
- [ ] The cleaned dataset is saved with a descriptive name.
- [ ] The cleaning log is saved.

---

## Compact One-Page Reference

### The Workflow
```
Understand → Inspect → Identify → Investigate → Decide → Clean → Validate → Save
```

### Mental Checklist (Before Touching Data)
1. What does one row represent?
2. Where did this data come from?
3. What should the data types be?
4. What ranges are reasonable?
5. What relationships should hold?

### First-Pass Commands
```python
import pandas as pd
import numpy as np

df = pd.read_csv("data.csv")
print(df.shape)           # Rows × columns
print(df.dtypes)          # Data types
print(df.head())          # First rows
print(df.tail())          # Last rows
print(df.isnull().sum())  # Missing values
print(df.duplicated().sum())  # Duplicates
print(df.describe())      # Numerical summary
```

### Essential Cleaning Patterns
```python
# Standardize missing values
df = df.replace(["N/A", "null", "-", "unknown"], np.nan)

# Strip text columns
for col in df.select_dtypes(include='object'):
    df[col] = df[col].str.strip()

# Clean column names
df.columns = df.columns.str.strip().str.lower().str.replace(' ', '_')

# Convert types
df["age"] = pd.to_numeric(df["age"], errors="coerce")
df["date"] = pd.to_datetime(df["date"], errors="coerce")
df["category"] = df["category"].astype("category")

# Handle missing numerics
df["salary"] = df["salary"].fillna(df["salary"].median())  # Skewed
df["temp"] = df["temp"].fillna(df["temp"].mean())          # Symmetric

# Handle missing categoricals
df["dept"] = df["dept"].fillna("Unknown")

# Remove duplicates
df = df.drop_duplicates(keep="first")

# Flag impossible values
df.loc[(df["age"] < 0) | (df["age"] > 150), "age"] = np.nan

# Validate relationships
assert (df["end_date"] >= df["start_date"]).all()
```

### Key Questions for Every Problem
- **What should this look like?**
- **Why is it wrong?**
- **What is the least harmful fix?**
- **How do I verify the fix worked?**
- **Did I document this decision?**

### Golden Rules
1. **Preserve the original.**
2. **Understand before cleaning.**
3. **Investigate before deciding.**
4. **Document every change.**
5. **Validate after every step.**
6. **An unusual value is not automatically wrong.**
7. **Imputation is a lie — make it an honest one.**
8. **If in doubt, flag — do not guess.**

---

> *"The goal of data cleaning is not perfection. The goal is to produce a dataset that you can defend — one where every change has a reason, every assumption is documented, and every remaining imperfection is acknowledged."*

---

*Guide version 1.0 | Created for beginner data analysts using Python and Pandas*
