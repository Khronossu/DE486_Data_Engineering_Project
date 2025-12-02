output "landing_bucket" {
  value = aws_s3_bucket.landing_bucket.bucket
}

output "processed_bucket" {
  value = aws_s3_bucket.processed_bucket.bucket
}

output "curated_bucket" {
  value = aws_s3_bucket.curated_bucket.bucket
}

output "schema_validation_lambda_arn" {
  value = aws_lambda_function.schema_validation.arn
}

output "model_inference_lambda_arn" {
  value = aws_lambda_function.model_inference.arn
}

output "dynamodb_table_name" {
  value = aws_dynamodb_table.fraud_table.name
}

output "glue_job_name" {
  value = aws_glue_job.etl_job.name
}

output "glue_crawler_name" {
  value = aws_glue_crawler.data_crawler.name
}

output "sagemaker_model_name" {
  value = aws_sagemaker_model.fraud_model.name
}
output "sagemaker_endpoint_name" {
  value = aws_sagemaker_endpoint.fraud_endpoint.name
}