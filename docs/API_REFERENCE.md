# VeloCity API Reference

Complete API documentation for all VeloCity microservices.

**Base URL (via Gateway)**: `http://localhost:5000`  
**Direct Service URLs**: See [Port Allocation](PORT_ALLOCATION.md)

---

## Table of Contents

1. [Authentication & User Service](#1-authentication--user-service)
2. [Driver Service](#2-driver-service)
3. [Ride Service](#3-ride-service)
4. [Payment Service](#4-payment-service)
5. [Notification Service](#5-notification-service)
6. [Common Response Format](#common-response-format)
7. [Error Codes](#error-codes)

---

## 1. Authentication & User Service

**Base URL**: `http://localhost:8081`  
**Gateway Route**: `/api/users/**`, `/api/auth/**`

### 1.1 Authentication Endpoints

#### POST `/api/auth/register`
Register a new user account.

**Request Body**:
```json
{
  "name": "John Doe",
  "email": "john@example.com",
  "phone": "+1234567890",
  "password": "SecurePass123!",
  "role": "RIDER"
}
```

**Response**: `201 Created`
```json
{
  "success": true,
  "message": "User registered successfully",
  "data": {
    "id": 1,
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "+1234567890",
    "role": "RIDER",
    "isVerified": false,
    "isActive": true,
    "createdAt": "2026-02-02T12:00:00Z"
  }
}
```

---

#### POST `/api/auth/login`
Authenticate user and receive JWT tokens.

**Request Body**:
```json
{
  "emailOrPhone": "john@example.com",
  "password": "SecurePass123!"
}
```

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Login successful",
  "data": {
    "accessToken": "eyJhbGciOiJIUzI1NiIs...",
    "refreshToken": "eyJhbGciOiJIUzI1NiIs...",
    "tokenType": "Bearer",
    "expiresIn": 3600,
    "user": {
      "id": 1,
      "name": "John Doe",
      "email": "john@example.com",
      "role": "RIDER"
    }
  }
}
```

---

#### POST `/api/auth/refresh-token`
Get new access token using refresh token.

**Request Body**:
```json
{
  "refreshToken": "eyJhbGciOiJIUzI1NiIs..."
}
```

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Token refreshed successfully",
  "data": {
    "accessToken": "eyJhbGciOiJIUzI1NiIs...",
    "refreshToken": "eyJhbGciOiJIUzI1NiIs...",
    "tokenType": "Bearer",
    "expiresIn": 3600
  }
}
```

---

#### POST `/api/auth/logout`
Logout user and invalidate refresh token.

**Headers**: `Authorization: Bearer {token}`

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Logout successful",
  "data": null
}
```

---

#### GET `/api/auth/status`
Check authentication status.

**Headers**: `Authorization: Bearer {token}`

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Authentication status retrieved",
  "data": true
}
```

---

### 1.2 User Management Endpoints

#### GET `/api/users/profile`
Get current user's profile.

**Headers**: `Authorization: Bearer {token}`

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Profile retrieved successfully",
  "data": {
    "id": 1,
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "+1234567890",
    "role": "RIDER",
    "isVerified": true,
    "isActive": true,
    "createdAt": "2026-02-02T12:00:00Z",
    "updatedAt": "2026-02-02T12:30:00Z"
  }
}
```

---

#### GET `/api/users/{userId}`
Get user details by ID.

**Headers**: `Authorization: Bearer {token}`

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "User retrieved successfully",
  "data": {
    "id": 1,
    "name": "John Doe",
    "email": "john@example.com",
    "phone": "+1234567890",
    "role": "RIDER"
  }
}
```

---

#### PUT `/api/users/profile`
Update current user's profile.

**Headers**: `Authorization: Bearer {token}`

**Request Body**:
```json
{
  "name": "John Updated",
  "phone": "+1234567891"
}
```

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Profile updated successfully",
  "data": {
    "id": 1,
    "name": "John Updated",
    "email": "john@example.com",
    "phone": "+1234567891",
    "role": "RIDER"
  }
}
```

---

#### PUT `/api/users/change-password`
Change user password.

**Headers**: `Authorization: Bearer {token}`

**Request Body**:
```json
{
  "currentPassword": "OldPass123!",
  "newPassword": "NewPass123!"
}
```

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Password changed successfully",
  "data": null
}
```

---

#### DELETE `/api/users/profile`
Deactivate current user's account.

**Headers**: `Authorization: Bearer {token}`

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Account deactivated successfully",
  "data": null
}
```

---

#### POST `/api/users/verify/{userId}`
Verify user email (admin only).

**Headers**: `Authorization: Bearer {token}`

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "User verified successfully",
  "data": null
}
```

---

## 2. Driver Service

**Base URL**: `http://localhost:8082`  
**Gateway Route**: `/api/drivers/**`

### 2.1 Driver Management

#### POST `/api/drivers/register`
Register a new driver.

**Request Body**:
```json
{
  "userId": 2,
  "licenseNumber": "DL123456789",
  "vehicleType": "SEDAN",
  "vehicleModel": "Toyota Camry",
  "vehicleNumber": "ABC-1234",
  "vehicleColor": "Black"
}
```

**Response**: `201 Created`
```json
{
  "success": true,
  "message": "Driver registered successfully",
  "data": {
    "id": 1,
    "userId": 2,
    "licenseNumber": "DL123456789",
    "vehicleType": "SEDAN",
    "vehicleModel": "Toyota Camry",
    "vehicleNumber": "ABC-1234",
    "vehicleColor": "Black",
    "rating": 0.0,
    "totalRides": 0,
    "isAvailable": false,
    "isVerified": false,
    "createdAt": "2026-02-02T12:00:00Z"
  }
}
```

---

#### GET `/api/drivers/{driverId}`
Get driver profile by driver ID.

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Driver profile retrieved",
  "data": {
    "id": 1,
    "userId": 2,
    "licenseNumber": "DL123456789",
    "vehicleType": "SEDAN",
    "vehicleModel": "Toyota Camry",
    "vehicleNumber": "ABC-1234",
    "vehicleColor": "Black",
    "rating": 4.8,
    "totalRides": 150,
    "isAvailable": true,
    "isVerified": true
  }
}
```

---

#### GET `/api/drivers/user/{userId}`
Get driver profile by user ID.

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Driver profile retrieved",
  "data": {
    "id": 1,
    "userId": 2,
    "licenseNumber": "DL123456789",
    "vehicleType": "SEDAN",
    "rating": 4.8,
    "totalRides": 150,
    "isAvailable": true
  }
}
```

---

#### PUT `/api/drivers/{driverId}/availability`
Update driver availability status.

**Request Body**:
```json
{
  "isAvailable": true
}
```

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Availability updated successfully",
  "data": {
    "id": 1,
    "userId": 2,
    "isAvailable": true,
    "vehicleType": "SEDAN"
  }
}
```

---

#### POST `/api/drivers/{driverId}/location`
Update driver location.

**Request Body**:
```json
{
  "latitude": 37.7749,
  "longitude": -122.4194
}
```

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Location updated successfully",
  "data": null
}
```

