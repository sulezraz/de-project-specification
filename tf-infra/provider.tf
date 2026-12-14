provider "aws" {
    region = "eu-west-2"

    assume_role {
      role_arn = "arn:aws:iam::240837126900:role/ETLPipelineTeamRole"
      session_name = "terraform-provider"
    }
}