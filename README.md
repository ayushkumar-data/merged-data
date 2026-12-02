<h1 align="center">Incremental Loan Application Pipeline</h1>

<p align="center">
  <b>Databricks + PySpark + Delta Lake MERGE + AWS S3</b>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Databricks-FF3621?style=for-the-badge&logo=databricks&logoColor=white" alt="Databricks">
  <img src="https://img.shields.io/badge/PySpark-E25A1C?style=for-the-badge&logo=apachespark&logoColor=white" alt="PySpark">
  <img src="https://img.shields.io/badge/Delta%20Lake-00ADD8?style=for-the-badge" alt="Delta Lake">
  <img src="https://img.shields.io/badge/AWS%20S3-569A31?style=for-the-badge&logo=amazons3&logoColor=white" alt="AWS S3">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
</p>

---

## Overview

A small data engineering project that:

1. **Reads** loan application files from an **Amazon S3 input folder**
2. **Cleans** them in Databricks with **PySpark**
3. **Merges** the second day's file into the first using **Delta Lake `MERGE`**
4. **Writes** the results to an **S3 output folder**

The three notebooks run as one **Databricks Job** with task dependencies:

`day1-files` → `day2-files` → `increment-both-days_files`

---

## Architecture

```
S3: input-files/day1.csv ──► [day1] clean ──► S3: output-files/load_delta  (Delta)
S3: input-files/day2.csv ──► [day2] clean ──► S3: output-files/day2_clean  (Delta, staging)
                                                      │
                          [merge-day1-day2]  MERGE day2_clean INTO load_delta
                                                      │
                                                      ▼
                                      S3: output-files/final_parquet  (Parquet)
```

---

## Tech Stack

| Area | Tools |
|---|---|
| **Compute** | Databricks (serverless) |
| **Processing** | PySpark, Python |
| **Storage format** | Delta Lake, Parquet |
| **Cloud storage** | AWS S3 (input and output folders) |

---

## Notebooks

| Notebook | What it does |
|---|---|
| **`day1.py`** | Reads `day1.csv`, strips spaces from column names, trims text values, drops rows with a missing `loan_id`, removes duplicate `loan_id`s, and writes a Delta table. |
| **`day2.py`** | Applies the same cleaning to `day2.csv` and writes it to a staging Delta folder (`day2_clean`). |
| **`merge-day1-day2.py`** | Merges the cleaned day 2 data into the day 1 table on `loan_id` (**updates** existing loans, **inserts** new ones), prints the insert and update counts, and exports the final data as Parquet. |

---

## Data Cleaning Rules

- **Column names:** leading and trailing spaces removed
- **Text values:** leading and trailing spaces trimmed
- **Missing keys:** rows with a null `loan_id` are dropped
- **Duplicates:** one row kept per `loan_id`

---

## Why MERGE and Not a Plain Append

Day 2 can contain applications that already exist in day 1. A plain append would create **duplicate rows**. `MERGE` matches on `loan_id`, so **existing loans are updated** and **only new loans are inserted**.

---

## Results

| Step | Rows |
|---|---:|
| Day 1 raw | 2136 |
| Day 1 after cleaning | 2136 |
| Day 2 raw | 2,133 |
| Day 2 after cleaning | 2,133 |
| Rows inserted by MERGE | 2,133 |
| Rows updated by MERGE | 0 |
| **Final row count** | **4,269** |

---

## Screenshots

<p align="center">
  <b>Job run graph</b><br>
  <img width="1658" height="570" alt="image" src="https://github.com/user-attachments/assets/79dd898e-1987-44c6-bde9-817605359106" />

</p>


<p align="center">
  <b>Job runs</b><br>
  <img width="1152" height="780" alt="image" src="https://github.com/user-attachments/assets/7e0b1da0-49cd-47f3-a0fe-4766ac82d00f" />
</p>


<p align="center">
  <b>S3 input folder</b><br>
  <img width="1883" height="251" alt="image" src="https://github.com/user-attachments/assets/78854339-e525-46cb-9c14-aefd232ac6b8" />

</p>


<p align="center">
  <b>S3 output folder</b><br>
  <img width="1862" height="287" alt="image" src="https://github.com/user-attachments/assets/b5a6681a-e247-4395-b956-b0a6c7ce6f39" />

</p>


<p align="center">
  <b>S3 output folder output parquet file</b><br>
 <img width="1891" height="537" alt="image" src="https://github.com/user-attachments/assets/4ac6feab-18dc-4a18-abdf-54b99124950a" />


</p>
---

## How to Run

1. Create an S3 bucket with `input-files/` and `output-files/` folders, and upload `day1.csv` and `day2.csv`.
2. Give Databricks access to the bucket through an **IAM role** (no access keys in the code).
3. Import the three notebooks into a Databricks workspace.
4. Replace the bucket name in the S3 paths with your own.
5. Create a Job with three tasks in this order: `day1`, `day2`, `merge-day1-day2`, then run it.

---

## Data Source

The loan data comes from a public loan approval dataset on Kaggle, split into two files to simulate daily loads. The data is **not included** in this repo.

---

## Limitations and Next Steps

- Validation only covers `loan_id` (null and duplicate checks). Business rules such as negative loan amounts or invalid credit scores are **not checked yet**.
- No rejected-records table yet.
- The schema is inferred (`inferSchema`). An explicit schema would be safer in production.
- No schedule, because only two files exist. A schedule makes sense once files arrive daily.
- **Planned:** a rejected-records folder, a data quality log, and an explicit schema.

---

## Author

**Ayush Kumar** | [LinkedIn](https://linkedin.com/in/ayushkumar99)
