# VeloCity Frontend Implementation Plan

## 📋 Executive Summary

This document provides a comprehensive plan for building the VeloCity frontend application. The frontend will be a modern, responsive React application that seamlessly integrates with the existing microservices backend architecture.

**Project:** VeloCity Ride-Sharing Platform  
**Frontend Stack:** React 19 + TypeScript + Vite  
**Backend Integration:** 5 Microservices (User, Driver, Ride, Payment, Notification)  
**Target Platforms:** Web (Desktop & Mobile Responsive), PWA-ready  
**Development Timeline:** 8-10 weeks

---

## 🎯 Project Goals

1. **User Experience First**: Intuitive, fast, and delightful user interface
2. **Real-Time Updates**: Live location tracking, ride status updates, notifications
3. **Cost-Effective**: Use free, open-source tools (Leaflet, OpenStreetMap, Firebase FCM)
4. **Type-Safe**: Full TypeScript coverage for reliability
5. **Performance**: Fast load times, optimized bundle size, smooth animations
6. **Accessibility**: WCAG 2.1 AA compliant
7. **Scalable Architecture**: Clean code, reusable components, maintainable structure

---

## 🏗️ Technology Stack

### Core Framework
- **React 19.2.0** - Latest React with concurrent features
- **TypeScript 5.9.3** - Type-safe JavaScript
- **Vite 7.2.4** - Lightning-fast build tool and dev server

### State Management
- **Zustand** - Lightweight, simple state management (preferred over Redux)
- **TanStack Query (React Query) v5** - Server state management, caching, synchronization
- **React Context API** - Auth and theme context

### Routing & Navigation
- **React Router v7** - Client-side routing with data loading

### UI Framework & Styling
- **Tailwind CSS v4** - Utility-first CSS framework
- **shadcn/ui** - High-quality, accessible React components
- **Radix UI** - Unstyled, accessible component primitives
- **Framer Motion** - Production-ready animation library
- **Lucide React** - Beautiful, consistent icon library

### Maps & Location (100% FREE)
- **Leaflet 1.9+** - Open-source map rendering library
- **React Leaflet** - React components for Leaflet
- **OpenStreetMap** - Free map tiles (no API key required)
- **Nominatim** - Free geocoding service (OpenStreetMap)
- **OSRM** - Free routing/directions service
- **Browser Geolocation API** - Native location access

### Real-Time Communication
- **Socket.IO Client** - WebSocket communication with backend
- **SockJS Client** - WebSocket fallback for older browsers

### Forms & Validation
- **React Hook Form** - Performant form management
- **Zod** - TypeScript-first schema validation

### HTTP Client
- **Axios** - Promise-based HTTP client with interceptors

### Push Notifications (FREE)
- **Firebase Cloud Messaging (FCM)** - Free push notifications
- **firebase SDK** - Firebase integration

### Development Tools
- **ESLint** - Code linting
- **Prettier** - Code formatting
- **Husky** - Git hooks for pre-commit checks
- **TypeScript ESLint** - TypeScript-specific linting
- **Vitest** - Fast unit testing framework
- **React Testing Library** - Component testing
- **Playwright** - E2E testing

### Build & Deployment
- **Vite** - Build tool
- **Vercel / Netlify** - Free hosting with CI/CD
- **GitHub Actions** - CI/CD pipeline

---

## 📁 Project Structure

