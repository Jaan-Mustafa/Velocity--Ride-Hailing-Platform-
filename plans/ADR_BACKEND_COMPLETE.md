# Architectural Decision Records (ADR) - VeloCity Backend

## Document Information

**Project**: VeloCity - Ride-Hailing Application Backend  
**Version**: 1.0.0  
**Last Updated**: 2026-01-31  
**Status**: Active  
**Purpose**: Document significant architectural decisions including problem statements, options considered, rationale, and trade-offs.

---

## Executive Summary

This document captures the key architectural decisions made for the VeloCity backend system. Each decision follows a structured format documenting the context, problem statement, options considered, decision rationale, and trade-offs accepted. These decisions form the foundation of a production-grade, scalable ride-hailing platform.

### Key Decisions Overview

| ADR | Decision | Impact | Status |
|-----|----------|--------|--------|
| ADR-001 | Microservices Architecture | High | Accepted |
| ADR-002 | Java 21 with Virtual Threads | High | Accepted |
| ADR-003 | Spring Boot 3.x Framework | High | Accepted |
| ADR-004 | PostgreSQL as Primary Database | High | Accepted |
| ADR-005 | Redis for Caching | Medium | Accepted |
| ADR-006 | JWT-Based Authentication | High | Accepted |
| ADR-007 | WebSocket for Real-Time | High | Accepted |
| ADR-008 | MapStruct for Object Mapping | Medium | Accepted |
| ADR-009 | Dummy Wallet Payment System | Medium | Accepted |
| ADR-010 | Self-Hosted SMTP | Low | Accepted |
| ADR-011 | Prometheus + Grafana Monitoring | Medium | Accepted |
| ADR-012 | Edge Validation Pattern | Medium | Accepted |
| ADR-013 | Multi-Module Maven Structure | Medium | Accepted |
| ADR-014 | Eventual Consistency Model | High | Accepted |
| ADR-015 | Redis Geospatial for Locations | High | Accepted |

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
13. [ADR-013: Multi-Module Maven Structure](#adr-013-multi-module-maven-structure)
14. [ADR-014: Eventual Consistency Model](#adr-014-eventual-consistency-model)
15. [ADR-015: Redis Geospatial for Driver Locations](#adr-015-redis-geospatial-for-driver-locations)

---

## ADR-001: Microservices Architecture

### Status
**ACCEPTED** - 2026-01-15

### Context
VeloCity requires a scalable, maintainable backend that can handle independent scaling of different services, support team autonomy for parallel development, provide technology flexibility, and ensure fault isolation to prevent cascading failures.

### Problem Statement
**How should we structure the backend to support independent development, deployment, and scaling of different business capabilities while maintaining system cohesion?**

### Options Considered

#### Option 1: Monolithic Architecture
**Pros:**
- Simpler initial development and deployment
- Easier debugging and testing
- Single deployment unit
- No distributed system complexity
- Shared codebase

**Cons:**
- Tight coupling between modules
- Difficult to scale specific features independently
- Single point of failure
- Technology lock-in (entire app uses same stack)
- Slower deployment cycles as app grows
- Team coordination overhead

#### Option 2: Microservices Architecture ✅ **CHOSEN**
**Pros:**
- Independent scalability per service
- Technology flexibility per service
- Fault isolation (one service failure doesn't crash entire system)
- Parallel team development
- Easier to understand individual services
- Can deploy services independently

**Cons:**
- Increased operational complexity
- Distributed system challenges (network latency, partial failures)
- Data consistency challenges
- More infrastructure overhead
- Requires service discovery and load balancing

#### Option 3: Modular Monolith
**Pros:**
- Clear module boundaries within single deployment
- Simpler than microservices
- Can evolve to microservices later
- Shared database simplifies transactions

**Cons:**
- Still shares deployment unit
- Limited independent scaling
- Potential for module coupling over time
- Cannot use different technologies per module

### Decision
We will adopt a **microservices architecture** with the following services:

1. **User Service** (Port 8081) - User registration, authentication, profile management
2. **Driver Service** (Port 8082) - Driver management, vehicle info, availability, location tracking
3. **Ride Service** (Port 8083) - Ride booking, matching, tracking, history
4. **Payment Service** (Port 8084) - Payment processing, wallet management, transactions
5. **Notification Service** (Port 8085) - Email, SMS, push notifications
6. **Gateway Service** (Port 8080) - API gateway, routing, authentication, rate limiting

### Rationale
- **Scalability**: Ride Service can scale independently during peak hours without scaling other services
- **Team Autonomy**: Different teams can own different services with minimal coordination
- **Fault Isolation**: Payment service failure doesn't affect ride tracking or driver location updates
- **Technology Flexibility**: Can use different databases or technologies per service if needed
- **Business Alignment**: Services map directly to business capabilities and domains

### Trade-offs Accepted

**Complexity vs Scalability**
- **Accepted**: Increased operational complexity (service discovery, distributed tracing, inter-service communication)
- **Gained**: Ability to scale to 10,000+ concurrent users, independent service scaling

**Consistency vs Availability**
- **Accepted**: Eventual consistency between services (CAP theorem - choosing AP over CP)
- **Gained**: Higher availability and partition tolerance (99.9%+ uptime possible)

**Development Speed vs Long-term Maintainability**
- **Accepted**: Slower initial development (need to set up multiple services)
- **Gained**: Faster feature development in the long run, easier to maintain and evolve

### Consequences

**Positive:**
- Each service can be deployed independently (continuous deployment)
- Teams can work in parallel without merge conflicts
- Services can scale based on individual load patterns
- Technology stack can evolve per service
- Easier to onboard new developers (smaller codebases)

**Negative:**
- Requires distributed tracing for debugging (correlation IDs across services)
- Need service discovery and load balancing infrastructure
- Data consistency requires careful design (eventual consistency)
- Increased infrastructure costs (more containers/VMs)
- Network latency between services

**Neutral:**
- Need to establish inter-service communication patterns (REST, events)
- Requires API versioning strategy
- Need centralized logging and monitoring
- Requires proper error handling and circuit breakers

### Implementation Notes
- Use Spring Cloud Gateway for API gateway
- Implement circuit breakers with Resilience4j
- Use correlation IDs for request tracing across services
- Implement health checks for each service
- Use Docker Compose for local development
- Each service has its own database (database per service pattern)

### Metrics to Monitor
- Service availability (uptime per service)
- Inter-service latency
- Service dependency graph
- Deployment frequency per service

### Related Decisions
- [ADR-003: Spring Boot 3.x Framework](#adr-003-spring-boot-3x-framework)
- [ADR-007: WebSocket for Real-Time Communication](#adr-007-websocket-for-real-time-communication)
- [ADR-013: Multi-Module Maven Structure](#adr-013-multi-module-maven-structure)
- [ADR-014: Eventual Consistency Model](#adr-014-eventual-consistency-model)

---

## ADR-002: Java 21 with Virtual Threads

### Status
**ACCEPTED** - 2026-01-15

### Context
The application needs to handle thousands of concurrent connections (WebSocket for real-time tracking, HTTP for API requests) efficiently without excessive resource consumption. Traditional thread-per-request models are resource-intensive and limit scalability.

### Problem Statement
**How can we efficiently handle high concurrency (10,000+ concurrent connections) without exhausting system resources or introducing reactive programming complexity?**

### Options Considered

#### Option 1: Traditional Thread Pool (Java 8-17)
**Pros:**
- Well-understood model
- Extensive documentation and examples
- Mature ecosystem
- Familiar to most Java developers

**Cons:**
- Limited to ~1000-2000 threads per JVM (memory constraints)
- High memory overhead (~1MB per thread)
- Context switching overhead with many threads
- Cannot handle 10,000+ concurrent connections efficiently
- Thread pool exhaustion under high load

#### Option 2: Reactive Programming (Spring WebFlux)
**Pros:**
- Non-blocking I/O
- High throughput with fewer threads
- Efficient resource usage
- Can handle 10,000+ connections

**Cons:**
- Steep learning curve
- Complex debugging (stack traces are difficult)
- Callback hell or complex reactive chains
- Limited library support (not all libraries are reactive)
- Difficult to maintain and understand
- Team training required

#### Option 3: Java 21 Virtual Threads ✅ **CHOSEN**
**Pros:**
- Can create millions of threads (lightweight)
- Familiar blocking code style (no reactive complexity)
- Low memory overhead (~1KB per virtual thread vs 1MB for platform thread)
- No code changes needed (drop-in replacement)
- Built into JDK (no external dependencies)
- Simple debugging (normal stack traces)

**Cons:**
- Requires Java 21 (newer version, not all hosting providers support it)
- Limited production track record (released in Sept 2023)
- Some libraries not optimized yet (thread pinning issues)
- Need to avoid synchronized blocks (use ReentrantLock instead)

### Decision
We will use **Java 21 with Virtual Threads** for all I/O-bound operations.

### Rationale
- **Simplicity**: Write blocking code that performs like async (best of both worlds)
- **Scalability**: Can handle 100,000+ concurrent connections with minimal resources
- **Maintainability**: No reactive complexity, easier to debug and maintain
- **Performance**: 10x better throughput than traditional threads
- **Future-proof**: Java's recommended approach going forward (Project Loom)
- **Resource Efficiency**: 1000x less memory per thread

### Trade-offs Accepted

**Maturity vs Performance**
- **Accepted**: Newer technology with less production history (1 year in production)
- **Gained**: 10x better performance and resource efficiency

**Compatibility vs Simplicity**
- **Accepted**: Requires Java 21 (not all hosting providers support it yet)
- **Gained**: Simple, maintainable code without reactive complexity

**Learning Curve vs Familiarity**
- **Accepted**: Team needs to understand virtual thread limitations (pinning, synchronized blocks)
- **Gained**: Familiar blocking code style (easier than learning reactive)

### Consequences

**Positive:**
- Can handle 10,000+ concurrent WebSocket connections per instance
- Reduced memory footprint (10x less than traditional threads)
- Simpler code compared to reactive programming
- Better debugging experience (normal stack traces)
- Familiar programming model for team

**Negative:**
- Requires Java 21 runtime (not available on all platforms)
- Some third-party libraries may not be optimized for virtual threads
- Team needs to understand virtual thread limitations (thread pinning)
- Need to avoid synchronized blocks (use ReentrantLock instead)

**Neutral:**
- Need to monitor for thread pinning issues
- Update deployment infrastructure to support Java 21
- May need to update some libraries to avoid pinning

### Implementation Notes

**Enable Virtual Threads in Spring Boot:**
```java
@Configuration
public class VirtualThreadConfig {
    
    @Bean
    public TomcatProtocolHandlerCustomizer<?> protocolHandlerVirtualThreadExecutorCustomizer() {
        return protocolHandler -> {
            protocolHandler.setExecutor(Executors.newVirtualThreadPerTaskExecutor());
        };
    }
}
```

**Use Virtual Threads for Async Tasks:**
```java
@Service
public class NotificationService {
    
    public void sendNotificationAsync(String userId, String message) {
        Thread.startVirtualThread(() -> {
            // This runs on a virtual thread
            sendEmail(userId, message);
        });
    }
}
```

**Avoid Synchronized Blocks (Use ReentrantLock):**
```java
// ❌ Bad: synchronized blocks pin virtual threads
private synchronized void updateBalance(BigDecimal amount) {
    balance = balance.add(amount);
}

// ✅ Good: ReentrantLock doesn't pin virtual threads
private final ReentrantLock lock = new ReentrantLock();

private void updateBalance(BigDecimal amount) {
    lock.lock();
    try {
        balance = balance.add(amount);
    } finally {
        lock.unlock();
    }
}
```

### Metrics to Monitor
- Thread count (should stay low even under high load)
- Memory usage (should be significantly lower than traditional threads)
- Response time (should improve by 2-3x)
- Throughput (requests per second)
- Thread pinning events (monitor and fix)

### Performance Expectations
- **Traditional Threads**: ~1000 concurrent connections, ~1GB memory
- **Virtual Threads**: ~100,000 concurrent connections, ~100MB memory
- **Response Time**: 2-3x improvement for I/O-bound operations

### Related Decisions
- [ADR-003: Spring Boot 3.x Framework](#adr-003-spring-boot-3x-framework)
- [ADR-007: WebSocket for Real-Time Communication](#adr-007-websocket-for-real-time-communication)

---

## ADR-003: Spring Boot 3.x Framework

### Status
**ACCEPTED** - 2026-01-15

### Context
Need a robust, production-ready framework for building microservices with minimal boilerplate, excellent ecosystem support, and enterprise-grade features. The framework should support Java 21, provide comprehensive libraries, and have strong community support.

### Problem Statement
**Which Java framework should we use to build microservices that are maintainable, testable, and production-ready?**

### Options Considered

#### Option 1: Spring Boot 3.x ✅ **CHOSEN**
**Pros:**
- Industry standard for Java microservices
- Excellent ecosystem (Spring Data, Spring Security, Spring Cloud)
- Auto-configuration reduces boilerplate significantly
- Production-ready features (Actuator, metrics, health checks)
- Large community and extensive documentation
- Native support for Java 21 and virtual threads
- Mature and battle-tested
- Excellent testing support

**Cons:**
- Larger memory footprint than lightweight frameworks (~200MB per service)
- Steeper learning curve for beginners
- Can be "magical" with auto-configuration (need to understand what's happening)
- Slower startup time (~3-5 seconds)

#### Option 2: Quarkus
**Pros:**
- Faster startup time (<1 second)
- Lower memory footprint (~50MB)
- Native compilation support (GraalVM)
- Modern developer experience (live reload)
- Kubernetes-native

**Cons:**
- Smaller ecosystem compared to Spring
- Less mature than Spring Boot
- Fewer third-party integrations
- Smaller community
- Team learning curve

#### Option 3: Micronaut
**Pros:**
- Compile-time dependency injection (faster startup)
- Low memory footprint
- Fast startup time
- Good for serverless

**Cons:**
- Smaller ecosystem
- Less documentation
- Fewer developers familiar with it
- Limited third-party integrations

#### Option 4: Plain Java with Javalin/Spark
**Pros:**
- Minimal dependencies
- Full control
- Very lightweight

**Cons:**
- Need to build everything from scratch
- No ecosystem
- More boilerplate code
- Slower development

### Decision
We will use **Spring Boot 3.2.1** as our primary framework for all microservices.

### Rationale
- **Maturity**: Battle-tested in production by thousands of companies (Netflix, Amazon, etc.)
- **Ecosystem**: Comprehensive libraries for all needs (security, data, messaging, caching)
- **Team Expertise**: Most Java developers know Spring Boot (easier hiring and onboarding)
- **Java 21 Support**: Full support for virtual threads and modern Java features
- **Observability**: Built-in support for Prometheus, Grafana, distributed tracing
- **Testing**: Excellent testing support with Spring Boot Test, Testcontainers
- **Documentation**: Extensive documentation and community resources
- **Productivity**: Auto-configuration and starters accelerate development

### Trade-offs Accepted

**Memory vs Productivity**
- **Accepted**: Higher memory usage (~200MB per service vs ~50MB for Quarkus)
- **Gained**: Faster development with auto-configuration and comprehensive ecosystem

**Startup Time vs Runtime Performance**
- **Accepted**: Slower startup (~3-5 seconds vs <1 second for Quarkus)
- **Gained**: Excellent runtime performance and stability (startup time less critical for long-running services)

**Simplicity vs Features**
- **Accepted**: More complex than lightweight frameworks
- **Gained**: Production-ready features out of the box (security, monitoring, caching)

### Consequences

**Positive:**
- Rapid development with Spring Boot starters
- Production-ready features out of the box (Actuator, metrics, health checks)
- Easy integration with databases, caching, messaging
- Excellent testing support (MockMvc, Testcontainers)
- Large community for support and troubleshooting
- Comprehensive security features (Spring Security)

**Negative:**
- Higher memory footprint than lightweight frameworks
- Slower startup time (not ideal for serverless, but fine for long-running services)
- Can be over-engineered for simple services
- Need to understand auto-configuration to avoid surprises

**Neutral:**
- Need to understand Spring Boot auto-configuration
- Requires proper configuration management
- Need to monitor memory usage
- Regular updates to stay current

### Implementation Notes

**Key Dependencies:**
```xml
<dependencies>
    <!-- Core -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-web</artifactId>
    </dependency>
    
    <!-- Data -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-data-jpa</artifactId>
    </dependency>
    
    <!-- Security -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-security</artifactId>
    </dependency>
    
    <!-- Caching -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-data-redis</artifactId>
    </dependency>
    
    <!-- Monitoring -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-actuator</artifactId>
    </dependency>
    
    <!-- WebSocket -->
    <dependency>
        <groupId>org.springframework.boot</groupId>
        <artifactId>spring-boot-starter-websocket</artifactId>
    </dependency>
</dependencies>
```

**Enable Virtual Threads:**
```yaml
spring:
  threads:
    virtual:
      enabled: true
```

**Configuration Best Practices:**
- Use YAML for configuration (more readable than properties)
- Externalize configuration (environment variables)
- Use profiles for different environments (dev, staging, prod)
- Enable Actuator for monitoring
- Configure proper logging levels

### Related Decisions
- [ADR-002: Java 21 with Virtual Threads](#adr-002-java-21-with-virtual-threads)
- [ADR-004: PostgreSQL as Primary Database](#adr-004-postgresql-as-primary-database)
- [ADR-011: Prometheus and Grafana for Monitoring](#adr-011-prometheus-and-grafana-for-monitoring)

---

## ADR-004: PostgreSQL as Primary Database

### Status
**ACCEPTED** - 2026-01-16

### Context
Need a reliable, scalable relational database that supports complex queries, ACID transactions, and geospatial data for the ride-hailing application. The database must handle user data, ride transactions, payment records, and driver locations efficiently.

### Problem Statement
**Which database should we use for storing user, driver, ride, and payment data with ACID guarantees and geospatial capabilities?**

### Options Considered

#### Option 1: PostgreSQL ✅ **CHOSEN**
**Pros:**
- ACID compliant (critical for financial transactions)
- Excellent geospatial support (PostGIS extension)
- JSON/JSONB support for flexible schemas
- Strong consistency guarantees
- Open-source and free (no licensing costs)
- Mature replication and backup tools
- Excellent performance for complex queries
- Rich indexing options (B-tree, GiST, GIN, BRIN)
- Window functions and CTEs for complex analytics

**Cons:**
- Vertical scaling limitations (need read replicas for horizontal scaling)
- Requires careful index management for performance
- More complex than NoSQL for simple key-value queries
- Vacuum process can impact performance

#### Option 2: MySQL
**Pros:**
- Popular and well-documented
- Good performance for simple queries
- Easy to set up
- Wide hosting support

**Cons:**
- Weaker geospatial support compared to PostgreSQL
- Less feature-rich than PostgreSQL
- Limited JSON support (improved in 8.0 but still behind PostgreSQL)
- Less sophisticated query optimizer

#### Option 3: MongoDB (NoSQL)
**Pros:**
- Flexible schema (good for rapidly changing requirements)
- Horizontal scaling built-in
- Good for unstructured data
- Simple to get started

**Cons:**
- No ACID transactions across documents (until v4.0, still limited)
- Eventual consistency (not suitable for financial data)
- Not ideal for complex relational queries
- Weaker query capabilities compared to SQL
- Geospatial support less mature than PostGIS

#### Option 4: CockroachDB
**Pros:**
- PostgreSQL compatible
- Distributed by design
- Horizontal scaling
- Strong consistency

**Cons:**
- More complex setup
- Higher resource usage
- Overkill for initial scale
- Less mature ecosystem

### Decision
We will use **PostgreSQL 15+** as our primary database for all services.

### Rationale
- **ACID Compliance**: Critical for payment and ride transactions (no data loss)
- **Geospatial Support**: PostGIS for efficient driver location queries and routing
- **JSON Support**: Flexible for storing ride metadata and dynamic attributes
- **Reliability**: Proven track record in production (used by Instagram, Uber, etc.)
- **Cost**: Open-source with no licensing fees
- **Ecosystem**: Excellent tooling (pgAdmin, pg_stat_statements, pg_repack)
- **Performance**: Excellent query optimizer and execution planner

### Trade-offs Accepted

**Consistency vs Scalability**
- **Accepted**: Vertical scaling limitations (can be mitigated with read replicas)
- **Gained**: Strong consistency and ACID guarantees (critical for payments)

**Complexity vs Features**
- **Accepted**: More complex than NoSQL databases (need schema design)
- **Gained**: Rich query capabilities and data integrity

**Flexibility vs Structure**
- **Accepted**: Schema changes require migrations
- **Gained**: Data integrity and type safety

### Consequences

**Positive:**
- Strong data consistency for financial transactions
- Efficient geospatial queries for driver matching (PostGIS)
- Excellent query optimization capabilities
- Reliable backup and recovery (pg_dump, WAL archiving)
- JSONB for flexible attributes without schema changes

**Negative:**
- Requires careful schema design upfront
- Need to manage indexes for performance
- Vertical scaling limitations (mitigated with read replicas)
- Vacuum process needs monitoring

**Neutral:**
- Need database migration tools (Flyway or Liquibase)
- Requires connection pooling (HikariCP)
- Need monitoring for slow queries
- Regular maintenance (VACUUM, ANALYZE)

### Implementation Notes

**Database Schema Design Principles:**
```sql
-- Users table with proper indexes
CREATE TABLE users (
    id BIGSERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(20) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('RIDER', 'DRIVER', 'ADMIN')),
    is_active BOOLEAN DEFAULT true,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Indexes for performance
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_phone ON users(phone);
CREATE INDEX idx_users_role ON users(role);
CREATE INDEX idx_users_created_at ON users(created_at);

-- Rides table with composite indexes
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
    status VARCHAR(20) NOT NULL CHECK (status IN ('REQUESTED', 'ACCEPTED', 'IN_PROGRESS', 'COMPLETED', 'CANCELLED')),
    fare DECIMAL(10,2),
    distance_km DECIMAL(10,2),
    duration_minutes INTEGER,
    requested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    started_at TIMESTAMP,
    completed_at TIMESTAMP
);

-- Composite indexes for common queries
CREATE INDEX idx_rides_user_id ON rides(user_id);
CREATE INDEX idx_rides_driver_id ON rides(driver_id);
CREATE INDEX idx_rides_status ON rides(status);
CREATE INDEX idx_rides_user_status ON rides(user_id, status);
CREATE INDEX idx_rides_driver_status ON rides(driver_id, status);
CREATE INDEX idx_rides_requested_at ON rides(requested_at DESC);

-- Geospatial index for driver locations (PostGIS)
CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TABLE driver_locations (
    driver_id BIGINT PRIMARY KEY REFERENCES drivers(id),
    location GEOGRAPHY(POINT, 4326),
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_driver_locations_geom ON driver_locations USING GIST(location);
```

**Connection Pooling Configuration:**
```yaml
spring:
  datasource:
    url: jdbc:postgresql://localhost:5432/velocity_db
    username: ${DB_USERNAME}
    password: ${DB_PASSWORD}
    driver-class-name: org.postgresql.Driver
    hikari:
      maximum-pool-size: 20
      minimum-idle: 5
      connection-timeout: 30000
      idle-timeout: 600000
      max-lifetime: 1800000
      pool-name: VelocityHikariPool
```

**JPA Configuration:**
```yaml
spring:
  jpa:
    hibernate:
      ddl-auto: validate  # Use Flyway for migrations
    show-sql: false
    properties:
      hibernate:
        format_sql: true
        dialect: org.hibernate.dialect.PostgreSQLDialect
        jdbc:
          batch_size: 20
        order_inserts: true
        order_updates: true
```

### Performance Optimization Strategies

**1. Indexing Strategy:**
- Single-column indexes for frequently queried fields
- Composite indexes for multi-column queries
- Partial indexes for filtered queries
- GiST indexes for geospatial queries

**2. Query Optimization:**
- Use EXPLAIN ANALYZE for slow queries
- Avoid N+1 queries (use JOIN FETCH in JPA)
- Use pagination for large result sets
- Implement query result caching

**3. Connection Pooling:**
- Configure HikariCP for optimal performance
- Monitor connection pool usage
- Set appropriate pool sizes based on load

**4. Read Replicas:**
- Use read replicas for read-heavy operations
- Route read queries to replicas
- Keep replicas in sync with streaming replication

### Metrics to Monitor
- Connection pool usage (active/idle connections)
- Query execution time (P95, P99)
- Database CPU and memory usage
- Slow query log (queries > 1 second)
- Index hit rate (should be > 99%)
- Cache hit rate
- Replication lag (for read replicas)

### Backup Strategy
- Daily full backups with pg_dump
- Continuous WAL archiving for point-in-time recovery
- Test restore procedures monthly
- Store backups in multiple locations

### Related Decisions
- [ADR-005: Redis for Caching](#adr-005-redis-for-caching-and-session-management)
- [ADR-015: Redis Geospatial for Driver Locations](#adr-015-redis-geospatial-for-driver-locations)

---

## ADR-005: Redis for Caching and Session Management

### Status
**ACCEPTED** - 2026-01-16

### Context
Need a fast, in-memory data store for caching frequently accessed data, managing user sessions, storing real-time driver locations, and reducing database load. The solution must provide sub-millisecond latency and support geospatial queries.

### Problem Statement
**How can we reduce database load, improve response times, and efficiently store real-time geospatial data?**

### Options Considered

#### Option 1: Redis ✅ **CHOSEN**
**Pros:**
- Extremely fast (sub-millisecond latency)
- Rich data structures (strings, hashes, sets, sorted sets, geo, streams)
- Built-in geospatial commands (GEORADIUS, GEOADD)
- Pub/Sub for real-time messaging
- TTL support for automatic expiration
- Open-source and free
- Mature and battle-tested
- Excellent client libraries

**Cons:**
- In-memory only (limited by available RAM)
- Data loss risk if not configured properly (need AOF/RDB)
- Single-threaded for command execution (can be bottleneck)
- No complex queries like SQL

#### Option 2: Memcached
**Pros:**
- Simple and fast
- Multi-threaded
- Low memory overhead
- Easy to set up

**Cons:**
- No data structures (only key-value)
- No persistence (data lost on restart)
- No geospatial support
- No pub/sub
- Limited features

#### Option 3: Hazelcast
**Pros:**
- Distributed caching
- Java-native
- Strong consistency
- Built-in data structures

**Cons:**
- More complex setup
- Higher memory usage
- Overkill for our needs
- Less mature than Redis

#### Option 4: Caffeine (Local Cache)
**Pros:**
- In-process (no network latency)
- Very fast
- Automatic eviction

**Cons:**
- Not distributed (each instance has own cache)
- No geospatial support
- Limited to single JVM
- Cache invalidation challenges

### Decision
We will use **Redis 7.x** for caching, session management, and geospatial data.

### Rationale
- **Performance**: Sub-millisecond latency for cache hits (100x faster than database)
- **Geospatial**: Built-in GEORADIUS for finding nearby drivers efficiently
- **