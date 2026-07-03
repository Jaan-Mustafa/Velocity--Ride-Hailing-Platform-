# Backend Planning Document - Uber Clone

## Project Overview

This document outlines the architecture, technology stack, and implementation plan for the backend of an Uber-like ride-hailing application built with Spring Boot.

---

## Technology Stack

### Core Framework
- **Java 21+** - Modern Java with Virtual Threads support
- **Spring Boot 3.x** - Latest stable version
- **Maven** - Dependency management and build tool

### Key Dependencies
- **Spring Web** - REST API development
- **Spring Data JPA** - Database abstraction layer
- **Spring Security** - Authentication & Authorization
- **Spring Validation** - Input validation
- **MapStruct** - Type-safe object mapping
- **Lombok** - Boilerplate reduction
- **PostgreSQL/MySQL** - Primary database
- **Redis** - Caching and session management
- **WebSocket** - Real-time communication
- **Micrometer + Prometheus** - Metrics collection
- **Spring Boot Actuator** - Application monitoring endpoints

### Additional Libraries
- **JWT (jjwt)** - Token-based authentication
- **Springdoc OpenAPI** - API documentation
- **Testcontainers** - Integration testing
- **JUnit 5 & Mockito** - Unit testing
- **Prometheus** - Metrics storage and querying
- **Grafana** - Metrics visualization and dashboards

---

## High-Level Design (HLD)

### System Architecture Overview

The Uber clone backend follows a **microservices architecture** with clear separation of concerns. Each service is independently deployable, scalable, and maintainable.

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              CLIENT LAYER                                    │
│  ┌──────────────────┐         ┌──────────────────┐                         │
│  │  React Frontend  │         │   Mobile Apps    │                         │
│  │   (Web/PWA)      │         │  (iOS/Android)   │                         │
│  └────────┬─────────┘         └────────┬─────────┘                         │
└───────────┼──────────────────────────────┼──────────────────────────────────┘
            │                              │
            │         HTTPS/WSS            │
            │                              │
┌───────────┴──────────────────────────────┴──────────────────────────────────┐
│                        API GATEWAY (Optional)                                │
│                    Load Balancer / Nginx / Spring Cloud Gateway             │
└───────────┬──────────────────────────────┬──────────────────────────────────┘
            │                              │
┌───────────┴──────────────────────────────┴──────────────────────────────────┐
│                          MICROSERVICES LAYER                                 │
│                                                                               │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐       │
│  │    User     │  │   Driver    │  │    Ride     │  │   Payment   │       │
│  │   Service   │  │   Service   │  │   Service   │  │   Service   │       │
│  │   :8081     │  │   :8082     │  │   :8083     │  │   :8084     │       │
│  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘  └──────┬──────┘       │
│         │                │                │                │                │
│         │                │                │                │                │
│  ┌──────┴────────────────┴────────────────┴────────────────┴──────┐        │
│  │                  Notification Service :8085                     │        │
│  │            (Email, SMS, Push Notifications)                     │        │
│  └──────────────────────────────────────────────────────────────┬─┘        │
└───────────────────────────────────────────────────────────────────┼─────────┘
                                                                    │
┌───────────────────────────────────────────────────────────────────┼─────────┐
│                           DATA LAYER                              │         │
│                                                                    │         │
│  ┌─────────────────────────────────────┐    ┌────────────────────┴──────┐  │
│  │      PostgreSQL Database            │    │    Redis Cache            │  │
│  │  ┌──────────┐  ┌──────────┐        │    │  - Driver Locations       │  │
│  │  │  Users   │  │ Drivers  │        │    │  - Nearby Drivers Cache   │  │
│  │  │  Rides   │  │ Payments │        │    │  - User Sessions          │  │
│  │  │Vehicles  │  │  Wallets │        │    │  - Rate Limiting          │  │
│  │  └──────────┘  └──────────┘        │    └───────────────────────────┘  │
│  └─────────────────────────────────────┘                                    │
└──────────────────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────────────────┐
│                      MONITORING & OBSERVABILITY                               │
│  ┌─────────────────┐         ┌─────────────────┐                            │
│  │   Prometheus    │────────▶│    Grafana      │                            │
│  │  (Metrics)      │         │  (Dashboards)   │                            │
│  └─────────────────┘         └─────────────────┘                            │
└──────────────────────────────────────────────────────────────────────────────┘
```

---

### Component Interaction Diagram

```
┌──────────────┐
│   Rider      │
│  (Frontend)  │
└──────┬───────┘
       │
       │ 1. Request Ride
       ▼
┌──────────────────┐
│  Ride Service    │
└──────┬───────────┘
       │
       │ 2. Find Nearby Drivers
       ▼
┌──────────────────┐         ┌──────────────────┐
│  Driver Service  │◀────────│  Redis Cache     │
└──────┬───────────┘         │  (Geo-spatial)   │
       │                     └──────────────────┘
       │ 3. Get Driver Details
       │
       │ 4. Send Ride Request (WebSocket)
       ▼
┌──────────────────┐
│     Driver       │
│   (Frontend)     │
└──────┬───────────┘
       │
       │ 5. Accept Ride
       ▼
┌──────────────────┐
│  Ride Service    │
└──────┬───────────┘
       │
       │ 6. Update Ride Status
       │
       │ 7. Notify Rider (WebSocket)
       ▼
