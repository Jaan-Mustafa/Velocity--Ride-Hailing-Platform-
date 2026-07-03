import json

collection = {
    "info": {
        "_postman_id": "velocity-complete-2026",
        "name": "VeloCity Complete API - Phase 1-7",
        "description": "Complete API collection for VeloCity. Test via Gateway at http://localhost:8080",
        "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
    },
    "variable": [
        {"key": "base_url", "value": "http://localhost:8080", "type": "string"},
        {"key": "rider_token", "value": "", "type": "string"},
        {"key": "driver_token", "value": "", "type": "string"},
        {"key": "rider_id", "value": "", "type": "string"},
        {"key": "driver_id", "value": "", "type": "string"},
        {"key": "driver_user_id", "value": "", "type": "string"},
        {"key": "ride_id", "value": "", "type": "string"}
    ],
    "item": []
}

# Authentication folder
auth_folder = {
    "name": "1. Authentication",
    "item": [
        {
            "name": "Register Rider",
            "event": [{
                "listen": "test",
                "script": {
                    "exec": [
                        "if (pm.response.code === 201) {",
                        "    var jsonData = pm.response.json();",
                        "    pm.collectionVariables.set('rider_id', jsonData.data.id);",
                        "}"
                    ]
                }
            }],
            "request": {
                "method": "POST",
                "header": [{"key": "Content-Type", "value": "application/json"}],
                "body": {
                    "mode": "raw",
                    "raw": json.dumps({
                        "name": "John Rider",
                        "email": "rider@velocity.com",
                        "phone": "9876543210",
                        "password": "password123",
                        "role": "RIDER"
                    })
                },
                "url": {"raw": "{{base_url}}/api/auth/register"}
            }
        },
        {
            "name": "Register Driver",
            "event": [{
                "listen": "test",
                "script": {
                    "exec": [
                        "if (pm.response.code === 201) {",
                        "    var jsonData = pm.response.json();",
                        "    pm.collectionVariables.set('driver_user_id', jsonData.data.id);",
                        "}"
                    ]
                }
            }],
            "request": {
                "method": "POST",
                "header": [{"key": "Content-Type", "value": "application/json"}],
                "body": {
                    "mode": "raw",
                    "raw": json.dumps({
                        "name": "Mike Driver",
                        "email": "driver@velocity.com",
                        "phone": "9876543211",
                        "password": "password123",
                        "role": "DRIVER"
                    })
                },
                "url": {"raw": "{{base_url}}/api/auth/register"}
            }
        },
        {
            "name": "Login Rider",
            "event": [{
                "listen": "test",
                "script": {
                    "exec": [
                        "if (pm.response.code === 200) {",
                        "    var jsonData = pm.response.json();",
                        "    pm.collectionVariables.set('rider_token', jsonData.data.accessToken);",
                        "}"
                    ]
                }
            }],
            "request": {
                "method": "POST",
                "header": [{"key": "Content-Type", "value": "application/json"}],
                "body": {
                    "mode": "raw",
                    "raw": json.dumps({
                        "emailOrPhone": "rider@velocity.com",
                        "password": "password123"
                    })
                },
                "url": {"raw": "{{base_url}}/api/auth/login"}
            }
        },
        {
            "name": "Login Driver",
            "event": [{
                "listen": "test",
                "script": {
                    "exec": [
                        "if (pm.response.code === 200) {",
                        "    var jsonData = pm.response.json();",
                        "    pm.collectionVariables.set('driver_token', jsonData.data.accessToken);",
                        "}"
                    ]
                }
            }],
            "request": {
                "method": "POST",
                "header": [{"key": "Content-Type", "value": "application/json"}],
                "body": {
                    "mode": "raw",
                    "raw": json.dumps({
                        "emailOrPhone": "driver@velocity.com",
                        "password": "password123"
                    })
                },
                "url": {"raw": "{{base_url}}/api/auth/login"}
            }
        }
    ]
}

# User Management folder
user_folder = {
    "name": "2. User Management",
    "item": [
        {
            "name": "Get User Profile",
            "request": {
                "auth": {"type": "bearer", "bearer": [{"key": "token", "value": "{{rider_token}}"}]},
                "method": "GET",
                "url": {"raw": "{{base_url}}/api/users/profile"}
            }
        },
        {
            "name": "Update Profile",
            "request": {
                "auth": {"type": "bearer", "bearer": [{"key": "token", "value": "{{rider_token}}"}]},
                "method": "PUT",
                "header": [{"key": "Content-Type", "value": "application/json"}],
                "body": {
                    "mode": "raw",
                    "raw": json.dumps({"name": "John Updated", "phone": "9876543210"})
                },
                "url": {"raw": "{{base_url}}/api/users/profile"}
            }
        }
    ]
}

