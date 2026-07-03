# ADR-001: Microservices Deployment Strategy

## Status
**Proposed** | Date: 2026-03-03

## Context

VeloCity is a ride-hailing application built with a microservices architecture consisting of:

| Service | Port | Purpose |
|---------|------|---------|
| User Service | 8081 | Authentication, user management |
| Driver Service | 8082 | Driver profiles, location tracking |
| Ride Service | 8083 | Ride booking, matching, status |
| Payment Service | 8084 | Wallet, transactions |
| Notification Service | 8085 | Email, push notifications |
| API Gateway | 5000 | Single entry point, routing |

**Supporting Infrastructure:**
- PostgreSQL 15 (database)
- Redis 7 (caching, geospatial queries)

**Current State:**
- Frontend deployed on GitHub Pages (static hosting)
- Backend runs only on localhost
- Frontend cannot reach localhost from the internet (CORS/connectivity issue)

**Problem:**
We need to deploy backend microservices to a publicly accessible server so the GitHub Pages frontend can communicate with them.

## Decision Drivers

1. **Cost** - Minimize hosting costs (ideally free tier for MVP)
2. **Simplicity** - Easy to deploy and maintain
3. **Scalability** - Ability to scale individual services
4. **Reliability** - Health checks, auto-restart on failure
5. **Security** - HTTPS, environment variable secrets
6. **CI/CD** - Automated deployments on code push

## Options Considered

### Option A: Single VPS with Docker Compose
Deploy all services to one Virtual Private Server using Docker Compose.

```
┌─────────────────────────────────────────┐
│            VPS (e.g., DigitalOcean)     │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐   │
│  │ User    │ │ Driver  │ │ Ride    │   │
│  │ Service │ │ Service │ │ Service │   │
│  └────┬────┘ └────┬────┘ └────┬────┘   │
│       └──────────┬┴───────────┘        │
│           ┌──────┴──────┐              │
│           │ API Gateway │ :5000        │
│           └──────┬──────┘              │
│    ┌─────────┐   │   ┌─────────┐       │
│    │PostgreSQL│   │   │  Redis  │       │
│    └─────────┘   │   └─────────┘       │
└──────────────────┼─────────────────────┘
                   │ HTTPS (Nginx/Caddy)
                   ▼
            api.velocity.com
```

**Pros:**
- Simple setup with single docker-compose.yml
- Low cost (~$5-12/month for basic VPS)
- Full control over infrastructure
- All services on same network (fast inter-service communication)

**Cons:**
- Single point of failure
- Manual scaling (need bigger VPS)
- Must manage SSL certificates
- Must manage server updates/security

### Option B: Container Platform (Railway/Render/Fly.io)
Deploy each service as a separate container on a managed platform.

```
┌─────────────────────────────────────────────────────┐
│              Railway / Render / Fly.io              │
│  ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐  │
│  │ User    │ │ Driver  │ │ Ride    │ │ Payment │  │
│  │ Service │ │ Service │ │ Service │ │ Service │  │
│  │ (free)  │ │ (free)  │ │ (free)  │ │ (free)  │  │
│  └────┬────┘ └────┬────┘ └────┬────┘ └────┬────┘  │
│       │           │           │           │        │
│  ┌────┴───────────┴───────────┴───────────┴────┐  │
│  │              Managed PostgreSQL              │  │
│  │              Managed Redis                   │  │
│  └──────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────┘
         │
         ▼ Each service gets unique URL
   user-service-xyz.railway.app
   driver-service-xyz.railway.app
   ...
```

**Pros:**
- Free tier available (500 hours/month on Railway)
- Auto-scaling built-in
- Managed SSL certificates
- GitHub integration (auto-deploy on push)
- No server management

**Cons:**
- Services on different URLs (no API Gateway pattern easily)
- Inter-service calls go over internet (slower)
- Free tier limits (may need to pay for production)
- Less control over infrastructure

