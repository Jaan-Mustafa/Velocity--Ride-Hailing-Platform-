# 🚀 VeloCity - Complete Execution Plan

## Document Information

**Project**: VeloCity - Ride-Hailing Application  
**Version**: 1.0.0  
**Created**: 2026-02-01  
**Status**: Active  
**Purpose**: Step-by-step implementation guide for building VeloCity from scratch

---

## 📋 Executive Summary

This execution plan provides a **detailed, actionable roadmap** for implementing VeloCity, a production-grade ride-hailing application. The plan follows a **backend-first approach** to establish stable APIs before frontend development.

### 🎯 Strategic Recommendation: **START WITH BACKEND FIRST**

**Why Backend First?**

1. ✅ **API Contract Definition**: Backend defines the contracts that frontend consumes
2. ✅ **Business Logic Foundation**: Core logic (matching, pricing, payments) must be solid first
3. ✅ **Data Models**: Database schemas and entities need to be established early
4. ✅ **Independent Testing**: Backend APIs can be tested without UI using Postman/Insomnia
5. ✅ **Parallel Development**: Once APIs are stable, teams can work in parallel
6. ✅ **Reduced Rework**: Stable backend means less frontend refactoring

### Development Flow

```mermaid
graph LR
    A[Backend Core] --> B[API Stabilization]
    B --> C[Frontend Development]
    C --> D[Integration]
    D --> E[Testing]
    E --> F[Production]
```

### Timeline Overview

| Phase | Focus | Duration | Deliverable |
|-------|-------|----------|-------------|
| **1-2** | Backend Foundation | Week 1-2 | Infrastructure + Database |
| **3-5** | Backend Core Features | Week 3-5 | User, Driver, Ride APIs |
| **6-7** | Backend Advanced | Week 6-7 | Payment, Notifications, Gateway |
| **8** | Backend Testing | Week 8 | Tests + Documentation |
| **9** | Frontend Foundation | Week 9 | React Setup + Architecture |
| **10-11** | Frontend Core | Week 10-11 | Auth + Ride Booking UI |
| **12-13** | Frontend Advanced | Week 12-13 | Maps + Status Polling + Polish |
| **14** | Integration Testing | Week 14 | E2E Tests |
| **15** | Production Launch | Week 15 | Deployment + Monitoring |

---

## 🏗️ BACKEND DEVELOPMENT (Weeks 1-8)

---

## 🎯 Phase 1: Backend Foundation - Core Services Setup

**Duration**: 3-4 days  
**Goal**: Set up project structure, build system, and core infrastructure

### 1.1 Verify Project Structure

```
backend/
├── pom.xml                          # Parent POM
├── velocity-core/                   # Shared utilities
├── velocity-gateway/                # API Gateway
├── velocity-user-service/           # User management
├── velocity-driver-service/         # Driver management
├── velocity-ride-service/           # Ride operations
├── velocity-payment-service/        # Payment processing
└── velocity-notification-service/   # Notifications
```

**Tasks**:
- [ ] Update parent [`pom.xml`](backend/pom.xml) with Java 21 and Spring Boot 3.2.x
- [ ] Configure dependency management for all modules
- [ ] Add common dependencies: Lombok, MapStruct, Validation
- [ ] Set up Maven build profiles (dev, test, prod)

### 1.2 Core Module - Shared Components

**Location**: [`backend/velocity-core/src/main/java/com/velocity/core/`](backend/velocity-core/src/main/java/com/velocity/core/)

Create:
- [ ] `constants/ErrorCodes.java` - Standardized error codes
- [ ] `dto/ApiResponse.java` - Wrapper for all API responses
- [ ] `dto/ErrorResponse.java` - Error response structure
- [ ] `dto/PageResponse.java` - Paginated response wrapper
- [ ] `exception/ValidationException.java` - Custom validation exception
- [ ] `exception/UnauthorizedException.java` - Auth exception
- [ ] `exception/BusinessException.java` - Business logic exception
- [ ] `util/DateTimeUtil.java` - Date/time utilities
- [ ] `util/DistanceCalculator.java` - Haversine formula for distance
- [ ] `util/PriceCalculator.java` - Fare calculation logic

