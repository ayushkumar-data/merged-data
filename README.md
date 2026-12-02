Incremental Loan Application Pipeline (Databricks + AWS S3)

A small data engineering project that loads loan application files from an Amazon S3 input folder, cleans them in Databricks with PySpark, merges a second day's file into the first using Delta Lake MERGE, and writes the results to an S3 output folder.

Architecture

S3: input-files/day1.csv ──► [day1] clean ──► S3: output-files/load_delta  (Delta)
S3: input-files/day2.csv ──► [day2] clean ──► S3: output-files/day2_clean  (Delta, staging)
                                                      │
                          [merge-day1-day2]  MERGE day2_clean INTO load_delta
                                                      │
                                                      ▼
                                      S3: output-files/final_parquet  (Parquet)

The three notebooks run as one Databricks Job with task dependencies: day1-files → day2-files → increment-both-days_files.

Tech stack
Databricks (serverless compute), PySpark, Delta Lake
AWS S3 (input and output folders)
Python
What each notebook does
Notebook	What it does
day1.py	Reads day1.csv, strips spaces from column names, trims text values, drops rows with a missing loan_id, removes duplicate loan_ids, and writes the result as a Delta table.
day2.py	Applies the same cleaning to day2.csv and writes it to a staging Delta folder (day2_clean).
merge-day1-day2.py	Merges the cleaned day 2 data into the day 1 Delta table on loan_id (updates existing loans, inserts new ones), prints the insert and update counts, and exports the final data as Parquet.
Data cleaning rules
Column names: leading and trailing spaces removed
Text values: leading and trailing spaces trimmed
Rows with a null loan_id are dropped
Duplicate loan_ids are removed (one row per loan)
Why MERGE instead of a plain append

Day 2 can contain applications that already exist in day 1. A plain append would create duplicate rows. MERGE matches on loan_id, so existing loans are updated and only new loans are inserted.

Results
Step	Rows
Day 1 raw	TODO
Day 1 after cleaning	TODO
Day 2 raw	TODO
Day 2 after cleaning	TODO
Rows inserted by MERGE	TODO
Rows updated by MERGE	TODO
Final row count	TODO
Screenshots

Job run graph Job runs S3 input folder S3 output folder

How to run
Create an S3 bucket with input-files/ and output-files/ folders and upload day1.csv and day2.csv.
Give Databricks access to the bucket through an IAM role (no access keys in the code).
Import the three notebooks into a Databricks workspace.
Replace the bucket name in the S3 paths with your own.
Create a Job with three tasks in this order: day1, day2, merge-day1-day2, and run it.
Data source

The loan data comes from a public loan approval dataset on Kaggle, split into two files to simulate daily loads. The data is not included in this repo.

Limitations and next steps
Validation only covers loan_id (null and duplicate checks). Business rules such as negative loan amounts or invalid credit scores are not checked yet.
No rejected-records table yet.
Schema is inferred (inferSchema). An explicit schema would be safer in production.
No schedule, because only two files exist. A schedule makes sense once files arrive daily.
Planned: add a rejected-records folder, a data quality log, and an explicit schema.
Author

Ayush Kumar | LinkedIn
