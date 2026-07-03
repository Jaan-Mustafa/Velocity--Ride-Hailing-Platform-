# Architecture Improvements Plan - Uber Clone

## Executive Summary

This document provides comprehensive improvements to elevate your Uber clone from a hobby project to a **production-grade application** while maintaining cost-effectiveness. All recommendations are designed to mimic real-world production systems used by companies like Uber, Lyft, and DoorDash.

---

## 📊 Current Architecture Analysis

### Strengths ✅
- Well-structured microservices architecture
- Modern technology stack (Java 21, React 18, Spring Boot 3.x)
- Cost-effective approach using free alternatives
- Comprehensive monitoring with Prometheus + Grafana
- Good separation of concerns
- Docker containerization ready

### Areas for Improvement 🔧
1. **Missing Event-Driven Architecture** for real-time operations
2. **No API Gateway** for centralized routing and security
3. **Limited resilience patterns** (circuit breakers, retries, bulkheads)
4. **No distributed tracing** for debugging microservices
5. **Missing rate limiting** and throttling mechanisms
6. **No service mesh** for advanced traffic management
7. **Limited database optimization** strategies
8. **No chaos engineering** practices
9. **Missing feature flags** for gradual rollouts
10. **No comprehensive disaster recovery** plan

---

## 🏗️ Architecture Enhancements

### 1. Event-Driven Architecture with Message Broker

**Why:** Real-time ride-hailing requires asynchronous communication between services.

**Current State:** Direct HTTP calls between services
**Improved State:** Event-driven with Apache Kafka or RabbitMQ

#### Implementation with Apache Kafka (FREE, Production-Grade)

```
┌─────────────────────────────────────────────────────────────┐
│                    Event-Driven Flow                         │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐    Event: RideRequested                   │
│  │ Ride Service │────────────────────┐                       │
│  └──────────────┘                    │                       │
│                                       ▼                       │
│                              ┌────────────────┐              │
│                              │  Kafka Broker  │              │
│                              └────────┬───────┘              │
│                                       │                       │
│         ┌─────────────────────────────┼─────────────┐        │
│         │                             │             │        │
│         ▼                             ▼             ▼        │
│  ┌──────────────┐            ┌──────────────┐  ┌─────────┐ │
│  │Driver Service│            │Notification  │  │Payment  │ │
│  │(Find drivers)│            │Service       │  │Service  │ │
│  └──────────────┘            └──────────────┘  └─────────┘ │
└─────────────────────────────────────────────────────────────┘
```

**Benefits:**
- ✅ Loose coupling between services
- ✅ Better scalability and fault tolerance
- ✅ Event sourcing for audit trails
- ✅ Replay capability for debugging
- ✅ Asynchronous processing

**Key Events:**
```java
// Domain Events
- RideRequestedEvent
- RideAcceptedEvent
- RideStartedEvent
- RideCompletedEvent
- DriverLocationUpdatedEvent
- PaymentProcessedEvent
- NotificationSentEvent
```

**Implementation:**

```yaml
# docker-compose.yml - Add Kafka
services:
  zookeeper:
    image: confluentinc/cp-zookeeper:7.5.0
    environment:
      ZOOKEEPER_CLIENT_PORT: 2181
      ZOOKEEPER_TICK_TIME: 2000
    ports:
      - "2181:2181"

  kafka:
    image: confluentinc/cp-kafka:7.5.0
    depends_on:
      - zookeeper
    ports:
      - "9092:9092"
    environment:
      KAFKA_BROKER_ID: 1
      KAFKA_ZOOKEEPER_CONNECT: zookeeper:2181
      KAFKA_ADVERTISED_LISTENERS: PLAINTEXT://kafka:9092
      KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR: 1
```

```java
// Event Publisher
@Service
@RequiredArgsConstructor
public class RideEventPublisher {
    
    private final KafkaTemplate<String, RideEvent> kafkaTemplate;
    
    public void publishRideRequested(Ride ride) {
        RideRequestedEvent event = RideRequestedEvent.builder()
            .rideId(ride.getId())
            .userId(ride.getUserId())
            .pickupLocation(ride.getPickupLocation())
            .dropoffLocation(ride.getDropoffLocation())
            .timestamp(Instant.now())
            .build();
            
        kafkaTemplate.send("ride-events", event.getRideId().toString(), event);
    }
}

// Event Consumer
@Service
@Slf4j
public class RideEventConsumer {
    
    @KafkaListener(topics = "ride-events", groupId = "driver-service")
    public void handleRideRequested(RideRequestedEvent event) {
        log.info("Received ride request: {}", event.getRideId());
        // Find nearby drivers and notify them
    }
}
```

