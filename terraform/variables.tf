# Note Summarizer - Terraform Variables (Production)
# Only essential variables that need to be configured

# =============================================================================
# Required Variables
# =============================================================================

variable "openai_api_key" {
  description = "OpenAI API key for Whisper API (required)"
  type        = string
  sensitive   = true
}

variable "rds_master_password" {
  description = "RDS master password (leave empty for auto-generation)"
  type        = string
  default     = ""
  sensitive   = true
}

# =============================================================================
# Optional Variables
# =============================================================================

variable "container_image" {
  description = "Docker container image to deploy"
  type        = string
  default     = "note-summarizer:latest"
}

variable "enable_deletion_protection" {
  description = "Enable deletion protection for ALB and RDS"
  type        = bool
  default     = true
}
