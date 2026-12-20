data "aws_secretsmanager_secret" "source_db" {
  name = "source_db_credentials"
}

resource "aws_iam_policy" "secrets_policy" {
  name = "etl-ingest-secrets-policy"
  path = "/"
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect   = "Allow"
        Action   = "secretsmanager:GetSecretValue"
        Resource = data.aws_secretsmanager_secret.source_db.arn
      }
    ]
  })
}

resource "aws_iam_role_policy_attachment" "secrets_attach" {
  role       = aws_iam_role.iam_base.name
  policy_arn = aws_iam_policy.secrets_policy.arn
}