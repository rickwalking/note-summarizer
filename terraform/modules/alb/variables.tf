# ALB Module Variables

variable "alb_name" {
  description = "Name of the Application Load Balancer"
  type        = string
  default     = "note-summarizer-alb"
}

variable "target_group_name" {
  description = "Name of the Target Group"
  type        = string
  default     = "note-summarizer-tg"
}

variable "vpc_id" {
  description = "VPC ID"
  type        = string
}

variable "subnet_ids" {
  description = "Public subnet IDs for the ALB"
  type        = list(string)
}

variable "security_group_id" {
  description = "Security group ID for the ALB"
  type        = string
}
