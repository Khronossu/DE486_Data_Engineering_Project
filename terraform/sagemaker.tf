resource "aws_sagemaker_model" "fraud_model" {
  name = "fraud-detection-model"

  execution_role_arn = aws_iam_role.lambda_execution_role.arn

  primary_container {
    image          = "683313688378.dkr.ecr.us-east-1.amazonaws.com/sagemaker-xgboost:1.5-1"
    model_data_url = "s3://${var.model_artifact_bucket}/${var.model_artifact_key}"
  }
}

resource "aws_sagemaker_endpoint_configuration" "fraud_config" {
  name = "fraud-endpoint-config"

  production_variants {
    variant_name           = "AllTraffic"
    model_name             = aws_sagemaker_model.fraud_model.name
    instance_type          = "ml.m5.large"
    initial_instance_count = 1
  }
}

resource "aws_sagemaker_endpoint" "fraud_endpoint" {
  name = "fraud-endpoint"
  endpoint_config_name = aws_sagemaker_endpoint_configuration.fraud_config.name
}
