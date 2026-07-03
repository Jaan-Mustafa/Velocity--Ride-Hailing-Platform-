# 🧪 Phase 7 Testing Guide - API Gateway & Status Updates

**Quick Start Guide for Testing Phase 7 Implementation**

---

## 🚀 Prerequisites

1. **Infrastructure Running**
   ```bash
   cd backend
   docker-compose up -d
   ```

2. **All Services Started**
   - Gateway (8080)
   - User Service (8081)
   - Driver Service (8082)
   - Ride Service (8083)
   - Payment Service (8084)
   - Notification Service (8085)

---

## 📝 Test Scenarios

### Scenario 1: Gateway Routing & CORS

```bash
# Test health endpoint through gateway
curl http://localhost:8080/actuator/health

# Test CORS preflight
curl -i -X OPTIONS http://localhost:8080/api/users/register \
  -H "Origin: http://localhost:5173" \
  -H "Access-Control-Request-Method: POST" \
  -H "Access-Control-Request-Headers: Content-Type"

# Expected: 200 OK with CORS headers
```

### Scenario 2: JWT Authentication

```bash
# 1. Register user (public endpoint)
curl -X POST http://localhost:8080/api/users/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Rider",
    "email": "rider@test.com",
    "phone": "9876543210",
    "password": "password123",
    "role": "RIDER"
  }'

# 2. Login
curl -X POST http://localhost:8080/api/users/login \
  -H "Content-Type: application/json" \
  -d '{
    "emailOrPhone": "rider@test.com",
    "password": "password123"
  }'

# Save the accessToken
export TOKEN="<your-access-token>"

# 3. Test protected endpoint
curl -X GET http://localhost:8080/api/users/profile \
  -H "Authorization: Bearer $TOKEN"

# Expected: User profile data

# 4. Test without token (should fail)
curl -X GET http://localhost:8080/api/users/profile

# Expected: 401 Unauthorized
```

### Scenario 3: Rate Limiting

```bash
# Make 25 rapid requests (limit is 20)
for i in {1..25}; do
  curl -s -o /dev/null -w "%{http_code}\n" \
    http://localhost:8080/api/users/profile \
    -H "Authorization: Bearer $TOKEN"
done

# Expected: First 20 return 200, rest return 429
```

### Scenario 4: Complete Ride Flow with Status Updates

```bash
# 1. Register driver
curl -X POST http://localhost:8080/api/users/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test Driver",
    "email": "driver@test.com",
    "phone": "9876543211",
    "password": "password123",
    "role": "DRIVER"
  }'

# 2. Login as driver
curl -X POST http://localhost:8080/api/users/login \
  -H "Content-Type: application/json" \
  -d '{
    "emailOrPhone": "driver@test.com",
    "password": "password123"
  }'

export DRIVER_TOKEN="<driver-access-token>"

# 3. Register driver profile
curl -X POST http://localhost:8080/api/drivers/register \
  -H "Authorization: Bearer $DRIVER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "licenseNumber": "DL1234567890",
    "vehicleType": "SEDAN",
    "vehicleModel": "Honda City",
    "vehicleNumber": "KA01AB1234"
  }'

# 4. Update driver location
curl -X POST http://localhost:8080/api/drivers/location \
  -H "Authorization: Bearer $DRIVER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 12.9716,
    "longitude": 77.5946
  }'

# 5. Set driver as available
curl -X PUT http://localhost:8080/api/drivers/availability \
  -H "Authorization: Bearer $DRIVER_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "isAvailable": true
  }'

# 6. User requests ride
curl -X POST http://localhost:8080/api/rides/request \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "pickupLatitude": 12.9716,
    "pickupLongitude": 77.5946,
    "dropoffLatitude": 12.9352,
    "dropoffLongitude": 77.6245,
    "vehicleType": "SEDAN",
    "pickupAddress": "MG Road, Bangalore",
    "dropoffAddress": "Indiranagar, Bangalore"
  }'

# Save ride ID
export RIDE_ID="<ride-id-from-response>"

# 7. User polls for status (can repeat every 5 seconds)
curl -X GET http://localhost:8080/api/rides/$RIDE_ID/status \
  -H "Authorization: Bearer $TOKEN"

# Expected: Status REQUESTED

# 8. Driver accepts ride
curl -X POST http://localhost:8080/api/rides/$RIDE_ID/accept \
  -H "Authorization: Bearer $DRIVER_TOKEN"

# 9. Poll status again
curl -X GET http://localhost:8080/api/rides/$RIDE_ID/status \
  -H "Authorization: Bearer $TOKEN"

# Expected: Status ACCEPTED with driver info

# 10. Driver marks arrival
curl -X POST http://localhost:8080/api/rides/$RIDE_ID/driver-arrived \
  -H "Authorization: Bearer $DRIVER_TOKEN"

# 11. Poll status
curl -X GET http://localhost:8080/api/rides/$RIDE_ID/status \
  -H "Authorization: Bearer $TOKEN"

# Expected: Status ARRIVED

# 12. Driver starts ride
curl -X POST http://localhost:8080/api/rides/$RIDE_ID/start \
  -H "Authorization: Bearer $DRIVER_TOKEN"

# 13. Poll status
curl -X GET http://localhost:8080/api/rides/$RIDE_ID/status \
  -H "Authorization: Bearer $TOKEN"

# Expected: Status IN_PROGRESS

# 14. Driver completes ride
curl -X POST http://localhost:8080/api/rides/$RIDE_ID/complete \
  -H "Authorization: Bearer $DRIVER_TOKEN"

# 15. Final status check
curl -X GET http://localhost:8080/api/rides/$RIDE_ID/status \
  -H "Authorization: Bearer $TOKEN"

# Expected: Status COMPLETED
```

