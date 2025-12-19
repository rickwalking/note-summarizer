# Note Summarizer - Infrastructure Architecture

## Architecture Diagram

```
                              Internet
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                     AWS Cloud (us-east-1)                       │
│                                                                 │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                   VPC (10.0.0.0/16)                       │  │
│  │                                                           │  │
│  │   ┌─────────────────────┐   ┌─────────────────────┐      │  │
│  │   │   Public Subnet     │   │   Public Subnet     │      │  │
│  │   │   10.0.1.0/24       │   │   10.0.2.0/24       │      │  │
│  │   │   (us-east-1a)      │   │   (us-east-1b)      │      │  │
│  │   │                     │   │                     │      │  │
│  │   │   ┌─────────────┐   │   │                     │      │  │
│  │   │   │ NAT Gateway │   │   │                     │      │  │
│  │   │   └─────────────┘   │   │                     │      │  │
│  │   └─────────────────────┘   └─────────────────────┘      │  │
│  │              │                         │                  │  │
│  │   ┌──────────┴─────────────────────────┴──────────┐      │  │
│  │   │        Application Load Balancer              │      │  │
│  │   │        - HTTP Port 80                         │      │  │
│  │   │        - Health: /api/v1/health               │      │  │
│  │   └──────────┬─────────────────────────┬──────────┘      │  │
│  │              │                         │                  │  │
│  │   ┌──────────┴──────────┐   ┌──────────┴──────────┐      │  │
│  │   │   Private Subnet    │   │   Private Subnet    │      │  │
│  │   │   10.0.10.0/24      │   │   10.0.20.0/24      │      │  │
│  │   │   (us-east-1a)      │   │   (us-east-1b)      │      │  │
│  │   │                     │   │                     │      │  │
│  │   │   ┌─────────────┐   │   │   ┌─────────────┐   │      │  │
│  │   │   │  EC2        │   │   │   │  EC2        │   │      │  │
│  │   │   │  t3.small   │   │   │   │  t3.small   │   │      │  │
│  │   │   │  (Docker)   │   │   │   │  (Docker)   │   │      │  │
│  │   │   └──────┬──────┘   │   │   └──────┬──────┘   │      │  │
│  │   └──────────┼──────────┘   └──────────┼──────────┘      │  │
│  │              │      Auto Scaling       │                  │  │
│  │              │      Min: 1, Max: 4     │                  │  │
│  │              └──────────┬──────────────┘                  │  │
│  │                         │                                 │  │
│  │              ┌──────────┴──────────┐                      │  │
│  │              │      RDS            │                      │  │
│  │              │      PostgreSQL 15  │                      │  │
│  │              │      db.t3.micro    │                      │  │
│  │              │      (Single AZ)    │                      │  │
│  │              └─────────────────────┘                      │  │
│  │                                                           │  │
│  └───────────────────────────────────────────────────────────┘  │
│                                                                 │
│  ┌───────────────────────────────────────────────────────────┐  │
│  │                    Internet Gateway                       │  │
│  └───────────────────────────────────────────────────────────┘  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

## Components

### VPC
- **CIDR**: 10.0.0.0/16
- **Region**: us-east-1
- **Availability Zones**: us-east-1a, us-east-1b

### Subnets

| Type | CIDR | AZ | Purpose |
|------|------|-----|---------|
| Public | 10.0.1.0/24 | us-east-1a | ALB, NAT Gateway |
| Public | 10.0.2.0/24 | us-east-1b | ALB |
| Private | 10.0.10.0/24 | us-east-1a | EC2 instances |
| Private | 10.0.20.0/24 | us-east-1b | EC2 instances, RDS |

### Application Load Balancer
- **Type**: Internet-facing
- **Listener**: HTTP port 80
- **Target**: EC2 instances on port 8000
- **Health Check**: `/api/v1/health`

### EC2 Auto Scaling
- **Instance Type**: t3.small
- **AMI**: Amazon Linux 2023
- **Min Instances**: 1
- **Max Instances**: 4
- **Desired**: 2
- **Scale Up**: CPU > 70%
- **Scale Down**: CPU < 30%

### RDS PostgreSQL
- **Engine**: PostgreSQL 15
- **Instance**: db.t3.micro
- **Storage**: 20 GB gp2
- **Multi-AZ**: No (single instance)
- **Encryption**: Enabled

## Security Groups

### ALB Security Group
```
Inbound:  Port 80 from 0.0.0.0/0
Outbound: Port 8000 to App SG
```

### App Security Group
```
Inbound:  Port 8000 from ALB SG
Outbound: Port 443 to 0.0.0.0/0 (OpenAI API)
Outbound: Port 5432 to DB SG
```

### DB Security Group
```
Inbound:  Port 5432 from App SG
```

## Data Flow

```
User Request:
Internet → ALB → EC2 (FastAPI) → RDS PostgreSQL

OpenAI API Call:
EC2 → NAT Gateway → Internet → OpenAI API
```

## Cost Estimate

| Service | Monthly Cost |
|---------|--------------|
| EC2 (2x t3.small) | ~$30 |
| ALB | ~$24 |
| RDS (db.t3.micro) | ~$15 |
| NAT Gateway | ~$35 |
| **Total** | **~$104** |

## Quick Start

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
# Edit terraform.tfvars with your OpenAI API key
terraform init
terraform plan
terraform apply
```
