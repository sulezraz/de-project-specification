data "archive_file" "ingestion_zip" {
    type = "zip"
    output_path = "${path.module}/../src/raw_ingest.zip"

    source {
        content = file("${path.module}/../src/raw_ingest.py")
        filename = "raw_ingest.py"
    }

    source {
        content = file("${path.module}/../src/extract.py")
        filename = "extract.py"
    }

    source {
        content = file("${path.module}/../src/connection.py")
        filename = "connection.py"
    }
}

resource "aws_lambda_function" "ingestion_lambda" {
    function_name = "etl-ingestion-lambda"
    role = aws_iam_role.iam_base.arn
    filename = data.archive_file.ingestion_zip.output_path
    runtime = "python3.13"
    handler = "extract.lambda_handler"
    source_code_hash = data.archive_file.ingestion_zip.output_base64sha256
    timeout = 60

    environment {
        variables = {
        S3_BUCKET_NAME = aws_s3_bucket.etl_ingestion.id
        DB_SECRET_NAME = data.aws_secretsmanager_secret.source_db.name
    }
    }
}

resource "aws_iam_role" "iam_base" {
    name = "lambda_execution_role"
    assume_role_policy = data.aws_iam_policy_document.assume_base_role.json
}

data "aws_iam_policy_document" "assume_base_role" {
    statement {
        effect = "Allow"

        principals {
          type = "Service"
          identifiers = ["lambda.amazonaws.com"]
        }

        actions = ["sts:AssumeRole"]
    }
    
}

resource "aws_iam_role_policy_attachment" "cloudwatch_attach" {
    role = aws_iam_role.iam_base.name
    policy_arn = aws_iam_policy.cloudwatch_policy.arn
}

resource "aws_iam_role_policy_attachment" "s3_attach" {
    role = aws_iam_role.iam_base.name
    policy_arn = aws_iam_policy.s3_policy.arn
}

resource "aws_iam_policy" "s3_policy" {
    name = "etl-ingest-s3-bucket-policy"
    path = "/"
    policy = jsonencode({

	"Version" = "2012-10-17",
	"Statement" = [
		{
			"Sid" = "VisualEditor0",
			"Effect" = "Allow",
			"Action" = [
                "s3:PutObject",
                "s3:GetObject",
                "s3:ListBucket"
            ],
			"Resource" = [
                aws_s3_bucket.etl_ingestion.arn, 
                "${aws_s3_bucket.etl_ingestion.arn}/*"
            ]
		}
	]
    })
}

resource "aws_iam_policy" "cloudwatch_policy" {
    name = "etl-ingest-cloudwatch-policy"
    path = "/"
    policy = jsonencode({
    "Version" = "2012-10-17",
    "Statement" = [
        {
            "Effect" = "Allow",
            "Action" = "logs:CreateLogGroup",
            "Resource" = "arn:aws:logs:eu-west-2:240837126900:*"
        },
        {
            "Effect" = "Allow",
            "Action" = [
                "logs:CreateLogStream",
                "logs:PutLogEvents"
            ],
            "Resource" = [
                "arn:aws:logs:eu-west-2:240837126900:log-group:/aws/lambda/*:*"
            ]
        }
    ] 
    })
}

resource "null_resource" "create_dependencies" {
  provisioner "local-exec" {
    command = "pip install -r ${path.module}/../requirements.txt -t ${path.module}/../dependencies/python"
  }

  triggers = {
    dependencies = filemd5("${path.module}/../requirements.txt")
  }
}

data "archive_file" "layer_code" {
  type        = "zip"
  output_path = "${path.module}/../packages/layer/layer.zip"
  source_dir  = "${path.module}/../dependencies"
}

resource "aws_lambda_layer_version" "dependencies" {
  layer_name = "requests_library_layer"
  s3_bucket  = aws_s3_object.lambda_layer.bucket
  s3_key     = aws_s3_object.lambda_layer.key
}