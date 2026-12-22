# data "aws_iam_policy_document" "sfn_assume_role" {
#   statement {
#     effect = "Allow"

#     principals {
#       type        = "Service"
#       identifiers = ["states.amazonaws.com"]
#     }

#     actions = ["sts:AssumeRole"]
#   }
# }

# resource "aws_iam_role" "sfn_role" {
#   name               = "etl-step-function-role"
#   assume_role_policy = data.aws_iam_policy_document.sfn_assume_role.json
# }

# # Permission to invoke the three ETL Lambda functions
# resource "aws_iam_policy" "sfn_invoke_lambdas_policy" {
#   name = "etl-sfn-invoke-lambdas-policy"
#   path = "/"

#   policy = jsonencode({
#     Version = "2012-10-17"
#     Statement = [
#       {
#         Sid    = "InvokeETLLambdas"
#         Effect = "Allow"
#         Action = "lambda:InvokeFunction"
#         Resource = [
#           aws_lambda_function.ingestion_lambda.arn,
#           aws_lambda_function.transform_lambda.arn,
#           aws_lambda_function.load_lambda.arn
#         ]
#       }
#     ]
#   })
# }

# resource "aws_iam_role_policy_attachment" "sfn_invoke_lambdas_attach" {
#   role       = aws_iam_role.sfn_role.name
#   policy_arn = aws_iam_policy.sfn_invoke_lambdas_policy.arn
# }

# resource "aws_sfn_state_machine" "etl_pipeline" {
#   name     = "etl-pipeline-state-machine"
#   role_arn = aws_iam_role.sfn_role.arn
#   type     = "STANDARD"

#   definition = jsonencode({
#     Comment = "ETL pipeline: Ingest -> Transform -> Load"
#     StartAt = "Ingest"
#     States = {
#       Ingest = {
#         Type     = "Task"
#         Resource = "arn:aws:states:::lambda:invoke"
#         Parameters = {
#           FunctionName = aws_lambda_function.ingestion_lambda.arn
#           "Payload.$"  = "$"
#         }
#         OutputPath = "$.Payload"
#         Retry = [
#           {
#             ErrorEquals = [
#               "Lambda.ServiceException",
#               "Lambda.AWSLambdaException",
#               "Lambda.SdkClientException",
#               "Lambda.TooManyRequestsException"
#             ]
#             IntervalSeconds = 2
#             MaxAttempts     = 3
#             BackoffRate     = 2
#           }
#         ]
#         Next = "Transform"
#       }

#       Transform = {
#         Type     = "Task"
#         Resource = "arn:aws:states:::lambda:invoke"
#         Parameters = {
#           FunctionName = aws_lambda_function.transform_lambda.arn
#           "Payload.$"  = "$"
#         }
#         OutputPath = "$.Payload"
#         Retry = [
#           {
#             ErrorEquals = [
#               "Lambda.ServiceException",
#               "Lambda.AWSLambdaException",
#               "Lambda.SdkClientException",
#               "Lambda.TooManyRequestsException"
#             ]
#             IntervalSeconds = 2
#             MaxAttempts     = 3
#             BackoffRate     = 2
#           }
#         ]
#         Next = "Load"
#       }

#       Load = {
#         Type     = "Task"
#         Resource = "arn:aws:states:::lambda:invoke"
#         Parameters = {
#           FunctionName = aws_lambda_function.load_lambda.arn
#           "Payload.$"  = "$"
#         }
#         OutputPath = "$.Payload"
#         Retry = [
#           {
#             ErrorEquals = [
#               "Lambda.ServiceException",
#               "Lambda.AWSLambdaException",
#               "Lambda.SdkClientException",
#               "Lambda.TooManyRequestsException"
#             ]
#             IntervalSeconds = 2
#             MaxAttempts     = 3
#             BackoffRate     = 2
#           }
#         ]
#         End = true
#       }
#     }
#   })

#   depends_on = [
#     aws_iam_role_policy_attachment.sfn_invoke_lambdas_attach
#   ]
# }