┌──────────────────┐
│     Rider        │
└──────────────────┘
       │
       │ 8. Ride Completed
       ▼
┌──────────────────┐         ┌──────────────────┐
│  Payment Service │────────▶│  Wallet Service  │
└──────┬───────────┘         │  (Dummy Balance) │
       │                     └──────────────────┘
       │ 9. Payment Success
       ▼
┌──────────────────┐
│  Notification    │
│    Service       │
└──────┬───────────┘
       │
       │ 10. Send Receipt (Email)
       ▼
┌──────────────────┐
│   Rider/Driver   │
└──────────────────┘
```

---

### Data Flow Diagrams

#### 1. User Registration Flow

```
┌─────────┐      ┌──────────────┐      ┌──────────────┐      ┌──────────────┐
│ Client  │─────▶│ User Service │─────▶│  PostgreSQL  │◀────▶│    Redis     │
└─────────┘      └──────────────┘      └──────────────┘      └──────────────┘
     │                   │                      │                     │
     │ 1. POST /register │                      │                     │
     │──────────────────▶│                      │                     │
     │                   │ 2. Validate Input    │                     │
     │                   │──────────────────────│                     │
     │                   │ 3. Hash Password     │                     │
     │                   │                      │                     │
     │                   │ 4. Save User         │                     │
     │                   │─────────────────────▶│                     │
     │                   │                      │                     │
     │                   │ 5. Generate JWT      │                     │
     │                   │──────────────────────────────────────────▶│
     │                   │                      │ 6. Store Session   │
     │                   │                      │                     │
     │ 7. Return Token   │                      │                     │
     │◀──────────────────│                      │                     │
```

#### 2. Ride Request Flow

```
┌────────┐  ┌─────────────┐  ┌────────────┐  ┌──────────┐  ┌─────────┐
│ Rider  │  │Ride Service │  │Driver Svc  │  │  Redis   │  │ Driver  │
└───┬────┘  └──────┬──────┘  └─────┬──────┘  └────┬─────┘  └────┬────┘
    │              │                │              │             │
    │ 1. Request   │                │              │             │
    │─────────────▶│                │              │             │
    │              │ 2. Find Nearby │              │             │
    │              │────────────────┼─────────────▶│             │
    │              │                │ 3. Get Geo   │             │
    │              │◀───────────────┼──────────────│             │
    │              │                │              │             │
    │              │ 4. Get Driver Details         │             │
    │              │────────────────▶│              │             │
    │              │◀────────────────│              │             │
    │              │                │              │             │
    │              │ 5. Create Ride (DB)           │             │
    │              │                │              │             │
    │              │ 6. Send Request (WebSocket)   │             │
    │              │───────────────────────────────┼────────────▶│
    │              │                │              │             │
    │              │                │              │ 7. Accept   │
    │              │◀──────────────────────────────┼─────────────│
    │              │                │              │             │
    │ 8. Notify    │                │              │             │
    │◀─────────────│                │              │             │
```

#### 3. Real-Time Location Tracking

```
┌────────┐     ┌────────────┐     ┌──────────┐     ┌────────┐
│ Driver │     │Driver Svc  │     │  Redis   │     │ Rider  │
└───┬────┘     └─────┬──────┘     └────┬─────┘     └───┬────┘
    │                │                 │               │
    │ Every 5 sec    │                 │               │
    │ Update Location│                 │               │
    │───────────────▶│                 │               │
    │                │ Store with TTL  │               │
    │                │────────────────▶│               │
    │                │  (30 seconds)   │               │
    │                │                 │               │
    │                │ Broadcast (WS)  │               │
    │                │─────────────────┼──────────────▶│
    │                │                 │               │
    │                │ Auto-expire     │               │
    │                │ after 30s       │               │
    │                │◀────────────────│               │
```

---

### Sequence Diagrams

#### Complete Ride Lifecycle

```mermaid
sequenceDiagram
    participant R as Rider
    participant RS as Ride Service
    participant DS as Driver Service
    participant Redis as Redis Cache
    participant D as Driver
    participant PS as Payment Service
    participant NS as Notification Service
    
    R->>RS: Request Ride (pickup, dropoff)
    RS->>Redis: Get nearby drivers (geo-radius)
    Redis-->>RS: List of driver IDs
    RS->>DS: Get driver details
    DS-->>RS: Driver info
    RS->>RS: Create ride record (status: REQUESTED)
    RS->>D: Send ride request (WebSocket)
    
    D->>RS: Accept ride
    RS->>RS: Update ride (status: ACCEPTED)
    RS->>R: Notify rider (WebSocket)
    
    D->>RS: Start ride
    RS->>RS: Update ride (status: IN_PROGRESS)
    
    loop Every 5 seconds
        D->>DS: Update location
        DS->>Redis: Store location (TTL: 30s)
        DS->>R: Broadcast location (WebSocket)
    end
    
    D->>RS: Complete ride
    RS->>RS: Update ride (status: COMPLETED)
    RS->>RS: Calculate fare
    
    RS->>PS: Process payment
    PS->>PS: Deduct from wallet
    PS-->>RS: Payment success
    
    RS->>NS: Send receipt
    NS->>R: Email receipt
    NS->>D: Email earnings summary
    
    RS->>R: Notify completion
    R->>RS: Rate driver
    RS->>DS: Update driver rating