### 1.3 Docker Compose Infrastructure

**File**: `backend/docker-compose.yml`

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15-alpine
    container_name: velocity-postgres
    environment:
      POSTGRES_DB: velocity_db
      POSTGRES_USER: velocity_user
      POSTGRES_PASSWORD: velocity_pass
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U velocity_user"]
      interval: 10s
      timeout: 5s
      retries: 5

  redis:
    image: redis:7-alpine
    container_name: velocity-redis
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 3s
      retries: 5

  prometheus:
    image: prom/prometheus:latest
    container_name: velocity-prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus_data:/prometheus

  grafana:
    image: grafana/grafana:latest
    container_name: velocity-grafana
    ports:
      - "3001:3000"
    environment:
      GF_SECURITY_ADMIN_PASSWORD: admin
    volumes:
      - grafana_data:/var/lib/grafana

  mailhog:
    image: mailhog/mailhog:latest
    container_name: velocity-mailhog
    ports:
      - "1025:1025"  # SMTP
      - "8025:8025"  # Web UI

volumes:
  postgres_data:
  redis_data:
  prometheus_data:
  grafana_data:
```

**Tasks**:
- [ ] Create `docker-compose.yml`
- [ ] Create `monitoring/prometheus.yml` configuration
- [ ] Test: `docker-compose up -d`
- [ ] Verify all services: `docker-compose ps`

### 1.4 Service Configuration Template

Create `application.yml` for each service:

```yaml
spring:
  application:
    name: velocity-{service-name}
  
  datasource:
    url: jdbc:postgresql://localhost:5432/velocity_db
    username: ${DB_USERNAME:velocity_user}
    password: ${DB_PASSWORD:velocity_pass}
    driver-class-name: org.postgresql.Driver
    hikari:
      maximum-pool-size: 20
      minimum-idle: 5
      connection-timeout: 30000

  jpa:
    hibernate:
      ddl-auto: validate
    show-sql: false
    properties:
      hibernate:
        dialect: org.hibernate.dialect.PostgreSQLDialect

  data:
    redis:
      host: localhost
      port: 6379

  threads:
    virtual:
      enabled: true

server:
  port: 808X  # 8081-8085 for services

management:
  endpoints:
    web:
      exposure:
        include: health,info,metrics,prometheus
```

### Deliverables ✅

- Multi-module Maven project configured
- Core module with shared utilities
- Docker Compose with all infrastructure
- Configuration templates ready
- Build system working: `mvn clean install`

---

## 🎯 Phase 2: Backend Foundation - Database & Infrastructure

**Duration**: 3-4 days  
**Goal**: Set up database schemas, migrations, and caching layer

### 2.1 Flyway Migrations

**User Service** - `V1__create_users_table.sql`:
```sql
CREATE TABLE users (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(20) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('RIDER', 'DRIVER', 'ADMIN')),
    is_active BOOLEAN DEFAULT true,
    is_verified BOOLEAN DEFAULT false,
    profile_image_url VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_phone ON users(phone);
