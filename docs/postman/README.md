# VeloCity Postman Collections

This directory contains Postman collections for testing VeloCity microservices.

## 📦 Available Collections

### 1. User Service Collection
**File:** `VeloCity-User-Service.postman_collection.json`

**Endpoints Included:**
- ✅ Register Rider
- ✅ Register Driver
- ✅ Login with Email
- ✅ Login with Phone
- ✅ Refresh Token
- ✅ Logout
- ✅ Get Profile
- ✅ Update Profile
- ✅ Change Password
- ✅ Get User by ID
- ✅ Health Check

**Features:**
- Automatic token management (saves access & refresh tokens)
- Pre-configured test scripts
- Collection variables for easy configuration
- Request validation tests

## 🚀 How to Import

### Method 1: Import from File

1. Open Postman
2. Click **"Import"** button (top left)
3. Click **"Upload Files"**
4. Select the collection JSON file
5. Click **"Import"**

### Method 2: Drag and Drop

1. Open Postman
2. Drag the JSON file into the Postman window
3. Collection will be imported automatically

## ⚙️ Configuration

After importing, configure the collection variables:

1. Click on the collection name
2. Go to **"Variables"** tab
3. Update these variables if needed:

| Variable | Default Value | Description |
|----------|---------------|-------------|
| `baseUrl` | `http://localhost:8081` | User Service URL |
| `accessToken` | (auto-filled) | JWT access token |
| `refreshToken` | (auto-filled) | JWT refresh token |
| `userId` | (auto-filled) | User ID from registration |

**Note:** If your service runs on a different port (e.g., 8082), update the `baseUrl` accordingly.

## 🧪 Running Tests

### Run Individual Request

1. Select a request from the collection
2. Click **"Send"**
3. View response and test results

### Run Entire Collection

1. Click on the collection name
2. Click **"Run"** button
3. Select requests to run
4. Click **"Run VeloCity User Service"**
5. View test results in the runner

### Recommended Test Sequence

For best results, run requests in this order:

1. **Health Check** - Verify service is running
2. **Register Rider** - Create a rider account
3. **Login with Email** - Get authentication tokens
4. **Get Profile** - Test protected endpoint
5. **Update Profile** - Modify user data
6. **Change Password** - Update credentials
7. **Refresh Token** - Get new access token
8. **Logout** - Invalidate session

## 📝 Test Scripts

Each request includes test scripts that:

- ✅ Validate HTTP status codes
- ✅ Check response structure
- ✅ Automatically save tokens to variables
- ✅ Log important information to console

### View Test Results

After sending a request:
1. Click on **"Test Results"** tab
2. See which tests passed/failed
3. Check console for logged information

## 🔧 Troubleshooting

### Issue: "Could not get response"

**Solutions:**
- Verify service is running: `curl http://localhost:8081/actuator/health`
- Check if port is correct in `baseUrl` variable
- Ensure Docker services are running: `docker-compose ps`

### Issue: "401 Unauthorized"

**Solutions:**
- Run the **Login** request first to get tokens
- Check if `accessToken` variable is populated
- Token expires in 15 minutes - login again if expired

### Issue: "Email already exists"

**Solutions:**
- Use a different email address
- Delete existing user from database
- Or login with existing credentials instead

## 📚 Additional Resources

- **Testing Guide:** [`../HOW_TO_TEST_PHASE3.md`](../HOW_TO_TEST_PHASE3.md)
- **Port Allocation:** [`../PORT_ALLOCATION.md`](../PORT_ALLOCATION.md)
- **Backend README:** [`../../backend/readme.MD`](../../backend/readme.MD)

## 🔄 Future Collections

Coming soon:
- Driver Service Collection
- Ride Service Collection
- Payment Service Collection
- Notification Service Collection
- Complete Integration Test Suite

## 💡 Tips

1. **Use Environments:** Create separate environments for dev, staging, and production
2. **Save Responses:** Use "Save Response" to create example responses
3. **Share Collections:** Export and share with team members
4. **Version Control:** Keep collections in Git for team collaboration
5. **Automate:** Use Newman CLI to run collections in CI/CD pipelines

## 🤝 Contributing

When adding new endpoints:
1. Add request to appropriate folder
2. Include test scripts
3. Update this README
4. Test the entire collection before committing

---

**Last Updated:** 2026-02-02  
**Maintained By:** VeloCity Development Team