```

---

### Database Schema (Entity Relationship Diagram)

```
┌─────────────────────────┐
│        users            │
├─────────────────────────┤
│ id (PK)                 │
│ name                    │
│ email (UNIQUE)          │
│ phone (UNIQUE)          │
│ password_hash           │
│ role (RIDER/DRIVER)     │
│ is_active               │
│ created_at              │
│ updated_at              │
└───────────┬─────────────┘
            │
            │ 1:1
            │
┌───────────┴─────────────┐         ┌─────────────────────────┐
│       drivers           │         │       vehicles          │
├─────────────────────────┤         ├─────────────────────────┤
│ id (PK)                 │    1:N  │ id (PK)                 │
│ user_id (FK) ───────────┼────────▶│ driver_id (FK)          │
│ license_number          │         │ make                    │
│ rating                  │         │ model                   │
│ total_rides             │         │ year                    │
│ status (ONLINE/OFFLINE) │         │ plate_number            │
│ is_verified             │         │ color                   │
│ created_at              │         │ created_at              │
└───────────┬─────────────┘         └─────────────────────────┘
            │
            │ N:M (through rides)
            │
┌───────────┴─────────────┐
│        rides            │
├─────────────────────────┤
│ id (PK)                 │
│ user_id (FK) ───────────┼────────▶ users.id
│ driver_id (FK) ─────────┼────────▶ drivers.id
│ pickup_latitude         │
│ pickup_longitude        │
│ dropoff_latitude        │
│ dropoff_longitude       │
│ pickup_address          │
│ dropoff_address         │
│ status                  │
│ fare                    │
│ distance_km             │
│ duration_minutes        │
│ requested_at            │
│ started_at              │
│ completed_at            │
└───────────┬─────────────┘
            │
            │ 1:1
            │
┌───────────┴─────────────┐         ┌─────────────────────────┐
│       payments          │         │        wallets          │
├─────────────────────────┤         ├─────────────────────────┤
│ id (PK)                 │    N:1  │ id (PK)                 │
│ ride_id (FK)            │         │ user_id (FK) ───────────┼────▶ users.id
│ user_id (FK)            │         │ balance                 │
│ wallet_id (FK) ─────────┼────────▶│ currency                │
│ amount                  │         │ created_at              │
│ method (WALLET)         │         │ updated_at              │
│ status                  │         └─────────────────────────┘
│ transaction_id          │
│ created_at              │
└─────────────────────────┘

┌─────────────────────────┐
│     notifications       │
├─────────────────────────┤
│ id (PK)                 │
│ user_id (FK) ───────────┼────────▶ users.id
│ type (EMAIL/SMS/PUSH)   │
│ channel                 │
│ message                 │
│ status (SENT/FAILED)    │
│ sent_at                 │
└─────────────────────────┘
```

---

### API Design Principles

#### RESTful API Structure

```
/api/v1/
├── users/
│   ├── POST   /register
│   ├── POST   /login
│   ├── GET    /{id}
│   ├── PUT    /{id}
│   └── DELETE /{id}
├── drivers/
│   ├── POST   /register
│   ├── GET    /{id}
│   ├── PUT    /{id}/status
│   ├── POST   /{id}/location
│   └── GET    /nearby?lat={lat}&lon={lon}&radius={radius}
├── rides/
│   ├── POST   /request
│   ├── POST   /{id}/accept
│   ├── PUT    /{id}/start
│   ├── PUT    /{id}/complete
│   ├── POST   /{id}/cancel
│   ├── GET    /{id}
│   └── GET    /history?userId={userId}
├── payments/
│   ├── POST   /process
│   ├── GET    /{id}
│   └── POST   /refund
└── wallets/
    ├── GET    /{userId}
    ├── POST   /{userId}/add-balance
    └── GET    /{userId}/transactions
```

#### WebSocket Events

```
Client → Server:
- driver-status: { online: boolean }
- driver-location: { latitude, longitude }
- join-ride: { rideId }
- leave-ride: { rideId }

Server → Client:
- ride-request: { rideId, pickup, dropoff, fare }
- ride-accepted: { rideId, driverId, driver }
- ride-started: { rideId }
- driver-location-update: { latitude, longitude, eta }
- ride-completed: { rideId, fare }
- nearby-drivers: [{ driverId, location, rating }]
```

---

### Scalability Considerations

#### Horizontal Scaling

```
┌──────────────────────────────────────────────────────────┐
│              Load Balancer (Nginx/ALB)                   │
└────────────────────┬─────────────────────────────────────┘
                     │
        ┌────────────┼────────────┐
        │            │            │
┌───────▼──────┐ ┌──▼─────────┐ ┌▼────────────┐
│ Ride Service │ │Ride Service│ │Ride Service │
│  Instance 1  │ │ Instance 2 │ │ Instance 3  │
└──────────────┘ └────────────┘ └─────────────┘
        │            │            │
        └────────────┼────────────┘
                     │
        ┌────────────▼────────────┐
        │   Shared PostgreSQL     │
        │   Shared Redis Cache    │
        └─────────────────────────┘
```

#### Caching Strategy

```
Request Flow:
1. Client → Service
2. Service checks Redis cache
3. If cache HIT → return cached data
4. If cache MISS → query database
5. Store result in cache with TTL
6. Return data to client

