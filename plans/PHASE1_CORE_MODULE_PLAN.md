# Phase 1A: Core Module Implementation Plan

## 🎯 Objective
Implement the **velocity-core** module with all shared components, utilities, DTOs, exceptions, and enums that will be used across all microservices.

## 📋 Implementation Checklist

### **Step 1: Enhanced Constants & Enums**
*Location: `backend/velocity-core/src/main/java/com/velocity/core/`*

#### 1.1 Error Codes
- [ ] `constants/ErrorCodes.java` - Centralized error code enums
  - Validation errors (1000-1999)
  - Authentication errors (2000-2999)
  - Business logic errors (3000-3999)
  - System errors (4000-4999)

#### 1.2 Rich Enums (following rules.md - enums with behavior)
- [ ] `enums/UserRole.java`
  - Values: RIDER, DRIVER, ADMIN
  - Methods: `hasPermission(String permission)`

- [ ] `enums/RideStatus.java`
  - Values: REQUESTED, ACCEPTED, ARRIVED, IN_PROGRESS, COMPLETED, CANCELLED
  - Methods: `canTransitionTo(RideStatus newStatus)`, `isTerminal()`

- [ ] `enums/VehicleType.java` ⭐ **Rich Enum Example**
  - Values: BIKE, AUTO, MINI, SEDAN, SUV
  - Fields: `baseFare`, `perKmRate`, `perMinuteRate`, `capacity`
  - Methods: `calculateFare(distance, duration)`, `getDisplayName()`

- [ ] `enums/TransactionType.java`
  - Values: CREDIT, DEBIT, REFUND
  - Methods: `isCredit()`, `getMultiplier()` (1 for credit, -1 for debit)

- [ ] `enums/NotificationType.java`
  - Values: EMAIL, SMS, PUSH, IN_APP
  - Methods: `requiresExternalService()`

#### 1.3 Enhanced AppConstants
- [ ] Update `constants/AppConstants.java`
  - Add ride-related constants
  - Add payment constants
  - Add validation patterns (email, phone regex)
  - Add distance/pricing constants

---

### **Step 2: Exception Hierarchy**
*Location: `backend/velocity-core/src/main/java/com/velocity/core/exception/`*

#### 2.1 Custom Exceptions
- [ ] `ValidationException.java` - For validation failures
  - Constructor with message
  - Constructor with field and error details

- [ ] `UnauthorizedException.java` - For auth failures
  - Constructor with message
  - Constructor with reason enum

- [ ] `BusinessException.java` - For business logic violations
  - Constructor with message and error code
  - Constructor with message, error code, and cause

- [ ] `InsufficientBalanceException.java` - For payment failures
  - Extends BusinessException
  - Includes required amount and available balance

- [ ] `RideNotFoundException.java` - For ride not found
  - Extends ResourceNotFoundException

- [ ] `DriverNotAvailableException.java` - For driver matching
  - Includes location and radius searched

#### 2.2 Global Exception Handler
- [ ] `GlobalExceptionHandler.java`
  - `@RestControllerAdvice` annotation
  - Handle all custom exceptions
  - Handle validation exceptions (`MethodArgumentNotValidException`)
  - Handle generic exceptions
  - Return standardized `ErrorResponse`
  - Log full stack traces (following rules.md)

---

### **Step 3: Response DTOs**
*Location: `backend/velocity-core/src/main/java/com/velocity/core/dto/`*

#### 3.1 API Response Wrappers
- [ ] `ApiResponse.java` - Generic wrapper for all API responses
  ```java
  @Data
  @Accessors(chain = true)
  public class ApiResponse<T> {
      private boolean success;
      private String message;
      private T data;
      private LocalDateTime timestamp;
  }
  ```

- [ ] `ErrorResponse.java` - Standardized error response
  ```java
  @Data
  @Accessors(chain = true)
  public class ErrorResponse {
      private String errorCode;
      private String message;
      private String path;
      private LocalDateTime timestamp;
      private Map<String, String> fieldErrors;
  }
  ```

- [ ] `PageResponse.java` - Paginated response wrapper
  ```java
  @Data
  @Accessors(chain = true)
  public class PageResponse<T> {
      private List<T> content;
      private int pageNumber;
      private int pageSize;
      private long totalElements;
      private int totalPages;
      private boolean last;
  }
  ```

- [ ] `ValidationErrorResponse.java` - For validation errors
  - Extends ErrorResponse
  - Includes field-level errors

---

