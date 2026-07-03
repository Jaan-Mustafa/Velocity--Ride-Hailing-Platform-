# VeloCity Troubleshooting Guide

## Common Issues and Solutions

### 1. Error: "Connection to localhost:5432 refused" (PostgreSQL)

**Problem:** The ride service (or any service) cannot connect to PostgreSQL database.

**Error Message:**
```
org.postgresql.util.PSQLException: Connection to localhost:5432 refused. 
Check that the hostname and port are correct and that the postmaster is accepting TCP/IP connections.
```

**Root Cause:** Docker infrastructure services (PostgreSQL, Redis) are not running.

**Solution:**

#### Step 1: Start Docker Desktop
- Open **Docker Desktop** application on your Mac
- Wait for Docker to fully start (Docker icon in menu bar should be solid, not animated)
- Verify Docker is running: `docker ps` should work without errors

#### Step 2: Start Infrastructure Services

**Option A: Using the startup script (Recommended)**
```bash
cd backend
./extra/start-services.sh docker
```

**Option B: Using docker-compose directly**
```bash
cd backend
docker-compose up -d postgres redis
```

**Option C: Start all infrastructure**
```bash
cd backend
docker-compose up -d
```

#### Step 3: Verify Services are Running
```bash
cd backend
docker-compose ps
```

You should see services with status "Up" and "healthy":
```
NAME                    STATUS
velocity-postgres       Up (healthy)
velocity-redis          Up (healthy)
```

#### Step 4: Wait for Health Checks
Wait 10-15 seconds for PostgreSQL to be fully ready. You can check logs:
```bash
docker-compose logs postgres
```

Look for: `database system is ready to accept connections`

#### Step 5: Run Your Service
```bash
# From the backend directory
mvn spring-boot:run -pl velocity-ride-service

# Or use the startup script
./extra/start-services.sh ride
```

---

### 2. Error: "Cannot connect to the Docker daemon"

**Problem:** Docker Desktop is not running.

**Error Message:**
```
Cannot connect to the Docker daemon at unix:///Users/md.rizabul/.docker/run/docker.sock. 
Is the docker daemon running?
```

**Solution:**
1. Open **Docker Desktop** application
2. Wait for it to fully start
3. Verify: `docker ps` should work
4. Retry your command

---

### 3. Port Already in Use

**Problem:** The port your service needs is already occupied.

**Error Message:**
```
Port 8083 is already in use
```

**Solution:**

#### Find what's using the port:
```bash
lsof -i :8083
```

#### Kill the process:
```bash
kill -9 <PID>
```

#### Or use a different port:
```bash
SERVER_PORT=8093 mvn spring-boot:run -pl velocity-ride-service
```

---

### 4. Redis Connection Refused

**Problem:** Service cannot connect to Redis.

**Solution:**
Same as PostgreSQL issue - ensure Docker services are running:
```bash
cd backend
docker-compose up -d redis
docker-compose logs redis
```

---

### 5. Flyway Migration Errors

**Problem:** Database migration fails.

**Common Causes:**
- Database not ready yet
- Previous failed migration
- Schema conflicts

**Solution:**

#### Check database is accessible:
```bash
docker exec -it velocity-postgres psql -U velocity_user -d velocity_db
```

#### Reset database (CAUTION: Deletes all data):
```bash
cd backend
docker-compose down -v
docker-compose up -d postgres redis
# Wait 15 seconds
mvn spring-boot:run -pl velocity-ride-service
```

---

### 6. Maven Build Errors

**Problem:** Maven cannot compile or build the project.

**Solution:**

#### Clean and rebuild:
```bash
cd backend
mvn clean install -DskipTests
```

#### If parent POM issues:
```bash
cd backend
mvn clean install -pl velocity-core
mvn clean install -pl velocity-ride-service
```

---

## Quick Start Checklist

Before running any service, ensure:

