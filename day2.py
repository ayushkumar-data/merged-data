# Databricks notebook source
from pyspark.sql.functions import col,trim
df_day2 = spark.read \
    .option("header", True) \
    .option("inferSchema", True) \
    .csv("s3://project-files-available/input-files/day2.csv")

# Remove duplicates and null IDs
df_day2 = df_day2.dropDuplicates(["loan_id"])
df_day2 = df_day2.filter(col("loan_id").isNotNull())

for c in df_day2.columns:
    df = df_day2.withColumnRenamed(c, c.strip())

