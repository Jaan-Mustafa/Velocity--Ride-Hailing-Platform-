# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

VeloCity is a full-stack ride-hailing application (Uber clone) with:
- **Backend**: Spring Boot 3.2.1 multi-module microservices (Java 21)
- **Frontend**: React 19 with TypeScript and Vite
- **Database**: PostgreSQL 15 with Flyway migrations
- **Cache**: Redis 7 (caching + geospatial operations)
- **Monitoring**: Prometheus + Grafana
- **Architecture**: Microservices with shared core module

## Directory Structure

```
VeloCity/
├── backend/                         # Spring Boot microservices
│   ├── velocity-core/               # Shared DTOs, exceptions, enums, utilities
│   ├── velocity-user-service/       # User auth & profile (port 8081)
│   ├── velocity-driver-service/     # Driver management & location (port 8082)
│   ├── velocity-ride-service/       # Ride booking & management (port 8083)
│   ├── velocity-payment-service/    # Wallet & payment processing (port 8084)
│   ├── velocity-notification-service/ # Email/push notifications (port 8085)
│   ├── velocity-gateway/            # API Gateway (port 5000)
│   ├── docker-compose.yml           # Infrastructure services
│   ├── pom.xml                      # Parent POM with dependency management
│   └── extra/                       # Scripts and additional documentation
├── frontend/                        # React + TypeScript + Vite
├── docs/                            # Project documentation
└── plans/                           # Planning documents
```

## Common Development Commands

### Backend Commands

**Start Infrastructure (PostgreSQL, Redis, monitoring):**
```bash
cd backend
docker-compose up -d
```

**Start a specific microservice:**
```bash
# From backend/ directory
./extra/start-services.sh user         # User Service (8081)
./extra/start-services.sh driver       # Driver Service (8082)
./extra/start-services.sh ride         # Ride Service (8083)
./extra/start-services.sh payment      # Payment Service (8084)
./extra/start-services.sh notification # Notification Service (8085)

# Alternative: using Maven directly
mvn spring-boot:run -pl velocity-user-service
```

**Restart all services:**
```bash
cd backend
./extra/restart-services.sh
```

**Build entire project:**
```bash
cd backend
mvn clean package
```

**Build specific service:**
```bash
cd backend
mvn clean package -pl velocity-user-service -am
```

**Run tests:**
```bash
# All tests
cd backend
mvn clean test

# Specific service
mvn test -pl velocity-user-service

# Integration tests
mvn verify
```

**Check service health:**
```bash
curl http://localhost:8081/actuator/health  # User Service
curl http://localhost:8082/actuator/health  # Driver Service
# etc.
```

### Frontend Commands

```bash
cd frontend
npm install        # Install dependencies
npm run dev        # Start dev server (default: port 5173)
npm run build      # Production build
npm run lint       # Run ESLint
npm run preview    # Preview production build
```

### Database Operations

**Access PostgreSQL CLI:**
```bash
docker exec -it velocity-postgres psql -U velocity_user -d velocity_db
```

**Access pgAdmin:**
- URL: http://localhost:5050
- Login: admin@velocity.com / admin

**View Redis data:**
- Redis Commander: http://localhost:8086

### Monitoring

- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3001 (admin/admin)
- **MailHog** (email testing): http://localhost:8025

## Architecture Patterns & Conventions

### Microservices Structure

Each service follows this package structure:
```
com.velocity.<service>/
├── config/          # Spring configuration classes
├── controller/      # REST controllers (HTTP edge, validation only)
├── service/         # Business logic layer
├── repository/      # JPA repositories
├── model/           # Database entities (@Entity)
├── mapper/          # MapStruct interfaces
├── security/        # Security filters, JWT handling
└── exception/       # Service-specific exceptions
```

### Core Module Pattern

