# Databricks notebook source

# Reading the cleaned day2 data (staging folder)
df_day2_clean = spark.read.format("delta").load(
    "s3://project-files-available/output-files/day2_clean"
)
print("Day2 clean rows to merge:", df_day2_clean.count())


# Opening the day1 Delta table
from delta.tables import DeltaTable

delta_table = DeltaTable.forPath(
    spark,
    "s3://project-files-available/output-files/load_delta"
)
print("Rows before merge:", delta_table.toDF().count())


# Merging day2 into the Delta table (update existing, inserting new)
(delta_table.alias("target")
    .merge(
        df_day2_clean.alias("source"),
        "target.loan_id = source.loan_id"
    )
    .whenMatchedUpdateAll()
    .whenNotMatchedInsertAll()
    .execute())


# Checking how many rows were inserted and updated
history = delta_table.history(1).select("operationMetrics").collect()[0][0]
print("Inserted:", history.get("numTargetRowsInserted"))
print("Updated:", history.get("numTargetRowsUpdated"))

final_df = spark.read.format("delta").load(
    "s3://project-files-available/output-files/load_delta"
)
print("Final count:", final_df.count())


# Exporting the final data as Parquet for the client
(final_df.write
    .format("parquet")
    .mode("overwrite")
    .save("s3://project-files-available/output-files/final_parquet"))
