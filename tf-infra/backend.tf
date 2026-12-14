terraform {
  backend "s3" {
    bucket       = "nc-etlpipeline-remote-state"
    key          = "state/terraform.tfstate"
    region       = "eu-west-2"
    use_lockfile = true

    assume_role = {
      role_arn     = "arn:aws:iam::240837126900:role/ETLPipelineTeamRole"
      session_name = "terraform-backend"
    }
  }
}