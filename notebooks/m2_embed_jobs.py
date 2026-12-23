# Databricks notebook source
# MAGIC %pip install mlflow==3.12.0 torch==2.16.0 transformers==5.27.1 tokenizers==0.23.3 pandas==2.3.3
# MAGIC dbutils.library.restartPython()

# COMMAND ----------

import mlflow
mlflow.set_registry_uri("databricks-uc")
model = mlflow.pyfunc.load_model("models:/workspace.skillbridge.embedder/1")
print("loaded")

# COMMAND ----------

import pandas as pd
df = pd.DataFrame({"text": ["python, sql, machine learning", "nursing, patient care"]})
out = model.predict(df)
print(type(out), len(out), len(out[0]))

# COMMAND ----------

jobs = (spark.table("workspace.skillbridge.jobs_clean")
        .select("id", "title", "description").toPandas())
jobs["text"] = jobs["title"] + ". " + jobs["description"].fillna("")
print(len(jobs), "ads | text length mean/max:",
      round(jobs["text"].str.len().mean()), jobs["text"].str.len().max())

# COMMAND ----------

import time
model = mlflow.pyfunc.load_model("models:/workspace.skillbridge.embedder/2")
t = time.time()
vectors = model.predict(jobs[["text"]])
print(f"{len(vectors)} vectors | {len(vectors[0])} dims | {time.time() - t:.0f}s")

# COMMAND ----------

import pandas as pd
out = pd.DataFrame({"id": jobs["id"], "embedding": vectors, "model_version": 2})
sdf = spark.createDataFrame(out, schema="id string, embedding array<double>, model_version int")
sdf.write.mode("overwrite").saveAsTable("workspace.skillbridge.job_embeddings")

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT count(*) AS n, count(DISTINCT id) AS ids,
# MAGIC        min(size(embedding)) AS d_min, max(size(embedding)) AS d_max,
# MAGIC        count(*) - count(e.id) AS missing_in_jobs
# MAGIC FROM workspace.skillbridge.job_embeddings e
# MAGIC LEFT ANTI JOIN workspace.skillbridge.jobs_clean j ON e.id = j.id

# COMMAND ----------

# MAGIC %sql
# MAGIC SELECT count(*) AS n, count(DISTINCT e.id) AS ids,
# MAGIC        min(size(e.embedding)) AS d_min, max(size(e.embedding)) AS d_max,
# MAGIC        count(j.id) AS matched_jobs
# MAGIC FROM workspace.skillbridge.job_embeddings e
# MAGIC LEFT JOIN workspace.skillbridge.jobs_clean j ON e.id = j.id

# COMMAND ----------

# MAGIC %sql
# MAGIC CREATE VOLUME IF NOT EXISTS workspace.skillbridge.exports

# COMMAND ----------

import os
info_cols = ["id", "title", "company", "location", "salary_min", "salary_max",
             "salary_is_predicted", "url", "created"]
info = spark.table("workspace.skillbridge.jobs_clean").select(*info_cols).toPandas()
full = info.merge(out, on="id", how="inner", validate="one_to_one")
path = "/Volumes/workspace/skillbridge/exports/job_embeddings_v2.parquet"
print("volume exists:", os.path.isdir(os.path.dirname(path)))
full.to_parquet(path, index=False)
print(len(full), "rows |", round(os.path.getsize(path) / 1e6, 1), "MB")

# COMMAND ----------