```
frontend/
├── public/
│   ├── favicon.ico
│   ├── manifest.json                 # PWA manifest
│   ├── service-worker.js             # PWA service worker
│   └── assets/
│       ├── icons/                    # App icons
│       ├── images/                   # Static images
│       └── markers/                  # Map marker icons
│           ├── car-icon.png
│           ├── pickup-icon.png
│           └── dropoff-icon.png
│
├── src/
│   ├── api/                          # API client and endpoints
│   │   ├── client.ts                 # Axios instance with interceptors
│   │   ├── auth.api.ts               # Auth endpoints
│   │   ├── user.api.ts               # User endpoints
│   │   ├── driver.api.ts             # Driver endpoints
│   │   ├── ride.api.ts               # Ride endpoints
│   │   ├── payment.api.ts            # Payment endpoints
│   │   └── notification.api.ts       # Notification endpoints
│   │
│   ├── components/                   # Reusable components
│   │   ├── ui/                       # shadcn/ui components
│   │   │   ├── button.tsx
│   │   │   ├── input.tsx
│   │   │   ├── card.tsx
│   │   │   ├── dialog.tsx
│   │   │   ├── dropdown-menu.tsx
│   │   │   ├── toast.tsx
│   │   │   └── ...
│   │   │
│   │   ├── common/                   # Common components
│   │   │   ├── LoadingSpinner.tsx
│   │   │   ├── ErrorBoundary.tsx
│   │   │   ├── ProtectedRoute.tsx
│   │   │   ├── PageHeader.tsx
│   │   │   └── EmptyState.tsx
│   │   │
│   │   ├── layout/                   # Layout components
│   │   │   ├── AppLayout.tsx
│   │   │   ├── Header.tsx
│   │   │   ├── Sidebar.tsx
│   │   │   ├── Footer.tsx
│   │   │   └── MobileNav.tsx
│   │   │
│   │   ├── map/                      # Map components
│   │   │   ├── MapView.tsx           # Main map container
│   │   │   ├── DriverMarker.tsx      # Driver location marker
│   │   │   ├── RoutePolyline.tsx     # Route visualization
│   │   │   ├── LocationSearch.tsx    # Address search
│   │   │   ├── CurrentLocationButton.tsx
│   │   │   └── MapControls.tsx
│   │   │
│   │   ├── ride/                     # Ride-related components
│   │   │   ├── RideRequestForm.tsx   # Request ride form
│   │   │   ├── RideCard.tsx          # Ride history card
│   │   │   ├── RideTracking.tsx      # Active ride tracking
│   │   │   ├── FareEstimate.tsx      # Fare calculation display
│   │   │   ├── DriverInfo.tsx        # Driver details
│   │   │   ├── RideRating.tsx        # Rate driver
│   │   │   └── NearbyDrivers.tsx     # Show nearby drivers
│   │   │
│   │   ├── driver/                   # Driver-specific components
│   │   │   ├── RideRequestCard.tsx   # Incoming ride request
│   │   │   ├── OnlineToggle.tsx      # Online/offline switch
│   │   │   ├── EarningsCard.tsx      # Earnings display
│   │   │   ├── NavigationPanel.tsx   # Navigation to pickup
│   │   │   └── PerformanceStats.tsx  # Driver statistics
│   │   │
│   │   ├── payment/                  # Payment components
│   │   │   ├── WalletCard.tsx        # Wallet balance
│   │   │   ├── AddMoneyForm.tsx      # Add money to wallet
│   │   │   ├── TransactionList.tsx   # Transaction history
│   │   │   └── PaymentMethod.tsx     # Payment method selector
│   │   │
│   │   └── notification/             # Notification components
│   │       ├── NotificationBell.tsx  # Notification icon
│   │       ├── NotificationList.tsx  # Notification dropdown
│   │       └── NotificationItem.tsx  # Single notification
│   │
│   ├── contexts/                     # React Context providers
│   │   ├── AuthContext.tsx           # Authentication context
│   │   ├── ThemeContext.tsx          # Theme (light/dark) context
│   │   └── SocketContext.tsx         # WebSocket connection context
│   │
│   ├── hooks/                        # Custom React hooks
│   │   ├── useAuth.ts                # Authentication hook
│   │   ├── useSocket.ts              # WebSocket hook
│   │   ├── useGeolocation.ts         # Browser geolocation
│   │   ├── useDebounce.ts            # Debounce values
│   │   ├── useLocalStorage.ts        # LocalStorage hook
│   │   ├── useMediaQuery.ts          # Responsive breakpoints
│   │   ├── useRideTracking.ts        # Real-time ride tracking
│   │   └── useNotifications.ts       # Push notifications
│   │
│   ├── pages/                        # Page components
│   │   ├── auth/
│   │   │   ├── LoginPage.tsx
│   │   │   ├── RegisterPage.tsx
│   │   │   ├── ForgotPasswordPage.tsx
│   │   │   └── VerifyEmailPage.tsx
│   │   │
│   │   ├── rider/
│   │   │   ├── HomePage.tsx          # Main rider dashboard
│   │   │   ├── RideHistoryPage.tsx   # Past rides
│   │   │   ├── ProfilePage.tsx       # User profile
│   │   │   ├── WalletPage.tsx        # Wallet management
│   │   │   └── SettingsPage.tsx      # User settings
│   │   │
│   │   ├── driver/
│   │   │   ├── DashboardPage.tsx     # Driver dashboard
│   │   │   ├── EarningsPage.tsx      # Earnings & analytics
│   │   │   ├── RideHistoryPage.tsx   # Driver ride history
│   │   │   ├── ProfilePage.tsx       # Driver profile
│   │   │   └── VehiclePage.tsx       # Vehicle information
│   │   │
│   │   ├── shared/
│   │   │   ├── NotificationsPage.tsx # All notifications
│   │   │   └── HelpPage.tsx          # Help & support
│   │   │
│   │   └── ErrorPage.tsx             # 404 and error pages
│   │
│   ├── routes/                       # Route configuration
│   │   ├── index.tsx                 # Main router setup
│   │   ├── RiderRoutes.tsx           # Rider-specific routes
│   │   ├── DriverRoutes.tsx          # Driver-specific routes
│   │   └── AuthRoutes.tsx            # Auth routes
│   │
│   ├── services/                     # Business logic services
│   │   ├── auth.service.ts           # Authentication logic
│   │   ├── ride.service.ts           # Ride business logic
│   │   ├── location.service.ts       # Geocoding, routing
│   │   ├── payment.service.ts        # Payment logic
│   │   ├── notification.service.ts   # Notification handling
│   │   └── storage.service.ts        # LocalStorage management
│   │
│   ├── store/                        # Zustand stores
│   │   ├── authStore.ts              # Auth state
│   │   ├── rideStore.ts              # Active ride state
│   │   ├── driverStore.ts            # Driver state
│   │   ├── uiStore.ts                # UI state (modals, toasts)
│   │   └── notificationStore.ts      # Notifications state
│   │
│   ├── types/                        # TypeScript type definitions
│   │   ├── auth.types.ts             # Auth types
│   │   ├── user.types.ts             # User types
│   │   ├── driver.types.ts           # Driver types
│   │   ├── ride.types.ts             # Ride types
│   │   ├── payment.types.ts          # Payment types
│   │   ├── notification.types.ts     # Notification types
│   │   ├── location.types.ts         # Location types
│   │   └── api.types.ts              # API response types
│   │
│   ├── utils/                        # Utility functions
│   │   ├── constants.ts              # App constants
│   │   ├── formatters.ts             # Date, currency formatters
│   │   ├── validators.ts             # Validation helpers
│   │   ├── helpers.ts                # General helpers
│   │   └── cn.ts                     # Tailwind class merger
│   │
│   ├── styles/                       # Global styles
│   │   ├── globals.css               # Global CSS + Tailwind
│   │   └── leaflet.css               # Leaflet customizations
│   │
│   ├── config/                       # Configuration files
│   │   ├── env.ts                    # Environment variables
│   │   ├── firebase.ts               # Firebase config
│   │   └── socket.ts                 # Socket.IO config
│   │
│   ├── App.tsx                       # Root component
│   ├── main.tsx                      # Entry point
│   └── vite-env.d.ts                 # Vite type definitions
│
├── tests/                            # Test files
│   ├── unit/                         # Unit tests
│   ├── integration/                  # Integration tests
│   └── e2e/                          # E2E tests
│
├── .env.example                      # Environment variables template
├── .env.local                        # Local environment (gitignored)
├── .eslintrc.cjs                     # ESLint configuration
├── .prettierrc                       # Prettier configuration
├── .gitignore
├── components.json                   # shadcn/ui config
├── index.html                        # HTML entry point
├── package.json
├── tsconfig.json                     # TypeScript config
├── tsconfig.node.json                # TypeScript config for Node
├── tailwind.config.js                # Tailwind configuration
├── vite.config.ts                    # Vite configuration
├── vitest.config.ts                  # Vitest configuration
└── README.md
```

