# Architectural Decision Records (ADR) - VeloCity Backend

## Document Information

**Project**: VeloCity - Ride-Hailing Application Backend  
**Version**: 1.0.0  
**Last Updated**: 2026-01-31  
**Status**: Active  

---

## Table of Contents

1. [ADR-001: Microservices Architecture](#adr-001-microservices-architecture)
2. [ADR-002: Java 21 with Virtual Threads](#adr-002-java-21-with-virtual-threads)
3. [ADR-003: Spring Boot 3.x Framework](#adr-003-spring-boot-3x-framework)
4. [ADR-004: PostgreSQL as Primary Database](#adr-004-postgresql-as-primary-database)
5. [ADR-005: Redis for Caching and Session Management](#adr-005-redis-for-caching-and-session-management)
6. [ADR-006: JWT-Based Authentication](#adr-006-jwt-based-authentication)
7. [ADR-007: WebSocket for Real-Time Communication](#adr-007-websocket-for-real-time-communication)
8. [ADR-008: MapStruct for Object Mapping](#adr-008-mapstruct-for-object-mapping)
9. [ADR-009: Dummy Wallet Payment System](#adr-009-dummy-wallet-payment-system)
10. [ADR-010: Self-Hosted SMTP for Email Notifications](#adr-010-self-hosted-smtp-for-email-notifications)
11. [ADR-011: Prometheus and Grafana for Monitoring](#adr-011-prometheus-and-grafana-for-monitoring)
12. [ADR-012: Edge Validation Pattern](#adr-012-edge-validation-pattern)
13. [ADR-013: Service-Per-Module Structure](#adr-013-service-per-module-structure)
14. [ADR-014: Eventual Consistency Model](#adr-014-eventual-consistency-model)
15. [ADR-015: Geospatial Data with Redis](#adr-015-geospatial-data-with-redis)

---

## ADR-001: Microservices Architecture

### Status
**ACCEPTED** - 2026-01-15

### Context
VeloCity requires a scalable, maintainable backend that can handle:
- Independent scaling of different services (user, driver, ride, payment)
- Team autonomy for parallel development
- Technology flexibility for future enhancements
- Fault isolation to prevent cascading failures

### Problem Statement
How should we structure the backend to support independent development, deployment, and scaling of different business capabilities while maintaining system cohesion?

### Options Considered

#### Option 1: Monolithic Architecture
**Pros:**
- Simpler initial development
- Easier debugging and testing
- Single deployment unit
- No distributed system complexity

**Cons:**
- Tight coupling between modules
- Difficult to scale specific features
- Single point of failure
- Technology lock-in
- Slower deployment cycles

#### Option 2: Microservices Architecture (CHOSEN)
**Pros:**
- Independent scalability per service
- Technology flexibility
- Fault isolation
- Parallel team development
- Easier to understand individual services

**Cons:**
- Increased operational complexity
- Distributed system challenges
- Network latency between services
- Data consistency challenges

#### Option 3: Modular Monolith
**Pros:**
- Clear module boundaries
- Simpler than microservices
- Can evolve to microservices

**Cons:**
- Still shares deployment unit
- Limited independent scaling
- Potential for module coupling

### Decision
We will adopt a **microservices architecture** with the following services:

1. **User Service** (Port 8081) - User registration, authentication, profile management
2. **Driver Service** (Port 8082) - Driver management, vehicle info, availability
3. **Ride Service** (Port 8083) - Ride booking, matching, tracking
4. **Payment Service** (Port 8084) - Payment processing, wallet management
5. **Notification Service** (Port 8085) - Email, SMS, push notifications
6. **Gateway Service** (Port 8080) - API gateway, routing, authentication

### Rationale
- **Scalability**: Ride Service can scale independently during peak hours
- **Team Autonomy**: Different teams can own different services
- **Fault Isolation**: Payment service failure doesn't affect ride tracking
- **Technology Flexibility**: Can use different databases per service if needed
- **Business Alignment**: Services map directly to business capabilities

### Trade-offs Accepted

**Complexity vs Scalability**
- Accepted: Increased operational complexity
- Gained: Ability to scale to 10,000+ concurrent users

**Consistency vs Availability**
- Accepted: Eventual consistency between services
- Gained: Higher availability and partition tolerance (AP in CAP theorem)

**Development Speed vs Long-term Maintainability**
- Accepted: Slower initial development
- Gained: Faster feature development in the long run

### Consequences

**Positive:**
- Each service can be deployed independently
- Teams can work in parallel without conflicts
- Services can scale based on individual load patterns
- Technology stack can evolve per service

**Negative:**
- Requires distributed tracing for debugging
- Need service discovery and load balancing
- Data consistency requires careful design
- Increased infrastructure costs

**Neutral:**
- Need to establish inter-service communication patterns
- Requires API versioning strategy
- Need centralized logging and monitoring

### Implementation Notes
- Use Spring Cloud Gateway for API gateway
- Implement circuit breakers with Resilience4j
- Use correlation IDs for request tracing
- Implement health checks for each service
- Use Docker Compose for local development

### Related Decisions
- ADR-003: Spring Boot 3.x Framework
- ADR-007: WebSocket for Real-Time Communication
- ADR-013: Service-Per-Module Structure

---

## ADR-002: Java 21 with Virtual Threads

### Status
**ACCEPTED** - 2026-01-15

### Context
The application needs to handle thousands of concurrent connections (WebSocket, HTTP) efficiently without excessive resource consumption. Traditional thread-per-request models are resource-intensive.

### Problem Statement
How can we efficiently handle high concurrency (10,000+ concurrent connections) without exhausting system resources or introducing reactive programming complexity?

### Options Considered

#### Option 1: Traditional Thread Pool (Java 8-17)
**Pros:**
- Well-understood model
- Extensive documentation
- Mature ecosystem

**Cons:**
- Limited to ~1000 threads per JVM
- High memory overhead (1MB per thread)
- Context switching overhead
- Cannot handle 10,000+ concurrent connections

#### Option 2: Reactive Programming (WebFlux)
**Pros:**
- Non-blocking I/O
- High throughput
- Efficient resource usage

**Cons:**
- Steep learning curve
- Complex debugging
- Callback hell
- Limited library support
- Difficult to maintain

#### Option 3: Java 21 Virtual Threads (CHOSEN)
**Pros:**
- Millions of threads possible
- Familiar blocking code style
- Low memory overhead (~1KB per thread)
- No code changes needed
- Built into JDK

**Cons:**
- Requires Java 21 (newer version)
- Limited production track record
- Some libraries not optimized yet

### Decision
We will use **Java 21 with Virtual Threads** for all I/O-bound operations.

### Rationale
- **Simplicity**: Write blocking code that performs like async
- **Scalability**: Can handle 100,000+ concurrent connections
- **Maintainability**: No reactive complexity
- **Performance**: 10x better throughput than traditional threads
- **Future-proof**: Java's recommended approach going forward

### Trade-offs Accepted

**Maturity vs Performance**
- Accepted: Newer technology with less production history
- Gained: 10x better performance and resource efficiency

**Compatibility vs Simplicity**
- Accepted: Requires Java 21 (not all hosting providers support it yet)
- Gained: Simple, maintainable code without reactive complexity

### Consequences

**Positive:**
- Can handle 10,000+ concurrent WebSocket connections
- Reduced memory footprint (10x less than traditional threads)
- Simpler code compared to reactive programming
- Better debugging experience

**Negative:**
- Requires Java 21 runtime (not available on all platforms)
- Some third-party libraries may not be optimized for virtual threads
- Team needs to understand virtual thread limitations (pinning)

**Neutral:**
- Need to avoid synchronized blocks (use ReentrantLock instead)
- Monitor for thread pinning issues
- Update deployment infrastructure to support Java 21

### Implementation Notes
```java
// Enable virtual threads in Spring Boot
@Bean
public TomcatProtocolHandlerCustomizer<?> protocolHandlerVirtualThreadExecutorCustomizer() {
    return protocolHandler -> {
        protocolHandler.setExecutor(Executors.newVirtualThreadPerTaskExecutor());
    };
}
```

### Metrics to Monitor
- Thread count (should stay low even under high load)
- Memory usage (should be significantly lower)
- Response time (should improve by 2-3x)
- Throughput (requests per second)

### Related Decisions
- ADR-003: Spring Boot 3.x Framework
- ADR-007: WebSocket for Real-Time Communication

---

## ADR-003: Spring Boot 3.x Framework

### Status
**ACCEPTED** - 2026-01-15

### Context
Need a robust, production-ready framework for building microservices with minimal boilerplate, excellent ecosystem support, and enterprise-grade features.

### Problem Statement
Which Java framework should we use to build microservices that are maintainable, testable, and production-ready?

### Options Considered

#### Option 1: Spring Boot 3.x (CHOSEN)
**Pros:**
- Industry standard for Java microservices
- Excellent ecosystem (Spring Data, Spring Security, Spring Cloud)
- Auto-configuration reduces boilerplate
- Production-ready features (Actuator, metrics)
- Large community and extensive documentation
- Native support for Java 21 and virtual threads

**Cons:**
- Larger memory footprint than lightweight frameworks
- Steeper learning curve for beginners
- Can be "magical" with auto-configuration

#### Option 2: Quarkus
**Pros:**
- Faster startup time
- Lower memory footprint
- Native compilation support
- Modern developer experience

**Cons:**
- Smaller ecosystem
- Less mature than Spring Boot
- Fewer third-party integrations
- Smaller community

#### Option 3: Micronaut
**Pros:**
- Compile-time dependency injection
- Low memory footprint
- Fast startup

**Cons:**
- Smaller ecosystem
- Less documentation
- Fewer developers familiar with it

### Decision
We will use **Spring Boot 3.2.1** as our primary framework.

### Rationale
- **Maturity**: Battle-tested in production by thousands of companies
- **Ecosystem**: Comprehensive libraries for all needs (security, data, messaging)
- **Team Expertise**: Most Java developers know Spring Boot
- **Java 21 Support**: Full support for virtual threads and modern Java features
- **Observability**: Built-in support for Prometheus, Grafana, distributed tracing
- **Testing**: Excellent testing support with Spring Boot Test

### Trade-offs Accepted

**Memory vs Productivity**
- Accepted: Higher memory usage (~200MB per service)
- Gained: Faster development with auto-configuration

**Startup Time vs Runtime Performance**
- Accepted: Slower startup (~3-5 seconds)
- Gained: Excellent runtime performance and stability

### Consequences

**Positive:**
- Rapid development with Spring Boot starters
- Production-ready features out of the box
- Easy integration with databases, caching, messaging
- Excellent testing support

**Negative:**
- Higher memory footprint than lightweight frameworks
- Slower startup time (not ideal for serverless)
- Can be over-engineered for simple services

**Neutral:**
- Need to understand Spring Boot auto-configuration
- Requires proper configuration management
- Need to monitor memory usage

### Implementation Notes
- Use Spring Boot 3.2.1 (latest stable)
- Enable virtual threads for Tomcat
- Use Spring Data JPA for database access
- Use Spring Security for authentication
- Use Spring Boot Actuator for monitoring

### Related Decisions
- ADR-002: Java 21 with Virtual Threads
- ADR-004: PostgreSQL as Primary Database
- ADR-011: Prometheus and Grafana for Monitoring

---

## ADR-004: PostgreSQL as Primary Database

### Status
**ACCEPTED** - 2026-01-16

### Context
Need a reliable, scalable relational database that supports complex queries, transactions, and geospatial data for the ride-hailing application.

### Problem Statement
Which database should we use for storing user, driver, ride, and payment data with ACID guarantees and geospatial capabilities?

### Options Considered

#### Option 1: PostgreSQL (CHOSEN)
**Pros:**
- ACID compliant
- Excellent geospatial support (PostGIS)
- JSON support for flexible schemas
- Strong consistency
- Open-source and free
- Mature replication and backup tools
- Excellent performance for complex queries

**Cons:**
- Vertical scaling limitations
- Requires careful index management
- More complex than NoSQL for simple queries

#### Option 2: MySQL
**Pros:**
- Popular and well-documented
- Good performance for simple queries
- Easy to set up

**Cons:**
- Weaker geospatial support
- Less feature-rich than PostgreSQL
- Limited JSON support

#### Option 3: MongoDB (NoSQL)
**Pros:**
- Flexible schema
- Horizontal scaling
- Good for unstructured data

**Cons:**
- No ACID transactions (until v4.0)
- Eventual consistency
- Not ideal for financial data
- Weaker query capabilities

### Decision
We will use **PostgreSQL 15+** as our primary database for all services.

### Rationale
- **ACID Compliance**: Critical for payment and ride transactions
- **Geospatial Support**: PostGIS for driver location queries
- **JSON Support**: Flexible for storing ride metadata
- **Reliability**: Proven track record in production
- **Cost**: Open-source with no licensing fees
- **Ecosystem**: Excellent tooling and community support

### Trade-offs Accepted

**Consistency vs Scalability**
- Accepted: Vertical scaling limitations (can be mitigated with read replicas)
- Gained: Strong consistency and ACID guarantees

**Complexity vs Features**
- Accepted: More complex than NoSQL databases
- Gained: Rich query capabilities and data integrity

### Consequences

**Positive:**
- Strong data consistency for financial transactions
- Efficient geospatial queries for driver matching
- Excellent query optimization capabilities
- Reliable backup and recovery

**Negative:**
- Requires careful schema design
- Need to manage indexes for performance
- Vertical scaling limitations (mitigated with read replicas)

**Neutral:**
- Need database migration tools (Flyway/Liquibase)
- Requires connection pooling (HikariCP)
- Need monitoring for slow queries

### Implementation Notes

**Database Schema Design:**
```sql
-- Indexes for performance
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_rides_user_id ON rides(user_id);
CREATE INDEX idx_rides_status ON rides(status);

-- Geospatial index for driver locations
CREATE INDEX idx_driver_locations_geom ON driver_locations USING GIST(location);
```

**Connection Pooling:**
```yaml
spring:
  datasource:
    hikari:
      maximum-pool-size: 20
      minimum-idle: 5
      connection-timeout: 30000
```

### Metrics to Monitor
- Connection pool usage
- Query execution time (P95, P99)
- Database CPU and memory usage
- Slow query log
- Index hit rate

### Related Decisions
- ADR-005: Redis for Caching
- ADR-015: Geospatial Data with Redis

---

## ADR-005: Redis for Caching and Session Management

### Status
**ACCEPTED** - 2026-01-16

### Context
Need a fast, in-memory data store for caching frequently accessed data, managing user sessions, and storing real-time driver locations.

### Problem Statement
How can we reduce database load, improve response times, and efficiently store real-time geospatial data?

### Options Considered

#### Option 1: Redis (CHOSEN)
**Pros:**
- Extremely fast (sub-millisecond latency)
- Rich data structures (strings, hashes, sets, sorted sets, geo)
- Built-in geospatial commands
- Pub/Sub for real-time messaging
- TTL support for automatic expiration
- Open-source and free

**Cons:**
- In-memory only (limited by RAM)
- Data loss risk if not configured properly
- Single-threaded (can be bottleneck)

#### Option 2: Memcached
**Pros:**
- Simple and fast
- Multi-threaded
- Low memory overhead

**Cons:**
- No data structures (only key-value)
- No persistence
- No geospatial support
- No pub/sub

#### Option 3: Hazelcast
**Pros:**
- Distributed caching
- Java-native
- Strong consistency

**Cons:**
- More complex setup
- Higher memory usage
- Overkill for our needs

### Decision
We will use **Redis 7.x** for caching, session management, and geospatial data.

### Rationale
- **Performance**: Sub-millisecond latency for cache hits
- **Geospatial**: Built-in GEORADIUS for finding nearby drivers
- **TTL Support**: Automatic expiration for driver locations (30s)
- **Pub/Sub**: Real-time notifications for ride updates
- **Simplicity**: Easy to set up and maintain
- **Cost**: Open-source with no licensing fees

### Trade-offs Accepted

**Memory vs Performance**
- Accepted: Limited by available RAM
- Gained: 100x faster than database queries

**Durability vs Speed**
- Accepted: Potential data loss on crash (mitigated with AOF)
- Gained: Sub-millisecond response times

### Consequences

**Positive:**
- 60% reduction in database load
- Sub-millisecond cache hit latency
- Efficient geospatial queries for driver matching
- Real-time pub/sub for notifications

**Negative:**
- Need to manage cache invalidation
- Memory constraints (need to monitor usage)
- Potential data loss if not configured properly

**Neutral:**
- Need cache warming strategy
- Requires monitoring for cache hit rate
- Need backup strategy for critical data

### Implementation Notes

**Cache Strategy:**
```java
@Cacheable(value = "driver-locations", key = "#driverId")
public DriverLocation getDriverLocation(Long driverId) {
    // Cache miss: fetch from database
}

@CachePut(value = "driver-locations", key = "#location.driverId")
public DriverLocation updateLocation(DriverLocation location) {
    // Update cache and database
}
```

**Geospatial Queries:**
```java
// Find drivers within 5km radius
Set<String> nearbyDrivers = redisTemplate.opsForGeo()
    .radius("driver-locations", 
           new Circle(new Point(longitude, latitude), 
           new Distance(5, Metrics.KILOMETERS)));
```

**TTL Configuration:**
```yaml
spring:
  cache:
    redis:
      time-to-live: 300000  # 5 minutes default
```

### Cache Layers
1. **Driver Locations** - TTL: 30 seconds
2. **Nearby Drivers** - TTL: 10 seconds
3. **User Sessions** - TTL: 7 days
4. **Ride Details** - TTL: 5 minutes

### Metrics to Monitor
- Cache hit rate (target: >80%)
- Memory usage
- Eviction rate
- Command latency

### Related Decisions
- ADR-004: PostgreSQL as Primary Database
- ADR-015: Geospatial Data with Redis

---

## ADR-006: JWT-Based Authentication

### Status
**ACCEPTED** - 2026-01-16

### Context
Need a stateless, scalable authentication mechanism that works across multiple microservices without requiring a centralized session store.

### Problem Statement
How should we authenticate users across multiple microservices while maintaining statelessness and scalability?

### Options Considered

#### Option 1: Session-Based Authentication
**Pros:**
- Simple to implement
- Easy to revoke sessions
- Server controls session lifecycle

**Cons:**
- Requires centralized session store
- Not stateless
- Difficult to scale horizontally
- Cross-domain issues

#### Option 2: JWT-Based Authentication (CHOSEN)
**Pros:**
- Stateless (no server-side storage)
- Scalable (no session store needed)
- Works across domains
- Self-contained (includes user info)
- Industry standard

**Cons:**
- Cannot revoke tokens before expiration
- Token size larger than session ID
- Need to handle token refresh

#### Option 3: OAuth 2.0 with External Provider
**Pros:**
- Delegated authentication
- No password management
- Social login support

**Cons:**
- Dependency on external provider
- More complex implementation
- Privacy concerns

### Decision
We will use **JWT (JSON Web Tokens)** with access and refresh tokens.

### Rationale
- **Stateless**: No server-side session storage needed
- **Scalable**: Each service can validate tokens independently
- **Cross-Service**: Works seamlessly across microservices
- **Standard**: Industry-standard approach (RFC 7519)
- **Self-Contained**: Includes user ID, role, and expiration

### Trade-offs Accepted

**Revocation vs Statelessness**
- Accepted: Cannot revoke tokens before expiration
- Mitigation: Short-lived access tokens (15 minutes)
- Gained: Stateless, scalable authentication

**Token Size vs Session ID**
- Accepted: Larger payload (~200 bytes vs 32 bytes)
- Gained: Self-contained user information

### Consequences

**Positive:**
- No centralized session store needed
- Services can validate tokens independently
- Horizontal scaling without session affinity
- Works across domains (mobile, web)

**Negative:**
- Cannot revoke tokens before expiration
- Need to implement token refresh mechanism
- Token size increases request payload

**Neutral:**
- Need secure token storage on client
- Requires HTTPS in production
- Need to handle token expiration gracefully

### Implementation Notes

**Token Structure:**
```json
{
  "sub": "user123",
  "role": "RIDER",
  "iat": 1706700000,
  "exp": 1706700900
}
```

**Token Lifecycle:**
- **Access Token**: 15 minutes (short-lived)
- **Refresh Token**: 7 days (long-lived)
- **Storage**: HTTP-only cookies (web), secure storage (mobile)

**Security Configuration:**
```java
@Configuration
@EnableWebSecurity
public class SecurityConfig {
    @Bean
    public SecurityFilterChain securityFilterChain(HttpSecurity http) {
        return http
            .csrf(csrf -> csrf.disable())
            .authorizeHttpRequests(auth -> auth
                .requestMatchers("/api/v1/auth/**").permitAll()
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

### Token Refresh Flow
1. Client sends expired access token + valid refresh token
2. Server validates refresh token
3. Server issues new access token
4. Client stores new access token

### Security Measures
- Use strong secret key (256-bit minimum)
- Sign tokens with HS256 or RS256
- Validate token signature on every request
- Check token expiration
- Implement rate limiting on auth endpoints

### Metrics to Monitor
- Token validation failures
- Token refresh rate
- Authentication failures
- Token expiration rate

### Related Decisions
- ADR-003: Spring Boot 3.x Framework
- ADR-005: Redis for Session Management

---

## ADR-007: WebSocket for Real-Time Communication

### Status
**ACCEPTED** - 2026-01-17

### Context
Need real-time, bidirectional communication for driver location updates, ride status changes, and instant notifications without polling.

### Problem Statement
How can we provide real-time updates to users and drivers without excessive server load and network traffic?

### Options Considered

#### Option 1: HTTP Polling
**Pros:**
- Simple to implement
- Works with standard HTTP
- No special infrastructure needed

**Cons:**
- High server load (constant requests)
- High latency (polling interval)
- Wasteful (most polls return no data)
- Poor user experience

#### Option 2: Server-Sent Events (SSE)
**Pros:**
- Unidirectional server-to-client
- Built on HTTP
- Automatic reconnection

**Cons:**
- One-way only (server to client)
- Limited browser support
- Connection limits per domain

#### Option 3: WebSocket (CHOSEN)
**Pros:**
- Full-duplex bidirectional communication
- Low latency (real-time)
- Efficient (persistent connection)
- Wide browser support
- Industry standard for real-time apps

**Cons:**
- More complex than HTTP
- Requires WebSocket-aware load balancer
- Connection management overhead

### Decision
We will use **WebSocket (STOMP over WebSocket)** for all real-time communication.

### Rationale
- **Real-Time**: Sub-second latency for updates
- **Bidirectional**: Both client and server can send messages
- **Efficient**: Single persistent connection vs constant polling
- **Scalable**: Can handle 10,000+ concurrent connections with virtual threads
- **Standard**: Industry standard for real-time applications

### Trade-offs Accepted

**Complexity vs Real-Time**
- Accepted: More complex than HTTP polling
- Gained: True real-time communication with low latency

**Connection Management vs Efficiency**
- Accepted: Need to manage persistent connections
- Gained: 90% reduction in network traffic vs polling

### Consequences

**Positive:**
- Real-time driver location updates (every 5 seconds)
- Instant ride status notifications
- Low latency (<100ms for updates)
- 90% reduction in server load vs polling

**Negative:**
- Need WebSocket-aware load balancer
- Connection management complexity
- Need to handle reconnection logic

**Neutral:**
- Requires monitoring for connection count
- Need heartbeat mechanism for connection health
- Requires proper error handling

### Implementation Notes

**WebSocket Configuration:**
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
        registry.addEndpoint("/ws")
                .setAllowedOrigins("*")
                .withSockJS();
    }
}
```

**Message Flow:**
```
Client → Server: /app/driver-location (update location)
Server → Client: /topic/ride/{rideId} (broadcast to subscribers)
```

### Use Cases
1. **Driver Location Updates**: Every 5 seconds during active ride
2. **Ride Status Changes**: REQUESTED → ACCEPTED → IN_PROGRESS → COMPLETED
3. **Ride Requests**: Notify nearby drivers of new ride requests
4. **Chat Messages**: Driver-rider communication

### Connection Management
- **Heartbeat**: Every 30 seconds to detect dead connections
- **Reconnection**: Automatic with exponential backoff
- **Authentication**: JWT token in WebSocket handshake
- **Max Connections**: 10,000 per instance (with virtual threads)

### Metrics to Monitor
- Active WebSocket connections
- Message throughput (messages/second)
- Connection errors and reconnections
- Message latency

### Related Decisions
- ADR-002: Java 21 with Virtual Threads
- ADR-006: JWT-Based Authentication

---

## ADR-008: MapStruct for Object Mapping

### Status
**ACCEPTED** - 2026-01-17

### Context
Need efficient, type-safe mapping between entities and DTOs without manual boilerplate code or reflection-based performance overhead.

### Problem Statement
How should we map between JPA entities and DTOs while maintaining type safety, performance, and code maintainability?

### Options Considered

#### Option 1: Manual Mapping
**Pros:**
- Full control over mapping logic
- No dependencies
- Easy to debug

**Cons:**
- Verbose and repetitive code
- Error-prone (easy to miss fields)
- Difficult to maintain
- No compile-time safety

#### Option 2: ModelMapper (Reflection-Based)
**Pros:**
- Automatic mapping by convention
- Less boilerplate
- Easy to use

**Cons:**
- Runtime reflection (performance overhead)
- Difficult to debug
- No compile-time safety
- Magic behavior can be confusing

#### Option 3: MapStruct (CHOSEN)
**Pros:**
- Compile-time code generation
- Type-safe
- High performance (no reflection)
- IDE support with auto-completion
- Explicit mapping configuration

**Cons:**
- Requires annotation processing
- Learning curve for complex mappings
- Build-time dependency

### Decision
We will use **MapStruct 1.5.5** for all entity-to-DTO mappings.

### Rationale
- **Performance**: No reflection overhead (compile-time generation)
- **Type Safety**: Compile-time errors for missing mappings
- **Maintainability**: Clear, explicit mapping definitions
- **IDE Support**: Auto-completion and refactoring support
- **Best Practice**: Recommended by Spring Boot team

### Trade-offs Accepted

**Build Time vs Runtime Performance**
- Accepted: Slightly longer build time (code generation)
- Gained: Zero runtime overhead, maximum performance

**Explicitness vs Convention**
- Accepted: Need to define mappings explicitly
- Gained: Clear, maintainable code with compile-time safety

### Consequences

**Positive:**
- Zero runtime overhead (no reflection)
- Compile-time type safety
- Clear mapping definitions
- Easy to debug (generated code is readable)

**Negative:**
- Requires annotation processing setup
- Need to define mappers for each entity-DTO pair
- Learning curve for complex mappings

**Neutral:**
- Generated code needs to be in version control (optional)
- Need to configure Maven/Gradle properly
- Requires understanding of mapping strategies

### Implementation Notes

**Mapper Interface:**
```java
@Mapper(componentModel = "spring")
public interface UserMapper {
    
    UserResponseDto toDto(User user);
    
    User toEntity(UserRequestDto dto);
    
    @Mapping(target = "id", ignore = true)
    @Mapping(target = "createdAt", ignore = true)
    User updateEntity(@MappingTarget User user, UserUpdateDto dto);
}
```

**Maven Configuration:**
```xml
<plugin>
    <groupId>org.apache.maven.plugins</groupId>
    <artifactId>maven-compiler-plugin</artifactId>
    <configuration>
        <annotationProcessorPaths>
            <path>
                <groupId>org.mapstruct</groupId>
                <artifactId>mapstruct-processor</artifactId>
                <version>1.5.5.Final</version>
            </path>
            <path>
                <groupId>org.projectlombok</groupId>
                <artifactId>lombok</artifactId>
                <version>1.18.30</version>
            </path>
        </annotationProcessorPaths>
    </configuration>
</plugin>
```

**Usage in Service:**
```java
@Service
@RequiredArgsConstructor
public class UserService {
    
    private final UserRepository userRepository;
    private final UserMapper userMapper;
    
    public UserResponseDto getUser(Long id) {
        User user = userRepository.findById(id)
            .orElseThrow(() -> new ResourceNotFoundException("User not found"));
        return userMapper.toDto(user);
    }
}
```

### Mapping Strategies
- **Default**: Map fields with same name automatically
- **Custom**: Use `@Mapping` for different field names
- **Ignore**: Use `@Mapping(target = "field", ignore = true)`
- **Expression**: Use `@Mapping(target = "field", expression = "java(...)")`

### Best Practices
- Never return entities from controllers (always use DTOs)
- Use `@MappingTarget` for update operations
- Define mappers at service layer boundaries
- Use `componentModel = "spring"` for dependency injection

### Related Decisions
- ADR-003: Spring Boot 3.x Framework
-