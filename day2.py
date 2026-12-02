# Databricks notebook source
# Databricks notebook source
# DBTITLE 1,Read day2 file from S3 input folder
from pyspark.sql.functions import col, trim

df_day2 = (spark.read
           .option("header", True)
           .option("inferSchema", True)
           .csv("s3://project-files-available/input-files/day2.csv"))

raw_count = df_day2.count()
print("Day2 raw rows:", raw_count)

# COMMAND ----------

# Cleaning column names (removing leading and trailing spaces)
df_day2 = df_day2.toDF(*[c.strip() for c in df_day2.columns])
print(df_day2.columns)


# Trimming spaces inside text values
for c, t in df_day2.dtypes:
    if t == "string":
        df_day2 = df_day2.withColumn(c, trim(col(c)))


# Removing missing loan_id and duplicate loan_id
df_day2 = df_day2.filter(col("loan_id").isNotNull())
df_day2 = df_day2.dropDuplicates(["loan_id"])

clean_count = df_day2.count()
print("Day2 clean rows:", clean_count)
print("Rows removed:", raw_count - clean_count)


# ,Writing cleaned day2 data to a staging folder (Delta)
(df_day2.write
   .format("delta")
   .mode("overwrite")
   .save("s3://project-files-available/output-files/day2_clean"))