# ADR-002: Distributed Tracing & Observability

## Status
**Proposed** | Date: 2026-03-03

## Context

VeloCity is a microservices-based ride-hailing application with 5+ services communicating via HTTP. Currently, we have:

**What we have:**
- Basic logging in each service (stdout)
- Prometheus metrics collection
- Grafana dashboards

**What we're missing:**
- No request tracing across services
- No correlation between logs from different services
- No way to debug a failed request end-to-end
- No visibility into service-to-service latency

### The Problem Illustrated

```
User requests a ride:

Frontend → User Service → Ride Service → Driver Service → Payment Service
              │              │               │                │
              ▼              ▼               ▼                ▼
           Log: OK       Log: OK        Log: ERROR         (never reached)

Question: Why did Driver Service fail?
Answer: No idea - logs are isolated, no trace ID linking them
```

### Current Pain Points

1. **Debugging failures** - Cannot follow a request across services
2. **Performance issues** - Don't know which service is slow
3. **Root cause analysis** - Takes hours to correlate logs manually
4. **No service dependency map** - Don't know what calls what

## Decision Drivers

1. **Ease of integration** - Minimal code changes to existing services
2. **Spring Boot support** - Native integration with Spring ecosystem
3. **Cost** - Self-hosted or affordable managed solution
4. **Standard compliance** - Use industry standards (OpenTelemetry)
5. **Visualization** - Good UI for trace analysis

## Options Considered

### Option A: Micrometer Tracing + Zipkin

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│ User Service│───►│ Ride Service│───►│Driver Service│
│ trace-id: abc│   │ trace-id: abc│   │ trace-id: abc│
└──────┬──────┘    └──────┬──────┘    └──────┬──────┘
       │                  │                  │
       └──────────────────┼──────────────────┘
                          ▼
                   ┌─────────────┐
                   │   Zipkin    │
                   │  (Storage)  │
                   └─────────────┘
```

**Components:**
- `micrometer-tracing-bridge-brave` - Auto-instruments Spring Boot
- `zipkin-reporter-brave` - Sends traces to Zipkin
- Zipkin server - Stores and visualizes traces

**Pros:**
- Native Spring Boot 3.x support
- Minimal code changes (just dependencies)
- Zipkin is lightweight and easy to run
- Auto-traces HTTP, JDBC, Redis, etc.

**Cons:**
- Zipkin UI is basic compared to Jaeger
- Less ecosystem support than OpenTelemetry

### Option B: OpenTelemetry + Jaeger

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│ User Service│───►│ Ride Service│───►│Driver Service│
│  OTel Agent │    │  OTel Agent │    │  OTel Agent │
└──────┬──────┘    └──────┬──────┘    └──────┬──────┘
       │                  │                  │
       └──────────────────┼──────────────────┘
                          ▼
              ┌──────────────────────┐
              │  OTel Collector      │
              └──────────┬───────────┘
                         ▼
                   ┌─────────────┐
                   │   Jaeger    │
                   └─────────────┘
```

**Components:**
- `opentelemetry-javaagent` - Zero-code instrumentation
- OTel Collector - Receives, processes, exports traces
- Jaeger - Stores and visualizes traces

**Pros:**
- Industry standard (CNCF project)
- Vendor-neutral (can switch backends easily)
- Jaeger has better UI than Zipkin
- Zero-code with Java agent

**Cons:**
- More complex setup (Collector + Jaeger)
- Java agent can have performance overhead
- More moving parts to manage

### Option C: Managed Solution (Datadog/New Relic/AWS X-Ray)

**Pros:**
- No infrastructure to manage
- Advanced features (AI anomaly detection, APM)
- Better dashboards

**Cons:**
- Expensive ($15-30 per host/month)
- Vendor lock-in
- Overkill for current scale

## Decision

**We choose Option A: Micrometer Tracing + Zipkin** for the following reasons:

1. **Native Spring Boot 3.x integration** - Works out of the box
2. **Minimal setup** - Just add dependencies + Zipkin container
3. **Auto-instrumentation** - Traces HTTP, database, Redis automatically
4. **Lightweight** - Zipkin runs in a single container (~128MB RAM)
5. **Migration path** - Can switch to OpenTelemetry later if needed

### Architecture After Implementation

