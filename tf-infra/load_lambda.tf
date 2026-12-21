data "archive_file" "load_zip" {
  type        = "zip"
  source_dir  = "${path.module}/../src/load"
  output_path = "${path.module}/../src/load.zip"

  excludes = [
    "**/__pycache__/**",
    "**/*.pyc",
    "**/.DS_Store",
  ]
}

resource "aws_lambda_function" "load_lambda" {
  function_name    = "etl-load-lambda"
  role             = aws_iam_role.load_role.arn
  filename         = data.archive_file.load_zip.output_path
  runtime          = "python3.13"
  handler          = "TBC.lambda_handler" # to confirm once script finalised
  source_code_hash = data.archive_file.load_zip.output_base64sha256
  timeout          = 60
  memory_size      = 512

  layers = [
    "arn:aws:lambda:eu-west-2:336392948345:layer:AWSSDKPandas-Python313:17",
    # aws_lambda_layer_version.load_deps_layer.arn
  ]

  environment {
    variables = {
      S3_PROCESSED_BUCKET_NAME = aws_s3_bucket.etl_processed.id
      OLAP_DB_SECRET_NAME = data.aws_secretsmanager_secret.load_db.name
    }
  } 
  
  vpc_config {
  subnet_ids         = ["subnet-0b65ac8b929ae1456"]
  security_group_ids = ["sg-0a8eb12c087e3e2a8"]
  }

  depends_on = [
    aws_iam_role_policy_attachment.load_vpc_attach
  ]
}

resource "aws_iam_role_policy_attachment" "load_vpc_attach" {
  role       = aws_iam_role.load_role.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaVPCAccessExecutionRole"
}

resource "aws_iam_policy" "load_s3_policy" {
  name = "etl-load-s3-bucket-policy"
  path = "/"
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "ReadFromProcessedBucket"
        Effect = "Allow"
        Action = [
          "s3:GetObject",
          "s3:ListBucket"
        ]
        Resource = [
          aws_s3_bucket.etl_processed.arn,
          "${aws_s3_bucket.etl_processed.arn}/*"
        ]
      }
    ]
  })
}

resource "aws_iam_role" "load_role" {
  name               = "load_lambda_execution_role"
  assume_role_policy = data.aws_iam_policy_document.assume_base_role.json
}

resource "aws_iam_role_policy_attachment" "load_s3_attach" {
  role       = aws_iam_role.load_role.name
  policy_arn = aws_iam_policy.load_s3_policy.arn
}
# ZIP needs to be created prior to running terraform if there are dependencies that lambda needs
# resource "aws_lambda_layer_version" "load_deps_layer" {
#   layer_name          = "etl-load-dependencies"
#   description         = "Contains dependencies for ETL load"
#   filename            = "${path.module}/../layer_build/load_deps.zip"
#   source_code_hash    = filebase64sha256("${path.module}/../layer_build/load_deps.zip")
#   compatible_runtimes = ["python3.13"]
# }