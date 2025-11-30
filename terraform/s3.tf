resource "aws_s3_bucket" "landing" {
  bucket = var.landing_bucket
}

resource "aws_s3_bucket" "processed" {
  bucket = var.processed_bucket
}

resource "aws_s3_bucket" "curated" {
  bucket = var.curated_bucket
}