---

## 🔌 Backend Integration

### API Endpoints Mapping

Based on the VeloCity backend architecture, here are the services and their endpoints:

#### 1. User Service (Port 8081)
```typescript
// api/user.api.ts
export const userApi = {
  // Auth endpoints
  register: (data: RegisterRequest) => 
    client.post('/users/auth/register', data),
  
  login: (data: LoginRequest) => 
    client.post('/users/auth/login', data),
  
  refreshToken: (data: RefreshTokenRequest) => 
    client.post('/users/auth/refresh', data),
  
  logout: () => 
    client.post('/users/auth/logout'),
  
  // User endpoints
  getProfile: () => 
    client.get('/users/profile'),
  
  updateProfile: (data: UpdateProfileRequest) => 
    client.put('/users/profile', data),
  
  changePassword: (data: ChangePasswordRequest) => 
    client.put('/users/profile/password', data),
};
```

#### 2. Driver Service (Port 8082)
```typescript
// api/driver.api.ts
export const driverApi = {
  // Driver management
  registerDriver: (data: RegisterDriverRequest) => 
    client.post('/drivers/register', data),
  
  getDriver: (id: number) => 
    client.get(`/drivers/${id}`),
  
  updateAvailability: (data: UpdateAvailabilityRequest) => 
    client.put('/drivers/availability', data),
  
  updateLocation: (data: UpdateLocationRequest) => 
    client.put('/drivers/location', data),
  
  // Location queries
  getNearbyDrivers: (params: NearbyDriverRequest) => 
    client.post('/drivers/nearby', params),
};
```

