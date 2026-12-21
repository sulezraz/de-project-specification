resource "aws_iam_role" "scheduler_role" {
    name ="etl-ingestion-scheduler-role"

    assume_role_policy = jsonencode({
        Version = "2012-10-17"
        Statement = [
            {
                Effect = "Allow"
                Principal = {
                    Service = "scheduler.amazonaws.com"
                }
                Action = "sts:AssumeRole"
            }
        ]
    })
}

resource "aws_iam_role_policy" "scheduler_invoke_lambda" {
    name = "allow-invoke-extract-ingest-lambda"
    role = aws_iam_role.scheduler_role.id
    policy = jsonencode({
        Version = "2012-10-17"
        Statement = [
            {
                Effect = "Allow"
                Action = "lambda:InvokeFunction"
                Resource = aws_lambda_function.ingestion_lambda.arn
            }
        ]
    })
}

resource "aws_scheduler_schedule" "ingestion_schedule" {
    name = "etl-ingestion-schedule"
    group_name = "default"

    flexible_time_window {
      mode = "OFF"
    }
    schedule_expression = "rate(20 minutes)"
    target {
        arn = aws_lambda_function.ingestion_lambda.arn
        role_arn = aws_iam_role.scheduler_role.arn
    }
}