Cache Keys:
- driver:location:{driverId} → TTL: 30s
- nearby:drivers:{lat}:{lon}:{radius} → TTL: 10s
- user:session:{userId} → TTL: 7 days
- ride:details:{rideId} → TTL: 5 minutes
```

---

### Security Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Security Layers                       │
├─────────────────────────────────────────────────────────┤
│                                                           │
│  1. EDGE SECURITY (Controller Layer)                    │
│     ├─ Input Validation (@Valid, @Validated)            │
│     ├─ Rate Limiting (Redis-based)                      │
│     └─ CORS Configuration                               │
│                                                           │
│  2. AUTHENTICATION                                       │
│     ├─ JWT Token Validation                             │
│     ├─ Refresh Token Mechanism                          │
│     └─ Role-Based Access Control (RBAC)                 │
│                                                           │
│  3. AUTHORIZATION                                        │
│     ├─ @PreAuthorize annotations                        │
│     ├─ Method-level security                            │
│     └─ Resource ownership validation                    │
│                                                           │
│  4. DATA SECURITY                                        │
│     ├─ Password hashing (BCrypt)                        │
│     ├─ Sensitive data encryption                        │
│     └─ SQL injection prevention (JPA)                   │
│                                                           │
│  5. NETWORK SECURITY                                     │
│     ├─ HTTPS/TLS encryption                             │
│     ├─ VPC isolation (production)                       │
│     └─ Security Groups                                  │
│                                                           │
└─────────────────────────────────────────────────────────┘
```

---

### Performance Optimization

#### Database Indexing Strategy

```sql
-- Users table
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_phone ON users(phone);
CREATE INDEX idx_users_role ON users(role);

-- Drivers table
CREATE INDEX idx_drivers_user_id ON drivers(user_id);
CREATE INDEX idx_drivers_status ON drivers(status);

-- Rides table
CREATE INDEX idx_rides_user_id ON rides(user_id);
CREATE INDEX idx_rides_driver_id ON rides(driver_id);
CREATE INDEX idx_rides_status ON rides(status);
CREATE INDEX idx_rides_created_at ON rides(requested_at);

-- Composite indexes for common queries
CREATE INDEX idx_rides_user_status ON rides(user_id, status);
CREATE INDEX idx_rides_driver_status ON rides(driver_id, status);

-- Geospatial index for location queries (PostGIS)
CREATE INDEX idx_drivers_location ON driver_locations 
  USING GIST(location);
```

#### Connection Pooling

```yaml
# application.yml
spring:
  datasource:
    hikari:
      maximum-pool-size: 20
      minimum-idle: 5
      connection-timeout: 30000
      idle-timeout: 600000
      max-lifetime: 1800000
```

---

### Monitoring & Observability

#### Key Metrics to Track

```
Application Metrics:
├─ Request Rate (requests/second)
├─ Response Time (p50, p95, p99)
├─ Error Rate (4xx, 5xx)
├─ Active Rides Count
├─ Online Drivers Count
└─ Wallet Balance Changes

Infrastructure Metrics:
├─ CPU Usage (%)
├─ Memory Usage (%)
├─ Database Connections (active/idle)
├─ Redis Cache Hit Rate (%)
└─ Network I/O (bytes/sec)

Business Metrics:
├─ Rides Completed (per hour/day)
├─ Average Ride Duration
├─ Average Fare
├─ Driver Earnings
└─ User Registrations
```

---

## System Architecture

### Multi-Module Structure

```
uber-backend/
├── uber-core/              # Shared models, exceptions, constants
├── uber-user-service/      # User management
├── uber-driver-service/    # Driver management
├── uber-ride-service/      # Ride booking & matching
├── uber-payment-service/   # Payment processing
├── uber-notification-service/ # Notifications (SMS, Email, Push)
└── uber-gateway/           # API Gateway (optional)
```

### Layered Architecture (Per Module)

```
src/main/java/
├── controller/     # REST endpoints (Edge validation)
├── service/        # Business logic
├── repository/     # Data access layer
├── model/
│   ├── entity/     # JPA entities
│   └── dto/        # Data Transfer Objects
├── mapper/         # MapStruct interfaces
├── config/         # Configuration classes
├── exception/      # Custom exceptions
└── constants/      # Domain-specific constants
```

---

## Core Modules & Features

### 1. User Service

**Responsibilities:**
- User registration and authentication
- Profile management
- User preferences

**Key Entities:**
- `User` (id, name, email, phone, password, role, createdAt, updatedAt)
- `UserProfile` (userId, address, profilePicture, preferences)

**API Endpoints:**
- `POST /api/v1/users/register` - Register new user
- `POST /api/v1/users/login` - User login
- `GET /api/v1/users/{id}` - Get user profile
- `PUT /api/v1/users/{id}` - Update user profile
- `DELETE /api/v1/users/{id}` - Deactivate account

---

### 2. Driver Service

**Responsibilities:**
- Driver registration and verification
- Driver profile management
- Vehicle management
- Driver availability status



**Key Entities:**
- `Driver` (id, userId, licenseNumber, rating, status, createdAt)
- `Vehicle` (id, driverId, make, model, year, plateNumber, color)
- `DriverLocation` (driverId, latitude, longitude, lastUpdated)

