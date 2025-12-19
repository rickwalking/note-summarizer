# Note Summarizer - Terraform Configuration (Production)

provider "aws" {
  region = "us-east-1"

  default_tags {
    tags = {
      Project   = "note-summarizer"
      ManagedBy = "Terraform"
    }
  }
}

# VPC
module "vpc" {
  source       = "./modules/vpc"
  project_name = "note-summarizer"
}

# Security Groups
module "security_groups" {
  source       = "./modules/security_groups"
  project_name = "note-summarizer"
  vpc_id       = module.vpc.vpc_id
}

# Application Load Balancer
module "alb" {
  source            = "./modules/alb"
  alb_name          = "note-summarizer-alb"
  target_group_name = "note-summarizer-tg"
  vpc_id            = module.vpc.vpc_id
  subnet_ids        = module.vpc.public_subnet_ids
  security_group_id = module.security_groups.alb_security_group_id
}

# RDS PostgreSQL
module "rds" {
  source                 = "./modules/rds"
  project_name           = "note-summarizer"
  subnet_ids             = module.vpc.private_subnet_ids
  vpc_security_group_ids = [module.security_groups.db_security_group_id]
  master_password        = var.rds_master_password
}

# EC2 Auto Scaling Group
module "ec2_asg" {
  source             = "./modules/ec2_asg"
  project_name       = "note-summarizer"
  private_subnet_ids = module.vpc.private_subnet_ids
  security_group_id  = module.security_groups.app_security_group_id
  target_group_arns  = [module.alb.target_group_arn]
  container_image    = var.container_image
  openai_api_key     = var.openai_api_key
}