### **Step 4: Utility Classes**
*Location: `backend/velocity-core/src/main/java/com/velocity/core/util/`*

#### 4.1 Date/Time Utilities
- [ ] `DateTimeUtil.java`
  - `private` no-args constructor (following rules.md)
  - `formatDateTime(LocalDateTime)` - Format to ISO 8601
  - `parseDateTime(String)` - Parse from string
  - `getCurrentTimestamp()` - Get current UTC timestamp
  - `getDurationInMinutes(LocalDateTime start, LocalDateTime end)`
  - `isWithinTimeRange(LocalDateTime time, int minutes)`

#### 4.2 Distance Calculator
- [ ] `DistanceCalculator.java`
  - `private` no-args constructor
  - `calculateDistance(lat1, lon1, lat2, lon2)` - Haversine formula
  - Returns distance in kilometers
  - Validate coordinate ranges
  ```java
  /**
   * Calculate distance between two coordinates using Haversine formula
   * @return distance in kilometers
   */
  public static double calculateDistance(
      double lat1, double lon1, 
      double lat2, double lon2
  ) {
      // Haversine formula implementation
  }
  ```

#### 4.3 Price Calculator
- [ ] `PriceCalculator.java`
  - `private` no-args constructor
  - `calculateFare(VehicleType, distance, duration)` - Calculate total fare
  - `applyDiscount(BigDecimal fare, BigDecimal discountPercent)`
  - `calculateDriverEarnings(BigDecimal fare, BigDecimal commissionPercent)`
  - Use `BigDecimal` for all monetary calculations
  ```java
  public static BigDecimal calculateFare(
      VehicleType vehicleType,
      double distanceKm,
      int durationMinutes
  ) {
      BigDecimal baseFare = vehicleType.getBaseFare();
      BigDecimal distanceFare = BigDecimal.valueOf(distanceKm)
          .multiply(vehicleType.getPerKmRate());
      BigDecimal timeFare = BigDecimal.valueOf(durationMinutes)
          .multiply(vehicleType.getPerMinuteRate());
      
      return baseFare.add(distanceFare).add(timeFare)
          .setScale(2, RoundingMode.HALF_UP);
  }
  ```

#### 4.4 Validation Utilities
- [ ] `ValidationUtil.java`
  - `private` no-args constructor
  - `isValidEmail(String email)` - Email validation
  - `isValidPhone(String phone)` - Phone validation (Indian format)
  - `isValidCoordinate(double latitude, double longitude)`
  - `sanitizeInput(String input)` - Remove special characters

---

### **Step 5: Common DTOs**
*Location: `backend/velocity-core/src/main/java/com/velocity/core/dto/`*

#### 5.1 Location DTOs
- [ ] `LocationDto.java`
  ```java
  @Data
  @Accessors(chain = true)
  public class LocationDto {
      @NotNull
      private Double latitude;
      
      @NotNull
      private Double longitude;
      
      private String address;
  }
  ```

- [ ] `CoordinatesDto.java` - Simple lat/lon pair
  ```java
  @Data
  @Accessors(chain = true)
  public class CoordinatesDto {
      private Double latitude;
      private Double longitude;
  }
  ```

---

## 🎨 Design Principles (from rules.md)

### Lombok Strategy
- **Mutable DTOs**: Use `@Data` + `@Accessors(chain = true)`
- **Immutable DTOs**: Use `@Builder` with `final` fields
- **No manual constructors** unless explicitly needed

### Code Style
- ✅ Use Java 21 features
- ✅ Stream API for collections
- ✅ Private constructors for utility classes
- ✅ Rich enums with behavior
- ✅ Concise, atomic methods
- ✅ Self-explanatory naming

### Exception Handling
- ✅ Never throw raw `RuntimeException`
- ✅ Use specific custom exceptions
- ✅ Log full stack traces
- ✅ Clean exception handling (avoid nested try-catch)

### Validation
- ✅ Use Jakarta Validation annotations (`@NotNull`, `@NotBlank`, etc.)
- ✅ Validate at the edge (controller level)
- ✅ Fail fast before reaching business logic

---

## 📦 File Structure After Implementation

