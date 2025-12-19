# Note Summarizer - Terraform Outputs (Production)

# =============================================================================
# Application URLs
# =============================================================================

output "application_url" {
  description = "URL to access the application"
  value       = "http://${module.alb.alb_dns_name}"
}

output "health_check_url" {
  description = "Health check endpoint"
  value       = "http://${module.alb.alb_dns_name}/api/v1/health"
}

output "api_docs_url" {
  description = "API documentation (Swagger UI)"
  value       = "http://${module.alb.alb_dns_name}/docs"
}

# =============================================================================
# Infrastructure IDs
# =============================================================================

output "vpc_id" {
  description = "VPC ID"
  value       = module.vpc.vpc_id
}

output "alb_dns_name" {
  description = "ALB DNS name"
  value       = module.alb.alb_dns_name
}

output "rds_endpoint" {
  description = "RDS endpoint"
  value       = module.rds.db_instance_endpoint
  sensitive   = true
}

output "autoscaling_group_name" {
  description = "Auto Scaling Group name"
  value       = module.ec2_asg.autoscaling_group_name
}