#### 3. Ride Service (Port 8083)
```typescript
// api/ride.api.ts
export const rideApi = {
  // Fare estimation
  estimateFare: (data: FareEstimateRequest) => 
    client.post('/rides/estimate', data),
  
  // Ride management
  requestRide: (data: RideRequestDto) => 
    client.post('/rides/request', data),
  
  acceptRide: (rideId: number) => 
    client.post(`/rides/${rideId}/accept`),
  
  startRide: (rideId: number) => 
    client.post(`/rides/${rideId}/start`),
  
  completeRide: (rideId: number) => 
    client.post(`/rides/${rideId}/complete`),
  
  cancelRide: (rideId: number, reason: string) => 
    client.post(`/rides/${rideId}/cancel`, { reason }),
  
  // Ride queries
  getRide: (rideId: number) => 
    client.get(`/rides/${rideId}`),
  
  getRideHistory: (params: { page: number; size: number }) => 
    client.get('/rides/history', { params }),
  
  getActiveRide: () => 
    client.get('/rides/active'),
};
```

#### 4. Payment Service (Port 8084)
```typescript
// api/payment.api.ts
export const paymentApi = {
  // Wallet management
  getWallet: (userId: number) => 
    client.get(`/wallets/${userId}`),
  
  addMoney: (data: AddMoneyRequest) => 
    client.post('/wallets/add', data),
  
  deductMoney: (data: DeductMoneyRequest) => 
    client.post('/wallets/deduct', data),
  
  // Transactions
  getTransactions: (userId: number, params: { page: number; size: number }) => 
    client.get(`/wallets/${userId}/transactions`, { params }),
  
  // Refunds
  refund: (data: RefundRequest) => 
    client.post('/wallets/refund', data),
};
```

#### 5. Notification Service (Port 8085)
```typescript
// api/notification.api.ts
export const notificationApi = {
  // Send notifications
  sendNotification: (data: SendNotificationRequest) => 
    client.post('/notifications/send', data),
  
  sendEmail: (data: EmailRequest) => 
    client.post('/notifications/email', data),
  
  // Get notifications
  getNotifications: (userId: number, params: { page: number; size: number }) => 
    client.get(`/notifications/${userId}`, { params }),
  
  markAsRead: (notificationId: number) => 
    client.put(`/notifications/${notificationId}/read`),
};
```

### API Client Configuration

