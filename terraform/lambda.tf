resource "aws_lambda_function" "schema_validator" {
  function_name = "schema_validation_lambda"
  runtime       = "python3.12"
  handler       = "lambda_function.lambda_handler"
  role          = aws_iam_role.lambda_execution_role.arn

  s3_bucket = var.lambda_code_bucket
  s3_key    = var.schema_lambda_s3_key
}

resource "aws_lambda_function" "inference_lambda" {
  function_name = "sagemaker_inference_lambda"
  runtime       = "python3.12"
  handler       = "lambda_function.lambda_handler"
  role          = aws_iam_role.lambda_execution_role.arn

  s3_bucket = var.lambda_code_bucket
  s3_key    = var.inference_lambda_s3_key
}

resource "aws_s3_bucket_notification" "landing_event" {
  bucket = var.landing_bucket

  lambda_function {
    lambda_function_arn = aws_lambda_function.schema_validator.arn
    events              = ["s3:ObjectCreated:*"]
  }
}
