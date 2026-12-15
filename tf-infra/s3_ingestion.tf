resource "aws_s3_bucket" "etl_ingestion" {
  bucket_prefix = "etl-ingestion-"
}

resource "aws_s3_object" "address" {
  bucket  = aws_s3_bucket.etl_ingestion.id
  key     = "address/"
  content = ""
}

resource "aws_s3_object" "design" {
  bucket  = aws_s3_bucket.etl_ingestion.id
  key     = "design/"
  content = ""
}

resource "aws_s3_object" "counterparty" {
  bucket  = aws_s3_bucket.etl_ingestion.id
  key     = "counterparty/"
  content = ""
}

resource "aws_s3_object" "sales_order" {
  bucket  = aws_s3_bucket.etl_ingestion.id
  key     = "sales_order/"
  content = ""
}

resource "aws_s3_object" "transaction" {
  bucket  = aws_s3_bucket.etl_ingestion.id
  key     = "transaction/"
  content = ""
}

resource "aws_s3_object" "purchase_order" {
  bucket  = aws_s3_bucket.etl_ingestion.id
  key     = "purchase_order/"
  content = ""
}

resource "aws_s3_object" "payment" {
  bucket  = aws_s3_bucket.etl_ingestion.id
  key     = "payment/"
  content = ""
}

resource "aws_s3_object" "staff" {
  bucket  = aws_s3_bucket.etl_ingestion.id
  key     = "staff/"
  content = ""
}

resource "aws_s3_object" "department" {
  bucket  = aws_s3_bucket.etl_ingestion.id
  key     = "department/"
  content = ""
}

resource "aws_s3_object" "payment_type" {
  bucket  = aws_s3_bucket.etl_ingestion.id
  key     = "payment_type/"
  content = ""
}

resource "aws_s3_object" "currency" {
  bucket  = aws_s3_bucket.etl_ingestion.id
  key     = "currency/"
  content = ""
}