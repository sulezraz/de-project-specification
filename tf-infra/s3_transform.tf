data "archive_file" "transform_zip" {
    type = "zip"
    source_dir = "${path.module}/../src/transform"
    output_path = "${path.module}/../src/transform.zip"

    excludes = [
        "**/__pycache__/**",
        "**/*.pyc",
        "**/.DS_Store",        
    ]
}

resource "aws_lambda_function" "transform_lambda" {
    function_name = "etl-transform-lambda"
    role = aws_iam_role.transform_role.arn
    filename = data.archive_file.transform_zip.output_path
    runtime = "python3.13"
    handler = "TBC.lambda_handler" # FIX
    source_code_hash = data.archive_file.transform_zip.output_base64sha256
    timeout = 60
    memory_size = 512

    layers = [
    aws_lambda_layer_version.transform_deps_layer.arn,
    "arn:aws:lambda:eu-west-2:336392948345:layer:AWSSDKPandas-Python313:17"
    ]

    environment {
        variables = {
        S3_BUCKET_NAME = aws_s3_bucket.etl_ingestion.id
        S3_PROCESSED_BUCKET_NAME = aws_s3_bucket.etl_processed.id
    }
    }
}

resource "aws_iam_role" "transform_role" {
  name               = "transform_lambda_execution_role"
  assume_role_policy = data.aws_iam_policy_document.assume_base_role.json
}

resource "aws_iam_role_policy_attachment" "transform_cloudwatch_attach" {
  role       = aws_iam_role.transform_role.name
  policy_arn = aws_iam_policy.cloudwatch_policy.arn
}

resource "aws_iam_policy" "transform_s3_policy" {
  name = "etl-transform-s3-bucket-policy"
  path = "/"
  policy = jsonencode({
    "Version" = "2012-10-17"
    "Statement" = [
      {
        "Sid"    = "ReadFromIngestionBucket"
        "Effect" = "Allow"
        "Action" = [
          "s3:GetObject",
          "s3:ListBucket"
        ]
        "Resource" = [
          aws_s3_bucket.etl_ingestion.arn,
          "${aws_s3_bucket.etl_ingestion.arn}/*"
        ]
      },
      {
        "Sid"      = "WriteToProcessedBucket"
        "Effect"   = "Allow"
        "Action"   = "s3:PutObject"
        "Resource" = "${aws_s3_bucket.etl_processed.arn}/*"
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "transform_s3_attach" {
  role       = aws_iam_role.transform_role.name
  policy_arn = aws_iam_policy.transform_s3_policy.arn
}

resource "aws_lambda_layer_version" "transform_deps_layer" {
  layer_name          = "etl-transform-dependencies"
  description         = "Contains dependencies for ETL transform"
  filename            = "${path.module}/../layer_build/transform_deps.zip"
  source_code_hash    = filebase64sha256("${path.module}/../layer_build/transform_deps.zip")
  compatible_runtimes = ["python3.13"]
}