```
backend/velocity-core/src/main/java/com/velocity/core/
├── constants/
│   ├── AppConstants.java (enhanced)
│   └── ErrorCodes.java (new)
├── enums/
│   ├── UserRole.java
│   ├── RideStatus.java
│   ├── VehicleType.java (rich enum)
│   ├── TransactionType.java
│   └── NotificationType.java
├── dto/
│   ├── ApiResponse.java
│   ├── ErrorResponse.java
│   ├── PageResponse.java
│   ├── ValidationErrorResponse.java
│   ├── LocationDto.java
│   └── CoordinatesDto.java
├── exception/
│   ├── ResourceNotFoundException.java (existing)
│   ├── ValidationException.java
│   ├── UnauthorizedException.java
│   ├── BusinessException.java
│   ├── InsufficientBalanceException.java
│   ├── RideNotFoundException.java
│   ├── DriverNotAvailableException.java
│   └── GlobalExceptionHandler.java
└── util/
    ├── DateTimeUtil.java
    ├── DistanceCalculator.java
    ├── PriceCalculator.java
    └── ValidationUtil.java
```

---

## ✅ Acceptance Criteria

### Functionality
- [ ] All utility methods work correctly with unit tests
- [ ] Distance calculator returns accurate results (Haversine formula)
- [ ] Price calculator handles all vehicle types correctly
- [ ] Exception handler returns standardized error responses
- [ ] Enums have proper behavior methods

### Code Quality (rules.md compliance)
- [ ] All utility classes have private constructors
- [ ] Rich enums with behavior (not just names)
- [ ] Lombok used correctly (`@Data` for mutable, `@Builder` for immutable)
- [ ] No raw `RuntimeException` thrown
- [ ] Stream API used for collections
- [ ] Methods are concise and atomic

### Testing
- [ ] Unit tests for all utility methods
- [ ] Test coverage > 80%
- [ ] Edge cases covered (null values, invalid inputs)
- [ ] Exception scenarios tested

### Documentation
- [ ] Javadoc for complex methods (Haversine formula, fare calculation)
- [ ] Code is self-documenting with clear naming
- [ ] "Note to Dev" comments for architectural choices

---

## 🚀 Next Steps After Core Module

Once the core module is complete, we'll proceed with:
1. **Phase 1B**: Docker Compose infrastructure setup
2. **Phase 1C**: Service configuration templates
3. **Phase 1D**: Service POM files and main application classes

---

## 📊 Estimated Complexity

| Component | Files | Complexity | Priority |
|-----------|-------|------------|----------|
| Constants & Enums | 6 files | Low | High |
| Exceptions | 8 files | Medium | High |
| Response DTOs | 6 files | Low | High |
| Utilities | 4 files | Medium | High |
| **Total** | **24 files** | **Medium** | **High** |

---

## 🔍 Key Implementation Notes

### VehicleType Enum Example (Rich Enum)
```java
@Getter
@AllArgsConstructor
public enum VehicleType {
    BIKE("Bike", new BigDecimal("10.00"), new BigDecimal("8.00"), new BigDecimal("1.00"), 1),
    AUTO("Auto", new BigDecimal("20.00"), new BigDecimal("12.00"), new BigDecimal("1.50"), 3),
    MINI("Mini", new BigDecimal("30.00"), new BigDecimal("15.00"), new BigDecimal("2.00"), 4),
    SEDAN("Sedan", new BigDecimal("40.00"), new BigDecimal("18.00"), new BigDecimal("2.50"), 4),
    SUV("SUV", new BigDecimal("50.00"), new BigDecimal("22.00"), new BigDecimal("3.00"), 6);
    
    private final String displayName;
    private final BigDecimal baseFare;
    private final BigDecimal perKmRate;
    private final BigDecimal perMinuteRate;
    private final int capacity;
    
    public BigDecimal calculateFare(double distanceKm, int durationMinutes) {
        return baseFare
            .add(BigDecimal.valueOf(distanceKm).multiply(perKmRate))
            .add(BigDecimal.valueOf(durationMinutes).multiply(perMinuteRate))
            .setScale(2, RoundingMode.HALF_UP);
    }
}
```

### Haversine Formula Implementation
```java
public static double calculateDistance(double lat1, double lon1, double lat2, double lon2) {
    final int EARTH_RADIUS_KM = 6371;
    
    double dLat = Math.toRadians(lat2 - lat1);
    double dLon = Math.toRadians(lon2 - lon1);
    
    double a = Math.sin(dLat / 2) * Math.sin(dLat / 2)
        + Math.cos(Math.toRadians(lat1)) * Math.cos(Math.toRadians(lat2))
        * Math.sin(dLon / 2) * Math.sin(dLon / 2);
    
    double c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
    
    return EARTH_RADIUS_KM * c;
}
```

---

**Ready to implement? Let's build a solid foundation! 🚀**