---

#### POST `/api/drivers/nearby`
Find nearby available drivers.

**Request Body**:
```json
{
  "latitude": 37.7749,
  "longitude": -122.4194,
  "radiusKm": 5.0,
  "vehicleType": "SEDAN"
}
```

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Found 3 nearby drivers",
  "data": [
    {
      "driverId": 1,
      "userId": 2,
      "vehicleType": "SEDAN",
      "vehicleModel": "Toyota Camry",
      "vehicleNumber": "ABC-1234",
      "vehicleColor": "Black",
      "rating": 4.8,
      "latitude": 37.7750,
      "longitude": -122.4195,
      "distanceKm": 0.15
    },
    {
      "driverId": 2,
      "userId": 3,
      "vehicleType": "SEDAN",
      "vehicleModel": "Honda Accord",
      "vehicleNumber": "XYZ-5678",
      "vehicleColor": "White",
      "rating": 4.9,
      "latitude": 37.7755,
      "longitude": -122.4200,
      "distanceKm": 0.82
    }
  ]
}
```

---

## 3. Ride Service

**Base URL**: `http://localhost:8083`  
**Gateway Route**: `/api/rides/**`

### 3.1 Ride Booking

#### POST `/api/rides/request`
Request a new ride.

**Headers**: `X-User-Id: {userId}`

**Request Body**:
```json
{
  "pickupLatitude": 37.7749,
  "pickupLongitude": -122.4194,
  "pickupAddress": "123 Market St, San Francisco, CA",
  "dropoffLatitude": 37.7849,
  "dropoffLongitude": -122.4094,
  "dropoffAddress": "456 Mission St, San Francisco, CA",
  "vehicleType": "SEDAN",
  "paymentMethod": "WALLET"
}
```

