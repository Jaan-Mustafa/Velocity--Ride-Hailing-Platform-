# Phase 2: Database & Infrastructure Setup Plan

## 🎯 Objective
Set up database schemas, Flyway migrations, JPA entities, and Redis configuration for all microservices.

## 📋 Prerequisites
- ✅ Phase 1A completed (Core module with utilities, DTOs, exceptions)
- ✅ Maven build system configured
- ✅ Service POMs created

---

## 📦 Implementation Checklist

### **Step 1: Docker Compose Infrastructure**
*Location: `backend/docker-compose.yml`*

#### 1.1 Create Docker Compose File
- [ ] PostgreSQL 15 container with health checks
- [ ] Redis 7 container with persistence
- [ ] Prometheus for metrics collection
- [ ] Grafana for dashboards
- [ ] MailHog for email testing
- [ ] Configure volumes for data persistence
- [ ] Set up network for service communication

**Services to Configure**:
```yaml
- postgres:15-alpine (Port 5432)
- redis:7-alpine (Port 6379)
- prometheus:latest (Port 9090)
- grafana:latest (Port 3001)
- mailhog:latest (Ports 1025, 8025)
```

---

### **Step 2: Flyway Migration Scripts**
*Location: `backend/velocity-{service}/src/main/resources/db/migration/`*

#### 2.1 User Service Migrations
- [ ] `V1__create_users_table.sql`
  - id, name, email, phone, password_hash, role
  - is_active, is_verified, profile_image_url
  - created_at, updated_at timestamps
  - Indexes on email, phone, role

#### 2.2 Driver Service Migrations
- [ ] `V1__create_drivers_table.sql`
  - id, user_id, license_number, vehicle_type
  - vehicle_model, vehicle_number, vehicle_color
  - is_available, is_verified, rating, total_rides
  - created_at, updated_at timestamps
  
- [ ] `V2__create_driver_locations_table.sql`
  - driver_id (FK), latitude, longitude
  - bearing, speed, accuracy
  - updated_at timestamp
  - Spatial index for geospatial queries

#### 2.3 Ride Service Migrations
- [ ] `V1__create_rides_table.sql`
  - id, user_id, driver_id
  - pickup_latitude, pickup_longitude, pickup_address
  - dropoff_latitude, dropoff_longitude, dropoff_address
  - status, vehicle_type, fare, distance_km, duration_minutes
  - requested_at, accepted_at, started_at, completed_at
  - Indexes on user_id, driver_id, status

- [ ] `V2__create_ride_tracking_table.sql`
  - id, ride_id, latitude, longitude
  - recorded_at timestamp
  - For tracking driver location during ride

#### 2.4 Payment Service Migrations
- [ ] `V1__create_wallets_table.sql`
  - id, user_id (unique), balance
  - is_active, created_at, updated_at
  - Index on user_id

- [ ] `V2__create_transactions_table.sql`
  - id, wallet_id, ride_id, type (CREDIT/DEBIT/REFUND)
  - amount, balance_before, balance_after
  - description, reference_id, status
  - created_at timestamp
  - Indexes on wallet_id, ride_id, created_at

#### 2.5 Notification Service Migrations
- [ ] `V1__create_notifications_table.sql`
  - id, user_id, type (EMAIL/SMS/PUSH/IN_APP)
  - title, message, data (JSONB)
  - is_read, sent_at, read_at
  - created_at timestamp
  - Indexes on user_id, is_read, created_at

---

### **Step 3: JPA Entity Classes**
*Location: `backend/velocity-{service}/src/main/java/com/velocity/{service}/model/entity/`*

#### 3.1 User Service Entities
- [ ] `User.java`
  - @Entity, @Table(name = "users")
  - @Id @GeneratedValue(strategy = IDENTITY)
  - @Column annotations with constraints
  - @Enumerated(EnumType.STRING) for UserRole
  - @CreatedDate, @LastModifiedDate
  - Lombok: @Data, @NoArgsConstructor, @AllArgsConstructor