**Alternative: RabbitMQ** (Simpler, also FREE)
- Better for simpler use cases
- Easier to set up
- Good for request/reply patterns

---

### 2. API Gateway Pattern

**Why:** Centralized entry point for all client requests, security, and routing.

**Recommended:** Spring Cloud Gateway (FREE, Production-Ready)

```
┌─────────────────────────────────────────────────────────────┐
│                    API Gateway Layer                         │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐                                            │
│  │   Clients    │                                            │
│  │ (Web/Mobile) │                                            │
│  └──────┬───────┘                                            │
│         │                                                     │
│         ▼                                                     │
│  ┌──────────────────────────────────────────────────────┐   │
│  │           Spring Cloud Gateway                        │   │
│  │  ┌────────────────────────────────────────────────┐  │   │
│  │  │ - Authentication & Authorization               │  │   │
│  │  │ - Rate Limiting                                │  │   │
│  │  │ - Request/Response Transformation              │  │   │
│  │  │ - Circuit Breaker                              │  │   │
│  │  │ - Load Balancing                               │  │   │
│  │  │ - Logging & Monitoring                         │  │   │
│  │  └────────────────────────────────────────────────┘  │   │
│  └──────┬───────────────────────────────────────────────┘   │
│         │                                                     │
│         ├──────────┬──────────┬──────────┬──────────┐       │
│         ▼          ▼          ▼          ▼          ▼       │
│    ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐ │
│    │  User  │ │ Driver │ │  Ride  │ │Payment │ │ Notify │ │
│    │Service │ │Service │ │Service │ │Service │ │Service │ │
│    └────────┘ └────────┘ └────────┘ └────────┘ └────────┘ │
└─────────────────────────────────────────────────────────────┘
```

**Implementation:**

```java
// Gateway Configuration
@Configuration
public class GatewayConfig {
    
    @Bean
    public RouteLocator customRouteLocator(RouteLocatorBuilder builder) {
        return builder.routes()
            // User Service Routes
            .route("user-service", r -> r
                .path("/api/v1/users/**")
                .filters(f -> f
                    .circuitBreaker(c -> c
                        .setName("userServiceCircuitBreaker")
                        .setFallbackUri("forward:/fallback/users"))
                    .requestRateLimiter(c -> c
                        .setRateLimiter(redisRateLimiter())
                        .setKeyResolver(userKeyResolver()))
                    .retry(c -> c
                        .setRetries(3)
                        .setBackoff(Duration.ofMillis(100), Duration.ofMillis(1000), 2, true)))
                .uri("lb://user-service"))
            
            // Driver Service Routes
            .route("driver-service", r -> r
                .path("/api/v1/drivers/**")
                .filters(f -> f
                    .circuitBreaker(c -> c.setName("driverServiceCircuitBreaker"))
                    .requestRateLimiter(c -> c.setRateLimiter(redisRateLimiter())))
                .uri("lb://driver-service"))
            
            // Ride Service Routes
            .route("ride-service", r -> r
                .path("/api/v1/rides/**")
                .filters(f -> f
                    .circuitBreaker(c -> c.setName("rideServiceCircuitBreaker"))
                    .requestRateLimiter(c -> c.setRateLimiter(redisRateLimiter())))
                .uri("lb://ride-service"))
            
            .build();
    }
    
    @Bean
    public RedisRateLimiter redisRateLimiter() {
        return new RedisRateLimiter(10, 20); // 10 requests per second, burst of 20
    }
}
```

**Benefits:**
- ✅ Single entry point for all services
- ✅ Centralized authentication/authorization
- ✅ Rate limiting per user/IP
- ✅ Request/response transformation
- ✅ Circuit breaker pattern
- ✅ Load balancing
- ✅ Simplified client code

---

### 3. Resilience Patterns with Resilience4j

**Why:** Production systems must handle failures gracefully.

**Patterns to Implement:**
1. **Circuit Breaker** - Prevent cascading failures
2. **Retry** - Handle transient failures
3. **Rate Limiter** - Protect from overload
4. **Bulkhead** - Isolate resources
5. **Time Limiter** - Prevent hanging requests