The `velocity-core` module provides shared components:
- **DTOs**: `ApiResponse`, `ErrorResponse`, `PageResponse`, `LocationDto`, `CoordinatesDto`
- **Exceptions**: `BusinessException`, `ResourceNotFoundException`, `ValidationException`, etc.
- **Enums**: `UserRole`, `VehicleType`, `RideStatus`, `TransactionType`, `NotificationType`
- **Utilities**: `DateTimeUtil`, `DistanceCalculator`, `PriceCalculator`, `ValidationUtil`

**Critical Rule**: All services depend on `velocity-core`. Never duplicate shared logic.

### Java Development Standards

These are **mandatory** patterns from the engineering guidelines:

#### 1. Dependency Injection
- **Always** use `@RequiredArgsConstructor` with `final` fields for dependency injection
- **Never** use `@Autowired` on fields or setters

#### 2. Lombok Strategy
- **Mutable objects**: Use `@Data` + `@Accessors(chain = true)` (NOT `@Builder`)
- **Immutable objects**: Use `@Builder` only when fields are `final`
- Keep injection constructors clean with `@RequiredArgsConstructor`

#### 3. HTTP Layer Rules
- **Controllers are lightweight**: No heavy processing in HTTP threads
- **Security at the edge**: Validate all inputs at Controller level before reaching business logic
- **Never return entities**: Use MapStruct to map `@Entity` to DTOs before returning

#### 4. Transaction Management
- **Default to read-only**: Use `@Transactional(readOnly = true)` on Service classes/methods
- **Explicit writes**: Only set `readOnly = false` where data modification occurs

#### 5. Stream API First
- Prefer Stream API for data processing over legacy `for`/`while` loops
- Use modern Java 21 features (records, pattern matching, virtual threads)

#### 6. Rich Enums
- Enums should contain behavior and properties, not just names
- Example: `VehicleType` enum has `baseFare`, `perKmRate`, `perMinuteRate` fields and `calculateFare()` method

#### 7. Error Handling
- **Never** throw raw `RuntimeException` - use specific exceptions
- **Always** log full stack traces for errors
- Avoid nested try-catch blocks - isolate risky logic in separate methods

#### 8. Constants Management
- Define constants in dedicated classes by domain context
- Never create single "God" constant classes

#### 9. Testing Requirements
- Target **95-100%** test coverage
- Unit tests for all service implementations
- Do NOT use reflection to test private methods - make them `protected` if direct testing is needed
- Prefer Test Factories (`@TestFactory`) for integration tests

### MapStruct Usage

All DTO conversions use MapStruct interfaces:
```java
@Mapper(componentModel = "spring")
public interface UserMapper {
    UserResponseDto toDto(User entity);
    User toEntity(UserRequestDto dto);
}
```

**Never** manually map entities to DTOs. Always use MapStruct mappers.

### API Response Pattern

All endpoints return standardized responses using `ApiResponse<T>`:
```java
return ResponseEntity.ok(ApiResponse.success(data, "Operation successful"));
```

### Configuration Format

- Use **YAML** for configuration (application.yml)
- Each service has profile-specific configs: `application-docker.yml`, `application-prod.yml`

## Service-Specific Notes

### User Service (8081)
- Handles JWT authentication (token generation/validation)
- User registration, login, profile management
- Security: `JwtAuthenticationFilter`, `JwtTokenProvider`

### Driver Service (8082)
- Driver registration, verification, availability
- Location tracking using Redis geospatial indexes
- Vehicle management

### Ride Service (8083)
- Ride booking and matching
- Status transitions (REQUESTED → ACCEPTED → STARTED → COMPLETED)
- Integration with driver and payment services

### Payment Service (8084)
- Wallet management (balance, top-up)
- Transaction processing and history
- Integration with ride service for payment collection

### Notification Service (8085)
- Email notifications via MailHog (dev) / SMTP (prod)
- Push notifications for ride updates
- Async processing using Spring's `@Async`

### API Gateway (5000)
- Routes requests to appropriate microservices
- Load balancing and rate limiting
- Centralized authentication/authorization

## Port Allocation