#### 3.2 Driver Service Entities
- [ ] `Driver.java`
  - All driver fields with proper annotations
  - @Enumerated for VehicleType
  - Validation annotations (@NotNull, @NotBlank)
  
- [ ] `DriverLocation.java`
  - @OneToOne relationship with Driver
  - Latitude/longitude with precision
  - Timestamp for last update

#### 3.3 Ride Service Entities
- [ ] `Ride.java`
  - All ride fields with proper annotations
  - @Enumerated for RideStatus, VehicleType
  - BigDecimal for fare (precision)
  - Multiple timestamp fields for lifecycle
  
- [ ] `RideTracking.java`
  - @ManyToOne relationship with Ride
  - Location tracking points

#### 3.4 Payment Service Entities
- [ ] `Wallet.java`
  - BigDecimal for balance
  - Optimistic locking with @Version
  
- [ ] `Transaction.java`
  - @ManyToOne relationship with Wallet
  - @Enumerated for TransactionType
  - BigDecimal for amounts

#### 3.5 Notification Service Entities
- [ ] `Notification.java`
  - @Enumerated for NotificationType
  - @Type(JsonBinaryType.class) for JSONB data
  - Boolean flags for read status

---

### **Step 4: JPA Repository Interfaces**
*Location: `backend/velocity-{service}/src/main/java/com/velocity/{service}/repository/`*

#### 4.1 User Service Repositories
- [ ] `UserRepository.java`
  - extends JpaRepository<User, Long>
  - Custom queries: findByEmail, findByPhone, existsByEmail

#### 4.2 Driver Service Repositories
- [ ] `DriverRepository.java`
  - findByUserId, findByLicenseNumber
  - findByIsAvailableTrue
  
- [ ] `DriverLocationRepository.java`
  - findByDriverId
  - Custom native query for nearby drivers (if not using Redis)

#### 4.3 Ride Service Repositories
- [ ] `RideRepository.java`
  - findByUserId, findByDriverId, findByStatus
  - Custom query for ride history with pagination
  
- [ ] `RideTrackingRepository.java`
  - findByRideIdOrderByRecordedAtDesc

#### 4.4 Payment Service Repositories
- [ ] `WalletRepository.java`
  - findByUserId
  - @Lock(LockModeType.PESSIMISTIC_WRITE) for balance updates
  
- [ ] `TransactionRepository.java`
  - findByWalletId, findByRideId
  - Custom query for transaction history

#### 4.5 Notification Service Repositories
- [ ] `NotificationRepository.java`
  - findByUserIdAndIsReadFalse
  - countByUserIdAndIsReadFalse

---

### **Step 5: Application Configuration Files**
*Location: `backend/velocity-{service}/src/main/resources/`*

#### 5.1 Create application.yml for Each Service
- [ ] User Service (Port 8081)
- [ ] Driver Service (Port 8082)
- [ ] Ride Service (Port 8083)
- [ ] Payment Service (Port 8084)
- [ ] Notification Service (Port 8085)

**Configuration Template**:
```yaml
spring:
  application:
    name: velocity-{service}
  
  datasource:
    url: jdbc:postgresql://localhost:5432/velocity_db
    username: ${DB_USERNAME:velocity_user}
    password: ${DB_PASSWORD:velocity_pass}
    driver-class-name: org.postgresql.Driver
    hikari:
      maximum-pool-size: 20
      minimum-idle: 5
      connection-timeout: 30000
      idle-timeout: 600000
      max-lifetime: 1800000

  jpa:
    hibernate:
      ddl-auto: validate
    show-sql: false
    properties:
      hibernate:
        dialect: org.hibernate.dialect.PostgreSQLDialect
        format_sql: true
        use_sql_comments: true
        jdbc:
          batch_size: 20
        order_inserts: true
        order_updates: true

  flyway:
    enabled: true
    baseline-on-migrate: true
    locations: classpath:db/migration

  data:
    redis:
      host: ${REDIS_HOST:localhost}
      port: ${REDIS_PORT:6379}
      timeout: 60000

  threads:
    virtual:
      enabled: true

server:
  port: 808X
  compression:
    enabled: true

management:
  endpoints:
    web:
      exposure:
        include: health,info,metrics,prometheus
  metrics:
    export:
      prometheus:
        enabled: true

logging:
  level:
    com.velocity: DEBUG
    org.hibernate.SQL: DEBUG
    org.hibernate.type.descriptor.sql.BasicBinder: TRACE
```

