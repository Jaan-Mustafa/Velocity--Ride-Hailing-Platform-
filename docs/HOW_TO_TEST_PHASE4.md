# 🧪 How to Test Phase 4: Driver & Location Services

**Service**: velocity-driver-service  
**Port**: 8083  
**Base URL**: `http://localhost:8083`

---

## 📋 Prerequisites

### 1. Services Running
Ensure the following services are running:
```bash
# Check if services are running
curl http://localhost:8083/actuator/health  # Driver Service
curl http://localhost:8082/actuator/health  # User Service (for user creation)

# Check Docker containers
docker ps | grep velocity
```

### 2. Database & Redis
```bash
# PostgreSQL should be running
docker exec velocity-postgres psql -U velocity_user -d velocity_db -c "\dt"

# Redis should be running
docker exec velocity-redis redis-cli ping
```

### 3. Create a Test User First
Before registering a driver, you need a user account:
```bash
# Register a user (from Phase 3)
curl -X POST http://localhost:8082/api/users/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "John Driver",
    "email": "john.driver@test.com",
    "phone": "9876543210",
    "password": "password123",
    "role": "DRIVER"
  }'
```

**Note the `userId` from the response - you'll need it for driver registration!**

---

## 🚀 Testing Workflow

### Step 1: Register a Driver

**Endpoint**: `POST /api/drivers/register`

```bash
curl -X POST http://localhost:8083/api/drivers/register \
  -H "Content-Type: application/json" \
  -d '{
    "userId": 1,
    "licenseNumber": "DL1234567890",
    "vehicleType": "SEDAN",
    "vehicleModel": "Toyota Camry",
    "vehicleNumber": "KA01AB1234"
  }'
```

**Expected Response** (201 Created):
```json
{
  "success": true,
  "message": "Driver registered successfully",
  "data": {
    "id": 1,
    "userId": 1,
    "licenseNumber": "DL1234567890",
    "vehicleType": "SEDAN",
    "vehicleModel": "Toyota Camry",
    "vehicleNumber": "KA01AB1234",
    "isAvailable": false,
    "rating": 5.0,
    "totalRides": 0,
    "createdAt": "2026-02-02T14:56:15.981189",
    "latitude": null,
    "longitude": null,
    "locationUpdatedAt": null
  },
  "timestamp": "2026-02-02T14:56:16.011247"
}
```

**Note the `driverId` (e.g., 1) for subsequent requests!**

---

### Step 2: Get Driver Profile

**Endpoint**: `GET /api/drivers/{driverId}`

```bash
# Get driver by driver ID
curl -X GET http://localhost:8083/api/drivers/1
```

**Expected Response** (200 OK):
```json
{
  "success": true,
  "message": "Operation completed successfully",
  "data": {
    "id": 1,
    "userId": 1,
    "licenseNumber": "DL1234567890",
    "vehicleType": "SEDAN",
    "vehicleModel": "Toyota Camry",
    "vehicleNumber": "KA01AB1234",
    "isAvailable": false,
    "rating": 5.00,
    "totalRides": 0,
    "createdAt": "2026-02-02T14:56:15.981189",
    "latitude": null,
    "longitude": null,
    "locationUpdatedAt": null
  },
  "timestamp": "2026-02-02T14:56:52.334409"
}
```

**Alternative**: Get driver by user ID
```bash
curl -X GET http://localhost:8083/api/drivers/user/1
```

---

### Step 3: Update Driver Availability (Go Online)

**Endpoint**: `PUT /api/drivers/{driverId}/availability`

```bash
# Make driver available (online)
curl -X PUT http://localhost:8083/api/drivers/1/availability \
  -H "Content-Type: application/json" \
  -d '{
    "isAvailable": true
  }'
```

**Expected Response** (200 OK):
```json
{
  "success": true,
  "message": "Availability updated successfully",
  "data": {
    "id": 1,
    "userId": 1,
    "licenseNumber": "DL1234567890",
    "vehicleType": "SEDAN",
    "vehicleModel": "Toyota Camry",
    "vehicleNumber": "KA01AB1234",
    "isAvailable": true,
    "rating": 5.00,
    "totalRides": 0,
    "createdAt": "2026-02-02T14:56:15.981189",
    "latitude": null,
    "longitude": null,
    "locationUpdatedAt": null
  },
  "timestamp": "2026-02-02T14:56:45.239079"
}
```

**Important**: Driver must be available (online) to appear in nearby searches!

---

### Step 4: Update Driver Location

**Endpoint**: `POST /api/drivers/{driverId}/location`

```bash
# Update driver location (Bangalore coordinates)
curl -X POST http://localhost:8083/api/drivers/1/location \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 12.9716,
    "longitude": 77.5946
  }'
```

**Expected Response** (200 OK):
```json
{
  "success": true,
  "message": "Location updated successfully",
  "data": null,
  "timestamp": "2026-02-02T14:58:52.407925"
}
```

**Location is stored in**:
- **Redis**: For fast geospatial queries (30-second TTL)
- **PostgreSQL**: For persistent history

---

### Step 5: Find Nearby Drivers

**Endpoint**: `POST /api/drivers/nearby`

