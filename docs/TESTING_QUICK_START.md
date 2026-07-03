# 🚀 VeloCity Testing Quick Start Guide

Get started testing VeloCity services in under 5 minutes!

## ⚡ Super Quick Start (3 Steps)

```bash
# 1. Start infrastructure
cd backend && ./start-services.sh docker

# 2. Start user service
./start-services.sh user

# 3. Import Postman collection and test!
# File: docs/postman/VeloCity-User-Service.postman_collection.json
```

## 📋 Prerequisites Checklist

- [ ] Java 17+ installed (`java -version`)
- [ ] Maven 3.8+ installed (`mvn -version`)
- [ ] Docker Desktop running (`docker ps`)
- [ ] Postman installed

## 🎯 Step-by-Step Guide

### Step 1: Start Infrastructure (30 seconds)

```bash
cd /Users/md.rizabul/Desktop/VeloCity/backend
./start-services.sh docker
```

**What this does:**
- Starts PostgreSQL on port 5432
- Starts Redis on port 6379
- Starts monitoring tools (Grafana, Prometheus)
- Starts development tools (pgAdmin, Redis Commander, MailHog)

**Verify it worked:**
```bash
docker-compose ps
```
All services should show "Up" status.

### Step 2: Start User Service (10 seconds)

```bash
./start-services.sh user
```

**Alternative (if port 8081 is busy):**
```bash
USER_SERVICE_PORT=8082 mvn spring-boot:run -pl velocity-user-service
```

**Verify it worked:**
```bash
curl http://localhost:8081/actuator/health
```
Should return: `{"status":"UP"}`

### Step 3: Import Postman Collection (20 seconds)

1. Open Postman
2. Click **"Import"** (top left)
3. Click **"Upload Files"**
4. Select: `docs/postman/VeloCity-User-Service.postman_collection.json`
5. Click **"Import"**

### Step 4: Run Your First Test (10 seconds)

1. In Postman, expand the collection
2. Click on **"Health Check"** request
3. Click **"Send"**
4. You should see: `{"status":"UP"}`

### Step 5: Test Complete Flow (2 minutes)

Run these requests in order:

1. **Register Rider** - Creates a new user
2. **Login with Email** - Gets authentication tokens (auto-saved!)
3. **Get Profile** - Uses the token to fetch user data
4. **Update Profile** - Modifies user information
5. **Logout** - Ends the session

## 🎨 Visual Guide

```
┌─────────────────────────────────────────────────────────────┐
│  1. Start Docker          2. Start Service    3. Test API   │
│  ┌──────────────┐        ┌──────────────┐   ┌────────────┐ │
│  │ PostgreSQL   │        │ User Service │   │  Postman   │ │
│  │ Redis        │───────▶│   Port 8081  │◀──│  Testing   │ │
│  │ Monitoring   │        │              │   │            │ │
│  └──────────────┘        └──────────────┘   └────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

## 🔍 Port Reference

| Service | Port | URL |
|---------|------|-----|
| User Service | 8081 | http://localhost:8081 |
| PostgreSQL | 5432 | localhost:5432 |
| Redis | 6379 | localhost:6379 |
| pgAdmin | 5050 | http://localhost:5050 |
| Redis Commander | 8086 | http://localhost:8086 |
| Grafana | 3001 | http://localhost:3001 |
| MailHog | 8025 | http://localhost:8025 |

**📖 Full port documentation:** [`PORT_ALLOCATION.md`](PORT_ALLOCATION.md)

## 🧪 Sample API Requests

### Register a User
```bash
curl -X POST http://localhost:8081/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Alice Rider",
    "email": "alice@example.com",
    "phone": "9876543210",
    "password": "Rider@123",
    "role": "RIDER"
  }'
```

### Login
```bash
curl -X POST http://localhost:8081/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "emailOrPhone": "alice@example.com",
    "password": "Rider@123"
  }'
```

### Get Profile (with token)
```bash
curl -X GET http://localhost:8081/api/users/profile \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

## 🛠️ Troubleshooting

### Problem: Port 8081 already in use

**Quick Fix:**
```bash
# Option 1: Use different port
USER_SERVICE_PORT=8082 mvn spring-boot:run -pl velocity-user-service

# Option 2: Check what's using the port
lsof -i :8081

# Option 3: Use the startup script (auto-detects conflicts)
./start-services.sh user
```

### Problem: Docker services not starting

**Quick Fix:**
```bash
# Restart Docker Desktop, then:
cd backend
docker-compose down
docker-compose up -d
```

### Problem: Database connection error

**Quick Fix:**
```bash
# Check if PostgreSQL is running
docker exec -it velocity-postgres pg_isready -U velocity_user

# If not, restart it
docker-compose restart postgres
```

### Problem: 401 Unauthorized in Postman

**Quick Fix:**
1. Run the **"Login with Email"** request first
2. The collection will automatically save the token
3. Try the protected endpoint again

## 📚 Detailed Documentation

- **Complete Testing Guide:** [`HOW_TO_TEST_PHASE3.md`](HOW_TO_TEST_PHASE3.md)
- **Postman Collections:** [`postman/README.md`](postman/README.md)
- **Backend Setup:** [`../backend/readme.MD`](../backend/readme.MD)
- **Port Management:** [`../backend/PORTS_AND_SERVICES.md`](../backend/PORTS_AND_SERVICES.md)

## ✅ Success Checklist

After following this guide, you should be able to:

- [ ] Start all infrastructure services with one command
- [ ] Start the user service successfully
- [ ] Import and use the Postman collection
- [ ] Register a new user via API
- [ ] Login and receive JWT tokens
- [ ] Access protected endpoints with authentication
- [ ] View data in pgAdmin (http://localhost:5050)
- [ ] Monitor Redis in Redis Commander (http://localhost:8086)
- [ ] Check emails in MailHog (http://localhost:8025)

## 🎓 Next Steps

Once you're comfortable with the User Service:

1. **Explore the Database**
   - Open pgAdmin: http://localhost:5050
   - Login: admin@velocity.com / admin
   - Connect to velocity_db

2. **Monitor Redis**
   - Open Redis Commander: http://localhost:8086
   - View refresh tokens and cached data

3. **Check Metrics**
   - Prometheus: http://localhost:9090
   - Grafana: http://localhost:3001 (admin/admin)

4. **Test Other Services**
   - Driver Service (coming soon)
   - Ride Service (coming soon)
   - Payment Service (coming soon)

## 💡 Pro Tips

1. **Save Time:** Use the startup script instead of manual commands
2. **Auto-Save Tokens:** The Postman collection automatically saves tokens
3. **Run All Tests:** Use Postman's Collection Runner to test everything at once
4. **Check Logs:** Service logs are in `backend/velocity-user-service/logs/`
5. **Use Variables:** Update `baseUrl` in Postman if you change ports

## 🆘 Need Help?

1. **Check service logs:**
   ```bash
   tail -f backend/velocity-user-service/logs/user-service.log
   ```

2. **Check Docker logs:**
   ```bash
   docker-compose logs -f postgres redis
   ```

3. **Restart everything:**
   ```bash
   cd backend
   docker-compose restart
   ./start-services.sh user
   ```

4. **View port allocation:**
   ```bash
   ./start-services.sh ports
   ```

---

**Ready to test?** Start with Step 1 above! 🚀

**Questions?** Check the [detailed testing guide](HOW_TO_TEST_PHASE3.md) or [port documentation](PORT_ALLOCATION.md).