#### 5.2 Create application-dev.yml
- [ ] Development-specific overrides
- [ ] Relaxed security settings
- [ ] Verbose logging

#### 5.3 Create application-prod.yml
- [ ] Production-specific settings
- [ ] Minimal logging
- [ ] Strict security

---

### **Step 6: Redis Configuration**
*Location: `backend/velocity-{service}/src/main/java/com/velocity/{service}/config/`*

#### 6.1 Redis Configuration Classes
- [ ] `RedisConfig.java` for each service that needs caching
  - @Configuration, @EnableCaching
  - RedisTemplate<String, Object> bean
  - StringRedisSerializer for keys
  - GenericJackson2JsonRedisSerializer for values
  - CacheManager bean with TTL configuration

#### 6.2 Driver Service - Geospatial Redis
- [ ] `RedisGeoConfig.java`
  - Special configuration for Redis Geo commands
  - GeoOperations for driver location storage
  - Methods: addLocation, findNearby, removeLocation

---

### **Step 7: Main Application Classes**
*Location: `backend/velocity-{service}/src/main/java/com/velocity/{service}/`*

#### 7.1 Create Application Classes
- [ ] `UserServiceApplication.java`
- [ ] `DriverServiceApplication.java`
- [ ] `RideServiceApplication.java`
- [ ] `PaymentServiceApplication.java`
- [ ] `NotificationServiceApplication.java`

**Template**:
```java
@SpringBootApplication
@EnableJpaAuditing
public class {Service}Application {
    public static void main(String[] args) {
        SpringApplication.run({Service}Application.class, args);
    }
}
```

---

### **Step 8: POM Dependencies Update**
*Location: `backend/velocity-{service}/pom.xml`*

#### 8.1 Add Required Dependencies
- [ ] spring-boot-starter-data-jpa
- [ ] spring-boot-starter-data-redis
- [ ] postgresql driver
- [ ] flyway-core
- [ ] flyway-database-postgresql
- [ ] hibernate-types (for JSONB support)
- [ ] spring-boot-starter-actuator
- [ ] micrometer-registry-prometheus

---

### **Step 9: Database Initialization & Testing**

#### 9.1 Start Infrastructure
- [ ] Run `docker-compose up -d`
- [ ] Verify PostgreSQL is running: `docker-compose ps`
- [ ] Verify Redis is running: `redis-cli ping`
- [ ] Check logs: `docker-compose logs -f postgres redis`

#### 9.2 Run Flyway Migrations
- [ ] Build all services: `mvn clean install`
- [ ] Run each service to apply migrations
- [ ] Verify tables created: `psql -U velocity_user -d velocity_db -c "\dt"`

#### 9.3 Test Database Connectivity
- [ ] Test User Service connection
- [ ] Test Driver Service connection
- [ ] Test Ride Service connection
- [ ] Test Payment Service connection
- [ ] Test Notification Service connection

#### 9.4 Test Redis Connectivity
- [ ] Test cache operations
- [ ] Test Redis Geo operations (Driver Service)
- [ ] Verify TTL settings

---

## 📊 File Structure After Implementation