```typescript
// api/client.ts
import axios, { AxiosError, AxiosRequestConfig } from 'axios';
import { authStore } from '@/store/authStore';
import { toast } from '@/components/ui/use-toast';

// Base URLs for each service
const SERVICE_URLS = {
  user: import.meta.env.VITE_USER_SERVICE_URL || 'http://localhost:8081/api/v1',
  driver: import.meta.env.VITE_DRIVER_SERVICE_URL || 'http://localhost:8082/api/v1',
  ride: import.meta.env.VITE_RIDE_SERVICE_URL || 'http://localhost:8083/api/v1',
  payment: import.meta.env.VITE_PAYMENT_SERVICE_URL || 'http://localhost:8084/api/v1',
  notification: import.meta.env.VITE_NOTIFICATION_SERVICE_URL || 'http://localhost:8085/api/v1',
};

// Create axios instance
const client = axios.create({
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor - Add auth token and route to correct service
client.interceptors.request.use(
  (config) => {
    // Add auth token
    const token = authStore.getState().accessToken;
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    
    // Route to correct service based on URL path
    const path = config.url || '';
    if (path.startsWith('/users')) {
      config.baseURL = SERVICE_URLS.user;
    } else if (path.startsWith('/drivers')) {
      config.baseURL = SERVICE_URLS.driver;
    } else if (path.startsWith('/rides')) {
      config.baseURL = SERVICE_URLS.ride;
    } else if (path.startsWith('/wallets') || path.startsWith('/payments')) {
      config.baseURL = SERVICE_URLS.payment;
    } else if (path.startsWith('/notifications')) {
      config.baseURL = SERVICE_URLS.notification;
    }
    
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor - Handle errors and token refresh
client.interceptors.response.use(
  (response) => response,
  async (error: AxiosError) => {
    const originalRequest = error.config as AxiosRequestConfig & { _retry?: boolean };
    
    // Handle 401 - Unauthorized (token expired)
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;
      
      try {
        const refreshToken = authStore.getState().refreshToken;
        if (!refreshToken) {
          throw new Error('No refresh token');
        }
        
        // Refresh token
        const response = await axios.post(
          `${SERVICE_URLS.user}/users/auth/refresh`,
          { refreshToken }
        );
        
        const { accessToken } = response.data;
        authStore.getState().setAccessToken(accessToken);
        
        // Retry original request
        if (originalRequest.headers) {
          originalRequest.headers.Authorization = `Bearer ${accessToken}`;
        }
        return client(originalRequest);
      } catch (refreshError) {
        // Refresh failed - logout user
        authStore.getState().logout();
        window.location.href = '/login';
        return Promise.reject(refreshError);
      }
    }
    
    // Handle other errors
    const message = error.response?.data?.message || 'An error occurred';
    toast({
      title: 'Error',
      description: message,
      variant: 'destructive',
    });
    
    return Promise.reject(error);
  }
);

export default client;
```

---

## 🗺️ Maps Integration (FREE - Leaflet + OpenStreetMap)

### Why Leaflet + OpenStreetMap?

✅ **100% FREE** - No API keys, no usage limits, no costs  
✅ **Open Source** - Community-driven, transparent  
✅ **No Vendor Lock-in** - Switch providers anytime  
✅ **Lightweight** - Smaller bundle size than Google Maps  
✅ **Customizable** - Full control over map appearance  
✅ **Privacy-Friendly** - No tracking, no data collection

### Installation

```bash
npm install leaflet react-leaflet
npm install -D @types/leaflet
```

### Map Component Implementation

