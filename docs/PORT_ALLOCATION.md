# VeloCity Port Allocation Guide

This document defines all port allocations for the VeloCity project to prevent conflicts and ensure consistent configuration across all services.

## Port Allocation Table

| Port | Service | Type | Description | Access URL |
|------|---------|------|-------------|------------|
| **3000** | Frontend | Application | React/Vite Development Server | http://localhost:3000 |
| **3001** | Grafana | Monitoring | Metrics Visualization Dashboard | http://localhost:3001 |
| **5000** | API Gateway | Application | Spring Cloud Gateway (Production) | http://localhost:5000 |
| **5050** | pgAdmin | Database Tool | PostgreSQL Admin Interface | http://localhost:5050 |
| **5432** | PostgreSQL | Database | Main Database Server | jdbc:postgresql://localhost:5432 |
| **6379** | Redis | Cache/Queue | Redis Server | redis://localhost:6379 |
| **8025** | MailHog UI | Email Tool | Email Testing Web Interface | http://localhost:8025 |
| **8081** | User Service | Application | Authentication & User Management | http://localhost:8081 |
| **8082** | Driver Service | Application | Driver Management & Location | http://localhost:8082 |
| **8083** | Ride Service | Application | Ride Booking & Management | http://localhost:8083 |
| **8084** | Payment Service | Application | Wallet & Payment Processing | http://localhost:8084 |
| **8085** | Notification Service | Application | Push & Email Notifications | http://localhost:8085 |
| **8086** | Redis Commander | Database Tool | Redis Web UI | http://localhost:8086 |
| **9090** | Prometheus | Monitoring | Metrics Collection Server | http://localhost:9090 |
| **1025** | MailHog SMTP | Email Tool | SMTP Server for Testing | smtp://localhost:1025 |

## Port Ranges by Category

### Application Services (8081-8089)
- **8081**: User Service
- **8082**: Driver Service
- **8083**: Ride Service
- **8084**: Payment Service
- **8085**: Notification Service
- **8086**: Redis Commander (Tool)
- **8087-8089**: Reserved for future services

### Infrastructure (5000-6999)
- **5000**: API Gateway
- **5050**: pgAdmin
- **5432**: PostgreSQL
- **6379**: Redis

### Frontend & Monitoring (3000-3999)
- **3000**: Frontend Development Server
- **3001**: Grafana

### Monitoring & Tools (9000-9999)
- **9090**: Prometheus

### Email Testing (1025, 8025)
- **1025**: MailHog SMTP
- **8025**: MailHog Web UI

## Environment Variables

Each service uses environment variables for port configuration:

```bash
# Application Services
USER_SERVICE_PORT=8081
DRIVER_SERVICE_PORT=8082
RIDE_SERVICE_PORT=8083
PAYMENT_SERVICE_PORT=8084
NOTIFICATION_SERVICE_PORT=8085
GATEWAY_PORT=5000

# Infrastructure
DB_PORT=5432
REDIS_PORT=6379

# Frontend
VITE_PORT=3000

# Monitoring
PROMETHEUS_PORT=9090
GRAFANA_PORT=3001
```

## Docker Compose Port Mappings

All Docker services follow the pattern: `HOST_PORT:CONTAINER_PORT`

```yaml
# Infrastructure
postgres: 5432:5432
redis: 6379:6379
pgadmin: 5050:80

# Monitoring
prometheus: 9090:9090
grafana: 3001:3000

# Tools
redis-commander: 8086:8081
mailhog: 1025:1025, 8025:8025
```

## Service Discovery

When services communicate with each other:

### Development (Local)
- Services use `localhost` with their assigned ports
- Example: User Service → Redis: `localhost:6379`

### Docker Network
- Services use service names as hostnames
- Example: User Service → Redis: `redis:6379`

### Production (Kubernetes/Cloud)
- Services use internal DNS or service mesh
- API Gateway handles external routing

## Quick Reference Commands

### Check if a port is in use
```bash
# macOS/Linux
lsof -i :PORT_NUMBER

# Windows
netstat -ano | findstr :PORT_NUMBER
```

### Kill process using a port
```bash
# macOS/Linux
kill -9 $(lsof -t -i:PORT_NUMBER)

# Windows
taskkill /PID <PID> /F
```

### Start services with custom ports
```bash
# User Service
USER_SERVICE_PORT=8081 mvn spring-boot:run -pl velocity-user-service

# Driver Service
DRIVER_SERVICE_PORT=8082 mvn spring-boot:run -pl velocity-driver-service

# Ride Service
RIDE_SERVICE_PORT=8083 mvn spring-boot:run -pl velocity-ride-service

# Payment Service
PAYMENT_SERVICE_PORT=8084 mvn spring-boot:run -pl velocity-payment-service

# Notification Service
NOTIFICATION_SERVICE_PORT=8085 mvn spring-boot:run -pl velocity-notification-service
```

## Troubleshooting

### Port Conflict Resolution

1. **Check running services**: `docker-compose ps` or `lsof -i :PORT`
2. **Stop conflicting service**: `docker stop CONTAINER_NAME`
3. **Use alternative port**: Set environment variable before starting
4. **Update configuration**: Modify `application.yml` or `docker-compose.yml`

### Common Conflicts

| Conflict | Cause | Solution |
|----------|-------|----------|
| Port 8081 in use | Redis Commander vs User Service | Changed Redis Commander to 8086 |
| Port 3000 in use | Multiple React apps | Use VITE_PORT=3001 for second app |
| Port 5432 in use | Multiple PostgreSQL instances | Stop other instance or use 5433 |

## Best Practices

1. **Always check this document** before assigning new ports
2. **Use environment variables** for port configuration
3. **Document any changes** to port allocations
4. **Reserve port ranges** for future expansion
5. **Avoid common ports** (80, 443, 3000, 8080) when possible
6. **Test port availability** before starting services

## Future Service Ports (Reserved)

- **8087**: Analytics Service (planned)
- **8088**: Admin Service (planned)
- **8089**: Reporting Service (planned)

---

**Last Updated**: 2026-02-02  
**Maintained By**: VeloCity Development Team