- [ ] Docker Desktop is running
- [ ] Infrastructure services are up: `cd backend && docker-compose up -d`
- [ ] Services are healthy: `docker-compose ps`
- [ ] Ports are available: `lsof -i :8083` (should return nothing)
- [ ] Project is built: `mvn clean install -DskipTests` (if first time)

---

## Recommended Startup Sequence

### First Time Setup:
```bash
# 1. Start Docker Desktop (GUI)

# 2. Navigate to backend
cd backend

# 3. Start infrastructure
./extra/start-services.sh docker

# 4. Wait 15 seconds for health checks

# 5. Build project (first time only)
mvn clean install -DskipTests

# 6. Start services in separate terminals
# Terminal 1:
./extra/start-services.sh user

# Terminal 2:
./extra/start-services.sh driver

# Terminal 3:
./extra/start-services.sh ride
```

### Subsequent Runs:
```bash
# 1. Ensure Docker Desktop is running

# 2. Check infrastructure
cd backend
docker-compose ps

# 3. If not running:
docker-compose up -d

# 4. Start your service
./extra/start-services.sh ride
```

---

## Useful Commands

### Docker Management
```bash
# View running containers
docker-compose ps

# View logs
docker-compose logs -f postgres
docker-compose logs -f redis

# Restart a service
docker-compose restart postgres

# Stop all services
docker-compose down

# Stop and remove volumes (DELETES DATA)
docker-compose down -v

# Start specific services
docker-compose up -d postgres redis
```

### Port Checking
```bash
# Check if port is in use
lsof -i :8083

# Check all VeloCity ports
lsof -i :8081 -i :8082 -i :8083 -i :8084 -i :8085

# View port allocation
cd backend
./extra/start-services.sh ports
```

### Database Access
```bash
# Connect to PostgreSQL
docker exec -it velocity-postgres psql -U velocity_user -d velocity_db

# List databases
\l

# List tables
\dt

# Exit
\q
```

### Redis Access
```bash
# Connect to Redis
docker exec -it velocity-redis redis-cli

# Test connection
PING

# View all keys
KEYS *

# Exit
exit
```

---

## Service URLs

After successful startup:

### Application Services
- User Service: http://localhost:8081
- Driver Service: http://localhost:8082
- Ride Service: http://localhost:8083
- Payment Service: http://localhost:8084
- Notification Service: http://localhost:8085
- API Gateway: http://localhost:5000

### Infrastructure
- PostgreSQL: localhost:5432
- Redis: localhost:6379

### Monitoring & Tools
- Prometheus: http://localhost:9090
- Grafana: http://localhost:3001 (admin/admin)
- pgAdmin: http://localhost:5050 (admin@velocity.com/admin)
- Redis Commander: http://localhost:8086
- MailHog: http://localhost:8025

---

## Getting Help

1. Check service logs: `docker-compose logs <service-name>`
2. Check application logs: Look in `backend/velocity-<service>/logs/`
3. Verify configuration: Check `backend/velocity-<service>/src/main/resources/application.yml`
4. Review documentation: See `docs/` directory

---

## Common Error Patterns

| Error Pattern | Likely Cause | Quick Fix |
|--------------|--------------|-----------|
| Connection refused | Service not running | Start Docker services |
| Port already in use | Duplicate process | Kill process or use different port |
| ClassNotFoundException | Build issue | `mvn clean install` |
| 401 Unauthorized | Missing/invalid token | Check authentication |
| 404 Not Found | Wrong URL/endpoint | Verify service is running |
| 500 Internal Server Error | Check service logs | `docker-compose logs` |

---

## Still Having Issues?

1. **Check Docker Desktop is running** - This is the #1 cause of issues
2. **Restart everything:**
   ```bash
   cd backend
   docker-compose down
   docker-compose up -d
   # Wait 15 seconds
   mvn spring-boot:run -pl velocity-ride-service
   ```
3. **Check the logs** for specific error messages
4. **Verify your Java version:** `java -version` (should be 17 or higher)
5. **Verify Maven:** `mvn -version`

---

*Last Updated: 2026-02-02*
