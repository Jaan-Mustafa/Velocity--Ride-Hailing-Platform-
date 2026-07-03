# Deployment Guide - Uber Clone

## Overview

This document outlines the deployment strategy for the Uber clone application, covering both frontend (React) and backend (Spring Boot microservices) deployment using modern containerization and cloud infrastructure.

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                     AWS Cloud Infrastructure                 │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────────┐         ┌─────────────────────────┐  │
│  │   Amazon S3      │         │   Amazon CloudFront     │  │
│  │  (Frontend)      │◄────────│   (CDN - Optional)      │  │
│  └──────────────────┘         └─────────────────────────┘  │
│                                                               │
│  ┌──────────────────────────────────────────────────────┐  │
│  │              Application Load Balancer                │  │
│  └────────────────────┬─────────────────────────────────┘  │
│                       │                                      │
│  ┌────────────────────┴─────────────────────────────────┐  │
│  │         Amazon ECS / EKS / EC2 with Docker           │  │
│  ├──────────────────────────────────────────────────────┤  │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐           │  │
│  │  │  User    │  │  Driver  │  │   Ride   │           │  │
│  │  │ Service  │  │ Service  │  │  Service │  ...      │  │
│  │  └──────────┘  └──────────┘  └──────────┘           │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                               │
│  ┌──────────────────┐         ┌─────────────────────────┐  │
│  │   Amazon RDS     │         │   Amazon ElastiCache    │  │
│  │  (PostgreSQL)    │         │      (Redis)            │  │
│  └──────────────────┘         └─────────────────────────┘  │
│                                                               │
│  ┌──────────────────────────────────────────────────────┐  │
│  │         Prometheus + Grafana (Monitoring)             │  │
│  └──────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

---

## Frontend Deployment (Amazon S3)

### Why Amazon S3?

- **Cost-effective**: Pay only for storage and bandwidth
- **Highly available**: 99.99% availability SLA
- **Scalable**: Handles any traffic volume
- **Simple**: No server management required
- **Fast**: Can be combined with CloudFront CDN

### Deployment Steps

#### 1. Build Production Bundle

```bash
# Navigate to frontend directory
cd uber-frontend

# Install dependencies
npm install

# Build for production
npm run build

# Output will be in dist/ folder
```

#### 2. Create S3 Bucket

```bash
# Create S3 bucket (replace with your bucket name)
aws s3 mb s3://uber-clone-frontend --region us-east-1

# Enable static website hosting
aws s3 website s3://uber-clone-frontend \
  --index-document index.html \
  --error-document index.html
```

#### 3. Configure Bucket Policy