**API Endpoints:**
- `POST /api/v1/drivers/register` - Register as driver
- `GET /api/v1/drivers/{id}` - Get driver details
- `PUT /api/v1/drivers/{id}/status` - Update availability
- `POST /api/v1/drivers/{id}/location` - Update location
- `GET /api/v1/drivers/nearby` - Find nearby drivers

---

### 3. Ride Service

**Responsibilities:**
- Ride booking and matching
- Ride tracking
- Ride history
- Fare calculation

**Key Entities:**
- `Ride` (id, userId, driverId, pickupLocation, dropoffLocation, status, fare, createdAt)
- `RideRequest` (id, userId, pickupLocation, dropoffLocation, requestedAt)
- `RideTracking` (rideId, currentLocation, estimatedArrival)

**API Endpoints:**
- `POST /api/v1/rides/request` - Request a ride
- `POST /api/v1/rides/{id}/accept` - Driver accepts ride
- `PUT /api/v1/rides/{id}/start` - Start ride
- `PUT /api/v1/rides/{id}/complete` - Complete ride
- `GET /api/v1/rides/{id}` - Get ride details
- `GET /api/v1/rides/history` - Get ride history
- `POST /api/v1/rides/{id}/cancel` - Cancel ride

---

### 4. Payment Service

**Responsibilities:**
- Payment processing (using dummy wallet balance)
- Wallet management
- Transaction history
- Refunds

> **Note:** This implementation uses a **dummy wallet system** for demonstration purposes. 
> No real payment gateway integration. Each user has a virtual wallet with dummy balance.

**Key Entities:**
- `Payment` (id, rideId, userId, amount, method, status, transactionId, createdAt)
- `Wallet` (id, userId, balance, currency, createdAt, updatedAt)
- `Transaction` (id, walletId, type, amount, description, createdAt)

**Dummy Wallet Features:**
- Initial balance: $1000 (dummy money)
- Deduct fare after ride completion
- Add balance manually (for testing)
- Transaction history tracking

**API Endpoints:**
- `POST /api/v1/payments/process` - Process payment from wallet
- `GET /api/v1/payments/{id}` - Get payment details
- `GET /api/v1/wallets/{userId}` - Get wallet balance
- `POST /api/v1/wallets/{userId}/add-balance` - Add dummy balance
- `GET /api/v1/wallets/{userId}/transactions` - Get transaction history
- `POST /api/v1/payments/refund` - Process refund to wallet

**Example Implementation:**
```java
@Service
@RequiredArgsConstructor
@Transactional(readOnly = true)
public class WalletService {
    
    private final WalletRepository walletRepository;
    private final TransactionRepository transactionRepository;
    
    @Transactional
    public Payment processPayment(Long userId, BigDecimal amount, String description) {
        Wallet wallet = walletRepository.findByUserId(userId)
            .orElseThrow(() -> new ResourceNotFoundException("Wallet not found"));
        
        if (wallet.getBalance().compareTo(amount) < 0) {
            throw new InsufficientBalanceException("Insufficient wallet balance");
        }
        
        // Deduct amount
        wallet.setBalance(wallet.getBalance().subtract(amount));
        walletRepository.save(wallet);
        
        // Record transaction
        Transaction transaction = Transaction.builder()
            .walletId(wallet.getId())
            .type(TransactionType.DEBIT)
            .amount(amount)
            .description(description)
            .build();
        transactionRepository.save(transaction);
        
        return createPaymentRecord(userId, amount, transaction.getId());
    }
}
```

---

### 5. Notification Service

**Responsibilities:**
- Send email notifications (self-hosted SMTP)
- Send SMS notifications (free tier only)
- Send push notifications (Firebase FCM - free)
- Notification preferences

> **Email Strategy:** Self-hosted SMTP server for complete control and zero cost.
> **SMS Strategy:** Use free tier of Twilio (limited messages) or skip for MVP.
> **Push Notifications:** Firebase Cloud Messaging (completely free).

**Key Entities:**
- `Notification` (id, userId, type, channel, message, status, sentAt)
- `NotificationPreference` (userId, smsEnabled, emailEnabled, pushEnabled)
- `EmailTemplate` (id, name, subject, body, variables)

**API Endpoints:**
- `POST /api/v1/notifications/send` - Send notification
- `GET /api/v1/notifications/{userId}` - Get user notifications
- `PUT /api/v1/notifications/preferences` - Update preferences
- `POST /api/v1/notifications/email` - Send email notification
- `POST /api/v1/notifications/push` - Send push notification

**Self-Hosted SMTP Configuration:**

```yaml
# application.yml
spring:
  mail:
    host: localhost  # Or your SMTP server
    port: 1025       # MailHog for dev, 587 for production
    username: ${SMTP_USERNAME:}
    password: ${SMTP_PASSWORD:}
    properties:
      mail:
        smtp:
          auth: true
          starttls:
            enable: true
            required: true
        transport:
          protocol: smtp
    default-encoding: UTF-8

notification:
  email:
    from: noreply@uber-clone.com
    from-name: Uber Clone
  sms:
    enabled: false  # Set to true if using Twilio free tier
    twilio:
      account-sid: ${TWILIO_ACCOUNT_SID:}
      auth-token: ${TWILIO_AUTH_TOKEN:}
      from-number: ${TWILIO_FROM_NUMBER:}
  push:
    firebase:
      credentials-path: ${FIREBASE_CREDENTIALS_PATH:}
```

