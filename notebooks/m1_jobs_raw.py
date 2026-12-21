# Databricks notebook source
# Read data, set types and save
from pyspark.sql import functions as F
from pyspark.sql.types import BooleanType, DoubleType, StringType, StructField, StructType

VOLUME = "/Volumes/workspace/skillbridge/raw"
FETCH_DATE = "2026-12-21"

schema = StructType([
    StructField("id", StringType(), False),
    StructField("title", StringType()),
    StructField("company", StringType()),
    StructField("location", StringType()),
    StructField("category", StringType()),
    StructField("description", StringType()),
    StructField("salary_min", DoubleType()),
    StructField("salary_max", DoubleType()),
    StructField("salary_is_predicted", BooleanType()),
    StructField("url", StringType()),
    StructField("created", StringType()),
])

df = (
    spark.read.schema(schema).json(f"{VOLUME}/adzuna_flat_{FETCH_DATE}.jsonl")
    .withColumn("created", F.to_timestamp("created"))
    .withColumn("fetch_date", F.lit(FETCH_DATE).cast("date"))
)
df.write.mode("overwrite").saveAsTable("workspace.skillbridge.jobs_raw")

# COMMAND ----------

display(spark.sql("""
SELECT count(*) AS n, count(DISTINCT id) AS ids,
       count_if(salary_is_predicted = false) AS real_salary,
       count_if(salary_is_predicted) AS predicted,
       count_if(company IS NULL) AS no_company,
       count_if(salary_min IS NULL) AS no_salary_min,
       count_if(created IS NULL) AS bad_dates
FROM workspace.skillbridge.jobs_raw
"""))

# COMMAND ----------

checks = spark.sql("""
SELECT
  count_if(description RLIKE '&[a-zA-Z]+;|&#[0-9]+;')   AS desc_entities,
  count_if(title RLIKE '&[a-zA-Z]+;|&#[0-9]+;')         AS title_entities,
  count_if(description RLIKE '<[^>]+>')                 AS desc_tags,
  count_if(title != trim(title) OR description RLIKE '\\\\s{2,}') AS extra_spaces,
  count_if(salary_min > salary_max)                     AS min_above_max,
  count_if(salary_min < 10000)                          AS salary_under_10k,
  count_if(salary_max > 300000)                         AS salary_over_300k
FROM workspace.skillbridge.jobs_raw
""")
display(checks)

display(spark.sql("""
SELECT title, company, location, count(*) AS copies,
       count(DISTINCT description) AS distinct_desc, collect_set(category) AS categories
FROM workspace.skillbridge.jobs_raw
GROUP BY title, company, location
HAVING count(*) > 1
ORDER BY copies DESC
LIMIT 10
"""))

display(spark.sql("""
SELECT title, salary_min, salary_max, salary_is_predicted
FROM workspace.skillbridge.jobs_raw
WHERE salary_min < 10000
ORDER BY salary_min
LIMIT 10
"""))

# COMMAND ----------

display(spark.sql("""
SELECT
  count_if(salary_min = 0)                                   AS min_zero,
  count_if(salary_min = 0 AND salary_max >= 10000)            AS min_zero_max_ok,
  count_if(salary_max < 10000)                                AS max_under_10k,
  count_if(salary_max < 10000 AND salary_is_predicted = false) AS max_under_10k_real,
  count_if(salary_max < 1000)                                 AS max_under_1k,
  count_if(salary_is_predicted = false AND salary_min >= 10000 AND salary_max <= 300000) AS real_and_clean
FROM workspace.skillbridge.jobs_raw
"""))

display(spark.sql("""
SELECT title, salary_min, salary_max, salary_is_predicted
FROM workspace.skillbridge.jobs_raw
WHERE salary_max > 300000
ORDER BY salary_max DESC
"""))