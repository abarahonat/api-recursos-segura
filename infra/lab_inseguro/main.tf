# CONDICIÓN INSEGURA DE LABORATORIO (versión 1.0.0). Solo para demostrar la detección con Checkov.
# No se aprovisiona. La versión corregida es ../terraform/main.tf.
terraform {
  required_providers {
    aws = { source = "hashicorp/aws", version = "~> 5.0" }
  }
}
variable "vpc_id" { type = string }
resource "aws_security_group" "api" {
  name   = "api-recursos"
  vpc_id = var.vpc_id
  ingress {
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
  ingress {
    from_port   = 8000
    to_port     = 8000
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }
}
resource "aws_s3_bucket" "reportes" {
  bucket = "api-recursos-reportes-lab"
}
resource "aws_s3_bucket_acl" "reportes" {
  bucket = aws_s3_bucket.reportes.id
  acl    = "public-read"
}