CREATE INDEX idx_users_role ON users(role);
```

**Driver Service** - `V1__create_drivers_table.sql`:
```sql
CREATE TABLE drivers (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT UNIQUE NOT NULL,
    license_number VARCHAR(50) UNIQUE NOT NULL,
    vehicle_type VARCHAR(20) NOT NULL,
    vehicle_model VARCHAR(100) NOT NULL,
    vehicle_number VARCHAR(20) UNIQUE NOT NULL,
    is_available BOOLEAN DEFAULT false,
    rating DECIMAL(3,2) DEFAULT 5.00,
    total_rides INTEGER DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE driver_locations (
    driver_id BIGINT PRIMARY KEY REFERENCES drivers(id),
    latitude DECIMAL(10,8) NOT NULL,
    longitude DECIMAL(11,8) NOT NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

**Ride Service** - `V1__create_rides_table.sql`:
```sql
CREATE TABLE rides (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL,
    driver_id BIGINT,
    pickup_latitude DECIMAL(10,8) NOT NULL,
    pickup_longitude DECIMAL(11,8) NOT NULL,
    dropoff_latitude DECIMAL(10,8) NOT NULL,
    dropoff_longitude DECIMAL(11,8) NOT NULL,
    pickup_address VARCHAR(255),
    dropoff_address VARCHAR(255),
    status VARCHAR(20) NOT NULL,
    vehicle_type VARCHAR(20) NOT NULL,
    fare DECIMAL(10,2),
    distance_km DECIMAL(10,2),
    requested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_rides_user_id ON rides(user_id);
CREATE INDEX idx_rides_status ON rides(status);
```

**Payment Service** - `V1__create_payments_table.sql`:
```sql
CREATE TABLE wallets (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT UNIQUE NOT NULL,
    balance DECIMAL(10,2) DEFAULT 0.00,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE transactions (
    id BIGSERIAL PRIMARY KEY,
    wallet_id BIGINT NOT NULL REFERENCES wallets(id),
    ride_id BIGINT,
    type VARCHAR(20) NOT NULL,
    amount DECIMAL(10,2) NOT NULL,
    balance_after DECIMAL(10,2) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 2.2 JPA Entities

Create entity classes for each service. Example structure:

```java
@Entity
@Table(name = "users")
@Data
@NoArgsConstructor
@AllArgsConstructor
public class User {
    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;
    
    @Column(nullable = false)
    private String name;
    
    @Column(nullable = false, unique = true)
    private String email;
    
    @Enumerated(EnumType.STRING)
    private UserRole role;
    
    @CreatedDate
    private LocalDateTime createdAt;
}
```

### 2.3 Redis Configuration

```java
@Configuration
@EnableCaching
public class RedisConfig {
    @Bean
    public RedisTemplate<String, Object> redisTemplate(
            RedisConnectionFactory connectionFactory) {
        RedisTemplate<String, Object> template = new RedisTemplate<>();
        template.setConnectionFactory(connectionFactory);
        template.setKeySerializer(new StringRedisSerializer());
        template.setValueSerializer(new GenericJackson2JsonRedisSerializer());
        return template;
    }
}
```

### Deliverables ✅

- Flyway migrations for all services
- JPA entities created
- Redis configuration
- Database indexes optimized
- Migrations applied: `mvn flyway:migrate`

---

## 🎯 Phase 3: Backend Core Features - User & Authentication

**Duration**: 4-5 days  
**Goal**: Implement user registration, login, and JWT authentication

### 3.1 User Registration & Login

**Endpoints**:
- `POST /api/users/register` - Register new user
- `POST /api/users/login` - Login and get JWT tokens
- `POST /api/users/refresh-token` - Refresh access token
- `GET /api/users/profile` - Get user profile (authenticated)
- `PUT /api/users/profile` - Update profile

### 3.2 JWT Implementation

**Components**:
- [ ] `JwtService.java` - Generate and validate JWT tokens
- [ ] `JwtAuthenticationFilter.java` - Filter to validate tokens
- [ ] `SecurityConfig.java` - Spring Security configuration
- [ ] `UserDetailsServiceImpl.java` - Load user for authentication

**Token Strategy**:
- Access Token: 15 minutes expiry
- Refresh Token: 7 days expiry
- Store refresh tokens in Redis with TTL

### 3.3 Security Features

- [ ] Password encryption with BCrypt
- [ ] JWT with HS256 algorithm
- [ ] CORS configuration for frontend
- [ ] Rate limiting on login endpoint
- [ ] Account lockout after failed attempts

### Deliverables ✅

- User registration working
- Login returns JWT tokens
- Token refresh mechanism
- Protected endpoints require authentication
- Password securely hashed

**Test with**:
```bash
# Register
curl -X POST http://localhost:8081/api/users/register \
  -H "Content-Type: application/json" \
  -d '{"name":"John","email":"john@test.com","phone":"9876543210","password":"pass123","role":"RIDER"}'

# Login
curl -X POST http://localhost:8081/api/users/login \
  -H "Content-Type: application/json" \
  -d '{"emailOrPhone":"john@test.com","password":"pass123"}'
```

---

## 🎯 Phase 4: Backend Core Features - Driver & Location Services

**Duration**: 4-5 days  
**Goal**: Implement driver management and real-time location tracking

### 4.1 Driver Management

**Endpoints**:
- `POST /api/drivers/register` - Register as driver
- `PUT /api/drivers/availability` - Toggle availability
- `POST /api/drivers/location` - Update location
- `GET /api/drivers/nearby` - Find nearby drivers
- `GET /api/drivers/profile` - Get driver profile

### 4.2 Redis Geospatial for Locations

**Implementation**:
```java
// Store driver location in Redis Geo
redisTemplate.opsForGeo().add(
    "driver:locations",
    new Point(longitude, latitude),
    driverId.toString()
);

// Find nearby drivers within 5km
Distance radius = new Distance(5, Metrics.KILOMETERS);
Circle area = new Circle(new Point(lon, lat), radius);
GeoResults results = redisTemplate.opsForGeo()
    .radius("driver:locations", area);
```

**Features**:
- [ ] Store driver locations in Redis Geo
- [ ] GEORADIUS query for nearby drivers
- [ ] Location TTL of 30 seconds (must update regularly)
- [ ] Filter by vehicle type
- [ ] Sort by distance

### 4.3 Driver Availability Management

- [ ] Mark driver as available/unavailable
- [ ] Store availability in Redis Set
- [ ] Remove location when unavailable
- [ ] Track online/offline status

### Deliverables ✅

- Driver registration working
- Location updates stored in Redis
- Nearby driver search functional
- Availability toggle working
- Location expires after 30s

---

## 🎯 Phase 5: Backend Core Features - Ride Matching & Booking ✅ COMPLETED

**Duration**: 5-6 days
**Status**: ✅ **COMPLETED** (2026-02-02)
**Goal**: Implement ride booking, matching algorithm, and ride lifecycle

### 5.1 Ride Booking Flow

**Endpoints**:
- `POST /api/rides/request` - Request a ride
- `POST /api/rides/{id}/accept` - Driver accepts ride
- `POST /api/rides/{id}/start` - Start ride
- `POST /api/rides/{id}/complete` - Complete ride
- `POST /api/rides/{id}/cancel` - Cancel ride
- `GET /api/rides/{id}` - Get ride details
- `GET /api/rides/history` - Get ride history

### 5.2 Ride Matching Algorithm

**Logic**:
```java
1. User requests ride with pickup/dropoff locations
2. Calculate fare based on distance
3. Find nearby available drivers (5km radius)
4. Filter by vehicle type
5. Sort by distance and rating
6. Send ride request to top 3 drivers
7. First driver to accept gets the ride
8. Update ride status to ACCEPTED
```

**Implementation**:
- [x] Calculate distance using Haversine formula
- [x] Calculate fare: Base fare + (Distance × Rate) + (Time × Rate)
- [x] Find nearby drivers using Redis GEORADIUS
- [x] Implement timeout for driver response (30 seconds)
- [⚠️] Notify drivers via Notification Service (To be implemented in Phase 7)

### 5.3 Ride Status Management

**States**:
```
REQUESTED → ACCEPTED → ARRIVED → IN_PROGRESS → COMPLETED
                ↓
            CANCELLED
```

**Business Rules**:
- [x] User can cancel before driver arrives
- [x] Driver can cancel with reason
- [x] Cancellation fee after driver arrives
- [⚠️] Auto-cancel if no driver accepts in 5 minutes (To be implemented)
- [⚠️] Update driver availability after ride completion (To be implemented in Phase 6)

### 5.4 Fare Calculation

```java
public BigDecimal calculateFare(
        Double distanceKm, 
        Integer durationMinutes,
        VehicleType vehicleType) {
    
    BigDecimal baseFare = getBaseFare(vehicleType);
    BigDecimal distanceFare = BigDecimal.valueOf(distanceKm)
        .multiply(getPerKmRate(vehicleType));
    BigDecimal timeFare = BigDecimal.valueOf(durationMinutes)
        .multiply(getPerMinuteRate(vehicleType));
    
    return baseFare.add(distanceFare).add(timeFare);
}
```

### Deliverables ✅

- [x] Ride request creates ride in database
- [x] Matching algorithm finds suitable drivers
- [x] Driver can accept/reject ride (API ready, driver-side pending)
- [x] Ride lifecycle management working
- [x] Fare calculation accurate with surge pricing support
- [x] Ride history retrieval with pagination
- [x] Active ride tracking
- [x] Ride cancellation with fees
- [x] Fare estimation endpoint
- [x] Comprehensive validation and error handling

**Completion Report**: [`PHASE5_COMPLETION_REPORT.md`](../docs/COMPLETION_REPORTS/PHASE5_COMPLETION_REPORT.md)

---

## 🎯 Phase 6: Backend Advanced Features - Payment & Notifications

**Duration**: 4-5 days  
**Goal**: Implement wallet system and notification service

### 6.1 Payment Service - Wallet System

**Endpoints**:
- `POST /api/wallets/create` - Create wallet for user
- `GET /api/wallets/balance` - Get wallet balance
- `POST /api/wallets/add-money` - Add money to wallet
- `POST /api/wallets/deduct` - Deduct money (for rides)
- `GET /api/wallets/transactions` - Get transaction history

**Features**:
- [ ] Create wallet on user registration
- [ ] Add money to wallet (dummy implementation)
- [ ] Deduct fare after ride completion
- [ ] Transaction history with pagination
- [ ] Refund on ride cancellation
- [ ] Insufficient balance check

### 6.2 Transaction Management

```java
@Transactional
public void processRidePayment(Long rideId, BigDecimal fare) {
    Wallet wallet = getWallet(userId);
    
    if (wallet.getBalance().compareTo(fare) < 0) {
        throw new InsufficientBalanceException();
    }
    
    wallet.setBalance(wallet.getBalance().subtract(fare));
    walletRepository.save(wallet);
    
    Transaction transaction = Transaction.builder()
        .walletId(wallet.getId())
        .rideId(rideId)
        .type(TransactionType.DEBIT)
        .amount(fare)
        .balanceAfter(wallet.getBalance())
        .build();
    transactionRepository.save(transaction);
}
```

### 6.3 Notification Service

**Endpoints**:
- `POST /api/notifications/send` - Send notification
- `GET /api/notifications` - Get user notifications
- `PUT /api/notifications/{id}/read` - Mark as read

**Notification Types**:
- [ ] Email notifications (using MailHog for dev)
- [ ] SMS notifications (dummy implementation)
- [ ] Push notifications (Firebase FCM)

**Events to Notify**:
- User registration confirmation
- Ride request sent to driver
- Ride accepted by driver
- Driver arrived at pickup
- Ride started
- Ride completed
- Payment processed

### 6.4 Email Service Implementation

```java
@Service
public class EmailService {
    @Async
    public void sendEmail(String to, String subject, String body) {
        // Use Spring Mail with MailHog in development
        MimeMessage message = mailSender.createMimeMessage();
        MimeMessageHelper helper = new MimeMessageHelper(message);
        helper.setTo(to);
        helper.setSubject(subject);
        helper.setText(body, true);
        mailSender.send(message);
    }
}
```

### Deliverables ✅

- Wallet creation on user registration
- Add money functionality
- Ride payment processing
- Transaction history
- Email notifications working
- Notification history retrieval

---

## 🎯 Phase 7: Backend Integration - API Gateway & Simplified Status Updates

**Duration**: 2-3 days
**Goal**: Set up API Gateway with simplified status-based ride tracking (NO WebSocket/Real-time)

> **🎯 SIMPLIFICATION**: This phase focuses on a **simple, polling-based approach** instead of complex real-time WebSocket implementation. The driver manually updates their status when they reach locations, and users can poll for updates.

### 7.1 API Gateway Setup

**File**: [`backend/velocity-gateway/src/main/resources/application.yml`](backend/velocity-gateway/src/main/resources/application.yml)

```yaml
spring:
  cloud:
    gateway:
      routes:
        - id: user-service
          uri: http://localhost:8081
          predicates:
            - Path=/api/users/**
          filters:
            - name: RequestRateLimiter
              args:
                redis-rate-limiter.replenishRate: 10
                redis-rate-limiter.burstCapacity: 20
        
        - id: driver-service
          uri: http://localhost:8082
          predicates:
            - Path=/api/drivers/**
        
        - id: ride-service
          uri: http://localhost:8083
          predicates:
            - Path=/api/rides/**
        
        - id: payment-service
          uri: http://localhost:8084
          predicates:
            - Path=/api/wallets/**,/api/payments/**
        
        - id: notification-service
          uri: http://localhost:8085
          predicates:
            - Path=/api/notifications/**

server:
  port: 8080
```

**Features**:
- [ ] Route requests to appropriate services
- [ ] JWT authentication filter
- [ ] Rate limiting per user
- [ ] CORS configuration
- [ ] Request/response logging
- [ ] Circuit breaker integration (optional)

### 7.2 Simplified Ride Status Flow (No Real-time Tracking)

**Simple Status-Based Approach**:

```
User Flow:
1. User requests ride → Status: REQUESTED
2. Driver accepts → Status: ACCEPTED
3. Driver clicks "I've Arrived" → Status: ARRIVED
4. User gets in cab, Driver clicks "Start Ride" → Status: IN_PROGRESS
5. Driver clicks "Complete Ride" → Status: COMPLETED

User sees updates by:
- Polling GET /api/rides/{id} every 5-10 seconds
- Receiving notifications via email/SMS
```

**No Real-time Features**:
- ❌ No WebSocket implementation
- ❌ No live driver location tracking on map
- ❌ No real-time ETA updates
- ✅ Simple status updates via REST API
- ✅ Driver manually updates status at each stage
- ✅ User polls for status changes

### 7.3 Enhanced Status Update Endpoints

**Additional endpoints for driver status updates**:

```java
// RideController.java - Add these endpoints

@PostMapping("/{id}/driver-arrived")
public ResponseEntity<ApiResponse<RideResponseDto>> markDriverArrived(
        @PathVariable Long id,
        @RequestHeader("X-User-Id") Long driverId) {
    RideResponseDto ride = rideService.markDriverArrived(id, driverId);
    return ResponseEntity.ok(ApiResponse.success(ride));
}

@GetMapping("/{id}/status")
public ResponseEntity<ApiResponse<RideStatusDto>> getRideStatus(
        @PathVariable Long id) {
    RideStatusDto status = rideService.getRideStatus(id);
    return ResponseEntity.ok(ApiResponse.success(status));
}
```

**RideStatusDto**:
```java
@Data
@Builder
public class RideStatusDto {
    private Long rideId;
    private RideStatus status;
    private String statusMessage;
    private LocalDateTime lastUpdated;
    private DriverBasicInfo driver;  // name, phone, vehicle
    private Integer estimatedArrivalMinutes;  // optional, can be null
}
```

### 7.4 Notification Integration

**Send notifications on status changes** (instead of real-time updates):

```java
@Service
public class RideNotificationService {
    
    @Autowired
    private RestTemplate restTemplate;
    
    public void notifyRideStatusChange(Ride ride, RideStatus newStatus) {
        String message = buildStatusMessage(ride, newStatus);
        
        // Send notification via notification service
        SendNotificationRequest request = SendNotificationRequest.builder()
            .userId(ride.getUserId())
            .type(NotificationType.RIDE_UPDATE)
            .title("Ride Update")
            .message(message)
            .build();
            
        restTemplate.postForEntity(
            "http://localhost:8085/api/notifications/send",
            request,
            ApiResponse.class
        );
    }
    
    private String buildStatusMessage(Ride ride, RideStatus status) {
        return switch(status) {
            case ACCEPTED -> "Driver accepted your ride request!";
            case ARRIVED -> "Driver has arrived at pickup location";
            case IN_PROGRESS -> "Your ride has started";
            case COMPLETED -> "Ride completed. Thank you!";
            default -> "Ride status updated";
        };
    }
}
```

### 7.5 Frontend Polling Strategy

**Simple polling implementation** (to be used in frontend):

```typescript
// Frontend polling example (for reference)
const pollRideStatus = async (rideId: number) => {
  const interval = setInterval(async () => {
    const response = await fetch(`/api/rides/${rideId}/status`);
    const data = await response.json();
    
    // Update UI with new status
    updateRideStatus(data);
    
    // Stop polling when ride is completed or cancelled
    if (['COMPLETED', 'CANCELLED'].includes(data.status)) {
      clearInterval(interval);
    }
  }, 5000); // Poll every 5 seconds
};
```

### Deliverables ✅

- [ ] API Gateway routing all requests correctly
- [ ] Rate limiting configured
- [ ] CORS enabled for frontend
- [ ] Enhanced ride status endpoints
- [ ] Driver status update endpoints (arrived, start, complete)
- [ ] Notification integration on status changes
- [ ] Simple polling-friendly API design
- [ ] No WebSocket/real-time complexity

**Benefits of This Approach**:
- ✅ Much simpler to implement and maintain
- ✅ No WebSocket infrastructure needed
- ✅ Works reliably with standard HTTP
- ✅ Easier to debug and test
- ✅ Lower server resource usage
- ✅ Can add real-time features later if needed

---

## 🎯 Phase 8: Backend Testing & Documentation

**Duration**: 4-5 days  
**Goal**: Write tests and document all APIs

### 8.1 Unit Tests

**Coverage Target**: 80%+

```java
@SpringBootTest
@AutoConfigureMockMvc
class UserServiceTest {
    
    @Test
    void shouldRegisterUserSuccessfully() {
        RegisterRequest request = new RegisterRequest();
        // ... test implementation
        
        UserResponse response = userService.register(request);
        
        assertNotNull(response.getId());
        assertEquals(request.getEmail(), response.getEmail());
    }
    
    @Test
    void shouldThrowExceptionWhenEmailExists() {
        // ... test duplicate email
        assertThrows(ValidationException.class, 
            () -> userService.register(request));
    }
}
```

**Test Coverage**:
- [ ] User Service: Registration, login, profile
- [ ] Driver Service: Registration, availability, location
- [ ] Ride Service: Request, accept, complete, cancel
- [ ] Payment Service: Wallet operations, transactions
- [ ] Notification Service: Email sending

### 8.2 Integration Tests

```java
@SpringBootTest(webEnvironment = WebEnvironment.RANDOM_PORT)
@Testcontainers
class RideIntegrationTest {
    
    @Container
    static PostgreSQLContainer<?> postgres = 
        new PostgreSQLContainer<>("postgres:15-alpine");
    
    @Container
    static GenericContainer<?> redis = 
        new GenericContainer<>("redis:7-alpine")
            .withExposedPorts(6379);
    
    @Test
    void shouldCompleteRideFlowSuccessfully() {
        // Test complete ride flow from request to completion
    }
}
```

### 8.3 API Documentation

**OpenAPI/Swagger**:

```java
@Configuration
public class OpenAPIConfig {
    @Bean
    public OpenAPI customOpenAPI() {
        return new OpenAPI()
            .info(new Info()
                .title("VeloCity API")
                .version("1.0.0")
                .description("Ride-hailing application API"))
            .addSecurityItem(new SecurityRequirement().addList("Bearer Authentication"))
            .components(new Components()
                .addSecuritySchemes("Bearer Authentication",
                    new SecurityScheme()
                        .type(SecurityScheme.Type.HTTP)
                        .scheme("bearer")
                        .bearerFormat("JWT")));
    }
}
```

**Documentation Tasks**:
- [ ] Add Swagger annotations to all controllers
- [ ] Document request/response examples
- [ ] Document error responses
- [ ] Create Postman collection
- [ ] Write API usage guide

### 8.4 Performance Testing

**Load Testing with Gatling**:

```scala
class RideSimulation extends Simulation {
  val httpProtocol = http
    .baseUrl("http://localhost:8080")
    .acceptHeader("application/json")
  
  val scn = scenario("Ride Booking")
    .exec(http("Request Ride")
      .post("/api/rides/request")
      .header("Authorization", "Bearer ${token}")
      .body(StringBody("""{"pickupLat":12.9716,"pickupLon":77.5946}"""))
      .check(status.is(201)))
  
  setUp(
    scn.inject(rampUsers(1000) during (60 seconds))
  ).protocols(httpProtocol)
}
```

### Deliverables ✅

- 80%+ unit test coverage
- Integration tests for critical flows
- Swagger UI accessible at `/swagger-ui.html`
- Postman collection exported
- Load test results documented
- API documentation complete

---

## 💻 FRONTEND DEVELOPMENT (Weeks 9-13)

---

## 🎯 Phase 9: Frontend Foundation - Project Setup & Architecture

**Duration**: 3-4 days  
**Goal**: Set up React project with TypeScript, routing, and state management

### 9.1 Project Initialization

```bash
cd frontend
npm create vite@latest . -- --template react-ts
npm install
```

### 9.2 Install Dependencies

```bash
# Core
npm install react-router-dom zustand @tanstack/react-query axios

# UI
npm install tailwindcss postcss autoprefixer
npm install @headlessui/react @heroicons/react
npm install framer-motion

# Maps
npm install leaflet react-leaflet
npm install @types/leaflet -D

# Forms
npm install react-hook-form zod @hookform/resolvers

# Utils
npm install date-fns clsx

# Note: No socket.io-client needed - using simple polling approach
```

### 9.3 Project Structure

```
frontend/src/
├── api/                    # API client functions
│   ├── auth.api.ts
│   ├── ride.api.ts
│   └── driver.api.ts
├── components/             # Reusable components
│   ├── common/
│   │   ├── Button.tsx
│   │   ├── Input.tsx
│   │   └── Modal.tsx
│   ├── layout/
│   │   ├── Header.tsx
│   │   ├── Footer.tsx
│   │   └── Layout.tsx
│   └── ride/
│       ├── RideCard.tsx
│       └── RideMap.tsx
├── hooks/                  # Custom hooks
│   ├── useAuth.ts
│   ├── useRide.ts
│   └── useRidePolling.ts
├── pages/                  # Page components
│   ├── auth/
│   │   ├── Login.tsx
│   │   └── Register.tsx
│   ├── rider/
│   │   ├── Home.tsx
│   │   ├── BookRide.tsx
│   │   └── RideHistory.tsx
│   └── driver/
│       ├── Dashboard.tsx
│       └── ActiveRide.tsx
├── stores/                 # Zustand stores
│   ├── authStore.ts
│   ├── rideStore.ts
│   └── uiStore.ts
├── types/                  # TypeScript types
│   ├── user.types.ts
│   ├── ride.types.ts
│   └── api.types.ts
├── utils/                  # Utility functions
│   ├── constants.ts
│   ├── formatters.ts
│   └── validators.ts
├── App.tsx
└── main.tsx
```

### 9.4 Tailwind Configuration

```javascript
// tailwind.config.js
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],