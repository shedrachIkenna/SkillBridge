# Databricks notebook source
import html
import re
from pyspark.sql import Window, functions as F

LOW, HIGH = 10_000, 300_000
BROKEN_HEX = re.compile(r"&x([0-9a-fA-F]+);")


@F.udf("string")
def unescape(s):
    """Restore the '#' in broken hex entities like &xa;, then decode all HTML entities."""
    if s is None:
        return None
    return html.unescape(BROKEN_HEX.sub(r"&#x\1;", s))



def tidy(col):
    """Collapse runs of whitespace to one space and trim the ends."""
    return F.trim(F.regexp_replace(col, r"\s+", " "))


smin = F.when(F.col("salary_min") > 0, F.col("salary_min"))  # 0 means "not given"
in_range = lambda c: c.between(LOW, HIGH)
salary_ok = in_range(F.col("salary_max")) & (smin.isNull() | in_range(smin))

newest_first = Window.partitionBy(
    F.lower("title"), F.coalesce("company", F.lit("")), F.lower("location")
).orderBy(F.col("created").desc(), "id")

clean = (
    spark.table("workspace.skillbridge.jobs_raw")
    .withColumn("title", tidy(unescape("title")))
    .withColumn("description", tidy(unescape("description")))
    .withColumn("salary_ok", F.coalesce(salary_ok, F.lit(False)))
    .withColumn("salary_min", F.when(F.col("salary_ok"), smin))
    .withColumn("salary_max", F.when(F.col("salary_ok"), F.col("salary_max")))
    .withColumn("rn", F.row_number().over(newest_first))
    .filter("rn = 1")
    .drop("rn")
)
clean.write.mode("overwrite").saveAsTable("workspace.skillbridge.jobs_clean")

# COMMAND ----------

display(spark.sql("""
SELECT count(*) AS n,
       count_if(salary_ok) AS salary_ok,
       count_if(salary_ok AND salary_is_predicted = false) AS m7_trainable,
       count_if(salary_ok AND (salary_max < 10000 OR salary_max > 300000)) AS bad_salaries_left,
       count_if(description RLIKE '&[a-zA-Z]+;|&#[0-9]+;|&#?x[0-9a-fA-F]+;') AS entities_left,
       count_if(description RLIKE '\\\\s{2,}' OR title != trim(title)) AS spaces_left
FROM workspace.skillbridge.jobs_clean
"""))

# COMMAND ----------

display(spark.sql("""
SELECT regexp_extract(description, '(&[a-zA-Z]+;|&#[0-9]+;)', 1) AS match,
       regexp_extract(description, '.{0,30}(&[a-zA-Z]+;|&#[0-9]+;).{0,30}', 0) AS context
FROM workspace.skillbridge.jobs_clean
WHERE description RLIKE '&[a-zA-Z]+;|&#[0-9]+;'
"""))

# COMMAND ----------

