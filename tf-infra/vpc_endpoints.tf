data "aws_subnet" "rds" {
  id = "subnet-0b65ac8b929ae1456"
}

data "aws_route_tables" "rds_vpc" {
  vpc_id = data.aws_subnet.rds.vpc_id
}

resource "aws_vpc_endpoint" "s3" {
  vpc_id            = data.aws_subnet.rds.vpc_id
  service_name      = "com.amazonaws.eu-west-2.s3"
  vpc_endpoint_type = "Gateway"
  route_table_ids   = data.aws_route_tables.rds_vpc.ids
}

resource "aws_security_group" "secrets_endpoint_sg" {
  name        = "etl-secrets-endpoint-sg"
  description = "Allow HTTPS from Load Lambda to Secrets Manager VPC endpoint"
  vpc_id      = data.aws_subnet.rds.vpc_id
}

resource "aws_vpc_security_group_ingress_rule" "secrets_endpoint_https" {
  security_group_id            = aws_security_group.secrets_endpoint_sg.id
  description                  = "Allow HTTPS from Load Lambda SG"
  referenced_security_group_id = "sg-0a8eb12c087e3e2a8"
  from_port                    = 443
  to_port                      = 443
  ip_protocol                  = "tcp"
}


resource "aws_vpc_endpoint" "secretsmanager" {
  vpc_id              = data.aws_subnet.rds.vpc_id
  service_name        = "com.amazonaws.eu-west-2.secretsmanager"
  vpc_endpoint_type   = "Interface"
  subnet_ids          = ["subnet-0b65ac8b929ae1456", "subnet-037480b17841d7dcc"]
  security_group_ids  = [aws_security_group.secrets_endpoint_sg.id]
  private_dns_enabled = true
}