| Service | Port | Health Check |
|---------|------|--------------|
| User Service | 8081 | http://localhost:8081/actuator/health |
| Driver Service | 8082 | http://localhost:8082/actuator/health |
| Ride Service | 8083 | http://localhost:8083/actuator/health |
| Payment Service | 8084 | http://localhost:8084/actuator/health |
| Notification Service | 8085 | http://localhost:8085/actuator/health |
| API Gateway | 5000 | http://localhost:5000/actuator/health |
| PostgreSQL | 5432 | - |
| Redis | 6379 | - |
| pgAdmin | 5050 | - |
| Redis Commander | 8086 | - |
| Prometheus | 9090 | - |
| Grafana | 3001 | - |
| MailHog Web | 8025 | - |
| MailHog SMTP | 1025 | - |

## Environment Configuration

**Backend services require:**
- Copy `backend/.env.example` to `backend/.env`
- Configure database credentials, Redis connection, JWT secrets, service ports

**Custom ports** can be set via environment variables:
```bash
USER_SERVICE_PORT=9001 mvn spring-boot:run -pl velocity-user-service
```

## Database Migrations

- **Tool**: Flyway (auto-runs on service startup)
- **Location**: `src/main/resources/db/migration/` in each service
- **Naming**: `V{version}__{description}.sql` (e.g., `V1__create_users_table.sql`)

## Common Pitfalls & Rules

### What NOT to Do

1. **Never** return `@Entity` objects directly from controllers - always map to DTOs
2. **Never** do heavy processing in controller methods - delegate to services
3. **Never** use `@Builder` on mutable objects - use `@Data` + `@Accessors(chain = true)`
4. **Never** validate at service layer - validate at controller (the edge)
5. **Never** touch files outside your change scope - focused changes only
6. **Never** use reflection to test private methods - make them `protected`
7. **Never** reinvent utilities - reuse from `velocity-core/util/`

### What TO Do

1. **Always** read the README and rules.md before implementing
2. **Always** use `@Transactional(readOnly = true)` by default on services
3. **Always** use MapStruct for entity-DTO conversions
4. **Always** propagate exceptions up to `GlobalExceptionHandler`
5. **Always** write tests for new implementations (95%+ coverage target)
6. **Always** use Stream API for data processing
7. **Always** follow the existing patterns in the codebase

## Testing Strategy

1. **Unit Tests**: Test service layer logic in isolation
2. **Integration Tests**: Use Test Factories for data-driven test cases
3. **API Tests**: Postman collections in `docs/postman/`
4. **Health Checks**: Verify all services respond to `/actuator/health`

## Troubleshooting

**Port conflicts:**
```bash
lsof -i :8081          # Check what's using port
kill -9 $(lsof -t -i:8081)  # Kill process
```

**Database connection issues:**
```bash
docker-compose logs postgres  # Check PostgreSQL logs
docker-compose ps             # Verify services are running
```

**Redis connection issues:**
```bash
redis-cli -h localhost -p 6379 ping  # Test connection
docker-compose logs redis            # Check Redis logs
```

## API Documentation

Each service exposes Swagger/OpenAPI documentation:
- User Service: http://localhost:8081/swagger-ui.html
- Driver Service: http://localhost:8082/swagger-ui.html
- Ride Service: http://localhost:8083/swagger-ui.html
- Payment Service: http://localhost:8084/swagger-ui.html
- Notification Service: http://localhost:8085/swagger-ui.html

## Additional Resources

- **Backend Planning**: `BACKEND_PLAN.md`, `backend/readme.MD`
- **Frontend Planning**: `FRONTEND_PLAN.md`
- **Deployment Guide**: `DEPLOYMENT.md`
- **Java Guidelines**: `backend/rules.md` (Staff Engineer standards)
- **Testing Guides**: `docs/HOW_TO_TEST_PHASE*.md`
- **API Reference**: `docs/API_REFERENCE.md`
- **Project Status**: `docs/PROJECT_PROGRESS_SUMMARY.md`
