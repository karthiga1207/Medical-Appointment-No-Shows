# Summary of Changes

| | Before | After |
|---|---|---|
| Rows | 110527 | 110516 |
| Columns | 14 | 16 |
| Missing values | 0 | 0 |
| Duplicate rows | 0 | 0 |

## Cleaning Log

| Issue | Action | Why | Rows affected |
|---|---|---|---|
| Column names had capitals, hyphen and spelling typos (Hipertension, Handcap) | Renamed all columns to lowercase snake_case and fixed typos | Uniform names are easier to type and avoid errors in later analysis | all columns |
| Checked missing values with isnull().sum() | No nulls found, so nothing was dropped or filled | Never fill or drop blindly; confirm first | 0 |
| Fully duplicated rows | Removed with drop_duplicates() | Duplicates count the same visit twice and bias the results | 0 |
| Same appointment_id repeated | Kept first, dropped the rest | appointment_id must be unique, one row per appointment | 0 |
| patient_id stored as float (scientific notation) | Converted to int64 | An ID is a whole number, not a decimal | all rows |
| Dates were text like 2016-04-29T18:38:08Z | Converted to datetime (invalid ones dropped) | Needed for date calculations and one consistent format | 0 |
| Appointment date earlier than scheduled date (impossible) | Removed these rows | Logical errors, a visit cannot happen before it is booked | 5 |
| Invalid ages (negative like -1, or above 110) | Removed rows with age outside 0-110 | These are data-entry errors, not real people | 6 |
| Gender was F/M, neighbourhood in capitals, no_show text | Gender -> Female/Male, neighbourhood -> Title Case, no_show -> Yes/No | Readable, consistent labels for reports and charts | all rows |
| waiting_days outliers above 38 days (IQR method) | Flagged in a new column, NOT removed | Long waits are real appointments; removing them would lose genuine information | 5802 |
| Task needs consistent date format | Saved dates as dd-mm-yyyy | Matches the format given in the task | all rows |