```java
// Circuit Breaker Configuration
@Configuration
public class Resilience4jConfig {
    
    @Bean
    public CircuitBreakerConfig circuitBreakerConfig() {
        return CircuitBreakerConfig.custom()
            .failureRateThreshold(50) // Open circuit if 50% failures
            .waitDurationInOpenState(Duration.ofSeconds(30))
            .slidingWindowSize(10)
            .minimumNumberOfCalls(5)
            .permittedNumberOfCallsInHalfOpenState(3)
            .build();
    }
    
    @Bean
    public RetryConfig retryConfig() {
        return RetryConfig.custom()
            .maxAttempts(3)
            .waitDuration(Duration.ofMillis(500))
            .retryExceptions(IOException.class, TimeoutException.class)
            .ignoreExceptions(BusinessException.class)
            .build();
    }
}

// Usage in Service
@Service
@RequiredArgsConstructor
public class RideService {
    
    private final DriverServiceClient driverServiceClient;
    private final CircuitBreakerRegistry circuitBreakerRegistry;
    
    @CircuitBreaker(name = "driverService", fallbackMethod = "findDriversFallback")
    @Retry(name = "driverService")
    @RateLimiter(name = "driverService")
    public List<Driver> findNearbyDrivers(Location location) {
        return driverServiceClient.findNearby(location);
    }
    
    // Fallback method
    private List<Driver> findDriversFallback(Location location, Exception ex) {
        log.error("Failed to find drivers, using cached data", ex);
        return getCachedDrivers(location);
    }
}
```

**Benefits:**
- ✅ Prevents cascading failures
- ✅ Graceful degradation
- ✅ Better user experience during failures
- ✅ System stability

---

### 4. Distributed Tracing with OpenTelemetry

**Why:** Debug issues across multiple microservices.

**Implementation:** OpenTelemetry + Jaeger (FREE)

```
┌─────────────────────────────────────────────────────────────┐
│              Distributed Tracing Flow                        │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  Request ID: abc-123                                         │
│                                                               │
│  ┌──────────┐  Span 1   ┌──────────┐  Span 2  ┌──────────┐ │
│  │  Client  │──────────▶│   API    │─────────▶│   Ride   │ │
│  │          │            │ Gateway  │           │ Service  │ │
│  └──────────┘            └──────────┘           └────┬─────┘ │
│                                                       │        │
│                                                  Span 3        │
│                                                       ▼        │
│                                                 ┌──────────┐  │
│                                                 │  Driver  │  │
│                                                 │ Service  │  │
│                                                 └──────────┘  │
│                                                               │
│  All spans collected in Jaeger for visualization             │
└─────────────────────────────────────────────────────────────┘
```

```yaml
# docker-compose.yml - Add Jaeger
services:
  jaeger:
    image: jaegertracing/all-in-one:latest
    ports:
      - "5775:5775/udp"
      - "6831:6831/udp"
      - "6832:6832/udp"
      - "5778:5778"
      - "16686:16686"  # Jaeger UI
      - "14268:14268"
      - "14250:14250"
      - "9411:9411"
    environment:
      COLLECTOR_ZIPKIN_HOST_PORT: 9411
```

```yaml
# application.yml
management:
  tracing:
    sampling:
      probability: 1.0  # Sample 100% in dev, 0.1 (10%) in production
  otlp:
    tracing:
      endpoint: http://jaeger:4318/v1/traces
```

**Benefits:**
- ✅ End-to-end request tracking
- ✅ Performance bottleneck identification
- ✅ Dependency visualization
- ✅ Root cause analysis

---

### 5. Database Optimization Strategies

#### A. Read Replicas for Scalability

```
┌─────────────────────────────────────────────────────────────┐
│              Database Architecture                           │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────┐                                            │
│  │  Services    │                                            │
│  └──────┬───────┘                                            │
│         │                                                     │
│         ├─────────────┬─────────────┐                        │
│         │ Writes      │ Reads       │                        │
│         ▼             ▼             ▼                        │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐                  │
│  │ Primary  │  │ Replica  │  │ Replica  │                  │
│  │   DB     │─▶│   DB 1   │  │   DB 2   │                  │
│  │ (Master) │  │ (Read)   │  │ (Read)   │                  │
│  └──────────┘  └──────────┘  └──────────┘                  │
│       │                                                       │
│       │ Async Replication                                    │
│       ▼                                                       │
└─────────────────────────────────────────────────────────────┘
```