**Email Service Implementation:**
```java
@Service
@RequiredArgsConstructor
@Slf4j
public class EmailService {
    
    private final JavaMailSender mailSender;
    
    @Value("${notification.email.from}")
    private String fromEmail;
    
    @Value("${notification.email.from-name}")
    private String fromName;
    
    public void sendEmail(String to, String subject, String body) {
        try {
            MimeMessage message = mailSender.createMimeMessage();
            MimeMessageHelper helper = new MimeMessageHelper(message, true, "UTF-8");
            
            helper.setFrom(new InternetAddress(fromEmail, fromName));
            helper.setTo(to);
            helper.setSubject(subject);
            helper.setText(body, true); // true = HTML
            
            mailSender.send(message);
            log.info("Email sent successfully to: {}", to);
        } catch (Exception e) {
            log.error("Failed to send email to: {}", to, e);
            throw new EmailSendException("Failed to send email", e);
        }
    }
    
    public void sendRideConfirmation(String email, RideDetails ride) {
        String subject = "Ride Confirmed - Uber Clone";
        String body = buildRideConfirmationEmail(ride);
        sendEmail(email, subject, body);
    }
}
```

**For Development:** Use **MailHog** (included in docker-compose.yml)
- SMTP Server: localhost:1025
- Web UI: http://localhost:8025
- Captures all emails without sending them

**For Production:** Options for self-hosted SMTP:
1. **Postfix** on your server (completely free)
2. **Docker Mail Server** (docker-mailserver/docker-mailserver)
3. **Mailu** (full-featured mail server in Docker)

---

## Database Schema Design

### Core Tables

