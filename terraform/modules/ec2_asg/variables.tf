# EC2 ASG Module Variables

variable "project_name" {
  description = "Name of the project"
  type        = string
  default     = "note-summarizer"
}

variable "private_subnet_ids" {
  description = "List of private subnet IDs"
  type        = list(string)
}

variable "security_group_id" {
  description = "Security group ID for EC2 instances"
  type        = string
}

variable "target_group_arns" {
  description = "List of target group ARNs"
  type        = list(string)
}

variable "instance_type" {
  description = "EC2 instance type"
  type        = string
  default     = "t3.small"
}

variable "asg_min_size" {
  description = "Minimum instances"
  type        = number
  default     = 1
}

variable "asg_max_size" {
  description = "Maximum instances"
  type        = number
  default     = 4
}

variable "asg_desired_capacity" {
  description = "Desired instances"
  type        = number
  default     = 2
}

variable "container_image" {
  description = "Docker image to deploy"
  type        = string
  default     = "note-summarizer:latest"
}

variable "openai_api_key" {
  description = "OpenAI API key"
  type        = string
  sensitive   = true
}