```java
// Read/Write Splitting Configuration
@Configuration
public class DataSourceConfig {
    
    @Bean
    @Primary
    public DataSource dataSource() {
        return new RoutingDataSource();
    }
    
    public class RoutingDataSource extends AbstractRoutingDataSource {
        @Override
        protected Object determineCurrentLookupKey() {
            return TransactionSynchronizationManager.isCurrentTransactionReadOnly() 
                ? "read" : "write";
        }
    }
}

// Usage
@Transactional(readOnly = true)  // Routes to read replica
public List<Ride> getRideHistory(Long userId) {
    return rideRepository.findByUserId(userId);
}

@Transactional  // Routes to primary (write)
public Ride createRide(RideRequest request) {
    return rideRepository.save(ride);
}
```

#### B. Database Sharding for Massive Scale

```
┌─────────────────────────────────────────────────────────────┐
│              Sharding Strategy                               │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  Shard by User ID (Hash-based)                              │
│                                                               │
│  ┌──────────────┐                                            │
│  │  Ride Service│                                            │
│  └──────┬───────┘                                            │
│         │                                                     │
│         │ userId % 4                                         │
│         │                                                     │
│    ┌────┼────┬────┬────┐                                    │
│    │    │    │    │    │                                    │
│    ▼    ▼    ▼    ▼    ▼                                    │
│  ┌───┐┌───┐┌───┐┌───┐┌───┐                                │
│  │Sh0││Sh1││Sh2││Sh3││Sh4│                                │
│  │DB ││DB ││DB ││DB ││DB │                                │
│  └───┘└───┘└───┘└───┘└───┘                                │
│  Users Users Users Users Users                              │
│  0,4,8 1,5,9 2,6,10 3,7,11 ...                             │
└─────────────────────────────────────────────────────────────┘
```

#### C. Connection Pooling Optimization

```yaml
# application.yml - Optimized HikariCP
spring:
  datasource:
    hikari:
      maximum-pool-size: 20
      minimum-idle: 5
      connection-timeout: 30000
      idle-timeout: 600000
      max-lifetime: 1800000
      leak-detection-threshold: 60000
      pool-name: UberHikariPool
      
      # Performance tuning
      data-source-properties:
        cachePrepStmts: true
        prepStmtCacheSize: 250
        prepStmtCacheSqlLimit: 2048
        useServerPrepStmts: true
        useLocalSessionState: true
        rewriteBatchedStatements: true
        cacheResultSetMetadata: true
        cacheServerConfiguration: true
        elideSetAutoCommits: true
        maintainTimeStats: false
```

#### D. Query Optimization

```java
// N+1 Query Problem - BAD
@Transactional(readOnly = true)
public List<RideDTO> getRideHistory(Long userId) {
    List<Ride> rides = rideRepository.findByUserId(userId);
    return rides.stream()
        .map(ride -> {
            Driver driver = driverRepository.findById(ride.getDriverId()); // N queries!
            return toDTO(ride, driver);
        })
        .collect(Collectors.toList());
}

// Optimized with JOIN FETCH - GOOD
@Query("SELECT r FROM Ride r JOIN FETCH r.driver WHERE r.userId = :userId")
List<Ride> findByUserIdWithDriver(@Param("userId") Long userId);

// Or use EntityGraph
@EntityGraph(attributePaths = {"driver", "payment"})
List<Ride> findByUserId(Long userId);
```

---

### 6. Caching Strategy Enhancement

**Multi-Level Caching:**

```
┌─────────────────────────────────────────────────────────────┐
│              Multi-Level Cache Architecture                  │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  Request Flow:                                               │
│                                                               │
│  ┌──────────┐                                                │
│  │  Client  │                                                │
│  └────┬─────┘                                                │
│       │                                                       │
│       ▼                                                       │
│  ┌─────────────────┐                                         │
│  │  L1: Caffeine   │  (In-Memory, Local)                    │
│  │  Cache          │  TTL: 30s, Size: 10,000                │
│  └────┬────────────┘                                         │
│       │ Cache Miss                                           │
│       ▼                                                       │
│  ┌─────────────────┐                                         │
│  │  L2: Redis      │  (Distributed)                         │
│  │  Cache          │  TTL: 5min, Shared across instances    │
│  └────┬────────────┘                                         │
│       │ Cache Miss                                           │
│       ▼                                                       │
│  ┌─────────────────┐                                         │
│  │  Database       │                                         │
│  └─────────────────┘                                         │
└─────────────────────────────────────────────────────────────┘
```