# Driver Management folder
driver_folder = {
    "name": "3. Driver Management",
    "item": [
        {
            "name": "Register Driver Profile",
            "event": [{
                "listen": "test",
                "script": {
                    "exec": [
                        "if (pm.response.code === 201) {",
                        "    var jsonData = pm.response.json();",
                        "    pm.collectionVariables.set('driver_id', jsonData.data.id);",
                        "}"
                    ]
                }
            }],
            "request": {
                "auth": {"type": "bearer", "bearer": [{"key": "token", "value": "{{driver_token}}"}]},
                "method": "POST",
                "header": [{"key": "Content-Type", "value": "application/json"}],
                "body": {
                    "mode": "raw",
                    "raw": "{\n  \"userId\": {{driver_user_id}},\n  \"licenseNumber\": \"DL1234567890\",\n  \"vehicleType\": \"SEDAN\",\n  \"vehicleModel\": \"Honda City\",\n  \"vehicleNumber\": \"KA01AB1234\"\n}"
                },
                "url": {"raw": "{{base_url}}/api/drivers/register"}
            }
        },
        {
            "name": "Update Driver Location",
            "request": {
                "auth": {"type": "bearer", "bearer": [{"key": "token", "value": "{{driver_token}}"}]},
                "method": "POST",
                "header": [{"key": "Content-Type", "value": "application/json"}],
                "body": {
                    "mode": "raw",
                    "raw": json.dumps({"latitude": 12.9716, "longitude": 77.5946})
                },
                "url": {"raw": "{{base_url}}/api/drivers/{{driver_id}}/location"}
            }
        },
        {
            "name": "Set Driver Available",
            "request": {
                "auth": {"type": "bearer", "bearer": [{"key": "token", "value": "{{driver_token}}"}]},
                "method": "PUT",
                "header": [{"key": "Content-Type", "value": "application/json"}],
                "body": {
                    "mode": "raw",
                    "raw": json.dumps({"isAvailable": True})
                },
                "url": {"raw": "{{base_url}}/api/drivers/{{driver_id}}/availability"}
            }
        },
        {
            "name": "Find Nearby Drivers",
            "request": {
                "auth": {"type": "bearer", "bearer": [{"key": "token", "value": "{{rider_token}}"}]},
                "method": "POST",
                "header": [{"key": "Content-Type", "value": "application/json"}],
                "body": {
                    "mode": "raw",
                    "raw": json.dumps({
                        "latitude": 12.9716,
                        "longitude": 77.5946,
                        "radiusKm": 5.0,
                        "vehicleType": "SEDAN"
                    })
                },
                "url": {"raw": "{{base_url}}/api/drivers/nearby"}
            }
        }
    ]
}

# Ride Management folder
ride_folder = {
    "name": "4. Ride Management",
    "item": [
        {
            "name": "Get Fare Estimate",
            "request": {
                "auth": {"type": "bearer", "bearer": [{"key": "token", "value": "{{rider_token}}"}]},
                "method": "GET",
                "url": {"raw": "{{base_url}}/api/rides/estimate?pickupLat=12.9716&pickupLon=77.5946&dropoffLat=12.9352&dropoffLon=77.6245&vehicleType=SEDAN"}
            }
        },
        {
            "name": "Request Ride",
            "event": [{
                "listen": "test",
                "script": {
                    "exec": [
                        "if (pm.response.code === 201) {",
                        "    var jsonData = pm.response.json();",
                        "    pm.collectionVariables.set('ride_id', jsonData.data.id);",
                        "}"
                    ]
                }
            }],
            "request": {
                "auth": {"type": "bearer", "bearer": [{"key": "token", "value": "{{rider_token}}"}]},
                "method": "POST",
                "header": [{"key": "Content-Type", "value": "application/json"}],
                "body": {
                    "mode": "raw",
                    "raw": json.dumps({
                        "pickupLatitude": 12.9716,
                        "pickupLongitude": 77.5946,
                        "dropoffLatitude": 12.9352,
                        "dropoffLongitude": 77.6245,
                        "vehicleType": "SEDAN",
                        "pickupAddress": "MG Road, Bangalore",
                        "dropoffAddress": "Indiranagar, Bangalore"
                    })
                },
                "url": {"raw": "{{base_url}}/api/rides/request"}
            }
        },
        {
            "name": "Get Ride Status (Polling)",
            "request": {
                "auth": {"type": "bearer", "bearer": [{"key": "token", "value": "{{rider_token}}"}]},
                "method": "GET",
                "url": {"raw": "{{base_url}}/api/rides/{{ride_id}}/status"}
            }
        },
        {
            "name": "Accept Ride (Driver)",
            "request": {
                "auth": {"type": "bearer", "bearer": [{"key": "token", "value": "{{driver_token}}"}]},
                "method": "POST",
                "url": {"raw": "{{base_url}}/api/rides/{{ride_id}}/accept"}
            }
        },
        {
            "name": "Mark Driver Arrived (Driver)",
            "request": {
                "auth": {"type": "bearer", "bearer": [{"key": "token", "value": "{{driver_token}}"}]},
                "method": "POST",
                "url": {"raw": "{{base_url}}/api/rides/{{ride_id}}/driver-arrived"}
            }
        },
        {
            "name": "Start Ride (Driver)",
            "request": {
                "auth": {"type": "bearer", "bearer": [{"key": "token", "value": "{{driver_token}}"}]},
                "method": "POST",
                "url": {"raw": "{{base_url}}/api/rides/{{ride_id}}/start"}
            }
        },
        {
            "name": "Complete Ride (Driver)",
            "request": {
                "auth": {"type": "bearer", "bearer": [{"key": "token", "value": "{{driver_token}}"}]},
                "method": "POST",
                "url": {"raw": "{{base_url}}/api/rides/{{ride_id}}/complete"}
            }
        },
        {
            "name": "Get Ride History",
            "request": {
                "auth": {"type": "bearer", "bearer": [{"key": "token", "value": "{{rider_token}}"}]},
                "method": "GET",
                "url": {"raw": "{{base_url}}/api/rides/history?page=0&size=20"}
            }
        }
    ]
}