#### users
```sql
CREATE TABLE users (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(20) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL, -- RIDER, DRIVER, ADMIN
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### drivers
```sql
CREATE TABLE drivers (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT REFERENCES users(id),
    license_number VARCHAR(50) UNIQUE NOT NULL,
    rating DECIMAL(3,2) DEFAULT 5.0,
    total_rides INTEGER DEFAULT 0,
    status VARCHAR(20) DEFAULT 'OFFLINE', -- ONLINE, OFFLINE, ON_RIDE
    is_verified BOOLEAN DEFAULT false,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### rides
```sql
CREATE TABLE rides (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT REFERENCES users(id),
    driver_id BIGINT REFERENCES drivers(id),
    pickup_latitude DECIMAL(10,8) NOT NULL,
    pickup_longitude DECIMAL(11,8) NOT NULL,
    dropoff_latitude DECIMAL(10,8) NOT NULL,
    dropoff_longitude DECIMAL(11,8) NOT NULL,
    pickup_address VARCHAR(255),
    dropoff_address VARCHAR(255),
    status VARCHAR(20) NOT NULL, -- REQUESTED, ACCEPTED, IN_PROGRESS, COMPLETED, CANCELLED
    fare DECIMAL(10,2),
    distance_km DECIMAL(10,2),
    duration_minutes INTEGER,
    requested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    started_at TIMESTAMP,
    completed_at TIMESTAMP
);
```

---

## Security Implementation

### Authentication & Authorization

**JWT-based Authentication:**
- Access Token (short-lived, 15 minutes)
- Refresh Token (long-lived, 7 days)
- Token stored in HTTP-only cookies

**Security Configuration:**
```java
@Configuration
@EnableWebSecurity
@RequiredArgsConstructor
public class SecurityConfig {
    
    private final JwtAuthenticationFilter jwtAuthFilter;
    
    @Bean
    public SecurityFilterChain securityFilterChain(HttpSecurity http) {
        return http
            .csrf(csrf -> csrf.disable())
            .authorizeHttpRequests(auth -> auth
                .requestMatchers("/api/v1/users/register", "/api/v1/users/login").permitAll()
                .requestMatchers("/api/v1/admin/**").hasRole("ADMIN")
                .requestMatchers("/api/v1/drivers/**").hasAnyRole("DRIVER", "ADMIN")
                .anyRequest().authenticated()
            )
            .sessionManagement(session -> session
                .sessionCreationPolicy(SessionCreationPolicy.STATELESS)
            )
            .addFilterBefore(jwtAuthFilter, UsernamePasswordAuthenticationFilter.class)
            .build();
    }
}
```

### Input Validation (Edge Security)

All controllers must validate inputs using Bean Validation:

```java
@RestController
@RequestMapping("/api/v1/rides")
@RequiredArgsConstructor
@Validated
public class RideController {
    
    @PostMapping("/request")
    public ResponseEntity<RideResponseDto> requestRide(
        @Valid @RequestBody RideRequestDto request
    ) {
        // Validation happens at the edge
        // Business logic receives clean data
    }
}
```

---

## Real-Time Features

### WebSocket Configuration

**Use Cases:**
- Real-time location tracking
- Ride status updates
- Driver-rider messaging

**Implementation:**
```java
@Configuration
@EnableWebSocketMessageBroker
public class WebSocketConfig implements WebSocketMessageBrokerConfigurer {
    
    @Override
    public void configureMessageBroker(MessageBrokerRegistry config) {
        config.enableSimpleBroker("/topic", "/queue");
        config.setApplicationDestinationPrefixes("/app");
    }
    
    @Override
    public void registerStompEndpoints(StompEndpointRegistry registry) {
        registry.addEndpoint("/ws").setAllowedOrigins("*").withSockJS();
    }
}
```

---

## Caching Strategy

### Redis Integration

**Cache Layers:**
1. **Driver Locations** - TTL: 30 seconds
2. **Nearby Drivers** - TTL: 10 seconds
3. **User Sessions** - TTL: 7 days
4. **Ride Details** - TTL: 5 minutes

**Example:**
```java
@Service
@RequiredArgsConstructor
public class DriverLocationService {
    
    private final RedisTemplate<String, DriverLocation> redisTemplate;
    
    @Cacheable(value = "driver-locations", key = "#driverId")
    public DriverLocation getDriverLocation(Long driverId) {
        // Fetch from cache or database
    }
    
    @CachePut(value = "driver-locations", key = "#location.driverId")
    public DriverLocation updateLocation(DriverLocation location) {
        // Update cache and database
    }
}
```

---

## Error Handling

### Global Exception Handler

```java
@RestControllerAdvice
@Slf4j
public class GlobalExceptionHandler {
    
    @ExceptionHandler(ResourceNotFoundException.class)
    public ResponseEntity<ErrorResponse> handleResourceNotFound(
        ResourceNotFoundException ex,
        WebRequest request
    ) {
        log.error("Resource not found", ex);
        ErrorResponse error = ErrorResponse.builder()
            .timestamp(LocalDateTime.now())
            .message(ex.getMessage())
            .path(request.getDescription(false))
            .build();
        return ResponseEntity.status(HttpStatus.NOT_FOUND).body(error);
    }
    
    @ExceptionHandler(Exception.class)
    public ResponseEntity<ErrorResponse> handleGlobalException(
        Exception ex,
        WebRequest request
    ) {
        log.error("Unexpected error occurred", ex); // Full stack trace
        ErrorResponse error = ErrorResponse.builder()
            .timestamp(LocalDateTime.now())
            .message("Internal server error")
            .path(request.getDescription(false))
            .build();
        return ResponseEntity.status(HttpStatus.INTERNAL_SERVER_ERROR).body(error);
    }
}
```

---

## Testing Strategy

### Test Coverage Goals: 95-100%

**Test Pyramid:**
1. **Unit Tests** - Service layer, utilities, mappers
2. **Integration Tests** - Repository layer with Testcontainers
3. **API Tests** - Controller endpoints with MockMvc
4. **E2E Tests** - Complete user flows

**Example Unit Test:**
```java
@ExtendWith(MockitoExtension.class)
class RideServiceTest {
    
    @Mock
    private RideRepository rideRepository;
    
    @Mock
    private RideMapper rideMapper;
    
    @InjectMocks
    private RideService rideService;
    
    @Test
    void shouldRequestRide_WhenValidRequest() {
        // Given
        RideRequestDto request = createValidRequest();
        Ride ride = createRide();
        
        when(rideMapper.toEntity(request)).thenReturn(ride);
        when(rideRepository.save(ride)).thenReturn(ride);
        
        // When
        RideResponseDto response = rideService.requestRide(request);
        
        // Then
        assertNotNull(response);
        verify(rideRepository).save(ride);
    }
}
```

---

## Observability & Monitoring

### Prometheus + Grafana Integration (FREE)

**Why Prometheus + Grafana?**
- ✅ **100% Free** - Open-source, no licensing costs
- ✅ **Self-hosted** - Full control over your data
- ✅ **Industry standard** - Used by major companies
- ✅ **Rich ecosystem** - Extensive community support
- ✅ **Powerful querying** - PromQL for complex metrics

**Dependencies:**

Add to `pom.xml`:
```xml
<dependencies>
    <!-- Spring Boot Actuator -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-actuator</artifactId>
    </dependency>
    
    <!-- Micrometer Prometheus Registry -->
    <dependency>
        <groupId>io.micrometer</groupId>
        <artifactId>micrometer-registry-prometheus</artifactId>
    </dependency>
</dependencies>
```

**Configuration:**
```yaml
# application.yml
management:
  endpoints:
    web:
      exposure:
        include: health,info,metrics,prometheus
      base-path: /actuator
  endpoint:
    health:
      show-details: always
    metrics:
      enabled: true
    prometheus:
      enabled: true
  metrics:
    export:
      prometheus:
        enabled: true
    distribution:
      percentiles-histogram:
        http.server.requests: true
    tags:
      application: ${spring.application.name}
      environment: ${spring.profiles.active}
```

**Custom Metrics Example:**
```java
@Service
@RequiredArgsConstructor
public class RideService {
    
    private final MeterRegistry meterRegistry;
    private final RideRepository rideRepository;
    
    public Ride requestRide(RideRequestDto request) {
        // Increment counter
        meterRegistry.counter("rides.requested", 
            "ride_type", request.getRideType()).increment();
        
        // Record timer
        return Timer.sample(meterRegistry)
            .record(() -> {
                Ride ride = createRide(request);
                return rideRepository.save(ride);
            });
    }
}
```

**Correlation ID Propagation:**
```java
@Component
public class CorrelationIdFilter extends OncePerRequestFilter {
    
    @Override
    protected void doFilterInternal(
        HttpServletRequest request,
        HttpServletResponse response,
        FilterChain filterChain
    ) throws ServletException, IOException {
        String correlationId = request.getHeader("X-Correlation-ID");
        if (correlationId == null) {
            correlationId = UUID.randomUUID().toString();
        }
        MDC.put("correlationId", correlationId);
        response.setHeader("X-Correlation-ID", correlationId);
        
        try {
            filterChain.doFilter(request, response);
        } finally {
            MDC.clear();
        }
    }
}
```

**Prometheus Scrape Configuration:**

See `DEPLOYMENT.md` for complete Prometheus and Grafana setup with Docker Compose.

**Key Metrics to Monitor:**
- `http_server_requests_seconds_count` - Request count
- `http_server_requests_seconds_sum` - Total request time
- `jvm_memory_used_bytes` - JVM memory usage
- `jvm_threads_live_threads` - Active threads
- `rides_requested_total` - Custom ride metrics
- `database_connections_active` - Database connections

---

## Configuration Management

### Application Properties (YAML)

```yaml
# application.yml
spring:
  application:
    name: uber-backend
  
  datasource:
    url: jdbc:postgresql://localhost:5432/uber_db
    username: ${DB_USERNAME}
    password: ${DB_PASSWORD}
    driver-class-name: org.postgresql.Driver
  
  jpa:
    hibernate:
      ddl-auto: validate
    show-sql: false
    properties:
      hibernate:
        format_sql: true
        dialect: org.hibernate.dialect.PostgreSQLDialect
  
  data:
    redis:
      host: localhost
      port: 6379
      password: ${REDIS_PASSWORD}
  
  security:
    jwt:
      secret-key: ${JWT_SECRET_KEY}
      access-token-expiration: 900000  # 15 minutes
      refresh-token-expiration: 604800000  # 7 days

server:
  port: 8080
  servlet:
    context-path: /api

logging:
  level:
    root: INFO
    com.uber: DEBUG
  pattern:
    console: "%d{yyyy-MM-dd HH:mm:ss} [%thread] %-5level %logger{36} [%X{correlationId}] - %msg%n"
```

---

## Development Workflow

### Phase 1: Foundation (Week 1-2)
- [ ] Set up multi-module Maven project
- [ ] Configure Spring Boot with Java 21
- [ ] Set up PostgreSQL and Redis
- [ ] Implement core module (shared models, exceptions)
- [ ] Configure security and JWT authentication
- [ ] Set up logging and monitoring

### Phase 2: Core Services (Week 3-4)
- [ ] Implement User Service
- [ ] Implement Driver Service
- [ ] Set up MapStruct mappers
- [ ] Write unit tests (95%+ coverage)
- [ ] Set up integration tests with Testcontainers

### Phase 3: Ride Management (Week 5-6)
- [ ] Implement Ride Service
- [ ] Implement ride matching algorithm
- [ ] Add WebSocket for real-time updates
- [ ] Implement location tracking
- [ ] Add Redis caching

### Phase 4: Payment & Notifications (Week 7-8)
- [ ] Implement Payment Service
- [ ] Integrate payment gateway
- [ ] Implement Notification Service
- [ ] Add email/SMS providers
- [ ] Complete API documentation

### Phase 5: Testing & Deployment (Week 9-10)
- [ ] Complete E2E testing
- [ ] Performance testing and optimization
- [ ] Security audit
- [ ] Deploy to staging
- [ ] Production deployment

---

## API Documentation

### Swagger/OpenAPI Configuration

```java
@Configuration
public class OpenApiConfig {
    
    @Bean
    public OpenAPI customOpenAPI() {
        return new OpenAPI()
            .info(new Info()
                .title("Uber Clone API")
                .version("1.0")
                .description("REST API for Uber-like ride-hailing application")
                .contact(new Contact()
                    .name("Development Team")
                    .email("dev@uber-clone.com")))
            .addSecurityItem(new SecurityRequirement().addList("bearerAuth"))
            .components(new Components()
                .addSecuritySchemes("bearerAuth",
                    new SecurityScheme()
                        .type(SecurityScheme.Type.HTTP)
                        .scheme("bearer")
                        .bearerFormat("JWT")));
    }
}
```

Access Swagger UI at: `http://localhost:8080/api/swagger-ui.html`

---

## Best Practices Checklist

- [x] Use Java 21+ with Virtual Threads
- [x] Leverage Stream API over legacy loops
- [x] Use `@RequiredArgsConstructor` with `final` fields for DI
- [x] Never return `@Entity` objects in API responses (use DTOs)
- [x] Use `@Transactional(readOnly = true)` by default
- [x] Validate inputs at Controller level (Edge Security)
- [x] Use MapStruct for object mapping
- [x] Log full stack traces for errors
- [x] Use YAML for configuration
- [x] Aim for 95-100% test coverage
- [x] Use specific exceptions, never raw `RuntimeException`
- [x] Keep methods short and atomic
- [x] Use New Relic for distributed tracing
- [x] Define constants in dedicated classes
- [x] Document architectural decisions with ADRs

---

## Next Steps

1. Review this plan and provide feedback
2. Set up development environment
3. Initialize multi-module Maven project
4. Begin Phase 1 implementation
5. Schedule regular code reviews

---

**Note to Dev:** This architecture follows a microservices-ready modular monolith approach. Each module can be extracted into a separate microservice in the future if needed. The use of Virtual Threads ensures high throughput for I/O-bound operations like database queries and external API calls. All design decisions prioritize maintainability, testability, and scalability.
