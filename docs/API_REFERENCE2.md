# VeloCity API Reference - Part 2

This document continues from [API_REFERENCE.md](API_REFERENCE.md) and provides additional API documentation, common response formats, error codes, and advanced usage examples.

---

## Table of Contents

1. [Email Service (Internal)](#1-email-service-internal)
2. [Common Response Format](#2-common-response-format)
3. [Error Codes](#3-error-codes)
4. [Authentication & Authorization](#4-authentication--authorization)
5. [Rate Limiting](#5-rate-limiting)
6. [Pagination](#6-pagination)
7. [WebSocket Events (Future)](#7-websocket-events-future)
8. [API Testing Examples](#8-api-testing-examples)

---

## 1. Email Service (Internal)

**Base URL**: `http://localhost:8085`  
**Note**: Email service is internal and not exposed via gateway.

### 1.1 Send Email

#### POST `/api/notifications/email/send`
Send an email notification (internal use only).

**Request Body**:
```json
{
  "to": "user@example.com",
  "subject": "Welcome to VeloCity",
  "body": "Thank you for registering with VeloCity!",
  "isHtml": false
}
```

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Email sent successfully",
  "data": null
}
```

---

## 2. Common Response Format

All API responses follow a consistent format for success and error cases.

### 2.1 Success Response

**Structure**:
```json
{
  "success": true,
  "message": "Operation completed successfully",
  "data": {
    // Response data object or array
  },
  "timestamp": "2026-02-02T12:00:00Z"
}
```

**Fields**:
- `success` (boolean): Always `true` for successful responses
- `message` (string): Human-readable success message
- `data` (object/array/null): Response payload
- `timestamp` (string): ISO 8601 timestamp (optional)

### 2.2 Error Response

**Structure**:
```json
{
  "success": false,
  "message": "Error description",
  "error": {
    "code": "ERROR_CODE",
    "details": "Detailed error information",
    "timestamp": "2026-02-02T12:00:00Z"
  }
}
```

**Fields**:
- `success` (boolean): Always `false` for error responses
- `message` (string): Human-readable error message
- `error` (object): Error details
  - `code` (string): Error code for programmatic handling
  - `details` (string): Additional error information
  - `timestamp` (string): ISO 8601 timestamp

### 2.3 Validation Error Response

**Structure**:
```json
{
  "success": false,
  "message": "Validation failed",
  "error": {
    "code": "VALIDATION_ERROR",
    "timestamp": "2026-02-02T12:00:00Z",
    "validationErrors": [
      {
        "field": "email",
        "message": "Email is required",
        "rejectedValue": null
      },
      {
        "field": "password",
        "message": "Password must be at least 8 characters",
        "rejectedValue": "short"
      }
    ]
  }
}
```

### 2.4 Paginated Response

**Structure**:
```json
{
  "success": true,
  "message": "Data retrieved successfully",
  "data": {
    "content": [
      // Array of items
    ],
    "totalElements": 100,
    "totalPages": 5,
    "size": 20,
    "number": 0,
    "first": true,
    "last": false,
    "numberOfElements": 20,
    "empty": false
  }
}
```

**Fields**:
- `content` (array): Array of items for current page
- `totalElements` (number): Total number of items across all pages
- `totalPages` (number): Total number of pages
- `size` (number): Page size (items per page)
- `number` (number): Current page number (0-indexed)
- `first` (boolean): Whether this is the first page
- `last` (boolean): Whether this is the last page
- `numberOfElements` (number): Number of items in current page
- `empty` (boolean): Whether the page is empty

---

## 3. Error Codes

### 3.1 HTTP Status Codes

| Status Code | Description | Usage |
|------------|-------------|-------|
| 200 | OK | Successful GET, PUT, DELETE requests |
| 201 | Created | Successful POST request creating a resource |
| 204 | No Content | Successful request with no response body |
| 400 | Bad Request | Invalid request parameters or body |
| 401 | Unauthorized | Missing or invalid authentication token |
| 403 | Forbidden | Authenticated but not authorized |
| 404 | Not Found | Resource not found |
| 409 | Conflict | Resource conflict (e.g., duplicate email) |
| 422 | Unprocessable Entity | Validation errors |
| 429 | Too Many Requests | Rate limit exceeded |
| 500 | Internal Server Error | Server-side error |
| 503 | Service Unavailable | Service temporarily unavailable |

### 3.2 Application Error Codes

#### Authentication & User Errors

| Error Code | HTTP Status | Description |
|-----------|-------------|-------------|
| `USER_NOT_FOUND` | 404 | User does not exist |
| `USER_ALREADY_EXISTS` | 409 | Email or phone already registered |
| `INVALID_CREDENTIALS` | 401 | Incorrect email/phone or password |
| `ACCOUNT_DEACTIVATED` | 403 | User account is deactivated |
| `ACCOUNT_NOT_VERIFIED` | 403 | Email not verified |
| `INVALID_TOKEN` | 401 | JWT token is invalid or expired |
| `TOKEN_EXPIRED` | 401 | JWT token has expired |
| `REFRESH_TOKEN_INVALID` | 401 | Refresh token is invalid |
| `UNAUTHORIZED_ACCESS` | 403 | User not authorized for this action |
| `PASSWORD_MISMATCH` | 400 | Current password is incorrect |

#### Driver Errors

| Error Code | HTTP Status | Description |
|-----------|-------------|-------------|
| `DRIVER_NOT_FOUND` | 404 | Driver does not exist |
| `DRIVER_ALREADY_EXISTS` | 409 | Driver already registered for this user |
| `DRIVER_NOT_AVAILABLE` | 400 | Driver is not available for rides |
| `DRIVER_NOT_VERIFIED` | 403 | Driver is not verified |
| `INVALID_LICENSE` | 400 | Invalid license number format |
| `INVALID_VEHICLE_TYPE` | 400 | Invalid vehicle type |

#### Ride Errors

| Error Code | HTTP Status | Description |
|-----------|-------------|-------------|
| `RIDE_NOT_FOUND` | 404 | Ride does not exist |
| `RIDE_ALREADY_ACCEPTED` | 409 | Ride already accepted by another driver |
| `RIDE_ALREADY_CANCELLED` | 400 | Ride is already cancelled |
| `RIDE_ALREADY_COMPLETED` | 400 | Ride is already completed |
| `INVALID_RIDE_STATUS` | 400 | Invalid ride status transition |
| `NO_DRIVERS_AVAILABLE` | 404 | No drivers available in the area |
| `INVALID_LOCATION` | 400 | Invalid pickup or dropoff location |
| `DISTANCE_TOO_SHORT` | 400 | Distance is too short for a ride |
| `DISTANCE_TOO_LONG` | 400 | Distance exceeds maximum allowed |
| `ACTIVE_RIDE_EXISTS` | 409 | User already has an active ride |

#### Payment Errors

| Error Code | HTTP Status | Description |
|-----------|-------------|-------------|
| `WALLET_NOT_FOUND` | 404 | Wallet does not exist |
| `WALLET_ALREADY_EXISTS` | 409 | Wallet already exists for user |
| `INSUFFICIENT_BALANCE` | 400 | Insufficient wallet balance |
| `INVALID_AMOUNT` | 400 | Invalid transaction amount |
| `TRANSACTION_FAILED` | 500 | Payment transaction failed |
| `TRANSACTION_NOT_FOUND` | 404 | Transaction does not exist |
| `REFUND_FAILED` | 500 | Refund processing failed |
| `PAYMENT_METHOD_INVALID` | 400 | Invalid payment method |

#### Notification Errors

| Error Code | HTTP Status | Description |
|-----------|-------------|-------------|
| `NOTIFICATION_NOT_FOUND` | 404 | Notification does not exist |
| `NOTIFICATION_SEND_FAILED` | 500 | Failed to send notification |
| `INVALID_NOTIFICATION_TYPE` | 400 | Invalid notification type |
| `EMAIL_SEND_FAILED` | 500 | Failed to send email |

#### Validation Errors

| Error Code | HTTP Status | Description |
|-----------|-------------|-------------|
| `VALIDATION_ERROR` | 422 | Request validation failed |
| `MISSING_REQUIRED_FIELD` | 400 | Required field is missing |
| `INVALID_FORMAT` | 400 | Field format is invalid |
| `VALUE_OUT_OF_RANGE` | 400 | Value is out of acceptable range |

#### System Errors

| Error Code | HTTP Status | Description |
|-----------|-------------|-------------|
| `INTERNAL_SERVER_ERROR` | 500 | Unexpected server error |
| `SERVICE_UNAVAILABLE` | 503 | Service is temporarily unavailable |
| `DATABASE_ERROR` | 500 | Database operation failed |
| `EXTERNAL_SERVICE_ERROR` | 502 | External service call failed |
| `RATE_LIMIT_EXCEEDED` | 429 | Too many requests |

---

## 4. Authentication & Authorization

### 4.1 JWT Token Structure

**Access Token**:
- **Expiration**: 1 hour (3600 seconds)
- **Claims**: userId, email, role, issuedAt, expiresAt

**Refresh Token**:
- **Expiration**: 7 days
- **Claims**: userId, tokenId, issuedAt, expiresAt

### 4.2 Using JWT Tokens

**Header Format**:
```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Example Request**:
```bash
curl -X GET http://localhost:5000/api/users/profile \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 4.3 Token Refresh Flow

1. Access token expires (401 error)
2. Client calls `/api/auth/refresh-token` with refresh token
3. Server validates refresh token
4. Server issues new access token and refresh token
5. Client uses new access token for subsequent requests

### 4.4 User Roles

| Role | Description | Permissions |
|------|-------------|-------------|
| `RIDER` | Regular user who books rides | Book rides, manage profile, view history |
| `DRIVER` | Driver who accepts rides | Accept rides, update location, view earnings |
| `ADMIN` | System administrator | All permissions, user management |

### 4.5 Protected Endpoints

Most endpoints require authentication. Public endpoints include:
- `POST /api/auth/register`
- `POST /api/auth/login`
- `POST /api/auth/refresh-token`
- `GET /api/rides/estimate` (may be public for fare calculation)

---

## 5. Rate Limiting

### 5.1 Rate Limit Headers

Responses include rate limit information in headers:

```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1643808000
```

### 5.2 Rate Limits by Endpoint Type

| Endpoint Type | Limit | Window |
|--------------|-------|--------|
| Authentication | 5 requests | 15 minutes |
| User Profile | 100 requests | 1 hour |
| Ride Requests | 10 requests | 1 minute |
| Location Updates | 60 requests | 1 minute |
| General API | 1000 requests | 1 hour |

### 5.3 Rate Limit Exceeded Response

**Status**: `429 Too Many Requests`

```json
{
  "success": false,
  "message": "Rate limit exceeded",
  "error": {
    "code": "RATE_LIMIT_EXCEEDED",
    "details": "Too many requests. Please try again in 60 seconds.",
    "retryAfter": 60,
    "timestamp": "2026-02-02T12:00:00Z"
  }
}
```

---

## 6. Pagination

### 6.1 Query Parameters

All paginated endpoints support these parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `page` | integer | 0 | Page number (0-indexed) |
| `size` | integer | 20 | Items per page (max: 100) |
| `sort` | string | varies | Sort field and direction |

### 6.2 Sort Parameter Format

**Format**: `field,direction`

**Examples**:
- `createdAt,desc` - Sort by creation date, newest first
- `name,asc` - Sort by name, A-Z
- `rating,desc` - Sort by rating, highest first

**Multiple Sort Fields**:
```
?sort=rating,desc&sort=totalRides,desc
```

### 6.3 Example Paginated Request

```bash
GET /api/rides/history?page=0&size=10&sort=requestedAt,desc
```

### 6.4 Navigating Pages

**First Page**:
```
GET /api/rides/history?page=0&size=20
```

**Next Page**:
```
GET /api/rides/history?page=1&size=20
```

**Last Page** (if totalPages = 5):
```
GET /api/rides/history?page=4&size=20
```

---

## 7. WebSocket Events (Future)

### 7.1 Real-Time Updates (Planned)

Future versions will support WebSocket connections for real-time updates:

**Connection URL**: `ws://localhost:5000/ws`

**Event Types**:
- `ride.requested` - New ride request
- `ride.accepted` - Ride accepted by driver
- `ride.driver_arrived` - Driver arrived at pickup
- `ride.started` - Ride started
- `ride.completed` - Ride completed
- `ride.cancelled` - Ride cancelled
- `driver.location_update` - Driver location update
- `notification.new` - New notification

**Example Event**:
```json
{
  "event": "ride.accepted",
  "data": {
    "rideId": 1,
    "driverId": 2,
    "estimatedArrival": "2026-02-02T12:10:00Z"
  },
  "timestamp": "2026-02-02T12:01:00Z"
}
```

---

## 8. API Testing Examples

### 8.1 Complete User Journey

#### Step 1: Register User
```bash
curl -X POST http://localhost:5000/api/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "+1234567890",
    "password": "SecurePass123!",
    "role": "RIDER"
  }'
```

#### Step 2: Login
```bash
curl -X POST http://localhost:5000/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "emailOrPhone": "john@example.com",
    "password": "SecurePass123!"
  }'
```

**Save the access token from response**

#### Step 3: Create Wallet
```bash
curl -X POST http://localhost:5000/api/wallets/create?userId=1 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

#### Step 4: Add Money to Wallet
```bash
curl -X POST http://localhost:5000/api/wallets/add-money/1 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 100.00,
    "paymentMethod": "CREDIT_CARD",
    "description": "Wallet top-up"
  }'
```

#### Step 5: Get Fare Estimate
```bash
curl -X GET "http://localhost:5000/api/rides/estimate?pickupLat=37.7749&pickupLon=-122.4194&dropoffLat=37.7849&dropoffLon=-122.4094&vehicleType=SEDAN" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

#### Step 6: Request Ride
```bash
curl -X POST http://localhost:5000/api/rides/request \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "X-User-Id: 1" \
  -H "Content-Type: application/json" \
  -d '{
    "pickupLatitude": 37.7749,
    "pickupLongitude": -122.4194,
    "pickupAddress": "123 Market St, San Francisco, CA",
    "dropoffLatitude": 37.7849,
    "dropoffLongitude": -122.4094,
    "dropoffAddress": "456 Mission St, San Francisco, CA",
    "vehicleType": "SEDAN",
    "paymentMethod": "WALLET"
  }'
```

#### Step 7: Check Ride Status
```bash
curl -X GET http://localhost:5000/api/rides/1/status \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

#### Step 8: Get Ride History
```bash
curl -X GET "http://localhost:5000/api/rides/history?page=0&size=10" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "X-User-Id: 1"
```

### 8.2 Driver Journey

#### Step 1: Register Driver
```bash
curl -X POST http://localhost:5000/api/drivers/register \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "userId": 2,
    "licenseNumber": "DL123456789",
    "vehicleType": "SEDAN",
    "vehicleModel": "Toyota Camry",
    "vehicleNumber": "ABC-1234",
    "vehicleColor": "Black"
  }'
```

#### Step 2: Update Availability
```bash
curl -X PUT http://localhost:5000/api/drivers/1/availability \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "isAvailable": true
  }'
```

#### Step 3: Update Location
```bash
curl -X POST http://localhost:5000/api/drivers/1/location \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 37.7749,
    "longitude": -122.4194
  }'
```

#### Step 4: Accept Ride
```bash
curl -X POST http://localhost:5000/api/rides/1/accept \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "X-User-Id: 2"
```

#### Step 5: Mark Driver Arrived
```bash
curl -X POST http://localhost:5000/api/rides/1/driver-arrived \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "X-User-Id: 2"
```

#### Step 6: Start Ride
```bash
curl -X POST http://localhost:5000/api/rides/1/start \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "X-User-Id: 2"
```

#### Step 7: Complete Ride
```bash
curl -X POST http://localhost:5000/api/rides/1/complete \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "X-User-Id: 2"
```

### 8.3 Testing with Postman

Import the Postman collection from:
```
docs/postman/VeloCity-Complete-API-Collection.postman_collection.json
```

**Collection Features**:
- Pre-configured requests for all endpoints
- Environment variables for tokens and IDs
- Test scripts for response validation
- Example requests with sample data

### 8.4 Common Testing Scenarios

#### Scenario 1: Insufficient Balance
```bash
# Add only $5 to wallet
curl -X POST http://localhost:5000/api/wallets/add-money/1 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"amount": 5.00, "paymentMethod": "CREDIT_CARD"}'

# Try to book a ride that costs $15
curl -X POST http://localhost:5000/api/rides/request \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "X-User-Id: 1" \
  -H "Content-Type: application/json" \
  -d '{
    "pickupLatitude": 37.7749,
    "pickupLongitude": -122.4194,
    "dropoffLatitude": 37.7849,
    "dropoffLongitude": -122.4094,
    "vehicleType": "SEDAN",
    "paymentMethod": "WALLET"
  }'

# Expected: 400 Bad Request with INSUFFICIENT_BALANCE error
```

#### Scenario 2: No Drivers Available
```bash
# Request ride in area with no drivers
curl -X POST http://localhost:5000/api/rides/request \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "X-User-Id: 1" \
  -H "Content-Type: application/json" \
  -d '{
    "pickupLatitude": 0.0,
    "pickupLongitude": 0.0,
    "dropoffLatitude": 0.1,
    "dropoffLongitude": 0.1,
    "vehicleType": "SEDAN",
    "paymentMethod": "WALLET"
  }'

# Expected: 404 Not Found with NO_DRIVERS_AVAILABLE error
```

#### Scenario 3: Cancel Ride and Refund
```bash
# Request ride
RIDE_ID=$(curl -X POST http://localhost:5000/api/rides/request \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "X-User-Id: 1" \
  -H "Content-Type: application/json" \
  -d '{"pickupLatitude": 37.7749, "pickupLongitude": -122.4194, "dropoffLatitude": 37.7849, "dropoffLongitude": -122.4094, "vehicleType": "SEDAN", "paymentMethod": "WALLET"}' \
  | jq -r '.data.id')

# Cancel ride
curl -X POST "http://localhost:5000/api/rides/${RIDE_ID}/cancel?reason=Changed%20plans" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "X-User-Id: 1"

# Check wallet balance (should be refunded)
curl -X GET http://localhost:5000/api/wallets/balance/1 \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

---

## 9. Additional Resources

### 9.1 Documentation Links

- [Main API Reference](API_REFERENCE.md) - Part 1 of API documentation
- [Port Allocation](PORT_ALLOCATION.md) - Service ports and URLs
- [Testing Guide](PHASE3_TESTING_GUIDE.md) - Comprehensive testing guide
- [Troubleshooting](TROUBLESHOOTING.md) - Common issues and solutions

### 9.2 Postman Collections

Located in `docs/postman/`:
- `VeloCity-Complete-API-Collection.postman_collection.json` - All endpoints
- `VeloCity-User-Service.postman_collection.json` - User service only
- `VeloCity-Driver-Service.postman_collection.json` - Driver service only
- `VeloCity-Phase6-Payment-Notification.postman_collection.json` - Payment & Notification

### 9.3 Environment Variables

**Development**:
```
GATEWAY_URL=http://localhost:5000
USER_SERVICE_URL=http://localhost:8081
DRIVER_SERVICE_URL=http://localhost:8082
RIDE_SERVICE_URL=http://localhost:8083
PAYMENT_SERVICE_URL=http://localhost:8084
NOTIFICATION_SERVICE_URL=http://localhost:8085
```

**Production** (when deployed):
```
GATEWAY_URL=https://api.velocity.com
```

---

## 10. Best Practices

### 10.1 API Usage Guidelines

1. **Always use HTTPS in production**
2. **Store tokens securely** (never in localStorage for sensitive apps)
3. **Implement token refresh logic** before access token expires
4. **Handle rate limits gracefully** with exponential backoff
5. **Validate input on client side** before sending requests
6. **Use appropriate HTTP methods** (GET for reads, POST for creates, etc.)
7. **Include proper error handling** for all API calls
8. **Log API errors** for debugging and monitoring

### 10.2 Performance Optimization

1. **Use pagination** for large datasets
2. **Cache responses** where appropriate (user profile, driver info)
3. **Batch requests** when possible
4. **Implement request debouncing** for location updates
5. **Use WebSocket** for real-time updates (when available)
6. **Compress request/response** bodies for large payloads

### 10.3 Security Best Practices

1. **Never expose tokens** in URLs or logs
2. **Validate all user input** on both client and server
3. **Use HTTPS** for all API communication
4. **Implement CSRF protection** for web applications
5. **Rotate tokens regularly** using refresh token flow
6. **Monitor for suspicious activity** (multiple failed logins, etc.)
7. **Implement proper CORS** policies

---

## 11. Changelog

### Version 1.0.0 (Current)
- Initial API release
- User authentication and management
- Driver registration and location tracking
- Ride booking and management
- Wallet and payment processing
- Notification system

### Planned Features
- WebSocket support for real-time updates
- Advanced search and filtering
- Ride scheduling (book for later)
- Multiple payment methods
- Rating and review system
- Promo codes and discounts
- Driver earnings dashboard
- Admin analytics dashboard

---

## Support

For API support and questions:
- **Documentation**: See [API_REFERENCE.md](API_REFERENCE.md)
- **Issues**: Check [TROUBLESHOOTING.md](TROUBLESHOOTING.md)
- **Testing**: See [PHASE3_TESTING_GUIDE.md](PHASE3_TESTING_GUIDE.md)

---

**Last Updated**: 2026-02-02  
**API Version**: 1.0.0  
**Documentation Version**: 2.0.0
