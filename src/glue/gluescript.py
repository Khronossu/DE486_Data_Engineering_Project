#Be sure to edit the values of database name and table name as needed.
import sys
import datetime
import boto3
from awsglue.transforms import *
from awsglue.utils import getResolvedOptions
from pyspark.context import SparkContext
from awsglue.context import GlueContext
from awsglue.job import Job
from awsgluedq.transforms import EvaluateDataQuality
from awsglue.dynamicframe import DynamicFrame
from pyspark.sql.functions import lit
import re

# Retrieve job name
args = getResolvedOptions(sys.argv, ['JOB_NAME'])
sc = SparkContext()
glueContext = GlueContext(sc)
spark = glueContext.spark_session
job = Job(glueContext)
job.init(args['JOB_NAME'], args)

# --------------------------
# Load processed data
# --------------------------
processed_dynamic = glueContext.create_dynamic_frame.from_catalog(
    database="de331-glue-db",
    table_name="de331_pj_processed_data_bucket",
    transformation_ctx="processed_dynamic"
)

# --------------------------
# Apply schema mapping
# --------------------------
mapped_dynamic = ApplyMapping.apply(
    frame=processed_dynamic,
    mappings=[
        ("transaction_id", "string", "transaction_id", "string"),
        ("customer_id", "string", "customer_id", "string"),
        ("state", "string", "state", "string"),
        ("city", "string", "city", "string"),
        ("bank_branch", "string", "bank_branch", "string"),
        ("account_type", "string", "account_type", "string"),
        ("transaction_date", "string", "transaction_date", "string"),
        ("transaction_time", "string", "transaction_time", "string"),
        ("transaction_amount", "double", "transaction_amount", "double"),
        ("merchant_id", "string", "merchant_id", "string"),
        ("transaction_type", "string", "transaction_type", "string"),
        ("merchant_category", "string", "merchant_category", "string"),
        ("account_balance", "double", "account_balance", "double"),
        ("transaction_device", "string", "transaction_device", "string"),
        ("transaction_location", "string", "transaction_location", "string"),
        ("device_type", "string", "device_type", "string"),
        ("transaction_currency", "string", "transaction_currency", "string"),
        ("transaction_description", "string", "transaction_description", "string"),
        ("transaction_datetime", "string", "transaction_datetime", "string"),
        ("hour", "long", "hour", "long"),
        ("dayofweek", "long", "dayofweek", "long"),
        ("month", "long", "month", "long")
    ],
    transformation_ctx="mapped_dynamic"
)

# --------------------------
# Convert to DataFrame and modify
# --------------------------
df = mapped_dynamic.toDF()
df = df.withColumn("Is_Fraud", lit(0).cast("int"))
ordered_columns = [
    "transaction_id","customer_id","state","city","bank_branch","account_type",
    "transaction_date","transaction_time","transaction_amount","merchant_id",
    "transaction_type","merchant_category","account_balance","transaction_device",
    "transaction_location","device_type","transaction_currency","transaction_description",
    "transaction_datetime","hour","dayofweek","month","Is_Fraud"
]
df = df.select(ordered_columns)

# --------------------------
# Data Quality
# --------------------------
final_dynamic = DynamicFrame.fromDF(df, glueContext, "final_dynamic")
DEFAULT_DATA_QUALITY_RULESET = """Rules = [ColumnCount > 0]"""
EvaluateDataQuality().process_rows(
    frame=final_dynamic,
    ruleset=DEFAULT_DATA_QUALITY_RULESET,
    publishing_options={"dataQualityEvaluationContext": "dq_context",
                        "enableDataQualityResultsPublishing": True},
    additional_options={"dataQualityResultsPublishing.strategy": "BEST_EFFORT",
                        "observations.scope": "ALL"}
)

# --------------------------
# Write CSV with predictable name
# --------------------------
s3 = boto3.client("s3")
bucket_name = "de331-pj-curated-zone-bucket"
output_prefix = "curated_data.csv"   # final desired S3 key
tmp_prefix = "tmp_csv_" + datetime.datetime.now().strftime("%Y%m%d%H%M%S") + "/"

tmp_path = f"s3://{bucket_name}/{tmp_prefix}"

# Write to temporary folder
df.coalesce(1).write.mode("overwrite").option("header", "true").csv(tmp_path)

# Find the part file
resp = s3.list_objects_v2(Bucket=bucket_name, Prefix=tmp_prefix)
part_file = None
for obj in resp.get("Contents", []):
    if re.match(r".*part-.*\.csv$", obj["Key"]):
        part_file = obj["Key"]
        break

if part_file is None:
    raise ValueError("No CSV part file found in temporary folder!")

# Copy part file to desired key
s3.copy_object(Bucket=bucket_name, CopySource={"Bucket": bucket_name, "Key": part_file},
               Key=output_prefix)

# Delete temporary folder
for obj in resp.get("Contents", []):
    s3.delete_object(Bucket=bucket_name, Key=obj["Key"])

job.commit()