```java
// Multi-Level Cache Configuration
@Configuration
@EnableCaching
public class CacheConfig {
    
    @Bean
    public CacheManager cacheManager(RedisConnectionFactory redisConnectionFactory) {
        // L1: Caffeine (local)
        CaffeineCacheManager caffeineCacheManager = new CaffeineCacheManager();
        caffeineCacheManager.setCaffeine(Caffeine.newBuilder()
            .maximumSize(10_000)
            .expireAfterWrite(30, TimeUnit.SECONDS)
            .recordStats());
        
        // L2: Redis (distributed)
        RedisCacheConfiguration redisCacheConfig = RedisCacheConfiguration.defaultCacheConfig()
            .entryTtl(Duration.ofMinutes(5))
            .serializeValuesWith(RedisSerializationContext.SerializationPair
                .fromSerializer(new GenericJackson2JsonRedisSerializer()));
        
        RedisCacheManager redisCacheManager = RedisCacheManager.builder(redisConnectionFactory)
            .cacheDefaults(redisCacheConfig)
            .build();
        
        // Combine both
        return new CompositeCacheManager(caffeineCacheManager, redisCacheManager);
    }
}

// Cache Usage with Patterns
@Service
@RequiredArgsConstructor
public class DriverService {
    
    // Cache-Aside Pattern
    @Cacheable(value = "drivers", key = "#driverId")
    public Driver getDriver(Long driverId) {
        return driverRepository.findById(driverId)
            .orElseThrow(() -> new DriverNotFoundException(driverId));
    }
    
    // Write-Through Pattern
    @CachePut(value = "drivers", key = "#driver.id")
    public Driver updateDriver(Driver driver) {
        return driverRepository.save(driver);
    }
    
    // Cache Eviction
    @CacheEvict(value = "drivers", key = "#driverId")
    public void deleteDriver(Long driverId) {
        driverRepository.deleteById(driverId);
    }
    
    // Geo-spatial caching for nearby drivers
    public List<Driver> findNearbyDrivers(double lat, double lon, double radius) {
        String key = String.format("nearby:drivers:%f:%f:%f", lat, lon, radius);
        
        // Try Redis Geo commands
        GeoResults<RedisGeoCommands.GeoLocation<String>> results = 
            redisTemplate.opsForGeo().radius(
                "driver:locations",
                new Circle(new Point(lon, lat), new Distance(radius, Metrics.KILOMETERS))
            );
        
        return results.getContent().stream()
            .map(result -> getDriver(Long.parseLong(result.getContent().getName())))
            .collect(Collectors.toList());
    }
}
```

**Cache Invalidation Strategies:**

```java
// Event-based cache invalidation
@Component
@RequiredArgsConstructor
public class CacheInvalidationListener {
    
    private final CacheManager cacheManager;
    
    @KafkaListener(topics = "driver-events")
    public void handleDriverEvent(DriverEvent event) {
        if (event instanceof DriverUpdatedEvent) {
            Cache cache = cacheManager.getCache("drivers");
            if (cache != null) {
                cache.evict(event.getDriverId());
            }
        }
    }
}
```

---

### 7. Security Hardening

#### A. Enhanced JWT Security

