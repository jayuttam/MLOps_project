
terraform {
  required_version = ">= 1.5.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# =========================================
# VPC
# =========================================

resource "aws_vpc" "careerai_vpc" {
  cidr_block           = "10.0.0.0/16"
  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = {
    Name    = "${var.project_name}-vpc"
    Project = var.project_name
  }
}

# =========================================
# PUBLIC SUBNET
# =========================================

resource "aws_subnet" "careerai_public_subnet" {
  vpc_id                  = aws_vpc.careerai_vpc.id
  cidr_block              = "10.0.1.0/24"
  availability_zone       = "${var.aws_region}a"
  map_public_ip_on_launch = true

  tags = {
    Name    = "${var.project_name}-public-subnet"
    Project = var.project_name
  }
}

# =========================================
# INTERNET GATEWAY
# =========================================

resource "aws_internet_gateway" "careerai_igw" {
  vpc_id = aws_vpc.careerai_vpc.id

  tags = {
    Name    = "${var.project_name}-igw"
    Project = var.project_name
  }
}

# =========================================
# PUBLIC ROUTE TABLE
# =========================================

resource "aws_route_table" "careerai_public_rt" {
  vpc_id = aws_vpc.careerai_vpc.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.careerai_igw.id
  }

  tags = {
    Name    = "${var.project_name}-public-rt"
    Project = var.project_name
  }
}

resource "aws_route_table_association" "careerai_public_assoc" {
  subnet_id      = aws_subnet.careerai_public_subnet.id
  route_table_id = aws_route_table.careerai_public_rt.id
}

# =========================================
# SECURITY GROUP
# =========================================

resource "aws_security_group" "careerai_sg" {
  name        = "${var.project_name}-sg"
  description = "CareerAI application security group"
  vpc_id      = aws_vpc.careerai_vpc.id

  ingress {
    description = "SSH - Admin only"
    from_port   = 22
    to_port     = 22
    protocol    = "tcp"
    cidr_blocks = [var.admin_cidr]
  }

  ingress {
    description = "CareerAI application"
    from_port   = 8000
    to_port     = 8000
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  egress {
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = {
    Name    = "${var.project_name}-sg"
    Project = var.project_name
  }
}

# =========================================
# EC2 INSTANCE
# =========================================

resource "aws_instance" "careerai_server" {
  ami                    = var.ami_id
  instance_type          = var.instance_type
  key_name               = var.key_name
  subnet_id              = aws_subnet.careerai_public_subnet.id
  vpc_security_group_ids = [aws_security_group.careerai_sg.id]

  root_block_device {
    volume_size = 20
    volume_type = "gp3"
    encrypted   = true
  }

  user_data = <<-EOF
    #!/bin/bash
    set -euxo pipefail

    exec > >(tee -a /var/log/careerai-setup.log) 2>&1

    apt-get update -y
    apt-get install -y docker.io

    systemctl enable docker
    systemctl start docker

    docker pull ${var.dockerhub_username}/career_ai:1.0

    docker run -d \
      --name careerai-app \
      --restart unless-stopped \
      -p 8000:8000 \
      ${var.dockerhub_username}/career_ai:1.0

    echo "CareerAI deployment script completed"
  EOF

  tags = {
    Name    = "${var.project_name}-server"
    Project = var.project_name
  }
}

# =========================================
# OUTPUTS
# =========================================

output "application_url" {
  description = "CareerAI application URL"
  value       = "http://${aws_instance.careerai_server.public_ip}:8000"
}

output "instance_public_ip" {
  description = "EC2 public IP"
  value       = aws_instance.careerai_server.public_ip
}

output "instance_public_dns" {
  description = "EC2 public DNS"
  value       = aws_instance.careerai_server.public_dns
}

output "security_group_id" {
  value = aws_security_group.careerai_sg.id
}

output "vpc_id" {
  value = aws_vpc.careerai_vpc.id
}