```
backend/
├── docker-compose.yml
├── velocity-user-service/
│   ├── src/main/
│   │   ├── java/com/velocity/user/
│   │   │   ├── UserServiceApplication.java
│   │   │   ├── config/
│   │   │   │   └── RedisConfig.java
│   │   │   ├── model/entity/
│   │   │   │   └── User.java
│   │   │   └── repository/
│   │   │       └── UserRepository.java
│   │   └── resources/
│   │       ├── application.yml
│   │       ├── application-dev.yml
│   │       └── db/migration/
│   │           └── V1__create_users_table.sql
│   └── pom.xml
├── velocity-driver-service/
│   ├── src/main/
│   │   ├── java/com/velocity/driver/
│   │   │   ├── DriverServiceApplication.java
│   │   │   ├── config/
│   │   │   │   ├── RedisConfig.java
│   │   │   │   └── RedisGeoConfig.java
│   │   │   ├── model/entity/
│   │   │   │   ├── Driver.java
│   │   │   │   └── DriverLocation.java
│   │   │   └── repository/
│   │   │       ├── DriverRepository.java
│   │   │       └── DriverLocationRepository.java
│   │   └── resources/
│   │       ├── application.yml
│   │       └── db/migration/
│   │           ├── V1__create_drivers_table.sql
│   │           └── V2__create_driver_locations_table.sql
│   └── pom.xml
├── velocity-ride-service/
│   └── [Similar structure]
├── velocity-payment-service/
│   └── [Similar structure]
└── velocity-notification-service/
    └── [Similar structure]
```

---

## ✅ Acceptance Criteria

### Infrastructure
- [ ] Docker Compose starts all services successfully
- [ ] PostgreSQL accessible on port 5432
- [ ] Redis accessible on port 6379
- [ ] All containers have health checks passing

### Database
- [ ] All Flyway migrations execute successfully
- [ ] All tables created with proper constraints
- [ ] Indexes created for performance
- [ ] Foreign keys properly configured
- [ ] No migration errors in logs

### JPA Entities
- [ ] All entities map correctly to tables
- [ ] Relationships (OneToOne, ManyToOne) working
- [ ] Auditing (CreatedDate, LastModifiedDate) functional
- [ ] Enums stored as strings
- [ ] BigDecimal used for monetary values

### Repositories
- [ ] All repositories extend JpaRepository
- [ ] Custom queries return correct results
- [ ] Pagination working correctly
- [ ] Transactions properly managed

### Configuration
- [ ] All services start without errors
- [ ] Database connections established
- [ ] Redis connections established
- [ ] Actuator endpoints accessible
- [ ] Prometheus metrics exposed

### Testing
- [ ] Can insert data into all tables
- [ ] Can query data from all tables
- [ ] Redis caching working
- [ ] Redis Geo operations working (Driver Service)
- [ ] No connection pool exhaustion

---

## 🎨 Design Principles

### Database Design
- ✅ Normalized schema (3NF)
- ✅ Proper indexing for query performance
- ✅ Foreign keys for referential integrity
- ✅ Timestamps for audit trail
- ✅ Soft deletes where appropriate

### JPA Best Practices
- ✅ Use @Entity with explicit @Table names
- ✅ Use @Column with constraints
- ✅ Use @Enumerated(EnumType.STRING) for enums
- ✅ Use BigDecimal for money
- ✅ Use LocalDateTime for timestamps
- ✅ Enable JPA auditing

### Configuration Management
- ✅ Externalize configuration
- ✅ Use environment variables for secrets
- ✅ Profile-specific configurations
- ✅ Sensible defaults

---

## 🚀 Next Steps After Phase 2

Once Phase 2 is complete, we'll proceed with:
1. **Phase 3**: User Service - Authentication & Registration
2. **Phase 4**: Driver Service - Location & Availability
3. **Phase 5**: Ride Service - Booking & Matching
4. **Phase 6**: Payment Service - Wallet & Transactions
5. **Phase 7**: Notification Service - Email & Push

---

## 📝 Notes

### PostgreSQL Configuration
- Database: `velocity_db`
- User: `velocity_user`
- Password: `velocity_pass`
- Port: `5432`

### Redis Configuration
- Host: `localhost`
- Port: `6379`
- No password (development)

### Service Ports
- User Service: `8081`
- Driver Service: `8082`
- Ride Service: `8083`
- Payment Service: `8084`
- Notification Service: `8085`
- Gateway: `8080` (Phase 7)

---

**Ready to implement Phase 2! Let's build the infrastructure foundation! 🚀**