**Response**: `201 Created`
```json
{
  "success": true,
  "message": "Ride requested successfully",
  "data": {
    "id": 1,
    "riderId": 1,
    "driverId": 2,
    "status": "REQUESTED",
    "vehicleType": "SEDAN",
    "pickupLocation": {
      "latitude": 37.7749,
      "longitude": -122.4194,
      "address": "123 Market St, San Francisco, CA"
    },
    "dropoffLocation": {
      "latitude": 37.7849,
      "longitude": -122.4094,
      "address": "456 Mission St, San Francisco, CA"
    },
    "estimatedFare": 15.50,
    "estimatedDistance": 2.5,
    "estimatedDuration": 10,
    "requestedAt": "2026-02-02T12:00:00Z"
  }
}
```

---

#### GET `/api/rides/estimate`
Get fare estimate.

**Query Parameters**:
- `pickupLat`: Pickup latitude (required)
- `pickupLon`: Pickup longitude (required)
- `dropoffLat`: Dropoff latitude (required)
- `dropoffLon`: Dropoff longitude (required)
- `vehicleType`: Vehicle type (required)

**Example**: `/api/rides/estimate?pickupLat=37.7749&pickupLon=-122.4194&dropoffLat=37.7849&dropoffLon=-122.4094&vehicleType=SEDAN`

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Fare estimated successfully",
  "data": {
    "estimatedFare": 15.50,
    "baseFare": 5.00,
    "distanceFare": 7.50,
    "timeFare": 3.00,
    "estimatedDistance": 2.5,
    "estimatedDuration": 10,
    "vehicleType": "SEDAN"
  }
}
```

---

#### GET `/api/rides/{id}`
Get ride details by ID.

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Ride retrieved successfully",
  "data": {
    "id": 1,
    "riderId": 1,
    "driverId": 2,
    "status": "IN_PROGRESS",
    "vehicleType": "SEDAN",
    "pickupLocation": {
      "latitude": 37.7749,
      "longitude": -122.4194,
      "address": "123 Market St, San Francisco, CA"
    },
    "dropoffLocation": {
      "latitude": 37.7849,
      "longitude": -122.4094,
      "address": "456 Mission St, San Francisco, CA"
    },
    "driver": {
      "id": 2,
      "name": "Jane Driver",
      "phone": "+1234567891",
      "vehicleModel": "Toyota Camry",
      "vehicleNumber": "ABC-1234",
      "rating": 4.8
    },
    "fare": 15.50,
    "distance": 2.5,
    "duration": 10,
    "requestedAt": "2026-02-02T12:00:00Z",
    "acceptedAt": "2026-02-02T12:01:00Z",
    "startedAt": "2026-02-02T12:05:00Z"
  }
}
```

---

#### GET `/api/rides/history`
Get user's ride history.

**Headers**: `X-User-Id: {userId}`

**Query Parameters**:
- `page`: Page number (default: 0)
- `size`: Page size (default: 20)
- `sort`: Sort field (default: requestedAt,desc)

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Ride history retrieved",
  "data": {
    "content": [
      {
        "id": 1,
        "status": "COMPLETED",
        "vehicleType": "SEDAN",
        "pickupAddress": "123 Market St",
        "dropoffAddress": "456 Mission St",
        "fare": 15.50,
        "distance": 2.5,
        "requestedAt": "2026-02-02T12:00:00Z",
        "completedAt": "2026-02-02T12:15:00Z"
      }
    ],
    "totalElements": 25,
    "totalPages": 2,
    "size": 20,
    "number": 0
  }
}
```

---

#### GET `/api/rides/active`
Get user's active ride.

**Headers**: `X-User-Id: {userId}`

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Active ride retrieved",
  "data": {
    "id": 1,
    "status": "IN_PROGRESS",
    "vehicleType": "SEDAN",
    "driver": {
      "name": "Jane Driver",
      "phone": "+1234567891",
      "vehicleModel": "Toyota Camry",
      "vehicleNumber": "ABC-1234"
    },
    "pickupLocation": {
      "latitude": 37.7749,
      "longitude": -122.4194
    },
    "dropoffLocation": {
      "latitude": 37.7849,
      "longitude": -122.4094
    }
  }
}
```

---

### 3.2 Ride Status Management

#### POST `/api/rides/{id}/cancel`
Cancel a ride.

**Headers**: `X-User-Id: {userId}`

**Query Parameters**:
- `reason`: Cancellation reason (optional)

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Ride cancelled successfully",
  "data": {
    "id": 1,
    "status": "CANCELLED",
    "cancelledAt": "2026-02-02T12:02:00Z",
    "cancellationReason": "Changed plans"
  }
}
```

---

#### POST `/api/rides/{id}/accept`
Accept a ride (Driver).

**Headers**: `X-User-Id: {driverId}`

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Ride accepted successfully",
  "data": {
    "id": 1,
    "status": "ACCEPTED",
    "driverId": 2,
    "acceptedAt": "2026-02-02T12:01:00Z"
  }
}
```

