# Phase 3: User & Authentication - Testing Guide

**Service**: velocity-user-service  
**Port**: 8081  
**Base URL**: http://localhost:8081

---

## 🚀 Quick Start

### 1. Start Infrastructure
```bash
cd backend
docker-compose up -d
```

### 2. Build and Run User Service
```bash
cd backend
mvn clean install -DskipTests
mvn spring-boot:run -pl velocity-user-service
```

### 3. Verify Service is Running
```bash
curl http://localhost:8081/actuator/health
```

Expected response:
```json
{"status":"UP"}
```

---

## 📝 Test Scenarios

### Scenario 1: Complete User Registration and Login Flow

#### Step 1: Register a Rider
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

**Expected Response** (201 Created):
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
    "createdAt": "2026-02-02T08:30:00",
    "updatedAt": "2026-02-02T08:30:00"
  }
}
```

#### Step 2: Register a Driver
```bash
curl -X POST http://localhost:8081/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Bob Driver",
    "email": "bob@example.com",
    "phone": "9876543211",
    "password": "Driver@123",
    "role": "DRIVER"
  }'
```

#### Step 3: Login with Email
```bash
curl -X POST http://localhost:8081/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "emailOrPhone": "alice@example.com",
    "password": "Rider@123"
  }'
```

**Expected Response** (200 OK):
```json
{
  "success": true,
  "message": "Login successful",
  "data": {
    "accessToken": "eyJhbGciOiJIUzI1NiJ9.eyJ1c2VySWQiOjEsImVtYWlsIjoiYWxpY2VAZXhhbXBsZS5jb20iLCJyb2xlIjoiUklERVIiLCJ0eXBlIjoiQUNDRVNTIiwiaXNzIjoiVmVsb0NpdHkiLCJpYXQiOjE3MDYxMTkyMzQsImV4cCI6MTcwNjEyMDEzNH0...",
    "refreshToken": "eyJhbGciOiJIUzI1NiJ9.eyJ1c2VySWQiOjEsInR5cGUiOiJSRUZSRVNIIiwiaXNzIjoiVmVsb0NpdHkiLCJpYXQiOjE3MDYxMTkyMzQsImV4cCI6MTcwNjcyNDAzNH0...",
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

**Save the tokens**:
```bash
# Save access token
export ACCESS_TOKEN="<paste_access_token_here>"

# Save refresh token
export REFRESH_TOKEN="<paste_refresh_token_here>"
```

#### Step 4: Login with Phone
```bash
curl -X POST http://localhost:8081/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "emailOrPhone": "9876543210",
    "password": "Rider@123"
  }'
```

---

### Scenario 2: Profile Management

#### Get Current User Profile
```bash
curl -X GET http://localhost:8081/api/users/profile \
  -H "Authorization: Bearer $ACCESS_TOKEN"
```

#### Update Profile
```bash
curl -X PUT http://localhost:8081/api/users/profile \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Alice Updated",
    "profileImageUrl": "https://example.com/alice.jpg"
  }'
```

#### Change Password
```bash
curl -X PUT http://localhost:8081/api/users/change-password \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "currentPassword": "Rider@123",
    "newPassword": "NewRider@456"
  }'
```

---

### Scenario 3: Token Management

#### Refresh Access Token
```bash
curl -X POST http://localhost:8081/api/auth/refresh-token \
  -H "Content-Type: application/json" \
  -d "{
    \"refreshToken\": \"$REFRESH_TOKEN\"
  }"
```

#### Check Authentication Status
```bash
curl -X GET http://localhost:8081/api/auth/status \
  -H "Authorization: Bearer $ACCESS_TOKEN"
```

#### Logout
```bash
curl -X POST http://localhost:8081/api/auth/logout \
  -H "Authorization: Bearer $ACCESS_TOKEN"
```

---

### Scenario 4: Error Handling Tests

#### Test Duplicate Email
```bash
curl -X POST http://localhost:8081/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Duplicate User",
    "email": "alice@example.com",
    "phone": "9999999999",
    "password": "Test@123",
    "role": "RIDER"
  }'
```

**Expected Response** (400 Bad Request):
```json
{
  "success": false,
  "message": "Email already exists",
  "data": null
}
```

#### Test Invalid Password
```bash
curl -X POST http://localhost:8081/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test User",
    "email": "test@example.com",
    "phone": "8888888888",
    "password": "weak",
    "role": "RIDER"
  }'
```

**Expected Response** (400 Bad Request):
```json
{
  "success": false,
  "message": "Validation failed",
  "data": {
    "password": "Password must contain at least one digit, one lowercase, one uppercase, and one special character"
  }
}
```

#### Test Wrong Password
```bash
curl -X POST http://localhost:8081/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "emailOrPhone": "alice@example.com",
    "password": "WrongPassword@123"
  }'
```

**Expected Response** (401 Unauthorized):
```json
{
  "success": false,
  "message": "Invalid credentials",
  "data": null
}
```

#### Test Expired/Invalid Token
```bash
curl -X GET http://localhost:8081/api/users/profile \
  -H "Authorization: Bearer invalid_token_here"
```

**Expected Response** (401 Unauthorized):
```json
{
  "success": false,
  "message": "Unauthorized",
  "data": null
}
```

---

## 🧪 Postman Collection

### Import into Postman

Create a new collection with these requests:

**Collection Variables**:
- `baseUrl`: http://localhost:8081
- `accessToken`: (will be set after login)
- `refreshToken`: (will be set after login)

**Requests**:

1. **Register Rider**
   - Method: POST
   - URL: `{{baseUrl}}/api/auth/register`
   - Body: (see Step 1 above)

2. **Register Driver**
   - Method: POST
   - URL: `{{baseUrl}}/api/auth/register`
   - Body: (see Step 2 above)

3. **Login**
   - Method: POST
   - URL: `{{baseUrl}}/api/auth/login`
   - Body: (see Step 3 above)
   - Tests (to save tokens):
   ```javascript
   pm.test("Login successful", function () {
       pm.response.to.have.status(200);
       var jsonData = pm.response.json();
       pm.collectionVariables.set("accessToken", jsonData.data.accessToken);
       pm.collectionVariables.set("refreshToken", jsonData.data.refreshToken);
   });
   ```

4. **Get Profile**
   - Method: GET
   - URL: `{{baseUrl}}/api/users/profile`
   - Headers: `Authorization: Bearer {{accessToken}}`

5. **Update Profile**
   - Method: PUT
   - URL: `{{baseUrl}}/api/users/profile`
   - Headers: `Authorization: Bearer {{accessToken}}`
   - Body: (see Scenario 2 above)

6. **Change Password**
   - Method: PUT
   - URL: `{{baseUrl}}/api/users/change-password`
   - Headers: `Authorization: Bearer {{accessToken}}`
   - Body: (see Scenario 2 above)

7. **Refresh Token**
   - Method: POST
   - URL: `{{baseUrl}}/api/auth/refresh-token`
   - Body: `{"refreshToken": "{{refreshToken}}"}`

8. **Logout**
   - Method: POST
   - URL: `{{baseUrl}}/api/auth/logout`
   - Headers: `Authorization: Bearer {{accessToken}}`

---

## 🔍 Verification Checklist

### Database Verification

```sql
-- Check users table
SELECT id, name, email, phone, role, is_active, is_verified, created_at 
FROM users;

-- Check password is hashed
SELECT id, email, password_hash 
FROM users 
WHERE email = 'alice@example.com';
-- password_hash should start with $2a$ (BCrypt)
```

### Redis Verification

```bash
# Connect to Redis
docker exec -it velocity-redis redis-cli

# Check refresh tokens
KEYS refresh_token:*

# Get token for user ID 1
GET refresh_token:1

# Check TTL (should be ~604800 seconds = 7 days)
TTL refresh_token:1
```

### Logs Verification

```bash
# Check user service logs
tail -f backend/velocity-user-service/logs/user-service.log

# Look for:
# - "User registered successfully with ID: X"
# - "User logged in successfully: email"
# - "User authenticated: email with role: ROLE"
```

---

## 📊 Expected Behavior

### Registration
- ✅ Email converted to lowercase
- ✅ Password hashed with BCrypt
- ✅ User created with isActive=true, isVerified=false
- ✅ Duplicate email/phone rejected
- ✅ Invalid role rejected

### Login
- ✅ Works with email or phone
- ✅ Password verified correctly
- ✅ Inactive accounts rejected
- ✅ Access token expires in 15 minutes
- ✅ Refresh token expires in 7 days
- ✅ Refresh token stored in Redis

### Authentication
- ✅ Valid token allows access to protected endpoints
- ✅ Invalid/expired token returns 401
- ✅ Missing token returns 401
- ✅ User ID extracted from token
- ✅ Role extracted and set in SecurityContext

### Profile Management
- ✅ Can update name and profile image
- ✅ Email change requires re-verification
- ✅ Phone change checks uniqueness
- ✅ Password change validates current password

---

## 🐛 Troubleshooting

### Service Won't Start

**Check PostgreSQL**:
```bash
docker ps | grep postgres
psql -h localhost -U velocity_user -d velocity_db
```

**Check Redis**:
```bash
docker ps | grep redis
docker exec -it velocity-redis redis-cli ping
```

**Check Logs**:
```bash
tail -f backend/velocity-user-service/logs/user-service.log
```

### 401 Unauthorized on Protected Endpoints

1. Check token is included: `Authorization: Bearer <token>`
2. Check token hasn't expired (15 min for access token)
3. Check token format is correct (no extra spaces)
4. Try refreshing the token

### Database Connection Issues

```bash
# Check if PostgreSQL is running
docker ps | grep postgres

# Check connection
psql -h localhost -p 5432 -U velocity_user -d velocity_db

# If connection refused, restart Docker
docker-compose restart postgres
```

---

## ✅ Success Criteria

Phase 3 is successful if:

- [x] User can register with valid data
- [x] Duplicate email/phone is rejected
- [x] User can login with email or phone
- [x] JWT tokens are generated correctly
- [x] Protected endpoints require authentication
- [x] User can update profile
- [x] User can change password
- [x] Token refresh works
- [x] Logout invalidates refresh token
- [x] All validation rules work
- [x] Errors return proper HTTP status codes

---

**Testing Status**: Ready for manual testing  
**Automated Tests**: To be added in Phase 8
