# ADR-001: Cloud Provider Selection

## Status

**Accepted**

## Date

2024-12-14

## Context

Speech AI is migrating the Note Summarizer application from on-premises infrastructure to a cloud environment. The company needs to select a cloud provider that will support the projected 60% customer growth over the next 12 months while meeting budget requirements.

### Current Situation

- Application runs on on-premises servers
- Limited scalability due to hardware constraints
- High operational overhead for server management
- Budget constraints for cloud spending

### Requirements

1. **Scalability**: Support elastic scaling for projected growth
2. **Cost Control**: Transparent pricing with cost management tools
3. **Managed Services**: Reduce operational overhead
4. **Team Expertise**: Align with team skills and learning curve
5. **Reliability**: High availability with SLA guarantees

## Decision Drivers

- Team familiarity and available training resources
- Cost-effectiveness for a startup
- Breadth of managed services
- Market adoption and community support

## Considered Options

### Option 1: Amazon Web Services (AWS)

**Pros:**
- Largest market share with extensive documentation
- Multiple regions with us-east-1 being the most cost-effective
- Simple and proven services (EC2, RDS, ALB, Auto Scaling)
- Mature cost management tools
- Strong partner ecosystem
- Well-established training programs
- Lowest pricing in us-east-1 region

**Cons:**
- Can be complex for beginners
- Pricing can be opaque for some services
- Vendor lock-in concerns

### Option 2: Google Cloud Platform (GCP)

**Pros:**
- Strong in AI/ML services
- Competitive pricing
- Good Kubernetes support (GKE)
- Clean interface

**Cons:**
- Smaller market share
- Less extensive documentation
- Fewer available professionals in the market

### Option 3: Microsoft Azure

**Pros:**
- Good enterprise integration
- Strong hybrid cloud options
- Comprehensive compliance certifications

**Cons:**
- Can be more expensive for startups
- Complex pricing model
- Less suitable for Linux-first workloads
- Steeper learning curve for non-Microsoft teams

### Option 4: Multi-Cloud Approach

**Pros:**
- Avoid vendor lock-in
- Best-of-breed services
- Redundancy across providers

**Cons:**
- Significantly increased complexity
- Higher operational overhead
- Inconsistent tooling
- Not suitable for small teams

## Decision

**We will use Amazon Web Services (AWS) as the primary cloud provider for Note Summarizer.**

## Rationale

1. **Cost Effectiveness**: AWS us-east-1 (N. Virginia) is the most cost-effective region with the lowest pricing for most services.

2. **Simplicity**: AWS provides all required services with straightforward setup:
   - EC2 for compute
   - Auto Scaling for elasticity
   - ALB for load balancing
   - RDS for managed PostgreSQL

3. **Team Alignment**: AWS is the most widely documented platform with abundant training resources, reducing the learning curve for the team.

4. **Market Standard**: AWS's market leadership means better community support, more available expertise, and easier hiring of skilled professionals.

5. **Migration Path**: AWS provides clear migration tools and documentation for moving from on-premises to cloud.

## Consequences

### Positive

- Access to simple, proven managed services
- Reduced operational overhead compared to on-premises
- Elastic scaling to support projected growth
- Extensive documentation and community support
- Most cost-effective pricing in us-east-1

### Negative

- Potential vendor lock-in with AWS-specific services
- Team needs to develop AWS expertise
- Ongoing cloud costs

### Risks and Mitigations

| Risk | Mitigation |
|------|------------|
| Cost overrun | Monitor AWS billing dashboard regularly |
| Vendor lock-in | Use standard technologies (Docker, PostgreSQL) where possible |
| Team skill gap | Allocate time for AWS training; use AWS documentation |

## Implementation Notes

1. **Account Setup**
   - Create AWS account
   - Enable MFA for root and IAM users

2. **Region Selection**
   - Primary region: us-east-1 (N. Virginia)
   - Most cost-effective region with best service availability

3. **Services to Use**
   - VPC with public and private subnets
   - EC2 with Auto Scaling Group (t3.small instances)
   - Application Load Balancer
   - RDS PostgreSQL (simple single instance)

4. **Architecture**
   ```
   Users → ALB → Auto Scaling Group (EC2) → RDS
   ```

## References

- [AWS Regions and Availability Zones](https://aws.amazon.com/about-aws/global-infrastructure/regions_az/)
- [AWS Well-Architected Framework](https://aws.amazon.com/architecture/well-architected/)
- [AWS Pricing Calculator](https://calculator.aws/)
- [AWS Free Tier](https://aws.amazon.com/free/)

## Related Decisions

- [ADR-002: Application Framework Selection](ADR-002-application-framework.md)
- [ADR-004: Containerization Strategy](ADR-004-containerization.md)