```
┌─────────────────────────────────────────────────────────────────┐
│                         Request Flow                             │
│                                                                  │
│  ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐     │
│  │  User    │──►│  Ride    │──►│  Driver  │──►│ Payment  │     │
│  │ Service  │   │ Service  │   │ Service  │   │ Service  │     │
│  └────┬─────┘   └────┬─────┘   └────┬─────┘   └────┬─────┘     │
│       │              │              │              │            │
│  trace-id: abc-123   │              │              │            │
│  span-id: 001        │              │              │            │
│       │         span-id: 002   span-id: 003   span-id: 004     │
│       │              │              │              │            │
│       └──────────────┴──────────────┴──────────────┘            │
│                              │                                   │
│                              ▼                                   │
│                    ┌──────────────────┐                         │
│                    │      Zipkin      │                         │
│                    │   localhost:9411 │                         │
│                    └──────────────────┘                         │
│                              │                                   │
│                              ▼                                   │
│              ┌───────────────────────────────┐                  │
│              │     Trace Visualization       │                  │
│              │  ┌─────────────────────────┐  │                  │
│              │  │ User     ████░░░░░░░░░░ │  │                  │
│              │  │ Ride       ██████░░░░░░ │  │                  │
│              │  │ Driver       ████░░░░░░ │  │                  │
│              │  │ Payment        ██████░░ │  │                  │
│              │  └─────────────────────────┘  │                  │
│              │  Total: 245ms                 │                  │
│              └───────────────────────────────┘                  │
└─────────────────────────────────────────────────────────────────┘
```

### What Gets Auto-Traced

| Component | Traced Automatically |
|-----------|---------------------|
| HTTP incoming requests | ✅ |
| HTTP outgoing (RestTemplate, WebClient) | ✅ |
| JDBC database queries | ✅ |
| Redis operations | ✅ |
| Spring @Async methods | ✅ |
| Custom spans | Manual annotation |

## Implementation Plan

### Step 1: Add Dependencies to Parent POM

```xml
<!-- velocity-core/pom.xml -->
<dependency>
    <groupId>io.micrometer</groupId>
    <artifactId>micrometer-tracing-bridge-brave</artifactId>
</dependency>
<dependency>
    <groupId>io.zipkin.reporter2</groupId>
    <artifactId>zipkin-reporter-brave</artifactId>
</dependency>
```

### Step 2: Configure Each Service

```yaml
# application.yml
management:
  tracing:
    sampling:
      probability: 1.0  # 100% sampling for dev, reduce in prod
  zipkin:
    tracing:
      endpoint: http://zipkin:9411/api/v2/spans

logging:
  pattern:
    level: "%5p [${spring.application.name:},%X{traceId:-},%X{spanId:-}]"
```

### Step 3: Add Zipkin to docker-compose.yml

```yaml
zipkin:
  image: openzipkin/zipkin:latest
  container_name: velocity-zipkin
  ports:
    - "9411:9411"
  networks:
    - velocity-network
```

### Step 4: Propagate Trace Headers in API Calls

```java
// Already automatic with RestTemplate/WebClient
// Headers propagated: X-B3-TraceId, X-B3-SpanId, X-B3-ParentSpanId
```

### Step 5: Add Custom Spans (Optional)

```java
@Observed(name = "ride.matching")
public Driver findNearestDriver(Location pickup) {
    // Custom span created automatically
}
```

## Consequences

### Positive
- End-to-end request visibility
- Easy debugging of failures
- Performance bottleneck identification
- Service dependency visualization
- Logs correlated by trace ID

### Negative
- Slight performance overhead (~1-2%)
- Additional container to manage (Zipkin)
- Storage requirements for trace data

### Log Output After Implementation

```
# Before (no correlation)
2026-03-03 INFO  UserService  - User 123 requesting ride
2026-03-03 INFO  RideService  - Creating ride
2026-03-03 ERROR DriverService - No drivers available

# After (with trace ID)
2026-03-03 INFO  [user-service,abc123,span1]  - User 123 requesting ride
2026-03-03 INFO  [ride-service,abc123,span2]  - Creating ride
2026-03-03 ERROR [driver-service,abc123,span3] - No drivers available

# Now you can grep: grep "abc123" *.log → see entire request flow
```

## Future Enhancements

1. **Reduce sampling in production** - 10-20% sampling to reduce storage
2. **Add Jaeger** - If need better UI, can export to Jaeger instead
3. **Integrate with Grafana** - Tempo for trace visualization in Grafana
4. **Add custom metrics** - Business metrics (rides/min, avg fare, etc.)

## References

- [Spring Boot 3 Observability](https://spring.io/blog/2022/10/12/observability-with-spring-boot-3)
- [Micrometer Tracing](https://micrometer.io/docs/tracing)
- [Zipkin Documentation](https://zipkin.io/)
- [OpenTelemetry Java](https://opentelemetry.io/docs/instrumentation/java/)