```java
// JWT Configuration with Refresh Tokens
@Configuration
public class JwtConfig {
    
    @Value("${jwt.secret}")
    private String secret;
    
    @Value("${jwt.access-token-expiration}")
    private long accessTokenExpiration; // 15 minutes
    
    @Value("${jwt.refresh-token-expiration}")
    private long refreshTokenExpiration; // 7 days
    
    public String generateAccessToken(UserDetails userDetails) {
        return Jwts.builder()
            .setSubject(userDetails.getUsername())
            .claim("type", "access")
            .claim("authorities", userDetails.getAuthorities())
            .setIssuedAt(new Date())
            .setExpiration(new Date(System.currentTimeMillis() + accessTokenExpiration))
            .signWith(getSigningKey(), SignatureAlgorithm.HS512)
            .compact();
    }
    
    public String generateRefreshToken(UserDetails userDetails) {
        return Jwts.builder()
            .setSubject(userDetails.getUsername())
            .claim("type", "refresh")
            .setIssuedAt(new Date())
            .setExpiration(new Date(System.currentTimeMillis() + refreshTokenExpiration))
            .signWith(getSigningKey(), SignatureAlgorithm.HS512)
            .compact();
    }
    
    private Key getSigningKey() {
        byte[] keyBytes = Decoders.BASE64.decode(secret);
        return Keys.hmacShaKeyFor(keyBytes);
    }
}

// Token Blacklist (for logout)
@Service
@RequiredArgsConstructor
public class TokenBlacklistService {
    
    private final RedisTemplate<String, String> redisTemplate;
    
    public void blacklistToken(String token, long expirationTime) {
        String key = "blacklist:token:" + token;
        redisTemplate.opsForValue().set(key, "true", expirationTime, TimeUnit.MILLISECONDS);
    }
    
    public boolean isBlacklisted(String token) {
        String key = "blacklist:token:" + token;
        return Boolean.TRUE.equals(redisTemplate.hasKey(key));
    }
}
```

#### B. Rate Limiting per User/IP

```java
// Advanced Rate Limiting
@Component
@RequiredArgsConstructor
public class RateLimitingFilter extends OncePerRequestFilter {
    
    private final RedisTemplate<String, String> redisTemplate;
    
    @Override
    protected void doFilterInternal(
        HttpServletRequest request,
        HttpServletResponse response,
        FilterChain filterChain
    ) throws ServletException, IOException {
        
        String userId = extractUserId(request);
        String ipAddress = request.getRemoteAddr();
        
        // Rate limit by user
        if (!checkRateLimit("user:" + userId, 100, 60)) { // 100 req/min
            response.setStatus(HttpStatus.TOO_MANY_REQUESTS.value());
            response.getWriter().write("Rate limit exceeded for user");
            return;
        }
        
        // Rate limit by IP
        if (!checkRateLimit("ip:" + ipAddress, 1000, 60)) { // 1000 req/min
            response.setStatus(HttpStatus.TOO_MANY_REQUESTS.value());
            response.getWriter().write("Rate limit exceeded for IP");
            return;
        }
        
        filterChain.doFilter(request, response);
    }
    
    private boolean checkRateLimit(String key, int maxRequests, int windowSeconds) {
        String redisKey = "rate_limit:" + key;
        Long currentCount = redisTemplate.opsForValue().increment(redisKey);
        
        if (currentCount == 1) {
            redisTemplate.expire(redisKey, windowSeconds, TimeUnit.SECONDS);
        }
        
        return currentCount <= maxRequests;
    }
}
```

#### C. Input Validation & Sanitization

```java
// Custom Validators
@Target({ElementType.FIELD, ElementType.PARAMETER})
@Retention(RetentionPolicy.RUNTIME)
@Constraint(validatedBy = CoordinateValidator.class)
public @interface ValidCoordinate {
    String message() default "Invalid coordinate";
    Class<?>[] groups() default {};
    Class<? extends Payload>[] payload() default {};
}

public class CoordinateValidator implements ConstraintValidator<ValidCoordinate, Double> {
    
    @Override
    public boolean isValid(Double value, ConstraintValidatorContext context) {
        if (value == null) return false;
        return value >= -180.0 && value <= 180.0;
    }
}

// DTO with validation
public class RideRequestDTO {
    
    @NotNull(message = "Pickup latitude is required")
    @ValidCoordinate
    private Double pickupLatitude;
    
    @NotNull(message = "Pickup longitude is required")
    @ValidCoordinate
    private Double pickupLongitude;
    
    @NotBlank(message = "Pickup address is required")
    @Size(min = 5, max = 255)
    @Pattern(regexp = "^[a-zA-Z0-9\\s,.-]+$", message = "Invalid address format")
    private String pickupAddress;
}
```

#### D. SQL Injection Prevention

```java
// Always use parameterized queries
@Repository
public interface RideRepository extends JpaRepository<Ride, Long> {
    
    // GOOD - Parameterized
    @Query("SELECT r FROM Ride r WHERE r.userId = :userId AND r.status = :status")
    List