---

#### POST `/api/rides/{id}/driver-arrived`
Mark driver as arrived at pickup location.

**Headers**: `X-User-Id: {driverId}`

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Driver arrival marked successfully",
  "data": {
    "id": 1,
    "status": "DRIVER_ARRIVED",
    "arrivedAt": "2026-02-02T12:04:00Z"
  }
}
```

---

#### POST `/api/rides/{id}/start`
Start a ride.

**Headers**: `X-User-Id: {driverId}`

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Ride started successfully",
  "data": {
    "id": 1,
    "status": "IN_PROGRESS",
    "startedAt": "2026-02-02T12:05:00Z"
  }
}
```

---

#### POST `/api/rides/{id}/complete`
Complete a ride.

**Headers**: `X-User-Id: {driverId}`

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Ride completed successfully",
  "data": {
    "id": 1,
    "status": "COMPLETED",
    "completedAt": "2026-02-02T12:15:00Z",
    "actualFare": 15.50,
    "actualDistance": 2.5,
    "actualDuration": 10
  }
}
```

---

#### GET `/api/rides/{id}/status`
Get ride status (for polling).

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Ride status retrieved",
  "data": {
    "rideId": 1,
    "status": "IN_PROGRESS",
    "driverId": 2,
    "currentLocation": {
      "latitude": 37.7799,
      "longitude": -122.4144
    },
    "estimatedArrival": "2026-02-02T12:15:00Z"
  }
}
```

---

## 4. Payment Service

**Base URL**: `http://localhost:8084`  
**Gateway Route**: `/api/wallets/**`

### 4.1 Wallet Management

#### POST `/api/wallets/create`
Create a new wallet for a user.

**Query Parameters**:
- `userId`: User ID (required)

**Response**: `201 Created`
```json
{
  "success": true,
  "message": "Wallet created successfully",
  "data": {
    "id": 1,
    "userId": 1,
    "balance": 0.00,
    "currency": "USD",
    "isActive": true,
    "createdAt": "2026-02-02T12:00:00Z"
  }
}
```

---

#### GET `/api/wallets/user/{userId}`
Get wallet details by user ID.

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Wallet retrieved successfully",
  "data": {
    "id": 1,
    "userId": 1,
    "balance": 150.00,
    "currency": "USD",
    "isActive": true,
    "lastTransactionAt": "2026-02-02T11:30:00Z"
  }
}
```

---

#### GET `/api/wallets/balance/{userId}`
Get wallet balance for a user.

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Balance retrieved successfully",
  "data": 150.00
}
```

---

### 4.2 Transactions

#### POST `/api/wallets/add-money/{userId}`
Add money to wallet.

**Request Body**:
```json
{
  "amount": 100.00,
  "paymentMethod": "CREDIT_CARD",
  "description": "Wallet top-up"
}
```

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Money added successfully",
  "data": {
    "transactionId": 1,
    "userId": 1,
    "amount": 100.00,
    "type": "CREDIT",
    "status": "SUCCESS",
    "newBalance": 250.00,
    "timestamp": "2026-02-02T12:00:00Z"
  }
}
```

---

#### POST `/api/wallets/deduct`
Deduct money from wallet (internal use).

**Request Body**:
```json
{
  "userId": 1,
  "amount": 15.50,
  "rideId": 1,
  "description": "Ride payment"
}
```

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Payment processed successfully",
  "data": {
    "transactionId": 2,
    "userId": 1,
    "amount": 15.50,
    "type": "DEBIT",
    "status": "SUCCESS",
    "newBalance": 234.50,
    "timestamp": "2026-02-02T12:15:00Z"
  }
}
```

---

#### POST `/api/wallets/refund`
Refund money to wallet.

