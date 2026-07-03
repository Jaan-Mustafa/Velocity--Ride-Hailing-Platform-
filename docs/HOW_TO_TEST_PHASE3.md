# 🧪 How to Test Phase 3 - Step-by-Step Guide

This guide will walk you through testing the User & Authentication service using Postman.

## 🚀 Quick Start (TL;DR)

**For experienced developers who want to start testing immediately:**

1. **Start Infrastructure:** `cd backend && ./start-services.sh docker`
2. **Start User Service:** `./start-services.sh user`
3. **Import Postman Collection:** Import `docs/postman/VeloCity-User-Service.postman_collection.json`
4. **Run Tests:** Click "Run" on the collection in Postman

**That's it!** The collection has 11 pre-configured requests with automatic token management.

---

## 📖 Detailed Guide

For those who want step-by-step instructions, continue reading below.

---

## 📋 Prerequisites

Before testing, ensure you have:
- ✅ Java 21 installed
- ✅ Maven 3.9+ installed
- ✅ Docker Desktop installed and running
- ✅ Postman installed

---

## 🚀 Step 1: Start Infrastructure (Docker)

The microservices need PostgreSQL and Redis to run. Start them using Docker Compose:

### Open Terminal and Navigate to Backend Directory
```bash
cd /Users/md.rizabul/Desktop/VeloCity/backend
```

### Start Docker Services
```bash
docker-compose up -d
```

This will start:
- **PostgreSQL** (port 5432) - Database
- **Redis** (port 6379) - For refresh tokens
- **pgAdmin** (port 5050) - Database management UI
- **Redis Commander** (port 8086) - Redis management UI ⚠️ **Updated from 8081**
- **Prometheus** (port 9090) - Metrics
- **Grafana** (port 3001) - Monitoring
- **MailHog** (port 8025) - Email testing

### Verify Docker Services are Running
```bash
docker-compose ps
```

You should see all services with status "Up":
```
NAME                    STATUS
velocity-postgres       Up
velocity-redis          Up
velocity-pgadmin        Up
velocity-redis-commander Up
velocity-prometheus     Up
velocity-grafana        Up
velocity-mailhog        Up
```

### Check PostgreSQL is Ready
```bash
docker exec -it velocity-postgres pg_isready -U velocity_user
```

Expected output: `localhost:5432 - accepting connections`

### Check Redis is Ready
```bash
docker exec -it velocity-redis redis-cli ping
```

Expected output: `PONG`

---

## 🏗️ Step 2: Build the Project

### Build All Modules (Including velocity-core)
```bash
cd /Users/md.rizabul/Desktop/VeloCity/backend
mvn clean install -DskipTests
```

This will:
1. Build `velocity-core` (shared module)
2. Build `velocity-user-service`
3. Install all dependencies

**Expected Output:**
```
[INFO] BUILD SUCCESS
[INFO] Total time: 30-60 seconds
```

If you see errors, check:
- Java version: `java -version` (should be 21)
- Maven version: `mvn -version` (should be 3.9+)

---

## ▶️ Step 3: Run the User Service

### Option A: Run Using Startup Script (Recommended)
```bash
cd /Users/md.rizabul/Desktop/VeloCity/backend
./start-services.sh user
```

This automatically:
- Checks if port 8081 is available
- Sets the correct environment variables
- Starts the service

### Option B: Run from Terminal (Manual)
```bash
cd /Users/md.rizabul/Desktop/VeloCity/backend
mvn spring-boot:run -pl velocity-user-service
```

**Note:** If port 8081 is in use, you can run on a different port:
```bash
USER_SERVICE_PORT=8082 mvn spring-boot:run -pl velocity-user-service
```
Then update Postman's `baseUrl` to `http://localhost:8082`

### Option B: Run from IDE (IntelliJ IDEA)
1. Open the project in IntelliJ IDEA
2. Navigate to `backend/velocity-user-service/src/main/java/com/velocity/user/UserServiceApplication.java`
3. Right-click on the file
4. Select "Run 'UserServiceApplication'"

