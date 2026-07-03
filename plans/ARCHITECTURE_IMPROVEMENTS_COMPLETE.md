# 🏗️ Production-Grade Architecture Improvements - Uber Clone

## Executive Summary

This document provides **comprehensive architectural improvements** to transform your Uber clone from a hobby project into a **production-grade, enterprise-level application**. All recommendations are based on real-world patterns used by companies like Uber, Lyft, DoorDash, and other ride-hailing platforms.

**Key Focus Areas:**
- Event-Driven Architecture
- Resilience & Fault Tolerance
- Advanced Security
- Performance Optimization
- Scalability Patterns
- Observability & Monitoring
- Data Consistency
- Frontend Best Practices

---

## 📋 Quick Wins (Implement First)

### Priority 1: Critical for Production
1. ✅ **API Gateway** - Spring Cloud Gateway for centralized routing
2. ✅ **Circuit Breakers** - Resilience4j for fault tolerance
3. ✅ **Distributed Tracing** - OpenTelemetry + Jaeger
4. ✅ **Rate Limiting** - Redis-based per user/IP
5. ✅ **Health Checks** - Comprehensive readiness/liveness probes

### Priority 2: Performance & Scale
6. ✅ **Event-Driven Architecture** - Apache Kafka for async communication
7. ✅ **Database Read Replicas** - Separate read/write traffic
8. ✅ **Multi-Level Caching** - Caffeine (L1) + Redis (L2)
9. ✅ **Connection Pooling** - Optimized HikariCP configuration
10. ✅ **Geospatial Optimization** - PostGIS + Redis Geo

### Priority 3: Advanced Features
11. ✅ **Feature Flags** - Togglz for gradual rollouts
12. ✅ **Saga Pattern** - Distributed transaction management
13. ✅ **Outbox Pattern** - Reliable event publishing
14. ✅ **Blue-Green Deployment** - Zero-downtime releases
15. ✅ **Chaos Engineering** - Resilience testing

---

## 🎯 Detailed Improvements

## 1. Event-Driven Architecture with Apache Kafka

### Why This Matters
Real-time ride-hailing requires **asynchronous, loosely-coupled communication** between services. Kafka provides:
- ✅ High throughput (millions of events/sec)
- ✅ Event sourcing for audit trails
- ✅ Replay capability for debugging
- ✅ Fault tolerance with replication

### Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    Event-Driven Flow                             │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────┐                                                │
│  │ Ride Service │ ──┐                                            │
│  └──────────────┘   │                                            │
│                     │ Publish: RideRequestedEvent                │
│                     ▼                                             │
│              ┌──────────────────┐                                │
│              │  Kafka Cluster   │                                │
│              │  (3 brokers)     │                                │
│              └────────┬─────────┘                                │
│                       │                                           │
│         ┌─────────────┼─────────────┬──────────────┐            │
│         │             │             │              │            │
│         ▼             ▼             ▼              ▼            │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────┐       │
│  │ Driver   │  │ Payment  │  │Notification│ │Analytics │       │
│  │ Service  │  │ Service  │  │  Service   │ │ Service  │       │
│  └──────────┘  └──────────┘  └──────────┘  └──────────┘       │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

### Implementation

#### Docker Compose Setup

```yaml
# docker-compose.yml
services:
  zookeeper:
    image: confluentinc/cp-zookeeper:7.5.0
    environment:
      ZOOKEEPER_CLIENT_PORT: 2181
      ZOOKEEPER_TICK_TIME: 2000
    ports:
      - "2181:2181"
    volumes:
      - zookeeper_data:/var/lib/zookeeper/data

  kafka:
    image: confluentinc/cp-kafka:7.5.0
    depends_on:
      - zookeeper
    ports:
      - "9092:9092"
      - "9093:9093"
    environment:
      KAFKA_BROKER_ID: 1
      KAFKA_ZOOKEEPER_CONNECT: zookeeper:2181
      KAFKA_ADVERTISED_LISTENERS: PLAINTEXT://kafka:9092,PLAINTEXT_HOST://localhost:9093
      KAFKA_LISTENER_SECURITY_PROTOCOL_MAP: PLAINTEXT:PLAINTEXT,PLAINTEXT_HOST:PLAINTEXT
      KAFKA_INTER_BROKER_LISTENER_NAME: PLAINTEXT
      KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR: 1
      KAFKA_AUTO_CREATE_TOPICS_ENABLE: "true"
    volumes:
      - kafka_data:/var/lib/kafka/data

  kafka-ui:
    image: provectuslabs/kafka-ui:latest
    depends_on:
      - kafka
    ports:
      - "8090:8080"
    environment:
      KAFKA_CLUSTERS_0_NAME: local
      KAFKA_CLUSTERS_0_BOOTSTRAPSERVERS: kafka:9092

volumes:
  zookeeper_data:
  kafka_data:
```