### Option C: Kubernetes (AWS EKS / GCP GKE / DigitalOcean K8s)
Full container orchestration with Kubernetes.

```
┌─────────────────────────────────────────────────────┐
│                  Kubernetes Cluster                  │
│  ┌──────────────────────────────────────────────┐   │
│  │                  Namespace: velocity          │   │
│  │  ┌─────────┐ ┌─────────┐ ┌─────────┐        │   │
│  │  │ User    │ │ Driver  │ │ Ride    │  ...   │   │
│  │  │ Pod x2  │ │ Pod x2  │ │ Pod x3  │        │   │
│  │  └────┬────┘ └────┬────┘ └────┬────┘        │   │
│  │       └──────────┬┴───────────┘             │   │
│  │           ┌──────┴──────┐                   │   │
│  │           │   Ingress   │                   │   │
│  │           └─────────────┘                   │   │
│  └──────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────┘
```

**Pros:**
- Production-grade orchestration
- Auto-scaling, self-healing
- Rolling deployments
- Service mesh capabilities

**Cons:**
- Complex setup and learning curve
- Expensive ($70+/month minimum)
- Overkill for MVP/small team

## Decision

**We choose Option A: Single VPS with Docker Compose** for the following reasons:

1. **Cost-effective** - $5-12/month vs $70+ for Kubernetes
2. **Simple** - One docker-compose command to deploy everything
3. **Appropriate scale** - Suitable for MVP with expected load
4. **Full control** - Can customize everything as needed
5. **Learning** - Good experience before moving to Kubernetes

### Deployment Flow

```
Developer pushes code
        │
        ▼
GitHub Actions triggered
        │
        ├──► Build Docker images
        │
        ├──► Push to GitHub Container Registry (ghcr.io)
        │
        ▼
SSH to VPS → docker-compose pull → docker-compose up -d
        │
        ▼
Services running at api.velocity.com
```

### VPS Provider Recommendation

| Provider | Cost | Specs | Notes |
|----------|------|-------|-------|
| **DigitalOcean** | $6/month | 1GB RAM, 1 vCPU | Good for start |
| **Hetzner** | €4.5/month | 2GB RAM, 2 vCPU | Best value |
| **Linode** | $5/month | 1GB RAM, 1 vCPU | Simple |
| **Vultr** | $5/month | 1GB RAM, 1 vCPU | Global locations |

**Recommended starting specs:** 2GB RAM, 2 vCPU (~$12/month)

## Consequences

### Positive
- Quick time to production
- Low operational cost
- Simple debugging (all logs on one machine)
- Easy to upgrade VPS if needed

### Negative
- No auto-scaling (must manually resize VPS)
- Single point of failure (mitigated by health checks + auto-restart)
- Must manage server security updates

### Mitigations
- Use Docker health checks for auto-restart
- Set up monitoring with Prometheus/Grafana (already in docker-compose)
- Regular backups of PostgreSQL data
- Use Cloudflare for DDoS protection (free tier)

## Implementation Plan

1. **Create Dockerfiles** for each microservice
2. **Update docker-compose.yml** to include all services
3. **Create docker-compose.prod.yml** for production overrides
4. **Set up GitHub Actions** for CI/CD pipeline
5. **Provision VPS** and install Docker
6. **Configure domain** and SSL (Caddy or Nginx)
7. **Deploy** and verify
8. **Update frontend** environment variables

## Future Considerations

When to migrate to Kubernetes:
- Traffic exceeds single VPS capacity
- Need for zero-downtime deployments
- Multiple environments (staging, production)
- Team grows beyond 5 engineers

## References

- [12 Factor App](https://12factor.net/)
- [Docker Compose Production](https://docs.docker.com/compose/production/)
- [DigitalOcean Docker Tutorial](https://www.digitalocean.com/community/tutorials/how-to-install-and-use-docker-on-ubuntu-22-04)
