# Architectural Decision Records (ADR) - Summary

## Document Information

**Project**: VeloCity - Ride-Hailing Application  
**Version**: 1.0.0  
**Last Updated**: 2026-01-31  
**Status**: Active  

---

## Overview

This document provides a comprehensive summary of all architectural decisions made for the VeloCity ride-hailing application. The decisions are documented in two separate ADR documents:

1. **[ADR_BACKEND_COMPLETE.md](./ADR_BACKEND_COMPLETE.md)** - Backend architectural decisions
2. **[ADR_FRONTEND.md](./ADR_FRONTEND.md)** - Frontend architectural decisions

---

## Why Architectural Decision Records Matter

### Purpose
Architectural Decision Records (ADRs) capture **why** decisions were made, not just **what** was decided. This is critical because:

1. **Context Preservation**: Future developers understand the reasoning behind decisions
2. **Trade-off Visibility**: Documents what was sacrificed to gain specific benefits
3. **Decision Accountability**: Makes architectural choices explicit and reviewable
4. **Knowledge Transfer**: Onboards new team members faster
5. **Prevents Revisiting**: Avoids rehashing old debates with documented rationale

### Generated Code Challenge
With AI-assisted development and code generation, architectural decisions are made faster but become **less visible**. ADRs ensure that critical decisions (database choice, consistency trade-offs, service boundaries) are explicitly documented and understood.

---

## Backend Architecture Decisions

### Technology Stack Summary

| Component | Decision | Rationale | Trade-off |
|-----------|----------|-----------|-----------|
| **Language** | Java 21 | Virtual threads for 10,000+ concurrent connections | Requires Java 21 runtime |
| **Framework** | Spring Boot 3.x | Industry standard, comprehensive ecosystem | Higher memory footprint |
| **Database** | PostgreSQL 15+ | ACID compliance, geospatial support (PostGIS) | Vertical scaling limitations |
| **Cache** | Redis 7.x | Sub-millisecond latency, geospatial queries | In-memory only (RAM limited) |
| **Authentication** | JWT | Stateless, scalable across microservices | Cannot revoke before expiration |
| **Real-Time** | WebSocket (STOMP) | Bidirectional, low latency (<100ms) | Connection management complexity |
| **Mapping** | MapStruct | Compile-time, zero runtime overhead | Requires annotation processing |
| **Monitoring** | Prometheus + Grafana | Open-source, powerful querying (PromQL) | Requires setup and maintenance |
| **Payment** | Dummy Wallet | Zero cost for MVP/demo | Not production-ready |
| **Email** | Self-hosted SMTP | Zero cost, full control | Lower deliverability |

### Key Architectural Patterns

#### 1. Microservices Architecture (ADR-001)
**Problem**: How to structure backend for independent scaling and development?

**Decision**: 6 microservices (User, Driver, Ride, Payment, Notification, Gateway)

**Rationale**:
- Independent scalability (Ride Service scales separately during peak hours)
- Team autonomy (parallel development)
- Fault isolation (Payment failure doesn't affect ride tracking)
- Technology flexibility per service

**Trade-offs**:
- ✅ **Gained**: 10,000+ concurrent users, independent scaling
- ❌ **Accepted**: Increased operational complexity, eventual consistency

---

#### 2. Java 21 with Virtual Threads (ADR-002)
**Problem**: How to handle 10,000+ concurrent connections efficiently?

**Decision**: Java 21 Virtual Threads (Project Loom)

**Rationale**:
- Millions of threads possible (vs ~1000 traditional threads)
- Familiar blocking code style (no reactive complexity)
- 1KB per thread (vs 1MB for platform threads)
- 10x better throughput

**Trade-offs**:
- ✅ **Gained**: 100,000+ concurrent connections, simple code
- ❌ **Accepted**: Requires Java 21 (newer, less hosting support)

---

#### 3. PostgreSQL as Primary Database (ADR-004)
**Problem**: Which database for ACID transactions and geospatial queries?

**Decision**: PostgreSQL 15+ with PostGIS

**Rationale**:
- ACID compliance (critical for payments)
- PostGIS for driver location queries
- JSON support for flexible schemas
- Open-source, zero cost

**Trade-offs**:
- ✅ **Gained**: Strong consistency, geospatial queries
- ❌ **Accepted**: Vertical scaling limitations (mitigated with read replicas)

---

#### 4. Redis for Caching and Geospatial (ADR-005, ADR-015)
**Problem**: How to reduce database load and find nearby drivers fast?

**Decision**: Redis with geospatial commands (GEORADIUS)

**Rationale**:
- Sub-10ms query response time
- Built-in GEORADIUS for nearby drivers
- TTL for automatic cleanup (30s for locations)
- 60% reduction in database load

**Trade-offs**:
- ✅ **Gained**: 100x faster than database, efficient geospatial queries
- ❌ **Accepted**: In-memory only (data lost on restart)

---

#### 5. JWT-Based Authentication (ADR-006)
**Problem**: How to authenticate across microservices?

**Decision**: JWT with access (15min) and refresh (7 days) tokens

**Rationale**:
- Stateless (no session store needed)
- Scalable (services validate independently)
- Cross-service authentication
- Industry standard (RFC 7519)

**Trade-offs**:
- ✅ **Gained**: Stateless, scalable authentication
- ❌ **Accepted**: Cannot revoke tokens before expiration (mitigated with short-lived access tokens)

---

#### 6. WebSocket for Real-Time (ADR-007)
**Problem**: How to provide real-time updates without polling?

**Decision**: WebSocket (STOMP over WebSocket)

**Rationale**:
- Full-duplex bidirectional communication
- Sub-second latency for updates
- 90% reduction in network traffic vs polling
- Can handle 10,000+ connections with virtual threads

**Trade-offs**:
- ✅ **Gained**: Real-time updates, low latency (<100ms)
- ❌ **Accepted**: Connection management complexity

---

#### 7. Eventual Consistency Model (ADR-014)
**Problem**: How to handle data consistency across microservices?

**Decision**: Eventual consistency with compensating actions

**Rationale**:
- High availability (AP in CAP theorem)
- Better performance (no blocking)
- Services scale independently
- Fault tolerant

**Trade-offs**:
- ✅ **Gained**: 99.9%+ uptime, better performance
- ❌ **Accepted**: Temporary inconsistency (seconds)

---

#### 8. Edge Validation Pattern (ADR-012)
**Problem**: Where to validate user inputs?

**Decision**: Validate at controller layer (edge)

**Rationale**:
- Fail fast (reject at entry point)
- Clean separation of concerns
- Business logic receives validated data
- Consistent error responses

**Trade-offs**:
- ✅ **Gained**: Clean code, better security
- ❌ **Accepted**: Cannot validate complex business rules at edge

---

### Backend Service Boundaries

```
┌─────────────────────────────────────────────────────────────┐
│                        API Gateway (8080)                    │
│              Routing, Auth, Rate Limiting                    │
└────────────────────────┬────────────────────────────────────┘
                         │
         ┌───────────────┼───────────────┐
         │               │               │
┌────────▼────────┐ ┌───▼──────────┐ ┌─▼──────────────┐
│  User Service   │ │Driver Service│ │  Ride Service  │
│    (8081)       │ │   (8082)     │ │    (8083)      │
│                 │ │              │ │                │
│ • Registration  │ │ • Driver Mgmt│ │ • Ride Booking │
│ • Auth          │ │ • Vehicles   │ │ • Matching     │
│ • Profile       │ │ • Locations  │ │ • Tracking     │
└─────────────────┘ └──────────────┘ └────────────────┘
         │               │               │
         └───────────────┼