# Payment folder
payment_folder = {
    "name": "5. Payment & Wallet",
    "item": [
        {
            "name": "Create Wallet",
            "request": {
                "auth": {"type": "bearer", "bearer": [{"key": "token", "value": "{{rider_token}}"}]},
                "method": "POST",
                "url": {"raw": "{{base_url}}/api/wallets/create?userId={{rider_id}}"}
            }
        },
        {
            "name": "Get Wallet Balance",
            "request": {
                "auth": {"type": "bearer", "bearer": [{"key": "token", "value": "{{rider_token}}"}]},
                "method": "GET",
                "url": {"raw": "{{base_url}}/api/wallets/balance/{{rider_id}}"}
            }
        },
        {
            "name": "Add Money to Wallet",
            "request": {
                "auth": {"type": "bearer", "bearer": [{"key": "token", "value": "{{rider_token}}"}]},
                "method": "POST",
                "header": [{"key": "Content-Type", "value": "application/json"}],
                "body": {
                    "mode": "raw",
                    "raw": json.dumps({
                        "amount": 1000.00,
                        "paymentMethod": "UPI",
                        "transactionId": "TXN" + str(int(1000000000))
                    })
                },
                "url": {"raw": "{{base_url}}/api/wallets/add-money/{{rider_id}}"}
            }
        },
        {
            "name": "Get Transaction History",
            "request": {
                "auth": {"type": "bearer", "bearer": [{"key": "token", "value": "{{rider_token}}"}]},
                "method": "GET",
                "url": {"raw": "{{base_url}}/api/wallets/transactions/{{rider_id}}?page=0&size=20"}
            }
        }
    ]
}

# Notification folder
notification_folder = {
    "name": "6. Notifications",
    "item": [
        {
            "name": "Get User Notifications",
            "request": {
                "auth": {"type": "bearer", "bearer": [{"key": "token", "value": "{{rider_token}}"}]},
                "method": "GET",
                "url": {"raw": "{{base_url}}/api/notifications/user/{{rider_id}}?page=0&size=20"}
            }
        },
        {
            "name": "Get Unread Notifications",
            "request": {
                "auth": {"type": "bearer", "bearer": [{"key": "token", "value": "{{rider_token}}"}]},
                "method": "GET",
                "url": {"raw": "{{base_url}}/api/notifications/user/{{rider_id}}/unread"}
            }
        },
        {
            "name": "Get Unread Count",
            "request": {
                "auth": {"type": "bearer", "bearer": [{"key": "token", "value": "{{rider_token}}"}]},
                "method": "GET",
                "url": {"raw": "{{base_url}}/api/notifications/user/{{rider_id}}/unread-count"}
            }
        }
    ]
}

# Add all folders to collection
collection["item"] = [
    auth_folder,
    user_folder,
    driver_folder,
    ride_folder,
    payment_folder,
    notification_folder
]

# Write to file
with open('docs/postman/VeloCity-Complete-API-Collection.postman_collection.json', 'w') as f:
    json.dump(collection, f, indent=2)

print("✅ Postman collection generated successfully!")
