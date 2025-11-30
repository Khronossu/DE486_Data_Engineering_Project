#Be sure to edit the values of ENDPOINT_NAME, BUCKET, ORDINAL_KEY, SCALER_KEY, and DDB_TABLE_NAME as needed.
import boto3
import pandas as pd
import numpy as np
import joblib
import io
from decimal import Decimal

# --- CONFIGURATION ---
ENDPOINT_NAME = "fraud-xgb-model-endpoint"
BUCKET = "de331-pj-model-data-to-train"

ORDINAL_KEY = "fraud-detection-xgb-model/preprocess/ordinal_encoder.pkl"
SCALER_KEY  = "fraud-detection-xgb-model/preprocess/minmax_scaler.pkl"

# CHANGE THIS to your real table name
DDB_TABLE_NAME = "Labeled_data"

# --- CLIENT INITIALIZATION ---
runtime = boto3.client("sagemaker-runtime")
s3 = boto3.client("s3")
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table(DDB_TABLE_NAME)


# -------------------------------
# LOAD ARTIFACTS
# -------------------------------
def load_joblib_from_s3(bucket, key):
    """Loads a joblib-serialized object (e.g., a Scikit-learn transformer) from S3."""
    obj = s3.get_object(Bucket=bucket, Key=key)
    return joblib.load(io.BytesIO(obj["Body"].read()))


# Load preprocessing artifacts on Lambda initialization
try:
    ordinal = load_joblib_from_s3(BUCKET, ORDINAL_KEY)
except Exception as e:
    ordinal = None
    print("Ordinal encoder load error:", e)

try:
    scaler = load_joblib_from_s3(BUCKET, SCALER_KEY)
except Exception as e:
    scaler = None
    print("Scaler load error:", e)


# -------------------------------
# HELPER: Convert floats for DynamoDB
# -------------------------------
def to_decimal(item):
    """
    Converts Python floats → Decimal (DynamoDB requirement)
    Recursively fixes nested dicts/lists
    """
    if isinstance(item, float):
        # Must use str() conversion to avoid float precision issues
        return Decimal(str(item))
    if isinstance(item, dict):
        return {k: to_decimal(v) for k, v in item.items()}
    if isinstance(item, list):
        return [to_decimal(v) for v in item]
    return item


# -------------------------------
# MAIN HANDLER (Lambda Entry Point)
# -------------------------------
def lambda_handler(event, context):
    """
    Processes an incoming transaction (event), preprocesses it,
    calls SageMaker for prediction, writes the result to DynamoDB,
    and returns the prediction.
    """
    if ordinal is None or scaler is None:
        return {
            "statusCode": 500,
            "error": "Preprocessing artifacts not loaded"
        }

    try:
        # event IS already one row → convert to DataFrame
        original_row = event.copy()     # keep original for DynamoDB write
        df = pd.DataFrame([event])

        # --- PREPROCESSING ---
        # 1. Identify and preprocess categorical columns
        cat_cols = [c for c in df.columns if df[c].dtype == object]
        df[cat_cols] = ordinal.transform(df[cat_cols].astype(str))

        # 2. Scale all features
        df_scaled = scaler.transform(df)

        # 3. Prepare CSV payload for SageMaker
        # SageMaker endpoint expects a single row as a comma-separated string
        payload = ",".join(map(str, df_scaled[0]))

        # --- INFERENCE ---
        # Call SageMaker endpoint
        response = runtime.invoke_endpoint(
            EndpointName=ENDPOINT_NAME,
            ContentType="text/csv",
            Body=payload
        )

        # Extract prediction score (float)
        prediction_score = float(response["Body"].read().decode("utf-8"))

        # Apply fraud threshold (0.5 is a common default for binary classification)
        is_fraud = 1 if prediction_score > 0.5 else 0

        # --- WRITE TO DYNAMODB ---
        item_to_store = original_row
        item_to_store["Is_Fraud"] = is_fraud
        item_to_store["prediction_score"] = prediction_score
        
        # Convert all floats to Decimal before writing to DynamoDB
        item_to_store = to_decimal(item_to_store)

        table.put_item(Item=item_to_store)

        # --- RETURN API RESULT ---
        return {
            "statusCode": 200,
            "prediction_score": prediction_score,
            "is_fraud": is_fraud,
            "transaction_id": event.get("transaction_id")
        }

    except Exception as e:
        # Log and return server error
        print(f"Error during processing: {e}")
        return {
            "statusCode": 500,
            "error": str(e)
        }