#### Spring Boot Configuration

```yaml
# application.yml
spring:
  kafka:
    bootstrap-servers: localhost:9093
    producer:
      key-serializer: org.apache.kafka.common.serialization.StringSerializer
      value-serializer: org.springframework.kafka.support.serializer.JsonSerializer
      acks: all
      retries: 3
      properties:
        enable.idempotence: true
        max.in.flight.requests.per.connection: 5
    consumer:
      key-deserializer: org.apache.kafka.common.serialization.StringDeserializer
      value-deserializer: org.springframework.kafka.support.serializer.JsonDeserializer
      group-id: ${spring.application.name}
      auto-offset-reset: earliest
      enable-auto-commit: false
      properties:
        spring.json.trusted.packages: "*"
```

#### Domain Events

```java
// Base Event
@Data
@SuperBuilder
@NoArgsConstructor
@AllArgsConstructor
public abstract class DomainEvent {
    private String eventId;
    private String eventType;
    private Instant timestamp;
    private String aggregateId;
    private Integer version;
}

// Ride Events
@Data
@SuperBuilder
@EqualsAndHashCode(callSuper = true)
public class RideRequestedEvent extends DomainEvent {
    private Long rideId;
    private Long userId;
    private Location pickupLocation;
    private Location dropoffLocation;
    private RideType rideType;
    private BigDecimal estimatedFare;
}

@Data
@SuperBuilder
@EqualsAndHashCode(callSuper = true)
public class RideAcceptedEvent extends DomainEvent {
    private Long rideId;
    private Long driverId;
    private String driverName;
    private String vehicleInfo;
    private Integer estimatedArrivalMinutes;
}

@Data
@SuperBuilder
@EqualsAndHashCode(callSuper = true)
public class RideCompletedEvent extends DomainEvent {
    private Long rideId;
    private Long userId;
    private Long driverId;
    private BigDecimal finalFare;
    private Double distanceKm;
    private Integer durationMinutes;
    private LocalDateTime completedAt;
}
```

#### Event Publisher

```java
@Service
@RequiredArgsConstructor
@Slf4j
public class RideEventPublisher {
    
    private final KafkaTemplate<String, DomainEvent> kafkaTemplate;
    
    private static final String RIDE_EVENTS_TOPIC = "ride-events";
    
    public void publishRideRequested(Ride ride) {
        RideRequestedEvent event = RideRequestedEvent.builder()
            .eventId(UUID.randomUUID().toString())
            .eventType("RideRequested")
            .timestamp(Instant.now())
            .aggregateId(ride.getId().toString())
            .version(1)
            .rideId(ride.getId())
            .userId(ride.getUserId())
            .pickupLocation(ride.getPickupLocation())
            .dropoffLocation(ride.getDropoffLocation())
            .rideType(ride.getRideType())
            .estimatedFare(ride.getEstimatedFare())
            .build();
        
        publishEvent(event);
    }
    
    public void publishRideAccepted(Ride ride, Driver driver) {
        RideAcceptedEvent event = RideAcceptedEvent.builder()
            .eventId(UUID.randomUUID().toString())
            .eventType("RideAccepted")
            .timestamp(Instant.now())
            .aggregateId(ride.getId().toString())
            .version(1)
            .rideId(ride.getId())
            .driverId(driver.getId())
            .driverName(driver.getName())
            .vehicleInfo(driver.getVehicle().getInfo())
            .estimatedArrivalMinutes(calculateETA(driver, ride))
            .build();
        
        publishEvent(event);
    }
    
    private void publishEvent(DomainEvent event) {
        try {
            ListenableFuture<SendResult<String, DomainEvent>> future = 
                kafkaTemplate.send(RIDE_EVENTS_TOPIC, event.getAggregateId(), event);
            
            future.addCallback(
                result -> log.info("Published event: {} for aggregate: {}", 
                    event.getEventType(), event.getAggregateId()),
                ex -> log.error("Failed to publish event: {}", event.getEventType(), ex)
            );
        } catch (Exception e) {
            log.error("Error publishing event: {}", event.getEventType(), e);
            throw new EventPublishException("Failed to publish event", e);
        }
    }
}
```