```bash
# Search for nearby drivers within 5km
curl -X POST http://localhost:8083/api/drivers/nearby \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 12.9716,
    "longitude": 77.5946,
    "radiusKm": 5.0,
    "limit": 10
  }'
```

**Expected Response** (200 OK):
```json
{
  "success": true,
  "message": "Found 1 nearby drivers",
  "data": [
    {
      "driverId": 1,
      "vehicleModel": "Toyota Camry",
      "vehicleNumber": "KA01AB1234",
      "vehicleType": "SEDAN",
      "rating": 5.00,
      "totalRides": 0,
      "latitude": 12.9716,
      "longitude": 77.5946,
      "distanceKm": 0.0
    }
  ],
  "timestamp": "2026-02-02T14:58:55.241674"
}
```

**With Vehicle Type Filter**:
```bash
curl -X POST http://localhost:8083/api/drivers/nearby \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 12.9716,
    "longitude": 77.5946,
    "radiusKm": 5.0,
    "vehicleType": "SEDAN",
    "limit": 10
  }'
```

---

### Step 6: Go Offline

```bash
# Make driver unavailable (offline)
curl -X PUT http://localhost:8083/api/drivers/1/availability \
  -H "Content-Type: application/json" \
  -d '{
    "isAvailable": false
  }'
```

**Result**: Driver will be removed from Redis and won't appear in nearby searches.

---

## 🧪 Complete Test Scenario

### Scenario: Multiple Drivers in Different Locations

```bash
# 1. Register Driver 1 (Bangalore - Koramangala)
curl -X POST http://localhost:8083/api/drivers/register \
  -H "Content-Type: application/json" \
  -d '{
    "userId": 1,
    "licenseNumber": "DL1111111111",
    "vehicleType": "SEDAN",
    "vehicleModel": "Toyota Camry",
    "vehicleNumber": "KA01AB1111"
  }'

# 2. Register Driver 2 (Bangalore - Indiranagar)
curl -X POST http://localhost:8083/api/drivers/register \
  -H "Content-Type: application/json" \
  -d '{
    "userId": 2,
    "licenseNumber": "DL2222222222",
    "vehicleType": "SUV",
    "vehicleModel": "Honda CR-V",
    "vehicleNumber": "KA01AB2222"
  }'

# 3. Register Driver 3 (Bangalore - Whitefield)
curl -X POST http://localhost:8083/api/drivers/register \
  -H "Content-Type: application/json" \
  -d '{
    "userId": 3,
    "licenseNumber": "DL3333333333",
    "vehicleType": "HATCHBACK",
    "vehicleModel": "Maruti Swift",
    "vehicleNumber": "KA01AB3333"
  }'

# 4. Make all drivers available
curl -X PUT http://localhost:8083/api/drivers/1/availability \
  -H "Content-Type: application/json" \
  -d '{"isAvailable": true}'

curl -X PUT http://localhost:8083/api/drivers/2/availability \
  -H "Content-Type: application/json" \
  -d '{"isAvailable": true}'

curl -X PUT http://localhost:8083/api/drivers/3/availability \
  -H "Content-Type: application/json" \
  -d '{"isAvailable": true}'

# 5. Update locations
# Driver 1 - Koramangala
curl -X POST http://localhost:8083/api/drivers/1/location \
  -H "Content-Type: application/json" \
  -d '{"latitude": 12.9352, "longitude": 77.6245}'

# Driver 2 - Indiranagar (2km away)
curl -X POST http://localhost:8083/api/drivers/2/location \
  -H "Content-Type: application/json" \
  -d '{"latitude": 12.9716, "longitude": 77.6412}'

# Driver 3 - Whitefield (15km away - outside 5km radius)
curl -X POST http://localhost:8083/api/drivers/3/location \
  -H "Content-Type: application/json" \
  -d '{"latitude": 12.9698, "longitude": 77.7499}'

# 6. Search from Koramangala
curl -X POST http://localhost:8083/api/drivers/nearby \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 12.9352,
    "longitude": 77.6245,
    "radiusKm": 5.0,
    "limit": 10
  }'
```

**Expected**: Should find Driver 1 and Driver 2, but NOT Driver 3 (too far).

---

## 🔍 Validation Tests

### Test 1: Duplicate License Number
```bash
curl -X POST http://localhost:8083/api/drivers/register \
  -H "Content-Type: application/json" \
  -d '{
    "userId": 4,
    "licenseNumber": "DL1234567890",
    "vehicleType": "SEDAN",
    "vehicleModel": "Honda City",
    "vehicleNumber": "KA01AB5555"
  }'
```
**Expected**: 400 Bad Request - "License number already registered"

### Test 2: Duplicate Vehicle Number
```bash
curl -X POST http://localhost:8083/api/drivers/register \
  -H "Content-Type: application/json" \
  -d '{
    "userId": 4,
    "licenseNumber": "DL9999999999",
    "vehicleType": "SEDAN",
    "vehicleModel": "Honda City",
    "vehicleNumber": "KA01AB1234"
  }'
```
**Expected**: 400 Bad Request - "Vehicle number already registered"

