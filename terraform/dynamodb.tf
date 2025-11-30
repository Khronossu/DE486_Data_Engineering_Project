resource "aws_dynamodb_table" "final_data" {
  name         = var.dynamodb_table_name
  billing_mode = "PAY_PER_REQUEST"

  hash_key = "transaction_id"

  attribute {
    name = "transaction_id"
    type = "S"
  }
}