```typescript
// components/map/MapView.tsx
import { MapContainer, TileLayer, Marker, Popup, Polyline, useMap } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';
import { useEffect } from 'react';

// Fix for default marker icons
import icon from 'leaflet/dist/images/marker-icon.png';
import iconShadow from 'leaflet/dist/images/marker-shadow.png';

const DefaultIcon = L.icon({
  iconUrl: icon,
  shadowUrl: iconShadow,
  iconSize: [25, 41],
  iconAnchor: [12, 41],
});

L.Marker.prototype.options.icon = DefaultIcon;

// Custom icons
const carIcon = new L.Icon({
  iconUrl: '/assets/markers/car-icon.png',
  iconSize: [40, 40],
  iconAnchor: [20, 40],
});

const pickupIcon = new L.Icon({
  iconUrl: '/assets/markers/pickup-icon.png',
  iconSize: [30, 40],
  iconAnchor: [15, 40],
});

const dropoffIcon = new L.Icon({
  iconUrl: '/assets/markers/dropoff-icon.png',
  iconSize: [30, 40],
  iconAnchor: [15, 40],
});

interface MapViewProps {
  center: { latitude: number; longitude: number };
  zoom?: number;
  drivers?: Array<{
    id: number;
    name: string;
    latitude: number;
    longitude: number;
    rating: number;
  }>;
  pickup?: { latitude: number; longitude: number };
  dropoff?: { latitude: number; longitude: number };
  route?: Array<{ latitude: number; longitude: number }>;
  onMapClick?: (lat: number, lng: number) => void;
}

// Component to update map center
function MapUpdater({ center }: { center: [number, number] }) {
  const map = useMap();
  
  useEffect(() => {
    map.setView(center, map.getZoom());
  }, [center, map]);
  
  return null;
}

export function MapView({
  center,
  zoom = 14,
  drivers = [],
  pickup,
  dropoff,
  route,
  onMapClick,
}: MapViewProps) {
  const mapCenter: [number, number] = [center.latitude, center.longitude];
  
  return (
    <MapContainer
      center={mapCenter}
      zoom={zoom}
      className="w-full h-full"
      zoomControl={true}
      onClick={(e) => {
        if (onMapClick) {
          onMapClick(e.latlng.lat, e.latlng.lng);
        }
      }}
    >
      {/* OpenStreetMap tiles - FREE */}
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      
      <MapUpdater center={mapCenter} />
      
      {/* Current location marker */}
      <Marker position={mapCenter}>
        <Popup>Your Location</Popup>
      </Marker>
      
      {/* Nearby drivers */}
      {drivers.map((driver) => (
        <Marker
          key={driver.id}
          position={[driver.latitude, driver.longitude]}
          icon={carIcon}
        >
          <Popup>
            <div className="text-sm">
              <p className="font-semibold">{driver.name}</p>
              <p>Rating: {driver.rating} ⭐</p>
            </div>
          </Popup>
        </Marker>
      ))}
      
      {/* Pickup marker */}
      {pickup && (
        <Marker
          position={[pickup.latitude, pickup.longitude]}
          icon={pickupIcon}
        >
          <Popup>Pickup Location</Popup>
        </Marker>
      )}
      
      {/* Dropoff marker */}
      {dropoff && (
        <Marker
          position={[dropoff.latitude, dropoff.longitude]}
          icon={dropoffIcon}
        >
          <Popup>Dropoff Location</Popup>
        </Marker>
      )}
      
      {/* Route polyline */}
      {route && route.length > 0 && (
        <Polyline
          positions={route.map((loc) => [loc.latitude, loc.longitude])}
          color="#4F46E5"
          weight={4}
          opacity={0.7}
        />
      )}
    </MapContainer>
  );
}
```

### Location Services (Geocoding & Routing)

```typescript
// services/location.service.ts

interface GeocodingResult {
  latitude: number;
  longitude: number;
  displayName: string;
}

interface RouteResult {
  distance: number; // meters
  duration: number; // seconds
  coordinates: Array<{ latitude: number; longitude: number }>;
}

export class LocationService {
  private static readonly NOMINATIM_URL = 'https://nominatim.openstreetmap.org';
  private static readonly OSRM_URL = 'https://router.project-osrm.org';
  
  /**
   * Convert address to coordinates (Geocoding)
   * FREE - Nominatim (OpenStreetMap)
   */
  static async geocodeAddress(address: string): Promise<GeocodingResult | null> {
    try {
      const response = await fetch(
        `${this.NOMINATIM_URL}/search?` +
        `q=${encodeURIComponent(address)}` +
        `&format=json&limit=1`,
        {
          headers: {
            'User-Agent': 'VeloCity/1.0',
          },
        }
      );
      
      const data = await response.json();
      
      if (data && data.length > 0) {
        return {
          latitude: parseFloat(data[0].lat),
          longitude: parseFloat(data[0].lon),
          displayName: data[0].display_name,
        };
      }
      
      return null;
    } catch (error) {
      console.error('Geocoding error:', error);
      return null;
    }
  }
  
  /**
   * Convert coordinates to address (Reverse Geocoding)
   * FREE - Nominatim (OpenStreetMap)
   */
  static async reverseGeocode(lat: number, lon: number): Promise<string | null> {
    try {
      const response = await fetch(
        `${this.NOMINATIM_URL}/reverse?` +
        `lat=${lat}&lon=${lon}&format=json`,
        {
          headers: {
            'User-Agent': 'VeloCity/1.0',
          },
        }
      );
      
      const data = await response.json();
      return data.display_name || null;
    } catch (error) {
      console.error('Reverse geocoding error:', error);
      return null;
    }
  }
  
  /**
   * Get route between two points
   * FREE - OSRM (Open Source Routing Machine)
   */
  static async getRoute(
    start: { latitude: number; longitude: number },
    end: { latitude: number; longitude: number }
  ): Promise<RouteResult | null> {
    try {
      const response = await fetch(
        `${this.OSRM_URL}/route/v1/driving/` +
        `${start.longitude},${start.latitude};` +
        `${end.longitude},${end.latitude}` +
        `?overview=full&geometries=geojson`
      );
      
      const data = await response.json();