**Request Body**:
```json
{
  "userId": 1,
  "amount": 15.50,
  "rideId": 1,
  "reason": "Ride cancelled"
}
```

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Refund processed successfully",
  "data": {
    "transactionId": 3,
    "userId": 1,
    "amount": 15.50,
    "type": "REFUND",
    "status": "SUCCESS",
    "newBalance": 250.00,
    "timestamp": "2026-02-02T12:20:00Z"
  }
}
```

---

#### GET `/api/wallets/transactions/{userId}`
Get transaction history for a user.

**Query Parameters**:
- `page`: Page number (default: 0)
- `size`: Page size (default: 20)

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Transaction history retrieved successfully",
  "data": {
    "content": [
      {
        "id": 1,
        "userId": 1,
        "amount": 100.00,
        "type": "CREDIT",
        "status": "SUCCESS",
        "description": "Wallet top-up",
        "balanceAfter": 250.00,
        "createdAt": "2026-02-02T12:00:00Z"
      },
      {
        "id": 2,
        "userId": 1,
        "amount": 15.50,
        "type": "DEBIT",
        "status": "SUCCESS",
        "description": "Ride payment",
        "rideId": 1,
        "balanceAfter": 234.50,
        "createdAt": "2026-02-02T12:15:00Z"
      }
    ],
    "totalElements": 10,
    "totalPages": 1,
    "size": 20,
    "number": 0
  }
}
```

---

#### GET `/api/wallets/transactions/detail/{transactionId}`
Get transaction details by ID.

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Transaction retrieved successfully",
  "data": {
    "id": 1,
    "userId": 1,
    "amount": 100.00,
    "type": "CREDIT",
    "status": "SUCCESS",
    "description": "Wallet top-up",
    "paymentMethod": "CREDIT_CARD",
    "balanceBefore": 150.00,
    "balanceAfter": 250.00,
    "createdAt": "2026-02-02T12:00:00Z"
  }
}
```

---

## 5. Notification Service

**Base URL**: `http://localhost:8085`  
**Gateway Route**: `/api/notifications/**`

### 5.1 Notification Management

#### POST `/api/notifications/send`
Send a notification to a user.

**Request Body**:
```json
{
  "userId": 1,
  "type": "RIDE_ACCEPTED",
  "title": "Driver Accepted Your Ride",
  "message": "Your driver is on the way!",
  "data": {
    "rideId": 1,
    "driverId": 2
  }
}
```

**Response**: `201 Created`
```json
{
  "success": true,
  "message": "Notification sent successfully",
  "data": {
    "notificationId": 1,
    "userId": 1,
    "type": "RIDE_ACCEPTED",
    "title": "Driver Accepted Your Ride",
    "message": "Your driver is on the way!",
    "sentAt": "2026-02-02T12:01:00Z"
  }
}
```

---

#### GET `/api/notifications/user/{userId}`
Get all notifications for a user.

**Query Parameters**:
- `page`: Page number (default: 0)
- `size`: Page size (default: 20)

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Notifications retrieved successfully",
  "data": {
    "content": [
      {
        "id": 1,
        "userId": 1,
        "type": "RIDE_ACCEPTED",
        "title": "Driver Accepted Your Ride",
        "message": "Your driver is on the way!",
        "isRead": false,
        "createdAt": "2026-02-02T12:01:00Z"
      },
      {
        "id": 2,
        "userId": 1,
        "type": "RIDE_COMPLETED",
        "title": "Ride Completed",
        "message": "Your ride has been completed. Thank you!",
        "isRead": true,
        "createdAt": "2026-02-02T11:30:00Z"
      }
    ],
    "totalElements": 15,
    "totalPages": 1,
    "size": 20,
    "number": 0
  }
}
```

---

#### GET `/api/notifications/user/{userId}/unread`
Get unread notifications for a user.

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Unread notifications retrieved successfully",
  "data": [
    {
      "id": 1,
      "userId": 1,
      "type": "RIDE_ACCEPTED",
      "title": "Driver Accepted Your Ride",
      "message": "Your driver is on the way!",
      "isRead": false,
      "createdAt": "2026-02-02T12:01:00Z"
    }
  ]
}
```

---

#### GET `/api/notifications/user/{userId}/unread-count`
Get count of unread notifications.

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Unread count retrieved successfully",
  "data": 3
}
```

---

#### PUT `/api/notifications/{notificationId}/read`
Mark a notification as read.

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Notification marked as read",
  "data": {
    "id": 1,
    "userId": 1,
    "type": "RIDE_ACCEPTED",
    "title": "Driver Accepted Your Ride",
    "message": "Your driver is on the way!",
    "isRead": true,
    "readAt": "2026-02-02T12:05:00Z"
  }
}
```

---

#### PUT `/api/notifications/user/{userId}/read-all`
Mark all notifications as read for a user.

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "All notifications marked as read",
  "data": null
}
```

---

#### DELETE `/api/notifications/{notificationId}`
Delete a notification.

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Notification deleted successfully",
  "data": null
}
```

---

#### GET `/api/notifications/{notificationId}`
Get notification details by ID.

**Response**: `200 OK`
```json
{
  "success": true,
  "message": "Notification retrieved successfully",
