resource "aws_s3_bucket" "etl_processed" {
    bucket_prefix = "etl-processed-"
}

resource "aws_s3_object" "fact_sales_order" {
    bucket = aws_s3_bucket.etl_processed.id
    key = "fact_sales_order/"
    content = ""
}

resource "aws_s3_object" "fact_purchase_orders" {
    bucket = aws_s3_bucket.etl_processed.id
    key = "fact_purchase_orders/"
    content = ""
}

resource "aws_s3_object" "fact_payment" {
    bucket = aws_s3_bucket.etl_processed.id
    key = "fact_payment/"
    content = ""
}

resource "aws_s3_object" "dim_transaction" {
    bucket = aws_s3_bucket.etl_processed.id
    key = "dim_transaction/"
    content = ""
}

resource "aws_s3_object" "dim_staff" {
    bucket = aws_s3_bucket.etl_processed.id
    key = "dim_staff/"
    content = ""
}

resource "aws_s3_object" "dim_payment_type" {
    bucket = aws_s3_bucket.etl_processed.id
    key = "dim_payment_type/"
    content = ""
}

resource "aws_s3_object" "dim_location" {
    bucket = aws_s3_bucket.etl_processed.id
    key = "dim_location/"
    content = ""
}

resource "aws_s3_object" "dim_design" {
    bucket = aws_s3_bucket.etl_processed.id
    key = "dim_design/"
    content = ""
}

resource "aws_s3_object" "dim_date" {
    bucket = aws_s3_bucket.etl_processed.id
    key = "dim_date/"
    content = ""
}

resource "aws_s3_object" "dim_currency" {
    bucket = aws_s3_bucket.etl_processed.id
    key = "dim_currency/"
    content = ""
}

resource "aws_s3_object" "dim_counterparty" {
    bucket = aws_s3_bucket.etl_processed.id
    key = "dim_counterparty/"
    content = ""
}