#Be sure to edit the values of RAW_BUCKET and PROCESSED_BUCKET and other variables as needed.
import boto3
import pandas as pd
import io

s3 = boto3.client('s3')

RAW_BUCKET = "de331-pj-raw-data-bucket"
PROCESSED_BUCKET = "de331-pj-processed-bucket"

def lambda_handler(event, context):

    # Extract file info from event trigger
    record = event['Records'][0]
    bucket = record['s3']['bucket']['name']
    key = record['s3']['object']['key']

    print(f"Triggered by file: {key} in bucket: {bucket}")

    # Read CSV from raw S3 bucket
    obj = s3.get_object(Bucket=bucket, Key=key)
    raw_data = obj['Body'].read()

    df = pd.read_csv(io.BytesIO(raw_data))

    # -------- FEATURE ENGINEERING -------- #

    # Convert date + time to datetime
    df['Transaction_DateTime'] = pd.to_datetime(
        df['Transaction_Date'] + " " + df['Transaction_Time'],
        errors='coerce'
    )

    # Extract features
    df['Hour'] = df['Transaction_DateTime'].dt.hour
    df['DayOfWeek'] = df['Transaction_DateTime'].dt.dayofweek
    df['Month'] = df['Transaction_DateTime'].dt.month

    # Replace missing numeric values
    df['Transaction_Amount'] = df['Transaction_Amount'].fillna(df['Transaction_Amount'].median())
    df['Account_Balance'] = df['Account_Balance'].fillna(df['Account_Balance'].median())

    # Clean categorical values
    cat_cols = df.select_dtypes(include=['object']).columns
    df[cat_cols] = df[cat_cols].fillna("Unknown")

    # Boolean target column to int
    df['Is_Fraud'] = df['Is_Fraud'].astype(int)

    # Save processed file to S3
    buffer = io.StringIO()
    df.to_csv(buffer, index=False)
    processed_key = key.replace(".csv", "_processed.csv")

    s3.put_object(
        Bucket=PROCESSED_BUCKET,
        Key=processed_key,
        Body=buffer.getvalue()
    )

    return {
        "statusCode": 200,
        "message": f"Processed file saved to {PROCESSED_BUCKET}/{processed_key}"
    }
