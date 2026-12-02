# Databricks notebook source
df_day2 = spark.read \
    .option("header", True) \
    .option("inferSchema", True) \
    .csv("s3://project-files-available/input-files/day2.csv")

# COMMAND ----------

from delta.tables import DeltaTable

delta_table = DeltaTable.forPath(
    spark,
    "s3://project-files-available/output-files/load_delta"
)

# COMMAND ----------

# DBTITLE 1,Merge day2 into Delta table
df_day2_clean = df_day2.toDF(*[c.strip() for c in df_day2.columns])

delta_table.alias("target").merge(
    df_day2_clean.alias("source"),
    "target.loan_id = source.loan_id"
).whenMatchedUpdateAll() \
 .whenNotMatchedInsertAll() \
 .execute()

# COMMAND ----------

final_df = spark.read.format("delta").load(
    "s3://project-files-available/output-files/load_delta"
)

print("Final count:", final_df.count())

# COMMAND ----------

final_df.write \
    .format("parquet") \
    .mode("overwrite") \
    .save("s3://project-files-available/output-files/final_parquet")