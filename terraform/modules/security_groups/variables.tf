# Security Groups Module Variables

variable "vpc_id" {
  description = "VPC ID"
  type        = string
}

variable "project_name" {
  description = "Project name"
  type        = string
  default     = "note-summarizer"
}
