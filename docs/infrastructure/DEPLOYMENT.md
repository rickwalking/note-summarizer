# Note Summarizer - Terraform Infrastructure

Terraform configuration to deploy the Note Summarizer application on AWS.

## Architecture

- **VPC**: Custom VPC with public and private subnets across 2 AZs
- **ALB**: Application Load Balancer for traffic distribution
- **EC2 + Auto Scaling**: Auto-scaling group running the FastAPI application
- **RDS**: PostgreSQL database (single instance)

See `ARCHITECTURE.md` for detailed diagrams.

## Prerequisites

1. **Terraform** >= 1.5.0
2. **AWS CLI** configured with credentials
3. **OpenAI API Key** for Whisper transcription

## Quick Start

```bash
# 1. Initialize Terraform
cd terraform
terraform init

# 2. Deploy (you'll be prompted for required variables)
terraform plan
terraform apply

# Required variables:
#   - openai_api_key: Your OpenAI API key
#   - rds_master_password: (optional) Leave empty for auto-generation
```

## Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `openai_api_key` | OpenAI API key | Yes |
| `rds_master_password` | RDS password (auto-generated if empty) | No |
| `container_image` | Docker image to deploy | No |
| `enable_deletion_protection` | Protect ALB/RDS from deletion | No |

## Project Structure

```
terraform/
├── main.tf              # Root configuration
├── variables.tf         # Input variables
├── outputs.tf           # Output values
├── versions.tf          # Provider versions
└── modules/
    ├── vpc/             # VPC and networking
    ├── security_groups/ # Security groups
    ├── alb/             # Application Load Balancer
    ├── ec2_asg/         # EC2 Auto Scaling Group
    └── rds/             # RDS PostgreSQL
```

## Common Operations

```bash
# View outputs
terraform output application_url
terraform output health_check_url

# Update infrastructure
terraform plan
terraform apply

# Destroy infrastructure
terraform destroy

# Format and validate
terraform fmt -recursive
terraform validate
```

## Outputs

After deployment:

```bash
terraform output application_url   # Application URL
terraform output health_check_url  # Health endpoint
terraform output api_docs_url      # Swagger UI
terraform output alb_dns_name      # ALB DNS name
```

## Cost Estimate

| Service | Monthly Cost |
|---------|--------------|
| EC2 (2x t3.small) | ~$30 |
| ALB | ~$24 |
| RDS (db.t3.micro) | ~$15 |
| NAT Gateway | ~$35 |
| **Total** | **~$104** |

## Remote State (Optional)

To use S3 backend for team collaboration:

1. Create S3 bucket and DynamoDB table for locking
2. Add backend configuration to `main.tf`:

```hcl
terraform {
  backend "s3" {
    bucket         = "your-terraform-state-bucket"
    key            = "note-summarizer/terraform.tfstate"
    region         = "us-east-1"
    encrypt        = true
    dynamodb_table = "terraform-locks"
  }
}
```

3. Run `terraform init -migrate-state`