#### Event Consumer

```java
@Service
@RequiredArgsConstructor
@Slf4j
public class RideEventConsumer {
    
    private final DriverService driverService;
    private final NotificationService notificationService;
    private final PaymentService paymentService;
    
    @KafkaListener(
        topics = "ride-events",
        groupId = "driver-service",
        containerFactory = "kafkaListenerContainerFactory"
    )
    public void handleRideEvent(DomainEvent event, Acknowledgment acknowledgment) {
        try {
            log.info("Received event: {} for aggregate: {}", 
                event.getEventType(), event.getAggregateId());
            
            switch (event.getEventType()) {
                case "RideRequested":
                    handleRideRequested((RideRequestedEvent) event);
                    break;
                case "RideAccepted":
                    handleRideAccepted((RideAcceptedEvent) event);
                    break;
                case "RideCompleted":
                    handleRideCompleted((RideCompletedEvent) event);
                    break;
                default:
                    log.warn("Unknown event type: {}", event.getEventType());
            }
            
            acknowledgment.acknowledge();
        } catch (Exception e) {
            log.error("Error processing event: {}", event.getEventType(), e);
            // Don't acknowledge - message will be redelivered
        }
    }
    
    private void handleRideRequested(RideRequestedEvent event) {
        // Find nearby drivers
        List<Driver> nearbyDrivers = driverService.findNearbyDrivers(
            event.getPickupLocation(),
            5.0 // 5km radius
        );
        
        // Notify drivers
        nearbyDrivers.forEach(driver -> 
            notificationService.notifyDriverOfRideRequest(driver, event)
        );
    }
    
    private void handleRideAccepted(RideAcceptedEvent event) {
        // Notify rider
        notificationService.notifyRiderOfAcceptance(event);
    }
    
    private void handleRideCompleted(RideCompletedEvent event) {
        // Process payment
        paymentService.processPayment(event.getRideId(), event.getFinalFare());
        
        // Send receipts
        notificationService.sendReceipt(event);
    }
}
```

### Benefits
- ✅ **Loose Coupling**: Services don't need to know about each other
- ✅ **Scalability**: Each consumer can scale independently
- ✅ **Reliability**: Events are persisted and can be replayed
- ✅ **Audit Trail**: Complete history of all domain events
- ✅ **Flexibility**: Easy to add new consumers without changing producers

---

## 2. API Gateway with Spring Cloud Gateway

### Why This Matters
A production system needs a **single entry point** for:
- Authentication & Authorization
- Rate Limiting
- Request/Response Transformation
- Circuit Breaking
- Load Balancing
- Centralized Logging

### Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                    API Gateway Pattern                           │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌──────────────┐                                                │
│  │   Clients    │                                                │
│  │ (Web/Mobile) │                                                │
│  └──────┬───────┘                                                │
│         │ HTTPS                                                  │
│         ▼                                                         │
│  ┌──────────────────────────────────────────────────────────┐   │
│  │         Spring Cloud Gateway :8080                        │   │
│  ├──────────────────────────────────────────────────────────┤   │
│  │  ┌────────────────────────────────────────────────────┐  │   │
│  │  │ Pre-Filters:                                       │  │   │
│  │  │  - JWT Authentication                              │  │   │
│  │  │  - Rate Limiting (Redis)                           │  │   │
│  │  │  - Request Logging                                 │  │   │
│  │  │  - Correlation ID                                  │  │   │
│  │  └────────────────────────────────────────────────────┘  │   │
│  │  ┌────────────────────────────────────────────────────┐  │   │
│  │  │ Routing:                                           │  │   │
│  │  │  - /api/v1/users/** → User Service                │  │   │
│  │  │  - /api/v1/drivers/** → Driver Service            │  │   │
│  │  │  - /api/v1/rides/** → Ride Service                │  │   │
│  │  └────────────────────────────────────────────────────┘  │   │
│  │  ┌────────────────────────────────────────────────────┐  │   │
│  │  │ Post-Filters:                                      │  │   │
│  │  │  - Response Logging                                │  │   │
│  │  │  - Metrics Collection                              │  │   │
│  │  └────────────────────────────────────────────────────┘  │   │
│  └──────┬───────────────────────────────────────────────────┘   │
│         │                                                         │
│         ├──────────┬──────────┬──────────┬──────────┐           │
│         ▼          ▼          ▼          ▼          ▼           │
│    ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐ ┌────────┐     │
│    │  User  │ │ Driver │ │  Ride  │ │Payment │ │ Notify │     │
│    │:8081   │ │:8082   │ │:8083   │ │:8084   │ │:8085   │     │
│    └────────┘ └────────┘ └────────┘ └────────┘ └────────┘     │
└─────────────────────────────────────────────────────────────────┘
```

### Implementation

#### Dependencies

```xml
<!-- pom.xml -->
<dependencies>
    <dependency>
        <groupId>org.springframework.cloud</groupId>
        <artifactId>spring-cloud-starter-gateway</artifactId>
    </dependency>
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-data-redis-reactive</artifactId>
    </dependency>
    <dependency>
        <groupId>org.springframework.cloud</groupId>
        <artifactId>spring-cloud-starter-circuitbreaker-reactor-resilience4j</artifactId>
    </dependency>
</dependencies>
```

#### Gateway Configuration

```java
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
                        .setStatuses(HttpStatus.INTERNAL_SERVER_ERROR)
                        .setBackoff(Duration.ofMillis(100), Duration.ofMillis(1000), 2, true))
                    .addRequestHeader("X-Gateway-Request", "true")
                    .removeRequestHeader("Cookie"))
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
            
            // Payment Service Routes
            .route("payment-service", r -> r
                .path("/api/v1/payments/**", "/api/v1/wallets/**")
                .filters(f -> f
                    .circuitBreaker(c -> c.setName("paymentServiceCircuitBreaker"))
                    .requestRateLimiter(c -> c.setRateLimiter(redisRateLimiter())))
                .uri("lb://payment-service"))
            
            .build();
    }
    
    @Bean
    public RedisRateLimiter redisRateLimiter() {
        return new RedisRateLimiter(
            10,  // replenishRate: tokens per second
            20,  // burstCapacity: maximum tokens
            1    // requestedTokens: tokens per request
        );
    }
    
    @Bean
    public KeyResolver userKeyResolver() {
        return exchange -> Mono.just(
            exchange.getRequest()
                .getHeaders()
                .getFirst("X-User-Id") != null 
                    ? exchange.getRequest().getHeaders().getFirst("X-User-Id")
                    : exchange.getRequest().getRemoteAddress().getAddress().getHostAddress()
        );
    }
}
```

#### Global Filters

```java
@Component
@Slf4j
public class AuthenticationFilter implements GlobalFilter, Ordered {
    
    @Autowired
    private JwtTokenProvider jwtTokenProvider;
    
    private static final List<String> PUBLIC_PATHS = Arrays.asList(
        "/api/v1/users/register",
        "/api/v1/users/login",
        "/actuator/health"
    );
    
    @Override
    public Mono<Void> filter(ServerWebExchange exchange, GatewayFilterChain chain) {
        String path = exchange.getRequest().getPath().toString();
        
        // Skip authentication for public paths
        if (PUBLIC_PATHS.stream().anyMatch(path::startsWith)) {
            return chain.filter(exchange);
        }
        
        // Extract JWT token
        String token = extractToken(exchange.getRequest());
        
        if (token == null || !jwtTokenProvider.validateToken(token)) {
            exchange.getResponse().setStatusCode(HttpStatus.UNAUTHORIZED);
            return exchange.getResponse().setComplete();
        }
        
        // Add user info to headers
        String userId = jwtTokenProvider.getUserIdFromToken(token);
        ServerHttpRequest modifiedRequest = exchange.getRequest().mutate()
            .header("X-User-Id", userId)
            .build();
        
        return chain.filter(exchange.mutate().request(modifiedRequest).build());
    }
    
    private String extractToken(ServerHttpRequest request) {
        String bearerToken = request.getHeaders().getFirst(HttpHeaders.AUTHORIZATION);
        if (bearerToken != null && bearerToken.startsWith("Bearer ")) {
            return bearerToken.substring(7);
        }
        return null;
    }
    
    @Override
    public int getOrder() {
        return -100; // Execute before other filters
    }
}

@Component
@Slf4j
public class LoggingFilter implements GlobalFilter, Ordered {
    
    @Override
    public Mono<Void> filter(ServerWebExchange exchange, GatewayFilterChain chain) {
        String correlationId = UUID.randomUUID().toString();
        
        ServerHttpRequest request = exchange.getRequest().mutate()
            .header("X-Correlation-ID", correlationId)
            .build();
        
        log.info("Request: {} {} - Correlation ID: {}",
            request.getMethod(),
            request.getPath(),
            correlationId);
        
        long startTime = System.currentTimeMillis();
        
        return chain.filter(exchange.mutate().request(request).build())
            .then(Mono.fromRunnable(() -> {
                long duration = System.currentTimeMillis() - startTime;
                log.info("Response: {} - Duration: {}ms - Correlation ID: {}",
                    exchange.getResponse().getStatusCode(),
                    duration,
                    correlationId);
            }));
    }
    
    @Override
    public int getOrder() {
        return -99;
    }
}
```

#### Fallback Controller

```java
@RestController
@RequestMapping("/fallback")
public class FallbackController {
    
    @GetMapping("/users")
    public ResponseEntity<ErrorResponse> userServiceFallback() {
        return ResponseEntity.status(HttpStatus.SERVICE_UNAVAILABLE)
            .body(ErrorResponse.builder()
                .message("User service is temporarily unavailable")
                .timestamp(LocalDateTime.now())
                .build());
    }
    
    @GetMapping("/drivers")
    public ResponseEntity<ErrorResponse> driverServiceFallback() {
        return ResponseEntity.status(HttpStatus.SERVICE_UNAVAILABLE)
            .body(ErrorResponse.builder()
                .message("Driver service is temporarily unavailable")
                .timestamp(LocalDateTime.now())
                .build());
    }
}
```

---

## 3. Resilience Patterns with Resilience4j

### Circuit Breaker Pattern

```java
// Configuration
@Configuration
public class Resilience4jConfig {
    
    @Bean
    public CircuitBreakerConfig circuitBreakerConfig() {
        return CircuitBreakerConfig.custom()
            .failureRateThreshold(50) // Open if 50% failures
            .slowCallRateThreshold(50) // Open if 50% slow calls
            .slowCallDurationThreshold(Duration.ofSeconds(2))
            .waitDurationInOpenState(Duration.ofSeconds(30))
            .slidingWindowType(CircuitBreakerConfig.SlidingWindowType.COUNT_BASED)
            .slidingWindowSize(10)
            .minimumNumberOfCalls(5)
            .permittedNumberOfCallsInHalfOpenState(3)
            .automaticTransitionFromOpenToHalfOpenEnabled(true)
            .recordExceptions(IOException.class, TimeoutException.class)
            .ignoreExceptions(BusinessException.class)
            .build();
    }
    
    @Bean
    public RetryConfig retryConfig() {
        return RetryConfig.custom()
            .maxAttempts(3)
            .waitDuration(Duration.ofMillis(500))
            .intervalFunction(IntervalFunction.ofExponentialBackoff(500, 2))
            .retryExceptions(IOException.class, TimeoutException.class)
            .ignoreExceptions(BusinessException.class)
            .build();
    }
    
    @Bean
    public BulkheadConfig bulkheadConfig() {
        return BulkheadConfig.custom()
            .maxConcurrentCalls(25)
            .maxWaitDuration(Duration.ofMillis(500))
            .build();
    }
    
    @Bean
    public RateLimiterConfig rateLimiterConfig() {
        return RateLimiterConfig.custom()
            .limitRefreshPeriod(Duration.ofSeconds(1))
            .limitForPeriod(10)
            .timeoutDuration(Duration.ofMillis(500))
            .build();
    }
}

// Usage in Service
@Service
@RequiredArgsConstructor
@Slf4j
public class RideService {
    
    private final DriverServiceClient driverServiceClient;
    private final PaymentServiceClient paymentServiceClient;
    private final CircuitBreakerRegistry circuitBreakerRegistry;
    
    @CircuitBreaker(name = "driverService", fallbackMethod = "findDriversFallback")
    @Retry(name = "driverService")
    @Bulkhead(name = "driverService")
    @RateLimiter(name = "driverService")
    public List<Driver> findNearbyDrivers(Location location, double radiusKm) {
        log.info("Finding nearby drivers for location: {}", location);
        return driverServiceClient.findNearby(location, radiusKm);
    }
    
    // Fallback method
    private List<Driver> findDriversFallback(Location location, double radiusKm, Exception ex) {
        log.error("Failed to find drivers, using cached data", ex);
        return getCachedDrivers(location, radiusKm);
    }
    
    @CircuitBreaker(name = "paymentService", fallbackMethod = "processPaymentFallback")
    @Retry(name = "paymentService")
    public Payment processPayment(Long rideId, BigDecimal amount) {
        return paymentServiceClient.processPayment(rideId, amount);
    }
    
    private Payment processPaymentFallback(Long rideId, BigDecimal amount, Exception ex) {
        log.error("Payment processing failed, queuing for retry", ex);
        queuePaymentForRetry(rideId, amount);
        return Payment.builder()
            .status(PaymentStatus.PENDING)
            .message("Payment queued for processing")
            .build();
    }
}
```

### Circuit Breaker Monitoring

```java
@Component
@RequiredArgsConstructor
public class CircuitBreakerMetrics {
    
    private final CircuitBreakerRegistry circuitBreakerRegistry;
    private final MeterRegistry meterRegistry;
    
    @PostConstruct
    public void registerMetrics() {
        circuitBreakerRegistry.getAllCircuitBreakers().forEach(circuitBreaker -> {
            circuitBreaker.getEventPublisher()
                .onStateTransition(event -> {
                    log.warn("Circuit Breaker {} transitioned from {} to {}",
                        circuitBreaker.getName(),
                        event.getStateTransition().getFromState(),
                        event.getStateTransition().getToState());
                    
                    meterRegistry.counter("circuit.breaker.state.transition",
                        "name", circuitBreaker.getName(),
                        "from", event.getStateTransition().getFromState().toString(),
                        "to", event.getStateTransition().getToState().toString()
                    ).increment();
                });
            
            circuitBreaker.getEventPublisher()
                .onError(event -> {
                    meterRegistry.counter("circuit.breaker.error",
                        "name", circuitBreaker.getName(),
                        "error", event.getThrowable().getClass().getSimpleName()
                    ).increment();
                });
        });
    }
}
```

---

## 4. Distributed Tracing with OpenTelemetry + Jaeger

### Setup

```yaml
# docker-compose.yml
services:
  jaeger:
    image: jaegertracing/all-in-one:latest
    container_name: uber-jaeger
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
      COLLECTOR_OTLP_ENABLED: true
```

```xml
<!-- pom.xml -->
<dependencies>
    <dependency>
        <groupId>io.micrometer</groupId>
        <artifactId>micrometer-tracing-bridge-otel</artifactId>
    </dependency>
    <dependency>
        <groupId>io.opentelemetry</groupId>
        <artifactId>opentelemetry-exporter-otlp</artifactId>
    </dependency>
</dependencies>
```

```yaml
# application.yml
management:
  tracing:
    sampling:
      probability: 1.0  # 100% in dev, 0.1 (10%) in production
  otlp:
    tracing:
      endpoint: http://localhost:4318/v1/traces
```

### Custom Spans

```java
@Service
@RequiredArgsConstructor
public class RideService {
    
    private final Tracer tracer;
    
    public Ride createRide(RideRequest request) {
        Span span