### Verify Service is Running

**Check Console Output:**
Look for these lines:
```
Started UserServiceApplication in X.XXX seconds
Tomcat started on port(s): 8081 (http)
```

**Test Health Endpoint:**
Open browser or use curl:
```bash
curl http://localhost:8081/actuator/health
```

Expected response:
```json
{"status":"UP"}
```

**Check Logs:**
The service creates logs at: `backend/velocity-user-service/logs/user-service.log`

---

## 📮 Step 4: Set Up Postman

### Create a New Collection

1. Open Postman
2. Click "New" → "Collection"
3. Name it: **VeloCity User Service**
4. Click "Create"

### Set Up Collection Variables

1. Click on your collection
2. Go to "Variables" tab
3. Add these variables:

| Variable | Initial Value | Current Value |
|----------|---------------|---------------|
| `baseUrl` | `http://localhost:8081` | `http://localhost:8081` |
| `accessToken` | (leave empty) | (leave empty) |
| `refreshToken` | (leave empty) | (leave empty) |
| `userId` | (leave empty) | (leave empty) |

4. Click "Save"

---

## 🧪 Step 5: Create Postman Requests

### Request 1: Register a Rider

**Create New Request:**
- Name: `Register Rider`
- Method: `POST`
- URL: `{{baseUrl}}/api/auth/register`

**Headers:**
```
Content-Type: application/json
```

**Body (raw JSON):**
```json
{
  "name": "Alice Rider",
  "email": "alice@example.com",
  "phone": "9876543210",
  "password": "Rider@123",
  "role": "RIDER"
}
```

**Tests (to save user ID):**
```javascript
pm.test("Status code is 201", function () {
    pm.response.to.have.status(201);
});

pm.test("User registered successfully", function () {
    var jsonData = pm.response.json();
    pm.expect(jsonData.success).to.eql(true);
    pm.collectionVariables.set("userId", jsonData.data.id);
});
```

**Click "Send"**

**Expected Response (201 Created):**
```json
{
  "success": true,
  "message": "User registered successfully",
  "data": {
    "id": 1,
    "name": "Alice Rider",
    "email": "alice@example.com",
    "phone": "9876543210",
    "role": "RIDER",
    "isActive": true,
    "isVerified": false,
    "profileImageUrl": null,
    "createdAt": "2026-02-02T14:10:00",
    "updatedAt": "2026-02-02T14:10:00"
  }
}
```

---

### Request 2: Register a Driver

**Create New Request:**
- Name: `Register Driver`
- Method: `POST`
- URL: `{{baseUrl}}/api/auth/register`

**Body (raw JSON):**
```json
{
  "name": "Bob Driver",
  "email": "bob@example.com",
  "phone": "9876543211",
  "password": "Driver@123",
  "role": "DRIVER"
}
```

**Click "Send"**

---

### Request 3: Login with Email

**Create New Request:**
- Name: `Login with Email`
- Method: `POST`
- URL: `{{baseUrl}}/api/auth/login`

**Body (raw JSON):**
```json
{
  "emailOrPhone": "alice@example.com",
  "password": "Rider@123"
}
```

**Tests (to save tokens):**
```javascript
pm.test("Status code is 200", function () {
    pm.response.to.have.status(200);
});

pm.test("Login successful", function () {
    var jsonData = pm.response.json();
    pm.expect(jsonData.success).to.eql(true);
    
    // Save tokens to collection variables
    pm.collectionVariables.set("accessToken", jsonData.data.accessToken);
    pm.collectionVariables.set("refreshToken", jsonData.data.refreshToken);
    
    console.log("Access Token saved:", jsonData.data.accessToken.substring(0, 20) + "...");
});
```

**Click "Send"**

