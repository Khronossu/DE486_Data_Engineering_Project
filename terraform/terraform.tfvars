aws_region       = "us-east-1"   # or your preferred region
project_prefix   = "fraud-detection"
environment      = "dev"

landing_bucket_name   = "fraud-detection-landing"
processed_bucket_name = "fraud-detection-processed"
curated_bucket_name   = "fraud-detection-curated"

glue_database_name    = "fraud_detection_db"
glue_crawler_name     = "fraud_detection_crawler"
glue_job_name         = "fraud_detection_etl"

lambda_schema_name    = "schema_validation_lambda"
lambda_inference_name = "model_inference_lambda"

dynamodb_table_name   = "FraudDetectionTable"

sagemaker_role_name   = "sagemaker-execution-role"
sagemaker_model_name  = "fraud-detection-xgboost"

# Optional: VPC networking for Lambda + SageMaker
lambda_subnet_ids     = []
lambda_security_group_ids = []