### Scenario 5: Notification Integration

```bash
# Check notification service logs after each status change
docker logs velocity-notification-service -f

# Expected: Notification entries for each status change
```

---

## ✅ Expected Results

### Gateway Routing
- ✅ All services accessible through port 8080
- ✅ CORS headers present in responses
- ✅ Circuit breaker fallbacks working

### JWT Authentication
- ✅ Public endpoints accessible without token
- ✅ Protected endpoints require valid JWT
- ✅ Invalid/expired tokens return 401
- ✅ User info headers added to downstream requests

### Rate Limiting
- ✅ Requests within limit succeed
- ✅ Excess requests return 429
- ✅ Rate limit resets after time window

### Ride Status Flow
- ✅ Status transitions follow correct sequence
- ✅ Driver ownership validated
- ✅ Notifications sent on each status change
- ✅ Status polling returns current state
- ✅ Driver info included when assigned

---

## 🐛 Troubleshooting

### Issue: 401 Unauthorized

**Cause**: Invalid or missing JWT token

**Solution**:
```bash
# Verify token format
echo $TOKEN

# Should start with: eyJ...

# Re-login if expired
curl -X POST http://localhost:8080/api/users/login \
  -H "Content-Type: application/json" \
  -d '{"emailOrPhone":"rider@test.com","password":"password123"}'
```

### Issue: 429 Too Many Requests

**Cause**: Rate limit exceeded

**Solution**:
```bash
# Wait 60 seconds for rate limit window to reset
sleep 60

# Or restart Redis to clear rate limit data
docker restart velocity-redis
```

### Issue: 503 Service Unavailable

**Cause**: Downstream service is down

**Solution**:
```bash
# Check service health
curl http://localhost:8081/actuator/health  # User Service
curl http://localhost:8082/actuator/health  # Driver Service
curl http://localhost:8083/actuator/health  # Ride Service

# Restart service if needed
cd backend/velocity-<service-name>
mvn spring-boot:run
```

### Issue: Cannot accept ride

**Cause**: Ride already accepted or wrong status

**Solution**:
```bash
# Check current ride status
curl -X GET http://localhost:8080/api/rides/$RIDE_ID \
  -H "Authorization: Bearer $TOKEN"

# Verify ride is in REQUESTED status
```

---

## 📊 Performance Validation

### Response Time Test

```bash
# Test gateway overhead
time curl -s http://localhost:8080/api/users/profile \
  -H "Authorization: Bearer $TOKEN" > /dev/null

# Should be < 100ms

# Test status endpoint
time curl -s http://localhost:8080/api/rides/$RIDE_ID/status \
  -H "Authorization: Bearer $TOKEN" > /dev/null

# Should be < 200ms
```

### Concurrent Users Test

```bash
# Install Apache Bench if not available
# brew install httpd (macOS)
# sudo apt-get install apache2-utils (Ubuntu)

# Test with 100 concurrent requests
ab -n 100 -c 10 -H "Authorization: Bearer $TOKEN" \
  http://localhost:8080/api/users/profile

# Expected: All requests succeed
```

---

## 🎯 Success Criteria Checklist

- [ ] Gateway routes all services correctly
- [ ] CORS allows frontend origins
- [ ] JWT authentication validates tokens
- [ ] Rate limiting prevents abuse
- [ ] Driver can accept rides
- [ ] Driver can mark arrival
- [ ] Driver can start rides
- [ ] Driver can complete rides
- [ ] User can poll for status
- [ ] Notifications sent on status changes
- [ ] Response times < 200ms
- [ ] System handles 100+ concurrent users

---

## 📚 Additional Resources

- [Phase 7 Completion Report](COMPLETION_REPORTS/PHASE7_COMPLETION_REPORT.md)
- [Phase 7 Simplification Summary](PHASE7_SIMPLIFICATION_SUMMARY.md)
- [API Gateway Documentation](https://spring.io/projects/spring-cloud-gateway)
- [JWT Best Practices](https://tools.ietf.org/html/rfc8725)

---

**Last Updated**: February 2, 2026  
**Version**: 1.0.0