**Expected Response (200 OK):**
```json
{
  "success": true,
  "message": "Login successful",
  "data": {
    "accessToken": "eyJhbGciOiJIUzI1NiJ9...",
    "refreshToken": "eyJhbGciOiJIUzI1NiJ9...",
    "tokenType": "Bearer",
    "expiresIn": 900,
    "user": {
      "id": 1,
      "name": "Alice Rider",
      "email": "alice@example.com",
      "phone": "9876543210",
      "role": "RIDER",
      "isActive": true,
      "isVerified": false
    }
  }
}
```

---

### Request 4: Get Profile (Protected Endpoint)

**Create New Request:**
- Name: `Get Profile`
- Method: `GET`
- URL: `{{baseUrl}}/api/users/profile`

**Headers:**
```
Authorization: Bearer {{accessToken}}
```

**Click "Send"**

**Expected Response (200 OK):**
```json
{
  "success": true,
  "message": "Profile retrieved successfully",
  "data": {
    "id": 1,
    "name": "Alice Rider",
    "email": "alice@example.com",
    "phone": "9876543210",
    "role": "RIDER",
    "isActive": true,
    "isVerified": false
  }
}
```

---

### Request 5: Update Profile

**Create New Request:**
- Name: `Update Profile`
- Method: `PUT`
- URL: `{{baseUrl}}/api/users/profile`

**Headers:**
```
Authorization: Bearer {{accessToken}}
Content-Type: application/json
```

**Body (raw JSON):**
```json
{
  "name": "Alice Updated",
  "profileImageUrl": "https://example.com/alice.jpg"
}
```

**Click "Send"**

---

### Request 6: Change Password

**Create New Request:**
- Name: `Change Password`
- Method: `PUT`
- URL: `{{baseUrl}}/api/users/change-password`

**Headers:**
```
Authorization: Bearer {{accessToken}}
Content-Type: application/json
```

**Body (raw JSON):**
```json
{
  "currentPassword": "Rider@123",
  "newPassword": "NewRider@456"
}
```

**Click "Send"**

---

### Request 7: Refresh Token

**Create New Request:**
- Name: `Refresh Token`
- Method: `POST`
- URL: `{{baseUrl}}/api/auth/refresh-token`

**Body (raw JSON):**
```json
{
  "refreshToken": "{{refreshToken}}"
}
```

**Tests (to update access token):**
```javascript
pm.test("Token refreshed", function () {
    var jsonData = pm.response.json();
    pm.collectionVariables.set("accessToken", jsonData.data.accessToken);
});
```

**Click "Send"**

---

### Request 8: Logout

**Create New Request:**
- Name: `Logout`
- Method: `POST`
- URL: `{{baseUrl}}/api/auth/logout`

**Headers:**
```
Authorization: Bearer {{accessToken}}
```

**Click "Send"**

---

## 🎯 Testing Workflow

### Complete Test Flow:

1. **Register Rider** → Creates user, saves userId
2. **Login with Email** → Gets tokens, saves accessToken and refreshToken
3. **Get Profile** → Uses accessToken to get user data
4. **Update Profile** → Updates user information
5. **Change Password** → Changes password
6. **Refresh Token** → Gets new accessToken
7. **Logout** → Invalidates refresh token

---

## 🔍 Troubleshooting

### Problem: "Connection refused" or "Cannot connect to localhost:8081"

**Solution:**
1. Check if service is running: `curl http://localhost:8081/actuator/health`
2. Check console for errors
3. Verify port 8081 is not in use: `lsof -i :8081` (Mac/Linux)
4. Check if Redis Commander is using port 8081 (it should be on 8086 now)

### Problem: "Port 8081 already in use"

**Solution:**
This was a common issue with Redis Commander. It's now fixed:
1. Redis Commander has been moved to port 8086
2. Restart Docker services: `cd backend && docker-compose restart redis-commander`
3. Verify: `docker-compose ps` should show Redis Commander on `0.0.0.0:8086->8081/tcp`
4. Alternatively, run User Service on a different port: `USER_SERVICE_PORT=8082 mvn spring-boot:run -pl velocity-user-service`

**Quick Fix Script:**
```bash
cd backend
./start-services.sh user  # Automatically checks port availability
```

