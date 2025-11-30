resource "aws_glue_crawler" "processed_crawler" {
  name         = "processed_crawler"
  role         = aws_iam_role.glue_role.arn
  database_name = "glue_catalog_db"

  s3_target {
    path = "s3://${var.processed_bucket}/"
  }
}

resource "aws_glue_job" "etl_job" {
  name     = "etl_transform_job"
  role_arn = aws_iam_role.glue_role.arn

  command {
    name            = "glueetl"
    script_location = "s3://${var.glue_script_bucket}/${var.glue_script_key}"
    python_version  = "3"
  }
}
