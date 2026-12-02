# Databricks notebook source
from pyspark.sql import SparkSession
spark = SparkSession.builder.appName("lala").getOrCreate()

# COMMAND ----------

df = spark.read.csv("s3://project-files-available/input-files/day1.csv",header=True,inferSchema=True)
df.count()


# COMMAND ----------

from pyspark.sql.functions import col, trim
df = df.dropDuplicates(["loan_id"])

#now trimming white spaces
for c in df.columns:
    if df.dtypes == "string":
        df = df.withColumn(c,trim(col(c)))

#removing record with missing laod_id's
df = df.filter(col("loan_id").isNotNull())



# COMMAND ----------

df.count()

# COMMAND ----------

# Removing spaces from column names
for c in df.columns:
    df = df.withColumnRenamed(c, c.strip())

# COMMAND ----------

#now we are keeping the day1 claned data in aws output folder
df.write.format("delta").mode("overwrite").save("s3://project-files-available/output-files/load_delta")

# COMMAND ----------

