
# =========================================
# CareerAI - Terraform Variables
# =========================================

variable "aws_region" {
  description = "AWS region for deployment"
  type        = string
  default     = "ap-south-1"
}

variable "project_name" {
  description = "Project name used for resource naming"
  type        = string
  default     = "careerai"
}

variable "instance_type" {
  description = "EC2 instance type"
  type        = string
  default     = "t3.micro"
}

variable "ami_id" {
  description = "Amazon Linux 2023 AMI ID"
  type        = string
  default     = "ami-0c2af51e265bd5e0e"
}

variable "key_name" {
  description = "SSH key pair name for EC2 access"
  type        = string
}

variable "admin_cidr" {
  description = "Your public IP address in /32 CIDR format"
  type        = string

  validation {
    condition = (
      can(cidrhost(var.admin_cidr, 0)) &&
      endswith(var.admin_cidr, "/32")
    )
    error_message = "Use your public IPv4 address followed by /32."
  }
}

variable "dockerhub_username" {
  description = "Docker Hub username for image pull"
  type        = string
}
