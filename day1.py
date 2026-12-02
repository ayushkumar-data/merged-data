# Databricks notebook source
#Reading day1 file from S3 input folder
df = (spark.read
      .option("header", True)
      .option("inferSchema", True)
      .csv("s3://project-files-available/input-files/day1.csv"))

raw_count = df.count()
print("Day1 raw rows:", raw_count)


# Cleaning column names (remove leading and trailing spaces)
df = df.toDF(*[c.strip() for c in df.columns])
print(df.columns)


# Trimming spaces inside text values
from pyspark.sql.functions import col, trim

for c, t in df.dtypes:
    if t == "string":
        df = df.withColumn(c, trim(col(c)))


# Removeing missing loan_id and duplicate loan_id
df = df.filter(col("loan_id").isNotNull())
df = df.dropDuplicates(["loan_id"])

clean_count = df.count()
print("Day1 clean rows:", clean_count)
print("Rows removed:", raw_count - clean_count)


# Writing cleaned day1 data to the S3 output folder (Delta)
(df.write
   .format("delta")
   .mode("overwrite")
   .save("s3://project-files-available/output-files/load_delta"))