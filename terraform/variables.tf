variable "aws_region" {
  description = "AWS region"
  type        = string
}

# S3 bucket names
variable "landing_bucket" {
  description = "S3 bucket for raw landing data"
  type        = string
}

variable "processed_bucket" {
  description = "S3 bucket for processed data"
  type        = string
}

variable "curated_bucket" {
  description = "S3 bucket for curated output"
  type        = string
}

# Lambda deployment
variable "schema_lambda_s3_key" {
  description = "S3 key for schema validation lambda ZIP"
  type        = string
}

variable "inference_lambda_s3_key" {
  description = "S3 key for sagemaker inference lambda ZIP"
  type        = string
}

variable "lambda_code_bucket" {
  description = "Bucket that stores Lambda deployment ZIPs"
  type        = string
}

# Glue script
variable "glue_script_bucket" {
  description = "Bucket containing Glue ETL script"
  type        = string
}

variable "glue_script_key" {
  description = "S3 key for Glue ETL script"
  type        = string
}

# SageMaker model artifacts
variable "model_artifact_bucket" {
  description = "Bucket containing model.tar.gz"
  type        = string
}

variable "model_artifact_key" {
  description = "S3 key for model.tar.gz"
  type        = string
}

# DynamoDB table
variable "dynamodb_table_name" {
  description = "Name of the DynamoDB table to store final results"
  type        = string
}
