# ADR-001: VeloCity Frontend Implementation

**Status:** Proposed
**Date:** 2026-02-23
**Decision Makers:** Development Team
**Technical Story:** Implement a fully functional React frontend for the VeloCity ride-hailing application

---

## Executive Summary

This Architecture Decision Record (ADR) documents the technical decisions for implementing a production-ready frontend that integrates with all VeloCity backend microservices. The frontend will provide a complete ride-hailing experience for both riders and drivers.

---

## Table of Contents

1. [Context and Problem Statement](#context-and-problem-statement)
2. [Decision Drivers](#decision-drivers)
3. [Technology Stack Decision](#technology-stack-decision)
4. [Architecture Overview](#architecture-overview)
5. [Backend API Catalog](#backend-api-catalog)
6. [Feature Implementation Plan](#feature-implementation-plan)
7. [Component Architecture](#component-architecture)
8. [State Management Strategy](#state-management-strategy)
9. [API Integration Layer](#api-integration-layer)
10. [TypeScript Type Definitions](#typescript-type-definitions)
11. [Page Structure & Routing](#page-structure--routing)
12. [Implementation Phases](#implementation-phases)
13. [Consequences](#consequences)

---

## Context and Problem Statement

VeloCity has a fully functional backend consisting of 5 microservices:
- **User Service** (8081): Authentication, registration, profile management
- **Driver Service** (8082): Driver registration, availability, location tracking
- **Ride Service** (8083): Ride booking, status management, fare estimation
- **Payment Service** (8084): Wallet management, transactions
- **Notification Service** (8085): Push/email notifications

**Current Frontend State:** Fresh Vite + React 19 + TypeScript setup with no implemented features.

**Challenge:** Build a complete, production-ready frontend that:
1. Integrates with all 35+ backend API endpoints
2. Supports two distinct user roles (Rider and Driver)
3. Provides real-time location tracking and ride status updates
4. Delivers a seamless, mobile-responsive user experience

---

## Decision Drivers

1. **Developer Productivity**: Modern tooling with excellent TypeScript support
2. **Performance**: Fast initial load, smooth interactions, efficient re-renders
3. **Scalability**: Architecture that supports future features without major refactors
4. **Cost Efficiency**: Prefer free/open-source solutions (maps, icons, etc.)
5. **User Experience**: Native app-like feel with real-time updates
6. **Maintainability**: Clear separation of concerns, testable components

---

## Technology Stack Decision

### Core Framework
| Technology | Version | Rationale |
|------------|---------|-----------|
| React | 19.x | Latest concurrent features, automatic batching |
| TypeScript | 5.9.x | Type safety, better IDE support |
| Vite | 7.x | Fast HMR, optimized builds |

### State Management
| Technology | Purpose |
|------------|---------|
| TanStack Query (React Query) | Server state (API data caching, sync) |
| Zustand | Client state (UI state, user preferences) |
| React Context | Auth state, theme, WebSocket connection |

### UI & Styling
| Technology | Rationale |
|------------|-----------|
| Tailwind CSS 4 | Utility-first, rapid development |
| Headless UI | Accessible, unstyled components |
| Framer Motion | Smooth animations |
| Lucide React | Modern, consistent icons |

### Maps & Location (FREE)
| Technology | Rationale |
|------------|-----------|
| Leaflet + React Leaflet | Open-source, no API costs |
| OpenStreetMap | Free map tiles |
| Nominatim | Free geocoding |
| OSRM | Free routing/directions |

### Forms & Validation
| Technology | Rationale |
|------------|-----------|
| React Hook Form | Minimal re-renders, great DX |
| Zod | Schema validation, TypeScript inference |

### HTTP & Real-time
| Technology | Rationale |
|------------|-----------|
| Axios | Request/response interceptors |
| Socket.IO Client | Real-time ride updates |

---

## Architecture Overview

```
src/
├── api/                    # API client layer
│   ├── client.ts           # Axios instance with interceptors
│   ├── auth.api.ts         # Authentication endpoints
│   ├── user.api.ts         # User management endpoints
│   ├── driver.api.ts       # Driver endpoints
│   ├── ride.api.ts         # Ride endpoints
│   ├── wallet.api.ts       # Payment/wallet endpoints
│   └── notification.api.ts # Notification endpoints
│
├── components/
│   ├── common/             # Shared UI components
│   │   ├── Button.tsx
│   │   ├── Input.tsx
│   │   ├── Modal.tsx
│   │   ├── Card.tsx
│   │   ├── Spinner.tsx
│   │   ├── Toast.tsx
│   │   └── Avatar.tsx
│   ├── layout/             # Layout components
│   │   ├── Header.tsx
│   │   ├── Sidebar.tsx
│   │   ├── BottomNav.tsx
│   │   └── PageContainer.tsx
│   ├── map/                # Map-related components
│   │   ├── MapView.tsx
│   │   ├── LocationSearch.tsx
│   │   ├── DriverMarker.tsx
│   │   ├── RoutePolyline.tsx
│   │   └── CurrentLocationMarker.tsx
│   ├── ride/               # Ride-specific components
│   │   ├── RideCard.tsx
│   │   ├── RideRequestPanel.tsx
│   │   ├── RideTracker.tsx
│   │   ├── FareEstimate.tsx
│   │   ├── VehicleSelector.tsx
│   │   └── DriverInfo.tsx
│   ├── driver/             # Driver-specific components
│   │   ├── OnlineToggle.tsx
│   │   ├── RideRequestCard.tsx
│   │   ├── EarningsCard.tsx
│   │   └── NavigationPanel.tsx
│   └── wallet/             # Payment components
│       ├── WalletCard.tsx
│       ├── AddMoney.tsx
│       └── TransactionList.tsx
│
├── contexts/               # React Context providers
│   ├── AuthContext.tsx
│   ├── SocketContext.tsx
│   └── ThemeContext.tsx
│
├── hooks/                  # Custom React hooks
│   ├── useAuth.ts
│   ├── useGeolocation.ts
│   ├── useSocket.ts
│   ├── useDebounce.ts
│   └── queries/            # TanStack Query hooks
│       ├── useUser.ts
│       ├── useRides.ts
│       ├── useDriver.ts
│       ├── useWallet.ts
│       └── useNotifications.ts
│
├── pages/
│   ├── auth/
│   │   ├── Login.tsx
│   │   ├── Register.tsx
│   │   └── ForgotPassword.tsx
│   ├── rider/
│   │   ├── Home.tsx           # Map + ride booking
│   │   ├── RideTracking.tsx   # Active ride view
│   │   ├── RideHistory.tsx
│   │   ├── Profile.tsx
│   │   └── Wallet.tsx
│   ├── driver/
│   │   ├── Dashboard.tsx      # Map + ride requests
│   │   ├── ActiveRide.tsx
│   │   ├── Earnings.tsx
│   │   ├── RideHistory.tsx
│   │   └── Profile.tsx
│   └── common/
│       ├── Notifications.tsx
│       ├── Settings.tsx
│       └── NotFound.tsx
│
├── routes/
│   ├── AppRoutes.tsx
│   ├── PrivateRoute.tsx
│   ├── RiderRoutes.tsx
│   └── DriverRoutes.tsx
│
├── store/                  # Zustand stores
│   ├── authStore.ts
│   ├── rideStore.ts
│   ├── locationStore.ts
│   └── uiStore.ts
│
├── types/                  # TypeScript definitions
│   ├── api.types.ts        # API response types
│   ├── auth.types.ts
│   ├── user.types.ts
│   ├── driver.types.ts
│   ├── ride.types.ts
│   ├── wallet.types.ts
│   └── notification.types.ts
│
├── utils/
│   ├── constants.ts
│   ├── formatters.ts
│   ├── validators.ts
│   └── helpers.ts
│
├── services/
│   ├── location.service.ts  # Geocoding, reverse geocoding
│   └── routing.service.ts   # Route calculation
│
└── styles/
    └── index.css           # Tailwind + custom styles
```

---

## Backend API Catalog

### 1. Authentication Service (User Service - Port 8081)

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/auth/register` | Register new user | No |
| POST | `/api/auth/login` | User login | No |
| POST | `/api/auth/refresh-token` | Refresh access token | No |
| POST | `/api/auth/logout` | Logout user | Yes |
| GET | `/api/auth/status` | Check auth status | Yes |

### 2. User Management (User Service - Port 8081)

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| GET | `/api/users/profile` | Get current user profile | Yes |
| GET | `/api/users/{userId}` | Get user by ID | Yes |
| PUT | `/api/users/profile` | Update profile | Yes |
| PUT | `/api/users/change-password` | Change password | Yes |
| DELETE | `/api/users/profile` | Deactivate account | Yes |
| POST | `/api/users/verify/{userId}` | Verify user (admin) | Yes |

### 3. Driver Service (Port 8082)

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/drivers/register` | Register as driver | Yes |
| GET | `/api/drivers/{driverId}` | Get driver profile | Yes |
| GET | `/api/drivers/user/{userId}` | Get driver by user ID | Yes |
| PUT | `/api/drivers/{driverId}/availability` | Toggle online/offline | Yes |
| POST | `/api/drivers/{driverId}/location` | Update location | Yes |
| POST | `/api/drivers/nearby` | Find nearby drivers | Yes |

### 4. Ride Service (Port 8083)

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/rides/request` | Request new ride | Yes |
| GET | `/api/rides/estimate` | Get fare estimate | Yes |
| GET | `/api/rides/{id}` | Get ride by ID | Yes |
| GET | `/api/rides/history` | Get ride history | Yes |
| GET | `/api/rides/active` | Get active ride | Yes |
| POST | `/api/rides/{id}/cancel` | Cancel ride | Yes |
| POST | `/api/rides/{id}/accept` | Accept ride (driver) | Yes |
| POST | `/api/rides/{id}/driver-arrived` | Mark arrival | Yes |
| POST | `/api/rides/{id}/start` | Start ride | Yes |
| POST | `/api/rides/{id}/complete` | Complete ride | Yes |
| GET | `/api/rides/{id}/status` | Get ride status | Yes |

### 5. Payment Service (Port 8084)

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/wallets/create` | Create wallet | Yes |
| GET | `/api/wallets/user/{userId}` | Get wallet | Yes |
| GET | `/api/wallets/balance/{userId}` | Get balance | Yes |
| POST | `/api/wallets/add-money/{userId}` | Add money | Yes |
| POST | `/api/wallets/deduct` | Deduct money (internal) | Yes |
| POST | `/api/wallets/refund` | Refund money | Yes |
| GET | `/api/wallets/transactions/{userId}` | Transaction history | Yes |
| GET | `/api/wallets/transactions/detail/{id}` | Transaction detail | Yes |

### 6. Notification Service (Port 8085)

| Method | Endpoint | Description | Auth Required |
|--------|----------|-------------|---------------|
| POST | `/api/notifications/send` | Send notification | Yes |
| GET | `/api/notifications/user/{userId}` | Get notifications | Yes |
| GET | `/api/notifications/user/{userId}/unread` | Get unread | Yes |
| GET | `/api/notifications/user/{userId}/unread-count` | Unread count | Yes |
| PUT | `/api/notifications/{id}/read` | Mark as read | Yes |
| PUT | `/api/notifications/user/{userId}/read-all` | Mark all read | Yes |
| DELETE | `/api/notifications/{id}` | Delete notification | Yes |
| GET | `/api/notifications/{id}` | Get notification | Yes |

---

## Feature Implementation Plan

### Rider Features

#### 1. Authentication Module
- [x] Login page with email/phone + password
- [x] Registration page (name, email, phone, password)
- [x] Forgot password flow
- [x] JWT token management (access + refresh)
- [x] Auto-logout on token expiry
- [x] Persistent login state

#### 2. Home / Ride Booking
- [ ] Interactive map showing current location
- [ ] Location search with autocomplete (pickup & dropoff)
- [ ] Display nearby available drivers on map
- [ ] Vehicle type selection (STANDARD, PREMIUM, XL)
- [ ] Fare estimation before booking
- [ ] Ride request submission
- [ ] Loading state while searching for driver

#### 3. Ride Tracking
- [ ] Real-time driver location on map
- [ ] Ride status updates (ACCEPTED → ARRIVED → IN_PROGRESS → COMPLETED)
- [ ] Driver info card (name, photo, vehicle, rating)
- [ ] ETA display
- [ ] Route visualization on map
- [ ] Cancel ride option
- [ ] Contact driver button

#### 4. Ride History
- [ ] Paginated list of past rides
- [ ] Ride details view
- [ ] Rating/review past rides
- [ ] Fare breakdown

#### 5. Profile Management
- [ ] View/edit personal info
- [ ] Change password
- [ ] Profile picture upload
- [ ] Account deactivation

#### 6. Wallet
- [ ] Current balance display
- [ ] Add money form
- [ ] Transaction history
- [ ] Transaction details

#### 7. Notifications
- [ ] Notification bell with unread count
- [ ] Notification list
- [ ] Mark as read
- [ ] Real-time push notifications

### Driver Features

#### 1. Driver Registration
- [ ] Register as driver form
- [ ] Vehicle details input
- [ ] License verification
- [ ] Pending approval state

#### 2. Driver Dashboard
- [ ] Online/offline toggle
- [ ] Current location tracking
- [ ] Incoming ride requests
- [ ] Accept/decline rides
- [ ] Daily earnings summary

#### 3. Active Ride Management
- [ ] Navigation to pickup location
- [ ] Mark arrival at pickup
- [ ] Start ride
- [ ] Navigation to dropoff
- [ ] Complete ride
- [ ] Ride summary

#### 4. Earnings
- [ ] Daily/weekly/monthly earnings
- [ ] Ride-wise breakdown
- [ ] Charts and analytics

#### 5. Ride History
- [ ] Completed rides list
- [ ] Ride details
- [ ] Rider ratings

---

## Component Architecture

### Common Components

```typescript
// Button.tsx
interface ButtonProps {
  variant: 'primary' | 'secondary' | 'outline' | 'ghost' | 'danger';
  size: 'sm' | 'md' | 'lg';
  isLoading?: boolean;
  disabled?: boolean;
  fullWidth?: boolean;
  children: React.ReactNode;
  onClick?: () => void;
}

// Input.tsx
interface InputProps {
  type: 'text' | 'email' | 'password' | 'tel' | 'number';
  label?: string;
  error?: string;
  leftIcon?: React.ReactNode;
  rightIcon?: React.ReactNode;
}

// Modal.tsx
interface ModalProps {
  isOpen: boolean;
  onClose: () => void;
  title?: string;
  size: 'sm' | 'md' | 'lg' | 'xl';
  children: React.ReactNode;
}
```

### Map Components

```typescript
// MapView.tsx
interface MapViewProps {
  center: { lat: number; lng: number };
  zoom?: number;
  markers?: Marker[];
  route?: Coordinates[];
  onMapClick?: (location: Coordinates) => void;
  showCurrentLocation?: boolean;
}

// LocationSearch.tsx
interface LocationSearchProps {
  placeholder: string;
  value?: string;
  onLocationSelect: (location: GeocodedLocation) => void;
  onClear?: () => void;
}
```

### Ride Components

```typescript
// RideRequestPanel.tsx
interface RideRequestPanelProps {
  pickup: Location | null;
  dropoff: Location | null;
  onPickupChange: (location: Location) => void;
  onDropoffChange: (location: Location) => void;
  onRequestRide: (vehicleType: VehicleType) => void;
  isLoading: boolean;
}

// RideTracker.tsx
interface RideTrackerProps {
  ride: RideResponse;
  driverLocation: Coordinates | null;
  onCancel?: () => void;
  onContactDriver?: () => void;
}
```

---

## State Management Strategy

### 1. Server State (TanStack Query)

```typescript
// hooks/queries/useRides.ts
export function useActiveRide() {
  return useQuery({
    queryKey: ['ride', 'active'],
    queryFn: () => rideApi.getActiveRide(),
    refetchInterval: 5000, // Poll every 5 seconds
  });
}

export function useRideHistory(page: number) {
  return useQuery({
    queryKey: ['rides', 'history', page],
    queryFn: () => rideApi.getRideHistory(page),
    staleTime: 5 * 60 * 1000,
  });
}

export function useRequestRide() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (request: RideRequest) => rideApi.requestRide(request),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['ride', 'active'] });
    },
  });
}
```

### 2. Client State (Zustand)

```typescript
// store/locationStore.ts
interface LocationState {
  currentLocation: Coordinates | null;
  pickup: Location | null;
  dropoff: Location | null;
  setCurrentLocation: (coords: Coordinates) => void;
  setPickup: (location: Location | null) => void;
  setDropoff: (location: Location | null) => void;
  clearLocations: () => void;
}

export const useLocationStore = create<LocationState>((set) => ({
  currentLocation: null,
  pickup: null,
  dropoff: null,
  setCurrentLocation: (coords) => set({ currentLocation: coords }),
  setPickup: (location) => set({ pickup: location }),
  setDropoff: (location) => set({ dropoff: location }),
  clearLocations: () => set({ pickup: null, dropoff: null }),
}));
```

### 3. Auth State (Context + Zustand)

```typescript
// store/authStore.ts
interface AuthState {
  user: User | null;
  accessToken: string | null;
  refreshToken: string | null;
  isAuthenticated: boolean;
  setAuth: (data: LoginResponse) => void;
  clearAuth: () => void;
  updateUser: (user: User) => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      accessToken: null,
      refreshToken: null,
      isAuthenticated: false,
      setAuth: (data) => set({
        user: data.user,
        accessToken: data.accessToken,
        refreshToken: data.refreshToken,
        isAuthenticated: true,
      }),
      clearAuth: () => set({
        user: null,
        accessToken: null,
        refreshToken: null,
        isAuthenticated: false,
      }),
      updateUser: (user) => set({ user }),
    }),
    { name: 'velocity-auth' }
  )
);
```

---

## API Integration Layer

### Axios Client Configuration

```typescript
// api/client.ts
import axios from 'axios';
import { useAuthStore } from '../store/authStore';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:5000';

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor - Add auth token
apiClient.interceptors.request.use(
  (config) => {
    const { accessToken } = useAuthStore.getState();
    if (accessToken) {
      config.headers.Authorization = `Bearer ${accessToken}`;
    }
    // Add user ID header for ride service
    const { user } = useAuthStore.getState();
    if (user) {
      config.headers['X-User-Id'] = user.id.toString();
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// Response interceptor - Handle token refresh
apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        const { refreshToken } = useAuthStore.getState();
        const response = await axios.post(`${API_BASE_URL}/api/auth/refresh-token`, {
          refreshToken,
        });

        const { accessToken: newToken } = response.data.data;
        useAuthStore.getState().setAuth({
          ...useAuthStore.getState(),
          accessToken: newToken,
        });

        originalRequest.headers.Authorization = `Bearer ${newToken}`;
        return apiClient(originalRequest);
      } catch (refreshError) {
        useAuthStore.getState().clearAuth();
        window.location.href = '/login';
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);
```

### API Service Modules

```typescript
// api/auth.api.ts
export const authApi = {
  register: (data: RegisterRequest) =>
    apiClient.post<ApiResponse<UserDto>>('/api/auth/register', data),

  login: (data: LoginRequest) =>
    apiClient.post<ApiResponse<LoginResponse>>('/api/auth/login', data),

  refreshToken: (refreshToken: string) =>
    apiClient.post<ApiResponse<LoginResponse>>('/api/auth/refresh-token', { refreshToken }),

  logout: () =>
    apiClient.post<ApiResponse<void>>('/api/auth/logout'),

  checkStatus: () =>
    apiClient.get<ApiResponse<boolean>>('/api/auth/status'),
};

// api/ride.api.ts
export const rideApi = {
  requestRide: (data: RideRequestDto) =>
    apiClient.post<ApiResponse<RideResponseDto>>('/api/rides/request', data),

  estimateFare: (params: FareEstimateParams) =>
    apiClient.get<ApiResponse<FareEstimateDto>>('/api/rides/estimate', { params }),

  getActiveRide: () =>
    apiClient.get<ApiResponse<RideResponseDto>>('/api/rides/active'),

  getRideHistory: (page = 0, size = 20) =>
    apiClient.get<ApiResponse<Page<RideResponseDto>>>('/api/rides/history', {
      params: { page, size },
    }),

  cancelRide: (id: number, reason?: string) =>
    apiClient.post<ApiResponse<RideResponseDto>>(`/api/rides/${id}/cancel`, null, {
      params: { reason },
    }),

  getRideStatus: (id: number) =>
    apiClient.get<ApiResponse<RideStatusDto>>(`/api/rides/${id}/status`),

  // Driver actions
  acceptRide: (id: number) =>
    apiClient.post<ApiResponse<RideResponseDto>>(`/api/rides/${id}/accept`),

  markArrived: (id: number) =>
    apiClient.post<ApiResponse<RideResponseDto>>(`/api/rides/${id}/driver-arrived`),

  startRide: (id: number) =>
    apiClient.post<ApiResponse<RideResponseDto>>(`/api/rides/${id}/start`),

  completeRide: (id: number) =>
    apiClient.post<ApiResponse<RideResponseDto>>(`/api/rides/${id}/complete`),
};
```

---

## TypeScript Type Definitions

```typescript
// types/api.types.ts
export interface ApiResponse<T> {
  success: boolean;
  message: string;
  data: T;
  timestamp: string;
}

export interface Page<T> {
  content: T[];
  totalElements: number;
  totalPages: number;
  size: number;
  number: number;
  first: boolean;
  last: boolean;
}

// types/auth.types.ts
export interface LoginRequest {
  emailOrPhone: string;
  password: string;
}

export interface RegisterRequest {
  name: string;
  email: string;
  phone: string;
  password: string;
  role: UserRole;
}

export interface LoginResponse {
  accessToken: string;
  refreshToken: string;
  tokenType: string;
  expiresIn: number;
  user: User;
}

// types/user.types.ts
export enum UserRole {
  RIDER = 'RIDER',
  DRIVER = 'DRIVER',
  ADMIN = 'ADMIN',
}

export interface User {
  id: number;
  name: string;
  email: string;
  phone: string;
  role: UserRole;
  isActive: boolean;
  isVerified: boolean;
  profileImageUrl: string | null;
  createdAt: string;
  updatedAt: string;
}

// types/ride.types.ts
export enum RideStatus {
  REQUESTED = 'REQUESTED',
  ACCEPTED = 'ACCEPTED',
  DRIVER_ARRIVED = 'DRIVER_ARRIVED',
  IN_PROGRESS = 'IN_PROGRESS',
  COMPLETED = 'COMPLETED',
  CANCELLED = 'CANCELLED',
}

export enum VehicleType {
  STANDARD = 'STANDARD',
  PREMIUM = 'PREMIUM',
  XL = 'XL',
}

export interface RideRequest {
  pickupLatitude: number;
  pickupLongitude: number;
  pickupAddress: string;
  dropoffLatitude: number;
  dropoffLongitude: number;
  dropoffAddress: string;
  vehicleType: VehicleType;
}

export interface RideResponse {
  id: number;
  userId: number;
  driverId: number | null;
  pickupLatitude: number;
  pickupLongitude: number;
  pickupAddress: string;
  dropoffLatitude: number;
  dropoffLongitude: number;
  dropoffAddress: string;
  status: RideStatus;
  vehicleType: VehicleType;
  fare: number;
  distanceKm: number;
  durationMinutes: number;
  driver: DriverInfo | null;
  requestedAt: string;
  acceptedAt: string | null;
  arrivedAt: string | null;
  startedAt: string | null;
  completedAt: string | null;
  cancelledAt: string | null;
  riderRating: number | null;
  driverRating: number | null;
}

export interface DriverInfo {
  id: number;
  name: string;
  phone: string;
  rating: number;
  vehicleModel: string;
  vehicleNumber: string;
  profileImageUrl: string | null;
}

// types/wallet.types.ts
export interface Wallet {
  id: number;
  userId: number;
  balance: number;
  currency: string;
  createdAt: string;
  updatedAt: string;
}

export interface Transaction {
  id: number;
  walletId: number;
  type: TransactionType;
  amount: number;
  referenceId: string | null;
  description: string;
  status: string;
  createdAt: string;
}

export enum TransactionType {
  CREDIT = 'CREDIT',
  DEBIT = 'DEBIT',
  REFUND = 'REFUND',
}
```

---

## Page Structure & Routing

```typescript
// routes/AppRoutes.tsx
import { lazy, Suspense } from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from '../hooks/useAuth';

// Lazy loaded pages
const Login = lazy(() => import('../pages/auth/Login'));
const Register = lazy(() => import('../pages/auth/Register'));
const RiderHome = lazy(() => import('../pages/rider/Home'));
const RiderRideTracking = lazy(() => import('../pages/rider/RideTracking'));
const RiderHistory = lazy(() => import('../pages/rider/RideHistory'));
const RiderProfile = lazy(() => import('../pages/rider/Profile'));
const RiderWallet = lazy(() => import('../pages/rider/Wallet'));
const DriverDashboard = lazy(() => import('../pages/driver/Dashboard'));
const DriverActiveRide = lazy(() => import('../pages/driver/ActiveRide'));
const DriverEarnings = lazy(() => import('../pages/driver/Earnings'));
const Notifications = lazy(() => import('../pages/common/Notifications'));
const NotFound = lazy(() => import('../pages/common/NotFound'));

export const AppRoutes = () => {
  const { isAuthenticated, user } = useAuth();

  return (
    <Suspense fallback={<LoadingScreen />}>
      <Routes>
        {/* Public Routes */}
        <Route path="/login" element={!isAuthenticated ? <Login /> : <Navigate to="/" />} />
        <Route path="/register" element={!isAuthenticated ? <Register /> : <Navigate to="/" />} />

        {/* Protected Routes */}
        <Route element={<PrivateRoute />}>
          {/* Rider Routes */}
          <Route path="/rider">
            <Route index element={<RiderHome />} />
            <Route path="ride/:id" element={<RiderRideTracking />} />
            <Route path="history" element={<RiderHistory />} />
            <Route path="profile" element={<RiderProfile />} />
            <Route path="wallet" element={<RiderWallet />} />
          </Route>

          {/* Driver Routes */}
          <Route path="/driver">
            <Route index element={<DriverDashboard />} />
            <Route path="ride/:id" element={<DriverActiveRide />} />
            <Route path="earnings" element={<DriverEarnings />} />
            <Route path="history" element={<DriverHistory />} />
            <Route path="profile" element={<DriverProfile />} />
          </Route>

          {/* Common Routes */}
          <Route path="/notifications" element={<Notifications />} />
        </Route>

        {/* Root redirect based on role */}
        <Route
          path="/"
          element={
            isAuthenticated ? (
              user?.role === 'DRIVER' ? (
                <Navigate to="/driver" />
              ) : (
                <Navigate to="/rider" />
              )
            ) : (
              <Navigate to="/login" />
            )
          }
        />

        {/* 404 */}
        <Route path="*" element={<NotFound />} />
      </Routes>
    </Suspense>
  );
};
```

---

## Implementation Phases

### Phase 1: Foundation (Week 1)
**Goal:** Project setup and core infrastructure

| Task | Priority | Effort |
|------|----------|--------|
| Install dependencies (Tailwind, React Router, TanStack Query, Zustand, etc.) | P0 | 0.5d |
| Configure Vite & TypeScript paths | P0 | 0.5d |
| Set up project folder structure | P0 | 0.5d |
| Create design system (colors, typography, spacing) | P0 | 1d |
| Build common components (Button, Input, Card, Modal, Spinner) | P0 | 1.5d |
| Set up Axios client with interceptors | P0 | 0.5d |
| Create TypeScript type definitions | P0 | 0.5d |

**Deliverables:**
- [ ] Project structure established
- [ ] Common components library
- [ ] API client ready
- [ ] Type definitions complete

---

### Phase 2: Authentication (Week 2)
**Goal:** Complete auth flow

| Task | Priority | Effort |
|------|----------|--------|
| Create AuthContext and authStore | P0 | 0.5d |
| Build Login page with validation | P0 | 1d |
| Build Registration page (role selection) | P0 | 1d |
| Implement JWT token management | P0 | 0.5d |
| Create PrivateRoute component | P0 | 0.5d |
| Add persistent login (localStorage) | P0 | 0.5d |
| Build forgot password page | P1 | 1d |

**Deliverables:**
- [ ] Users can register (Rider/Driver)
- [ ] Users can login/logout
- [ ] JWT tokens managed properly
- [ ] Protected routes working

---

### Phase 3: Maps & Location (Week 3)
**Goal:** Location services and map integration

| Task | Priority | Effort |
|------|----------|--------|
| Install Leaflet & React Leaflet | P0 | 0.25d |
| Create MapView component | P0 | 1d |
| Build LocationSearch with geocoding | P0 | 1.5d |
| Implement useGeolocation hook | P0 | 0.5d |
| Create custom map markers (car, pickup, dropoff) | P0 | 0.5d |
| Build RoutePolyline component | P0 | 0.5d |
| Implement routing service (OSRM) | P0 | 0.75d |

**Deliverables:**
- [ ] Interactive map working
- [ ] Location search with autocomplete
- [ ] Current location tracking
- [ ] Route visualization

---

### Phase 4: Rider Features (Week 4-5)
**Goal:** Complete rider experience

| Task | Priority | Effort |
|------|----------|--------|
| Build Rider Home page (map + booking) | P0 | 2d |
| Create RideRequestPanel component | P0 | 1.5d |
| Implement fare estimation | P0 | 0.5d |
| Build VehicleSelector component | P0 | 0.5d |
| Implement ride request flow | P0 | 1d |
| Create RideTracking page | P0 | 2d |
| Build DriverInfo component | P0 | 0.5d |
| Implement ride cancellation | P0 | 0.5d |
| Build RideHistory page | P1 | 1d |
| Create Profile page | P1 | 1d |
| Build Wallet page | P1 | 1.5d |

**Deliverables:**
- [ ] Riders can search locations
- [ ] Riders can book rides
- [ ] Riders can track active ride
- [ ] Riders can view history
- [ ] Wallet management working

---

### Phase 5: Driver Features (Week 6-7)
**Goal:** Complete driver experience

| Task | Priority | Effort |
|------|----------|--------|
| Create driver registration flow | P0 | 1d |
| Build Driver Dashboard | P0 | 2d |
| Implement OnlineToggle component | P0 | 0.5d |
| Create RideRequestCard component | P0 | 1d |
| Implement accept/decline ride flow | P0 | 1d |
| Build ActiveRide page (navigation) | P0 | 2d |
| Implement ride status transitions | P0 | 1d |
| Create Earnings page | P1 | 1.5d |
| Build driver RideHistory page | P1 | 1d |

**Deliverables:**
- [ ] Drivers can go online/offline
- [ ] Drivers receive ride requests
- [ ] Drivers can manage active ride
- [ ] Earnings tracking

---

### Phase 6: Real-time Features (Week 8)
**Goal:** WebSocket integration for live updates

| Task | Priority | Effort |
|------|----------|--------|
| Set up Socket.IO client | P0 | 0.5d |
| Create SocketContext | P0 | 0.5d |
| Implement driver location updates | P0 | 1d |
| Add ride status real-time updates | P0 | 1d |
| Build notifications system | P0 | 1.5d |
| Create toast notifications | P1 | 0.5d |

**Deliverables:**
- [ ] Real-time driver tracking
- [ ] Live ride status updates
- [ ] Push notifications working

---

### Phase 7: Polish & Optimization (Week 9)
**Goal:** Production-ready quality

| Task | Priority | Effort |
|------|----------|--------|
| Add Framer Motion animations | P1 | 1d |
| Implement dark mode | P2 | 0.5d |
| Loading states & skeletons | P1 | 1d |
| Error boundaries | P0 | 0.5d |
| Form validation improvements | P1 | 0.5d |
| Performance optimization | P0 | 1d |
| Mobile responsiveness | P0 | 1d |

**Deliverables:**
- [ ] Smooth animations
- [ ] Proper loading states
- [ ] Error handling
- [ ] Mobile-friendly UI

---

### Phase 8: Testing & Deployment (Week 10)
**Goal:** Tested and deployed application

| Task | Priority | Effort |
|------|----------|--------|
| Unit tests for components | P0 | 2d |
| Integration tests | P1 | 1.5d |
| E2E tests (Playwright) | P1 | 1.5d |
| Performance audit (Lighthouse) | P1 | 0.5d |
| Build optimization | P0 | 0.5d |
| Deploy to Vercel/Netlify | P0 | 0.5d |

**Deliverables:**
- [ ] >80% test coverage
- [ ] Lighthouse score >90
- [ ] Production deployment

---

## Consequences

### Positive
1. **Modern Tech Stack**: Latest React 19 features, excellent developer experience
2. **Type Safety**: TypeScript prevents runtime errors, better refactoring
3. **Cost Effective**: Free maps with Leaflet/OpenStreetMap
4. **Scalable Architecture**: Clear separation of concerns, easy to extend
5. **Performance**: TanStack Query caching, code splitting, lazy loading

### Negative
1. **Learning Curve**: Team needs familiarity with TanStack Query, Zustand
2. **Map Limitations**: OpenStreetMap may have less detailed data than Google Maps
3. **Initial Setup Time**: ~1 week for foundation before feature development

### Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| WebSocket connection issues | High | Implement polling fallback |
| Map performance with many markers | Medium | Implement marker clustering |
| Token refresh race conditions | High | Use axios-retry with queue |
| Large bundle size | Medium | Aggressive code splitting |

---

## Dependencies (package.json additions)

```json
{
  "dependencies": {
    "react": "^19.2.0",
    "react-dom": "^19.2.0",
    "react-router-dom": "^7.x",
    "@tanstack/react-query": "^5.x",
    "zustand": "^5.x",
    "axios": "^1.x",
    "leaflet": "^1.9.x",
    "react-leaflet": "^5.x",
    "socket.io-client": "^4.x",
    "react-hook-form": "^7.x",
    "@hookform/resolvers": "^3.x",
    "zod": "^3.x",
    "framer-motion": "^11.x",
    "lucide-react": "^0.x",
    "clsx": "^2.x",
    "tailwind-merge": "^2.x",
    "date-fns": "^3.x"
  },
  "devDependencies": {
    "tailwindcss": "^4.x",
    "@headlessui/react": "^2.x",
    "@testing-library/react": "^16.x",
    "@testing-library/jest-dom": "^6.x",
    "vitest": "^2.x",
    "playwright": "^1.x",
    "@types/leaflet": "^1.x"
  }
}
```

---

## Approval

| Role | Name | Date | Signature |
|------|------|------|-----------|
| Tech Lead | | | |
| Frontend Lead | | | |
| Product Manager | | | |

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | 2026-02-23 | Claude | Initial ADR creation |