Create `bucket-policy.json`:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "PublicReadGetObject",
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::uber-clone-frontend/*"
    }
  ]
}
```

Apply policy:

```bash
aws s3api put-bucket-policy \
  --bucket uber-clone-frontend \
  --policy file://bucket-policy.json
```

#### 4. Upload Build Files

```bash
# Upload all files from dist/ to S3
aws s3 sync dist/ s3://uber-clone-frontend \
  --delete \
  --cache-control "public, max-age=31536000" \
  --exclude "index.html"

# Upload index.html with no-cache
aws s3 cp dist/index.html s3://uber-clone-frontend/index.html \
  --cache-control "no-cache"
```

#### 5. Access Your Application

Your app will be available at:
```
http://uber-clone-frontend.s3-website-us-east-1.amazonaws.com
```

### Optional: CloudFront CDN Setup

For better performance and HTTPS support:

```bash
# Create CloudFront distribution
aws cloudfront create-distribution \
  --origin-domain-name uber-clone-frontend.s3.amazonaws.com \
  --default-root-object index.html
```

**Benefits:**
- Global CDN with edge locations
- HTTPS support with free SSL certificate
- Better performance worldwide
- Custom domain support

### CI/CD Pipeline for Frontend

Create `.github/workflows/deploy-frontend.yml`:

```yaml
name: Deploy Frontend to S3

on:
  push:
    branches: [main]
    paths:
      - 'uber-frontend/**'

jobs:
  deploy:
    runs-on: ubuntu-latest
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '18'
          
      - name: Install dependencies
        working-directory: ./uber-frontend
        run: npm ci
        
      - name: Build
        working-directory: ./uber-frontend
        run: npm run build
        
      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v2
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: us-east-1
          
      - name: Deploy to S3
        working-directory: ./uber-frontend
        run: |
          aws s3 sync dist/ s3://uber-clone-frontend \
            --delete \
            --cache-control "public, max-age=31536000" \
            --exclude "index.html"
          aws s3 cp dist/index.html s3://uber-clone-frontend/index.html \
            --cache-control "no-cache"
            
      - name: Invalidate CloudFront (if using)
        run: |
          aws cloudfront create-invalidation \
            --distribution-id ${{ secrets.CLOUDFRONT_DISTRIBUTION_ID }} \
            --paths "/*"
```

---

## Backend Deployment (Docker + Container Orchestration)

### Containerization Strategy

Each microservice will be containerized using Docker and deployed to a container orchestration platform.

### Docker Container Setup

#### 1. Create Dockerfile for Each Service

Example for User Service (`uber-user-service/Dockerfile`):

```dockerfile
# Multi-stage build for optimized image size
FROM maven:3.9-eclipse-temurin-21 AS build

WORKDIR /app

# Copy parent POM and core module first (for better caching)
COPY pom.xml .
COPY uber-core/pom.xml uber-core/
COPY uber-core/src uber-core/src

# Copy user service
COPY uber-user-service/pom.xml uber-user-service/
COPY uber-user-service/src uber-user-service/src

# Build the application
RUN mvn clean package -pl uber-user-service -am -DskipTests

# Runtime stage
FROM eclipse-temurin:21-jre-alpine

WORKDIR /app

# Create non-root user for security
RUN addgroup -S spring && adduser -S spring -G spring
USER spring:spring

# Copy JAR from build stage
COPY --from=build /app/uber-user-service/target/*.jar app.jar

# Expose port
EXPOSE 8081

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=40s --retries=3 \
  CMD wget --no-verbose --tries=1 --spider http://localhost:8081/actuator/health || exit 1

# Run the application
ENTRYPOINT ["java", \
  "-XX:+UseContainerSupport", \
  "-XX:MaxRAMPercentage=75.0", \
  "-Djava.security.egd=file:/dev/./urandom", \
  "-jar", "app.jar"]
```

#### 2. Create Docker Compose for Local Testing

`docker-compose.yml`:

```yaml
version: '3.8'

services:
  # PostgreSQL Database
  postgres:
    image: postgres:16-alpine
    container_name: uber-postgres
    environment:
      POSTGRES_DB: uber_db
      POSTGRES_USER: uber_user
      POSTGRES_PASSWORD: uber_password
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    networks:
      - uber-network
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U uber_user"]
      interval: 10s
      timeout: 5s
      retries: 5

  # Redis Cache
  redis:
    image: redis:7-alpine
    container_name: uber-redis
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    networks:
      - uber-network
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 3s
      retries: 5

  # User Service
  user-service:
    build:
      context: .
      dockerfile: uber-user-service/Dockerfile
    container_name: uber-user-service
    environment:
      SPRING_PROFILES_ACTIVE: docker
      SPRING_DATASOURCE_URL: jdbc:postgresql://postgres:5432/uber_db
      SPRING_DATASOURCE_USERNAME: uber_user
      SPRING_DATASOURCE_PASSWORD: uber_password
      SPRING_DATA_REDIS_HOST: redis
      SPRING_DATA_REDIS_PORT: 6379
    ports:
      - "8081:8081"
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    networks:
      - uber-network
    restart: unless-stopped

  # Driver Service
  driver-service:
    build:
      context: .
      dockerfile: uber-driver-service/Dockerfile
    container_name: uber-driver-service
    environment:
      SPRING_PROFILES_ACTIVE: docker
      SPRING_DATASOURCE_URL: jdbc:postgresql://postgres:5432/uber_db
      SPRING_DATASOURCE_USERNAME: uber_user
      SPRING_DATASOURCE_PASSWORD: uber_password
      SPRING_DATA_REDIS_HOST: redis
      SPRING_DATA_REDIS_PORT: 6379
    ports:
      - "8082:8082"
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    networks:
      - uber-network
    restart: unless-stopped

  # Ride Service
  ride-service:
    build:
      context: .
      dockerfile: uber-ride-service/Dockerfile
    container_name: uber-ride-service
    environment:
      SPRING_PROFILES_ACTIVE: docker
      SPRING_DATASOURCE_URL: jdbc:postgresql://postgres:5432/uber_db
      SPRING_DATASOURCE_USERNAME: uber_user
      SPRING_DATASOURCE_PASSWORD: uber_password
      SPRING_DATA_REDIS_HOST: redis
      SPRING_DATA_REDIS_PORT: 6379
    ports:
      - "8083:8083"
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    networks:
      - uber-network
    restart: unless-stopped

  # Payment Service
  payment-service:
    build:
      context: .
      dockerfile: uber-payment-service/Dockerfile
    container_name: uber-payment-service
    environment:
      SPRING_PROFILES_ACTIVE: docker
      SPRING_DATASOURCE_URL: jdbc:postgresql://postgres:5432/uber_db
      SPRING_DATASOURCE_USERNAME: uber_user
      SPRING_DATASOURCE_PASSWORD: uber_password
    ports:
      - "8084:8084"
    depends_on:
      postgres:
        condition: service_healthy
    networks:
      - uber-network
    restart: unless-stopped

  # Notification Service
  notification-service:
    build:
      context: .
      dockerfile: uber-notification-service/Dockerfile
    container_name: uber-notification-service
    environment:
      SPRING_PROFILES_ACTIVE: docker
      SMTP_HOST: mailhog
      SMTP_PORT: 1025
    ports:
      - "8085:8085"
    depends_on:
      - mailhog
    networks:
      - uber-network
    restart: unless-stopped

  # MailHog (SMTP Server for Development/Testing)
  mailhog:
    image: mailhog/mailhog:latest
    container_name: uber-mailhog
    ports:
      - "1025:1025"  # SMTP port
      - "8025:8025"  # Web UI
    networks:
      - uber-network

  # Prometheus (Monitoring)
  prometheus:
    image: prom/prometheus:latest
    container_name: uber-prometheus
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus_data:/prometheus
    ports:
      - "9090:9090"
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
    networks:
      - uber-network
    restart: unless-stopped

  # Grafana (Visualization)
  grafana:
    image: grafana/grafana:latest
    container_name: uber-grafana
    environment:
      GF_SECURITY_ADMIN_USER: admin
      GF_SECURITY_ADMIN_PASSWORD: admin
    volumes:
      - grafana_data:/var/lib/grafana
      - ./monitoring/grafana/dashboards:/etc/grafana/provisioning/dashboards
      - ./monitoring/grafana/datasources:/etc/grafana/provisioning/datasources
    ports:
      - "3000:3000"
    depends_on:
      - prometheus
    networks:
      - uber-network
    restart: unless-stopped

networks:
  uber-network:
    driver: bridge

volumes:
  postgres_data:
  redis_data:
  prometheus_data:
  grafana_data:
```

#### 3. Prometheus Configuration

Create `monitoring/prometheus.yml`:

```yaml
global:
  scrape_interval: 15s
  evaluation_interval: 15s

scrape_configs:
  - job_name: 'user-service'
    metrics_path: '/actuator/prometheus'
    static_configs:
      - targets: ['user-service:8081']
        labels:
          service: 'user-service'

  - job_name: 'driver-service'
    metrics_path: '/actuator/prometheus'
    static_configs:
      - targets: ['driver-service:8082']
        labels:
          service: 'driver-service'

  - job_name: 'ride-service'
    metrics_path: '/actuator/prometheus'
    static_configs:
      - targets: ['ride-service:8083']
        labels:
          service: 'ride-service'

  - job_name: 'payment-service'
    metrics_path: '/actuator/prometheus'
    static_configs:
      - targets: ['payment-service:8084']
        labels:
          service: 'payment-service'

  - job_name: 'notification-service'
    metrics_path: '/actuator/prometheus'
    static_configs:
      - targets: ['notification-service:8085']
        labels:
          service: 'notification-service'
```

---

## Production Deployment Options

### Option 1: Amazon ECS (Elastic Container Service) - **RECOMMENDED**

**Pros:**
- Fully managed container orchestration
- No Kubernetes complexity
- Integrates well with AWS services
- Auto-scaling support
- Cost-effective for small to medium workloads

**Cons:**
- AWS vendor lock-in
- Less flexible than Kubernetes

#### ECS Deployment Steps

1. **Push Docker Images to Amazon ECR**

```bash
# Authenticate to ECR
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin \
  <account-id>.dkr.ecr.us-east-1.amazonaws.com

# Create ECR repositories
aws ecr create-repository --repository-name uber/user-service
aws ecr create-repository --repository-name uber/driver-service
aws ecr create-repository --repository-name uber/ride-service
aws ecr create-repository --repository-name uber/payment-service
aws ecr create-repository --repository-name uber/notification-service

# Build and push images
docker build -t uber/user-service -f uber-user-service/Dockerfile .
docker tag uber/user-service:latest \
  <account-id>.dkr.ecr.us-east-1.amazonaws.com/uber/user-service:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/uber/user-service:latest
```

2. **Create ECS Task Definitions**

Example `user-service-task-definition.json`:

```json
{
  "family": "uber-user-service",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "executionRoleArn": "arn:aws:iam::<account-id>:role/ecsTaskExecutionRole",
  "containerDefinitions": [
    {
      "name": "user-service",
      "image": "<account-id>.dkr.ecr.us-east-1.amazonaws.com/uber/user-service:latest",
      "portMappings": [
        {
          "containerPort": 8081,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "SPRING_PROFILES_ACTIVE",
          "value": "production"
        },
        {
          "name": "SPRING_DATASOURCE_URL",
          "value": "jdbc:postgresql://uber-db.xxxxx.us-east-1.rds.amazonaws.com:5432/uber_db"
        }
      ],
      "secrets": [
        {
          "name": "SPRING_DATASOURCE_PASSWORD",
          "valueFrom": "arn:aws:secretsmanager:us-east-1:<account-id>:secret:uber/db-password"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/uber-user-service",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      },
      "healthCheck": {
        "command": ["CMD-SHELL", "wget --no-verbose --tries=1 --spider http://localhost:8081/actuator/health || exit 1"],
        "interval": 30,
        "timeout": 5,
        "retries": 3,
        "startPeriod": 60
      }
    }
  ]
}
```

3. **Create ECS Cluster**

```bash
aws ecs create-cluster --cluster-name uber-cluster
```

4. **Create ECS Services**

```bash
aws ecs create-service \
  --cluster uber-cluster \
  --service-name user-service \
  --task-definition uber-user-service \
  --desired-count 2 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx,subnet-yyy],securityGroups=[sg-xxx],assignPublicIp=ENABLED}" \
  --load-balancers "targetGroupArn=arn:aws:elasticloadbalancing:...,containerName=user-service,containerPort=8081"
```

5. **Set Up Application Load Balancer**

```bash
# Create ALB
aws elbv2 create-load-balancer \
  --name uber-alb \
  --subnets subnet-xxx subnet-yyy \
  --security-groups sg-xxx

# Create target groups for each service
aws elbv2 create-target-group \
  --name user-service-tg \
  --protocol HTTP \
  --port 8081 \
  --vpc-id vpc-xxx \
  --target-type ip \
  --health-check-path /actuator/health
```

---

### Option 2: Amazon EKS (Elastic Kubernetes Service)

**Pros:**
- Industry-standard Kubernetes
- Maximum flexibility and portability
- Rich ecosystem of tools
- Multi-cloud capability

**Cons:**
- More complex to set up and manage
- Higher operational overhead
- More expensive

#### EKS Deployment (Brief Overview)

```bash
# Create EKS cluster
eksctl create cluster \
  --name uber-cluster \
  --region us-east-1 \
  --nodegroup-name standard-workers \
  --node-type t3.medium \
  --nodes 3 \
  --nodes-min 1 \
  --nodes-max 4

# Deploy services using Kubernetes manifests
kubectl apply -f k8s/user-service-deployment.yaml
kubectl apply -f k8s/user-service-service.yaml
```

---

### Option 3: Amazon EC2 with Docker Swarm

**Pros:**
- Full control over infrastructure
- Simple orchestration with Docker Swarm
- Cost-effective for predictable workloads

**Cons:**
- Manual server management
- Need to handle scaling manually
- More operational burden

---

### Option 4: AWS Lightsail (Budget Option)

**Pros:**
- Very cost-effective ($10-40/month)
- Simple to set up
- Includes load balancer and database

**Cons:**
- Limited scalability
- Not suitable for high traffic
- Fewer features

---

## Database & Cache Deployment

### Amazon RDS (PostgreSQL)

```bash
# Create RDS instance
aws rds create-db-instance \
  --db-instance-identifier uber-postgres \
  --db-instance-class db.t3.micro \
  --engine postgres \
  --engine-version 16.1 \
  --master-username uber_admin \
  --master-user-password <secure-password> \
  --allocated-storage 20 \
  --storage-type gp3 \
  --vpc-security-group-ids sg-xxx \
  --db-subnet-group-name uber-db-subnet \
  --backup-retention-period 7 \
  --multi-az \
  --publicly-accessible false
```

### Amazon ElastiCache (Redis)

```bash
# Create ElastiCache cluster
aws elasticache create-cache-cluster \
  --cache-cluster-id uber-redis \
  --cache-node-type cache.t3.micro \
  --engine redis \
  --engine-version 7.0 \
  --num-cache-nodes 1 \
  --cache-subnet-group-name uber-cache-subnet \
  --security-group-ids sg-xxx
```

---

## Cost Estimation (AWS)

### Monthly Cost Breakdown

| Service | Configuration | Estimated Cost |
|---------|--------------|----------------|
| **S3 (Frontend)** | 5 GB storage, 50 GB transfer | $1-3 |
| **CloudFront (Optional)** | 50 GB transfer | $4-6 |
| **ECS Fargate** | 5 services × 2 tasks × 0.5 vCPU × 1 GB | $70-90 |
| **Application Load Balancer** | 1 ALB | $16-20 |
| **RDS PostgreSQL** | db.t3.micro, 20 GB | $15-20 |
| **ElastiCache Redis** | cache.t3.micro | $12-15 |
| **ECR** | 10 GB storage | $1 |
| **CloudWatch Logs** | 10 GB logs | $5-7 |
| **Data Transfer** | 100 GB outbound | $9-12 |
| **TOTAL** | | **$133-174/month** |

### Cost Optimization Tips

1. **Use Reserved Instances** for predictable workloads (save 30-50%)
2. **Enable Auto-scaling** to scale down during low traffic
3. **Use Spot Instances** for non-critical services (save 70-90%)
4. **Implement caching** to reduce database queries
5. **Compress assets** to reduce bandwidth costs
6. **Use S3 Intelligent-Tiering** for storage optimization

---

## CI/CD Pipeline for Backend

Create `.github/workflows/deploy-backend.yml`:

```yaml
name: Deploy Backend to ECS

on:
  push:
    branches: [main]
    paths:
      - 'uber-backend/**'

env:
  AWS_REGION: us-east-1
  ECR_REGISTRY: <account-id>.dkr.ecr.us-east-1.amazonaws.com

jobs:
  build-and-deploy:
    runs-on: ubuntu-latest
    
    strategy:
      matrix:
        service: [user-service, driver-service, ride-service, payment-service, notification-service]
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up JDK 21
        uses: actions/setup-java@v3
        with:
          java-version: '21'
          distribution: 'temurin'
          
      - name: Build with Maven
        working-directory: ./uber-backend
        run: mvn clean package -pl uber-${{ matrix.service }} -am -DskipTests
        
      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v2
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: ${{ env.AWS_REGION }}
          
      - name: Login to Amazon ECR
        id: login-ecr
        uses: aws-actions/amazon-ecr-login@v1
        
      - name: Build and push Docker image
        working-directory: ./uber-backend
        run: |
          docker build -t uber/${{ matrix.service }} -f uber-${{ matrix.service }}/Dockerfile .
          docker tag uber/${{ matrix.service }}:latest \
            ${{ env.ECR_REGISTRY }}/uber/${{ matrix.service }}:latest
          docker push ${{ env.ECR_REGISTRY }}/uber/${{ matrix.service }}:latest
          
      - name: Update ECS service
        run: |
          aws ecs update-service \
            --cluster uber-cluster \
            --service ${{ matrix.service }} \
            --force-new-deployment
```

---

## Monitoring & Observability

### Prometheus + Grafana Setup

Already included in `docker-compose.yml`. Access:
- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3000 (admin/admin)

### Pre-configured Grafana Dashboards

Create `monitoring/grafana/dashboards/spring-boot-dashboard.json`:

```json
{
  "dashboard": {
    "title": "Uber Services Monitoring",
    "panels": [
      {
        "title": "Request Rate",
        "targets": [
          {
            "expr": "rate(http_server_requests_seconds_count[5m])"
          }
        ]
      },
      {
        "title": "Response Time (p95)",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, rate(http_server_requests_seconds_bucket[5m]))"
          }
        ]
      },
      {
        "title": "Error Rate",
        "targets": [
          {
            "expr": "rate(http_server_requests_seconds_count{status=~\"5..\"}[5m])"
          }
        ]
      },
      {
        "title": "JVM Memory Usage",
        "targets": [
          {
            "expr": "jvm_memory_used_bytes"
          }
        ]
      }
    ]
  }
}
```

---

## Security Best Practices

### 1. Secrets Management

Use AWS Secrets Manager:

```bash
# Store database password
aws secretsmanager create-secret \
  --name uber/db-password \
  --secret-string "your-secure-password"

# Store JWT secret
aws secretsmanager create-secret \
  --name uber/jwt-secret \
  --secret-string "your-jwt-secret-key"
```

### 2. Network Security

- Use VPC with private subnets for services
- Only expose ALB to the internet
- Use Security Groups to restrict traffic
- Enable VPC Flow Logs

### 3. Container Security

- Use non-root users in containers
- Scan images for vulnerabilities
- Keep base images updated
- Use minimal base images (Alpine)

---

## Deployment Checklist

### Pre-Deployment

- [ ] All tests passing (unit, integration, E2E)
- [ ] Code reviewed and approved
- [ ] Security scan completed
- [ ] Performance testing done
- [ ] Database migrations prepared
- [ ] Environment variables configured
- [ ] Secrets stored in AWS Secrets Manager
- [ ] Monitoring dashboards created

### Deployment

- [ ] Build Docker images
- [ ] Push images to ECR
- [ ] Update task definitions
- [ ] Deploy to staging first
- [ ] Run smoke tests
- [ ] Deploy to production
- [ ] Monitor metrics and logs
- [ ] Verify all services healthy

### Post-Deployment

- [ ] Monitor error rates
- [ ] Check response times
- [ ] Verify database connections
- [ ] Test critical user flows
- [ ] Update documentation
- [ ] Notify team of deployment

---

## Rollback Strategy

### Quick Rollback

```bash
# Rollback to previous task definition
aws ecs update-service \
  --cluster uber-cluster \
  --service user-service \
  --task-definition uber-user-service:previous-revision
```

### Database Rollback

- Keep database migrations backward-compatible
- Use feature flags for new features
- Always test rollback procedures

---

## Scaling Strategy

### Horizontal Scaling (ECS)

```bash
# Update desired count
aws ecs update-service \
  --cluster uber-cluster \
  --service user-service \
  --desired-count 5
```

### Auto-Scaling Configuration

```bash
# Register scalable target
aws application-autoscaling register-scalable-target \
  --service-namespace ecs \
  --scalable-dimension ecs:service:DesiredCount \
  --resource-id service/uber-cluster/user-service \
  --min-capacity 2 \
  --max-capacity 10

# Create scaling policy
aws application-autoscaling put-scaling-policy \
  --service-namespace ecs \
  --scalable-dimension ecs:service:DesiredCount \
  --resource-id service/uber-cluster/user-service \
  --policy-name cpu-scaling \
  --policy-type TargetTrackingScaling \
  --target-tracking-scaling-policy-configuration \
    '{"TargetValue": 70.0, "PredefinedMetricSpecification": {"PredefinedMetricType": "ECSServiceAverageCPUUtilization"}}'
```

---

## Disaster Recovery

### Backup Strategy

1. **Database**: Automated daily backups (7-day retention)
2. **Redis**: Daily snapshots
3. **Application**: Docker images in ECR (immutable)
4. **Configuration**: Version controlled in Git

### Recovery Procedures

1. **Database Recovery**: Restore from RDS snapshot
2. **Service Recovery**: Redeploy from ECR images
3. **Configuration Recovery**: Restore from Git

---

## Next Steps

1. **Set up AWS account** and configure IAM roles
2. **Create VPC and subnets** for network isolation
3. **Set up RDS and ElastiCache** instances
4. **Build and test Docker images** locally
5. **Deploy to staging environment** first
6. **Set up monitoring and alerts**
7. **Deploy to production** with gradual rollout

---

**Note**: This deployment strategy is production-ready and follows AWS best practices. Start with ECS Fargate for simplicity, and migrate to EKS only if you need advanced Kubernetes features.
