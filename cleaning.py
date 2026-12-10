"""
Task 1: Data Cleaning and Preprocessing
Dataset : Medical Appointment No Shows (Kaggle, KaggleV2-May-2016.csv)
Tool    : Python (Pandas)
Run     : python cleaning.py
"""
import pandas as pd

RAW = "data/raw_data.csv"
CLEAN = "data/cleaned_data.csv"
SUMMARY = "cleaning_summary.md"

log = []  # (issue, action, reason, rows_affected)


def add(issue, action, reason, n="-"):
    log.append((issue, action, reason, n))


# ---------------------------------------------------------------- 1. LOAD
df = pd.read_csv(RAW)
rows_before, cols_before = df.shape
nulls_before = int(df.isnull().sum().sum())
dups_before = int(df.duplicated().sum())
print("BEFORE -> shape:", df.shape, "| nulls:", nulls_before, "| duplicates:", dups_before)
print(df.dtypes, "\n")

# ------------------------------------------------- 2. COLUMN NAMES CLEAN
df.columns = df.columns.str.strip().str.lower().str.replace("-", "_").str.replace(" ", "_")
df = df.rename(columns={
    "patientid": "patient_id",
    "appointmentid": "appointment_id",
    "scheduledday": "scheduled_day",
    "appointmentday": "appointment_day",
    "hipertension": "hypertension",   # spelling typo in the original data
    "handcap": "handicap",            # spelling typo in the original data
})
add("Column names had capitals, hyphen and spelling typos (Hipertension, Handcap)",
    "Renamed all columns to lowercase snake_case and fixed typos",
    "Uniform names are easier to type and avoid errors in later analysis", "all columns")

# ------------------------------------------------------ 3. MISSING VALUES
missing = df.isnull().sum()
print("Missing values per column:\n", missing, "\n")
if missing.sum() == 0:
    add("Checked missing values with isnull().sum()",
        "No nulls found, so nothing was dropped or filled",
        "Never fill or drop blindly; confirm first", 0)
else:
    for col in missing[missing > 0].index:
        if pd.api.types.is_numeric_dtype(df[col]):
            df[col] = df[col].fillna(df[col].median())
            how = "median"
        else:
            df[col] = df[col].fillna("Unknown")
            how = "'Unknown'"
        add(f"Missing values in {col}", f"Filled with {how}",
            "Median is not affected by outliers; 'Unknown' keeps the row", int(missing[col]))

# --------------------------------------------------------- 4. DUPLICATES
n = int(df.duplicated().sum())
df = df.drop_duplicates()
add("Fully duplicated rows", "Removed with drop_duplicates()",
    "Duplicates count the same visit twice and bias the results", n)

n = int(df.duplicated(subset="appointment_id").sum())
df = df.drop_duplicates(subset="appointment_id", keep="first")
add("Same appointment_id repeated", "Kept first, dropped the rest",
    "appointment_id must be unique, one row per appointment", n)

# ------------------------------------------------------- 5. DATA TYPES
df["patient_id"] = df["patient_id"].astype("int64")  # was float like 2.987250e+13
df["appointment_id"] = df["appointment_id"].astype("int64")
add("patient_id stored as float (scientific notation)", "Converted to int64",
    "An ID is a whole number, not a decimal", "all rows")

# -------------------------------------------------------- 6. DATE FORMAT
df["scheduled_day"] = pd.to_datetime(df["scheduled_day"], errors="coerce", utc=True).dt.tz_localize(None)
df["appointment_day"] = pd.to_datetime(df["appointment_day"], errors="coerce", utc=True).dt.tz_localize(None)
bad_dates = int(df[["scheduled_day", "appointment_day"]].isnull().any(axis=1).sum())
df = df.dropna(subset=["scheduled_day", "appointment_day"])
add("Dates were text like 2016-04-29T18:38:08Z", "Converted to datetime (invalid ones dropped)",
    "Needed for date calculations and one consistent format", bad_dates)

# Logic check: appointment cannot be BEFORE the booking date
sched_date = df["scheduled_day"].dt.normalize()
appt_date = df["appointment_day"].dt.normalize()
df["waiting_days"] = (appt_date - sched_date).dt.days
n = int((df["waiting_days"] < 0).sum())
df = df[df["waiting_days"] >= 0]
add("Appointment date earlier than scheduled date (impossible)", "Removed these rows",
    "Logical errors, a visit cannot happen before it is booked", n)

# ----------------------------------------------------------- 7. AGE
n = int(((df["age"] < 0) | (df["age"] > 110)).sum())
df = df[(df["age"] >= 0) & (df["age"] <= 110)]
df["age"] = df["age"].astype(int)
add("Invalid ages (negative like -1, or above 110)", "Removed rows with age outside 0-110",
    "These are data-entry errors, not real people", n)

# --------------------------------------------------- 8. STANDARDIZE TEXT
df["gender"] = df["gender"].str.strip().str.upper().map({"F": "Female", "M": "Male"})
df["neighbourhood"] = df["neighbourhood"].str.strip().str.title()
df["no_show"] = df["no_show"].str.strip().str.title()  # Yes / No
add("Gender was F/M, neighbourhood in capitals, no_show text", "Gender -> Female/Male, neighbourhood -> Title Case, no_show -> Yes/No",
    "Readable, consistent labels for reports and charts", "all rows")

# ---------------------------------------------------------- 9. OUTLIERS (IQR)
q1, q3 = df["waiting_days"].quantile([0.25, 0.75])
iqr = q3 - q1
upper = q3 + 1.5 * iqr
n_out = int((df["waiting_days"] > upper).sum())
df["is_long_wait_outlier"] = df["waiting_days"] > upper
add(f"waiting_days outliers above {upper:.0f} days (IQR method)", "Flagged in a new column, NOT removed",
    "Long waits are real appointments; removing them would lose genuine information", n_out)

# --------------------------------------------- 10. DATE FORMAT dd-mm-yyyy
df["scheduled_day"] = df["scheduled_day"].dt.strftime("%d-%m-%Y")
df["appointment_day"] = df["appointment_day"].dt.strftime("%d-%m-%Y")
add("Task needs consistent date format", "Saved dates as dd-mm-yyyy",
    "Matches the format given in the task", "all rows")

# --------------------------------------------------------- 11. SAVE
df = df.reset_index(drop=True)
df.to_csv(CLEAN, index=False)
rows_after, cols_after = df.shape
print("AFTER -> shape:", df.shape, "| nulls:", int(df.isnull().sum().sum()),
      "| duplicates:", int(df.duplicated().sum()))
print(df.dtypes)

# ------------------------------------------------------- 12. SUMMARY FILE
with open(SUMMARY, "w", encoding="utf-8") as f:
    f.write("# Summary of Changes\n\n")
    f.write("| | Before | After |\n|---|---|---|\n")
    f.write(f"| Rows | {rows_before} | {rows_after} |\n")
    f.write(f"| Columns | {cols_before} | {cols_after} |\n")
    f.write(f"| Missing values | {nulls_before} | {int(df.isnull().sum().sum())} |\n")
    f.write(f"| Duplicate rows | {dups_before} | {int(df.duplicated().sum())} |\n\n")
    f.write("## Cleaning Log\n\n| Issue | Action | Why | Rows affected |\n|---|---|---|---|\n")
    for issue, action, reason, n in log:
        f.write(f"| {issue} | {action} | {reason} | {n} |\n")
print("\nSaved:", CLEAN, "and", SUMMARY)
