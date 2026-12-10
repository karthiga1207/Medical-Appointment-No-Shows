# Task 1: Data Cleaning and Preprocessing

**Internship:** Data Analyst Internship, Elevate Labs
**Dataset:** [Medical Appointment No Shows](https://www.kaggle.com/datasets/joniarroba/noshowappointments) (Kaggle, `KaggleV2-May-2016.csv`)
**Tool:** Python (Pandas)

## Objective
Clean a raw dataset that has inconsistent formats, wrong data types, spelling typos and invalid values, and produce a clean dataset ready for analysis.

## About the dataset
Appointment records from public hospitals in Brazil. Each row is one appointment and shows whether the patient came (`No`) or missed it (`Yes`).

## Folder structure
```
data-cleaning-task-1/
├── data/
│   ├── raw_data.csv        # original file from Kaggle (renamed)
│   └── cleaned_data.csv    # output after cleaning
├── screenshots/            # before / after df.info() and isnull()
├── cleaning.ipynb          # notebook I ran in Google Colab (step by step)
├── cleaning.py             # same cleaning steps as one script
├── cleaning_summary.md     # auto-generated before/after + cleaning log
└── README.md
```

## How to run
- **Notebook:** open `cleaning.ipynb` in Google Colab, upload `raw_data.csv`, and run the cells in order.
- **Script:** `pip install pandas`, then `python cleaning.py` (keep `raw_data.csv` inside the `data` folder).

## Before vs After
Numbers from running `cleaning.py` on the real Kaggle file.

| | Before | After |
|---|---|---|
| Rows | 110,527 | 110,516 |
| Columns | 14 | 16 (added `waiting_days`, `is_long_wait_outlier`) |
| Missing values | 0 | 0 |
| Duplicate rows | 0 | 0 |

Removed: 5 rows with appointment date before scheduled date, 6 rows with invalid age. Flagged (not removed): 5,802 long-wait outliers (above 38 days).

## Steps and reasons
1. **Loaded and inspected** with `head()`, `info()`, `isnull().sum()`, `duplicated().sum()`.
2. **Column names:** lowercase, underscores, fixed typos (`Hipertension` to `hypertension`, `Handcap` to `handicap`, `No-show` to `no_show`). Uniform names avoid errors.
3. **Missing values:** checked every column. This dataset has no nulls, so nothing was filled or dropped. (The script still has logic to fill with median / "Unknown" if nulls appear.)
4. **Duplicates:** removed duplicate rows and repeated `appointment_id` values, since each appointment should appear once.
5. **Data types:** `patient_id` float to int; date columns from text to datetime; `age` to int.
6. **Dates:** converted to datetime, then saved as **dd-mm-yyyy** as required by the task.
7. **Logical errors:** removed rows where the appointment date is before the scheduled date (impossible).
8. **Age:** removed invalid ages (negative, or above 110) as data-entry errors.
9. **Text standardization:** gender `F/M` to `Female/Male`, neighbourhood to Title Case, `no_show` to `Yes/No`.
10. **Outliers:** used the IQR method on `waiting_days`. Long waits are real, so they are **flagged** in `is_long_wait_outlier`, not deleted.
11. **New column:** `waiting_days` (days between booking and appointment), useful for analysis.

Full table of issue, action and reason: see `cleaning_summary.md`.

## Key learnings
- Always verify before cleaning (no nulls here, so no filling needed).
- Removing outliers is a judgement call; flagging keeps real data safe.
- Logical checks (date order) catch errors that type checks miss.