### Test 3: Invalid Coordinates
```bash
curl -X POST http://localhost:8083/api/drivers/1/location \
  -H "Content-Type: application/json" \
  -d '{
    "latitude": 95.0,
    "longitude": 200.0
  }'
```
**Expected**: 400 Bad Request - Validation errors

### Test 4: Driver Not Found
```bash
curl -X GET http://localhost:8083/api/drivers/999
```
**Expected**: 404 Not Found - "Driver not found"

---

## 🔧 Debugging Commands

### Check Database
```bash
# View all drivers
docker exec velocity-postgres psql -U velocity_user -d velocity_db \
  -c "SELECT id, user_id, license_number, vehicle_type, is_available FROM drivers;"

# View driver locations
docker exec velocity-postgres psql -U velocity_user -d velocity_db \
  -c "SELECT * FROM driver_locations;"
```

### Check Redis
```bash
# Check if driver locations are in Redis
docker exec velocity-redis redis-cli GEORADIUS driver:locations 77.5946 12.9716 10 km WITHDIST

# Check all keys
docker exec velocity-redis redis-cli KEYS "*"

# Get specific driver location
docker exec velocity-redis redis-cli GEOPOS driver:locations 1
```

### Check Service Logs
```bash
# View driver service logs
tail -f backend/velocity-driver-service/logs/driver-service.log

# Or check console output in the terminal where service is running
```

---

## 📊 Expected Database State After Tests

### drivers table
```
 id | user_id | license_number | vehicle_type | is_available | rating | total_rides
----+---------+----------------+--------------+--------------+--------+-------------
  1 |       1 | DL1234567890   | SEDAN        | true         |   5.00 |           0
  2 |       2 | DL2222222222   | SUV          | true         |   5.00 |           0
  3 |       3 | DL3333333333   | HATCHBACK    | true         |   5.00 |           0
```

### driver_locations table
```
 driver_id | latitude  | longitude |       updated_at
-----------+-----------+-----------+---------------------
         1 | 12.935200 | 77.624500 | 2026-02-02 14:58:52
         2 | 12.971600 | 77.641200 | 2026-02-02 14:59:10
         3 | 12.969800 | 77.749900 | 2026-02-02 14:59:25
```

---

## ⚠️ Common Issues & Solutions

### Issue 1: "Driver not found" when updating location
**Cause**: Driver ID doesn't exist  
**Solution**: Check driver ID from registration response

### Issue 2: No drivers found in nearby search
**Causes**:
1. Driver is not available (offline)
2. Location not updated
3. Location expired (>30 seconds old)
4. Driver is outside search radius

**Solution**: 
```bash
# Make driver available
curl -X PUT http://localhost:8083/api/drivers/1/availability \
  -H "Content-Type: application/json" \
  -d '{"isAvailable": true}'

# Update location
curl -X POST http://localhost:8083/api/drivers/1/location \
  -H "Content-Type: application/json" \
  -d '{"latitude": 12.9716, "longitude": 77.5946}'
```

### Issue 3: Service not responding
**Solution**:
```bash
# Check if service is running
curl http://localhost:8083/actuator/health

# Restart service
pkill -f "velocity-driver-service"
cd backend && DRIVER_SERVICE_PORT=8083 mvn spring-boot:run -pl velocity-driver-service &
```

### Issue 4: Redis connection error
**Solution**:
```bash
# Check Redis is running
docker ps | grep redis

# Restart Redis if needed
docker restart velocity-redis
```

---

## 🎯 Success Criteria

✅ **Phase 4 is working correctly if**:

1. ✅ Driver registration succeeds with valid data
2. ✅ Duplicate license/vehicle number is rejected
3. ✅ Driver profile can be retrieved
4. ✅ Availability can be toggled
5. ✅ Location updates succeed
6. ✅ Nearby search returns available drivers within radius
7. ✅ Offline drivers don't appear in search
8. ✅ Distance calculation is accurate
9. ✅ Vehicle type filter works
10. ✅ All validations work correctly

---

## 📝 Test Checklist

- [ ] Register a driver successfully
- [ ] Get driver profile by ID
- [ ] Get driver profile by user ID
- [ ] Update driver availability to online
- [ ] Update driver location
- [ ] Find nearby drivers (should find the driver)
- [ ] Update driver availability to offline
- [ ] Find nearby drivers (should NOT find the driver)
- [ ] Test with multiple drivers at different locations
- [ ] Test vehicle type filtering
- [ ] Test radius filtering
- [ ] Test validation errors (invalid coordinates, duplicate data)
- [ ] Verify data in PostgreSQL
- [ ] Verify data in Redis
- [ ] Check service logs for errors

---

## 🚀 Next Steps

Once all tests pass:
1. ✅ Phase 4 is complete
2. 📋 Ready for Phase 5: Ride Matching & Booking
3. 🔄 Driver Service will integrate with Ride Service for complete ride-hailing flow

---

**Happy Testing! 🎉**

For issues or questions, check the logs or refer to [`PHASE4_COMPLETION_REPORT.md`](COMPLETION_REPORTS/PHASE4_COMPLETION_REPORT.md)