### Problem: "role velocity_user does not exist"

**Solution:**
1. Stop local PostgreSQL: `brew services stop postgresql@14`
2. Restart Docker: `docker-compose restart postgres`

### Problem: "401 Unauthorized" on protected endpoints

**Solution:**
1. Make sure you logged in first
2. Check that `{{accessToken}}` variable is set in Postman
3. Token expires in 15 minutes - login again if expired

### Problem: "Email already exists"

**Solution:**
- Use a different email or delete the user from database:
```sql
-- Connect to database
docker exec -it velocity-postgres psql -U velocity_user -d velocity_db

-- Delete user
DELETE FROM users WHERE email = 'alice@example.com';
```

---

## 📊 Verify in Database

### Connect to PostgreSQL
```bash
docker exec -it velocity-postgres psql -U velocity_user -d velocity_db
```

### Check Users Table
```sql
SELECT id, name, email, phone, role, is_active, is_verified 
FROM users;
```

### Check Password is Hashed
```sql
SELECT id, email, password_hash 
FROM users 
WHERE email = 'alice@example.com';
```

The `password_hash` should start with `$2a$` (BCrypt)

### Exit PostgreSQL
```sql
\q
```

---

## 🔴 Verify in Redis

### Connect to Redis
```bash
docker exec -it velocity-redis redis-cli
```

### Check Refresh Tokens
```redis
KEYS refresh_token:*
GET refresh_token:1
TTL refresh_token:1
```

TTL should show ~604800 seconds (7 days)

### Exit Redis
```redis
exit
```

---

## 📥 Import Postman Collection (Quick Setup)

Instead of creating requests manually, you can import the pre-configured collection:

### Method 1: Import from File (Recommended)

1. Open Postman
2. Click "Import" button (top left)
3. Click "Upload Files"
4. Navigate to: `docs/postman/VeloCity-User-Service.postman_collection.json`
5. Click "Import"

The collection includes:
- ✅ All 11 API endpoints pre-configured
- ✅ Automatic token management (saves tokens after login)
- ✅ Test scripts for validation
- ✅ Collection variables (baseUrl, accessToken, refreshToken, userId)

### Method 2: Import from Link

If you have the collection in a repository:
1. Click "Import" → "Link"
2. Paste the raw GitHub URL
3. Click "Continue" → "Import"

### After Import

1. The collection will appear in your sidebar
2. All variables are pre-configured for `http://localhost:8081`
3. If your service runs on a different port, update the `baseUrl` variable:
   - Click on the collection
   - Go to "Variables" tab
   - Change `baseUrl` to `http://localhost:8082` (or your port)
   - Click "Save"

### Test the Collection

Run all requests in sequence:
1. Click on the collection name
2. Click "Run" button
3. Select all requests
4. Click "Run VeloCity User Service"
5. Watch the tests execute automatically!

---

## ✅ Success Checklist

- [ ] Docker services running (postgres, redis)
- [ ] User service running on port 8081
- [ ] Health endpoint returns `{"status":"UP"}`
- [ ] Can register new user
- [ ] Can login and get JWT tokens
- [ ] Can access protected endpoints with token
- [ ] Can update profile
- [ ] Can change password
- [ ] Can refresh token
- [ ] Can logout

---

## 🎓 Tips

1. **Save your collection** - Click "Save" after creating each request
2. **Use environment variables** - Makes it easy to switch between dev/prod
3. **Check console logs** - Service logs show detailed information
4. **Use Postman Console** - View → Show Postman Console to see request/response details
5. **Test scripts** - Add tests to automatically save tokens and verify responses

---

## 📞 Need Help?

If you encounter issues:
1. Check service logs: `tail -f backend/velocity-user-service/logs/user-service.log`
2. Check Docker logs: `docker-compose logs -f postgres redis`
3. Verify database connection: `docker exec -it velocity-postgres pg_isready`
4. Restart everything: `docker-compose restart && mvn spring-boot:run -pl velocity-user-service`

---

**Happy Testing! 🚀**
