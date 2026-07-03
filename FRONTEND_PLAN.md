# Frontend Planning Document - Uber Clone

## Project Overview

This document outlines the architecture, technology stack, and implementation plan for the frontend of an Uber-like ride-hailing application built with React 18.

---

## Technology Stack

### Core Framework
- **React 18** - Latest React with concurrent features
- **TypeScript** - Type-safe JavaScript
- **Vite** - Fast build tool and dev server

### State Management
- **React Context API** - Global state management
- **React Query (TanStack Query)** - Server state management
- **Zustand** - Lightweight state management (alternative to Context)

### Routing
- **React Router v6** - Client-side routing

### UI & Styling
- **Tailwind CSS v4** - Utility-first CSS framework
- **Headless UI** - Unstyled, accessible UI components
- **Framer Motion** - Animation library
- **React Icons** - Icon library

### Maps & Location
- **Leaflet** - Open-source map rendering library (FREE)
- **React Leaflet** - React components for Leaflet
- **OpenStreetMap** - Free map tiles (no API key required)
- **Nominatim** - Free geocoding service (OpenStreetMap)
- **OSRM** - Free routing/directions service
- **Geolocation API** - Browser location access

### Real-Time Communication
- **Socket.IO Client** - WebSocket communication
- **SockJS Client** - WebSocket fallback

### Push Notifications
- **Firebase Cloud Messaging (FCM)** - Free push notifications
- **firebase** - Firebase SDK for web

### Forms & Validation
- **React Hook Form** - Form management
- **Zod** - Schema validation

### HTTP Client
- **Axios** - HTTP requests with interceptors

### Development Tools
- **ESLint** - Code linting
- **Prettier** - Code formatting
- **Husky** - Git hooks
- **TypeScript ESLint** - TypeScript linting

---

## Project Structure

```
uber-frontend/
├── public/
│   ├── favicon.ico
│   └── assets/
├── src/
│   ├── api/                    # API client and endpoints
│   │   ├── axios.config.ts
│   │   ├── auth.api.ts
│   │   ├── ride.api.ts
│   │   └── user.api.ts
│   ├── components/             # Reusable components
│   │   ├── common/
│   │   │   ├── Button.tsx
│   │   │   ├── Input.tsx
│   │   │   ├── Modal.tsx
│   │   │   └── Spinner.tsx
│   │   ├── layout/
│   │   │   ├── Header.tsx
│   │   │   ├── Footer.tsx
│   │   │   └── Sidebar.tsx
│   │   ├── map/
│   │   │   ├── MapView.tsx
│   │   │   ├── DriverMarker.tsx
│   │   │   ├── RoutePolyline.tsx
│   │   │   └── LocationSearch.tsx
│   │   └── ride/
│   │       ├── RideCard.tsx
│   │       ├── RideRequest.tsx
│   │       └── RideTracking.tsx
│   ├── contexts/               # React Context providers
│   │   ├── AuthContext.tsx
│   │   ├── ThemeContext.tsx
│   │   └── SocketContext.tsx
│   ├── hooks/                  # Custom React hooks
│   │   ├── useAuth.ts
│   │   ├── useGeolocation.ts
│   │   ├── useSocket.ts
│   │   └── useDebounce.ts
│   ├── pages/                  # Page components
│   │   ├── auth/
│   │   │   ├── Login.tsx
│   │   │   ├── Register.tsx
│   │   │   └── ForgotPassword.tsx
│   │   ├── rider/
│   │   │   ├── Home.tsx
│   │   │   ├── RideHistory.tsx
│   │   │   └── Profile.tsx
│   │   ├── driver/
│   │   │   ├── Dashboard.tsx
│   │   │   ├── Earnings.tsx
│   │   │   └── RideRequests.tsx
│   │   └── NotFound.tsx
│   ├── routes/                 # Route configuration
│   │   ├── AppRoutes.tsx
│   │   ├── PrivateRoute.tsx
│   │   └── PublicRoute.tsx
│   ├── services/               # Business logic services
│   │   ├── auth.service.ts
│   │   ├── ride.service.ts
│   │   └── location.service.ts
│   ├── store/                  # State management (Zustand)
│   │   ├── authStore.ts
│   │   ├── rideStore.ts
│   │   └── uiStore.ts
│   ├── types/                  # TypeScript type definitions
│   │   ├── auth.types.ts
│   │   ├── ride.types.ts
│   │   └── user.types.ts
│   ├── utils/                  # Utility functions
│   │   ├── constants.ts
│   │   ├── formatters.ts
│   │   └── validators.ts
│   ├── styles/                 # Global styles
│   │   └── index.css
│   ├── App.tsx                 # Root component
│   ├── main.tsx                # Entry point
│   └── vite-env.d.ts
├── .env.example
├── .eslintrc.cjs
├── .prettierrc
├── index.html
├── package.json
├── tsconfig.json
├── tailwind.config.js
└── vite.config.ts
```

---

## Core Features & Pages

### 1. Authentication

**Pages:**
- Login
- Register (Rider/Driver)
- Forgot Password
- Email Verification

**Features:**
- JWT-based authentication
- Persistent login (refresh tokens)
- Role-based access (Rider/Driver)
- Social login (Google, Facebook) - Optional

**Components:**
```typescript
// Login.tsx
interface LoginFormData {
  email: string;
  password: string;
}

const Login: React.FC = () => {
  const { login } = useAuth();
  const navigate = useNavigate();
  
  const onSubmit = async (data: LoginFormData) => {
    await login(data);
    navigate('/home');
  };
  
  return (
    <form onSubmit={handleSubmit(onSubmit)}>
      {/* Form fields */}
    </form>
  );
};
```

---

### 2. Rider Dashboard

**Pages:**
- Home (Map + Ride Request)
- Ride History
- Profile & Settings
- Payment Methods
- Help & Support

**Key Features:**
- Real-time map with current location
- Search pickup and dropoff locations
- View nearby drivers
- Request ride
- Track ongoing ride
- Rate driver after ride
- View ride history

**Main Component:**
```typescript
// rider/Home.tsx
const RiderHome: React.FC = () => {
  const [pickup, setPickup] = useState<Location | null>(null);
  const [dropoff, setDropoff] = useState<Location | null>(null);
  const [nearbyDrivers, setNearbyDrivers] = useState<Driver[]>([]);
  const { currentLocation } = useGeolocation();
  const { socket } = useSocket();
  
  useEffect(() => {
    // Fetch nearby drivers
    socket.on('nearby-drivers', (drivers) => {
      setNearbyDrivers(drivers);
    });
  }, [socket]);
  
  return (
    <div className="flex h-screen">
      <MapView 
        center={currentLocation}
        drivers={nearbyDrivers}
        pickup={pickup}
        dropoff={dropoff}
      />
      <RideRequestPanel 
        onPickupChange={setPickup}
        onDropoffChange={setDropoff}
      />
    </div>
  );
};
```

---

### 3. Driver Dashboard

**Pages:**
- Dashboard (Map + Ride Requests)
- Earnings & Analytics
- Ride History
- Profile & Vehicle Info
- Help & Support

**Key Features:**
- Toggle online/offline status
- Receive ride requests
- Accept/reject rides
- Navigate to pickup location
- Start/end ride
- View earnings
- Track performance metrics

**Main Component:**
```typescript
// driver/Dashboard.tsx
const DriverDashboard: React.FC = () => {
  const [isOnline, setIsOnline] = useState(false);
  const [currentRide, setCurrentRide] = useState<Ride | null>(null);
  const [rideRequests, setRideRequests] = useState<RideRequest[]>([]);
  const { socket } = useSocket();
  
  useEffect(() => {
    socket.on('ride-request', (request: RideRequest) => {
      setRideRequests(prev => [...prev, request]);
    });
  }, [socket]);
  
  const toggleOnlineStatus = () => {
    setIsOnline(!isOnline);
    socket.emit('driver-status', { online: !isOnline });
  };
  
  return (
    <div className="flex h-screen">
      <MapView currentRide={currentRide} />
      <DriverPanel 
        isOnline={isOnline}
        onToggleStatus={toggleOnlineStatus}
        rideRequests={rideRequests}
        currentRide={currentRide}
      />
    </div>
  );
};
```

---

## State Management Strategy

### 1. React Context API (Global State)

**AuthContext:**
```typescript
// contexts/AuthContext.tsx
interface AuthContextType {
  user: User | null;
  isAuthenticated: boolean;
  login: (credentials: LoginData) => Promise<void>;
  logout: () => void;
  register: (data: RegisterData) => Promise<void>;
}

export const AuthProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  
  const login = async (credentials: LoginData) => {
    const response = await authApi.login(credentials);
    setUser(response.user);
    localStorage.setItem('accessToken', response.accessToken);
  };
  
  return (
    <AuthContext.Provider value={{ user, login, logout, register }}>
      {children}
    </AuthContext.Provider>
  );
};
```

**SocketContext:**
```typescript
// contexts/SocketContext.tsx
export const SocketProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const [socket, setSocket] = useState<Socket | null>(null);
  const { user } = useAuth();
  
  useEffect(() => {
    if (user) {
      const newSocket = io('http://localhost:8080', {
        auth: { token: localStorage.getItem('accessToken') }
      });
      setSocket(newSocket);
      
      return () => {
        newSocket.close();
      };
    }
  }, [user]);
  
  return (
    <SocketContext.Provider value={{ socket }}>
      {children}
    </SocketContext.Provider>
  );
};
```

---

### 2. React Query (Server State)

**Usage Example:**
```typescript
// hooks/useRideHistory.ts
export const useRideHistory = () => {
  return useQuery({
    queryKey: ['rideHistory'],
    queryFn: async () => {
      const response = await rideApi.getHistory();
      return response.data;
    },
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
};

// Usage in component
const RideHistory: React.FC = () => {
  const { data: rides, isLoading, error } = useRideHistory();
  
  if (isLoading) return <Spinner />;
  if (error) return <ErrorMessage />;
  
  return (
    <div>
      {rides.map(ride => <RideCard key={ride.id} ride={ride} />)}
    </div>
  );
};
```

---

## API Integration

### Axios Configuration

```typescript
// api/axios.config.ts
import axios from 'axios';

const apiClient = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8080/api/v1',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor - Add auth token
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('accessToken');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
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
        const refreshToken = localStorage.getItem('refreshToken');
        const response = await axios.post('/auth/refresh', { refreshToken });
        localStorage.setItem('accessToken', response.data.accessToken);
        
        originalRequest.headers.Authorization = `Bearer ${response.data.accessToken}`;
        return apiClient(originalRequest);
      } catch (refreshError) {
        // Redirect to login
        window.location.href = '/login';
        return Promise.reject(refreshError);
      }
    }
    
    return Promise.reject(error);
  }
);

export default apiClient;
```

---

## Real-Time Features

### WebSocket Integration

```typescript
// hooks/useSocket.ts
export const useSocket = () => {
  const context = useContext(SocketContext);
  
  if (!context) {
    throw new Error('useSocket must be used within SocketProvider');
  }
  
  return context;
};

// Usage in component
const RideTracking: React.FC<{ rideId: string }> = ({ rideId }) => {
  const { socket } = useSocket();
  const [driverLocation, setDriverLocation] = useState<Location | null>(null);
  
  useEffect(() => {
    socket?.emit('join-ride', { rideId });
    
    socket?.on('driver-location-update', (location: Location) => {
      setDriverLocation(location);
    });
    
    socket?.on('ride-status-update', (status: RideStatus) => {
      // Handle status update
    });
    
    return () => {
      socket?.emit('leave-ride', { rideId });
      socket?.off('driver-location-update');
      socket?.off('ride-status-update');
    };
  }, [socket, rideId]);
  
  return <MapView driverLocation={driverLocation} />;
};
```

---

## Maps Integration (FREE - Leaflet + OpenStreetMap)

### Why Leaflet + OpenStreetMap?

- ✅ **100% FREE** - No API keys, no usage limits, no costs
- ✅ **Open Source** - Community-driven, transparent
- ✅ **No Vendor Lock-in** - Switch providers anytime
- ✅ **Lightweight** - Smaller bundle size than Google Maps
- ✅ **Customizable** - Full control over map appearance

### Installation

```bash
npm install leaflet react-leaflet
npm install -D @types/leaflet
```

### Leaflet Map Component

```typescript
// components/map/MapView.tsx
import { MapContainer, TileLayer, Marker, Popup, Polyline, useMap } from 'react-leaflet';
import L from 'leaflet';
import 'leaflet/dist/leaflet.css';

// Fix for default marker icons in Leaflet
import icon from 'leaflet/dist/images/marker-icon.png';
import iconShadow from 'leaflet/dist/images/marker-shadow.png';

const DefaultIcon = L.icon({
  iconUrl: icon,
  shadowUrl: iconShadow,
  iconSize: [25, 41],
  iconAnchor: [12, 41],
});

L.Marker.prototype.options.icon = DefaultIcon;

// Custom car icon for drivers
const carIcon = new L.Icon({
  iconUrl: '/assets/car-icon.png',
  iconSize: [40, 40],
  iconAnchor: [20, 40],
});

const pickupIcon = new L.Icon({
  iconUrl: '/assets/pickup-icon.png',
  iconSize: [30, 40],
  iconAnchor: [15, 40],
});

const dropoffIcon = new L.Icon({
  iconUrl: '/assets/dropoff-icon.png',
  iconSize: [30, 40],
  iconAnchor: [15, 40],
});

interface MapViewProps {
  center: Location;
  drivers?: Driver[];
  pickup?: Location;
  dropoff?: Location;
  route?: Location[];
}

const MapView: React.FC<MapViewProps> = ({ center, drivers, pickup, dropoff, route }) => {
  return (
    <MapContainer
      center={[center.latitude, center.longitude]}
      zoom={14}
      className="w-full h-full"
      zoomControl={true}
    >
      {/* OpenStreetMap tiles - FREE */}
      <TileLayer
        attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
        url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
      />
      
      {/* Current location marker */}
      <Marker position={[center.latitude, center.longitude]}>
        <Popup>Your Location</Popup>
      </Marker>
      
      {/* Nearby drivers */}
      {drivers?.map(driver => (
        <Marker
          key={driver.id}
          position={[driver.latitude, driver.longitude]}
          icon={carIcon}
        >
          <Popup>
            Driver: {driver.name}<br />
            Rating: {driver.rating} ⭐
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
          positions={route.map(loc => [loc.latitude, loc.longitude])}
          color="#4F46E5"
          weight={4}
        />
      )}
    </MapContainer>
  );
};

export default MapView;
```

### Geocoding with Nominatim (FREE)

```typescript
// services/location.service.ts

interface GeocodingResult {
  latitude: number;
  longitude: number;
  displayName: string;
}

export class LocationService {
  private static readonly NOMINATIM_URL = 'https://nominatim.openstreetmap.org';
  
  /**
   * Convert address to coordinates (Geocoding)
   */
  static async geocodeAddress(address: string): Promise<GeocodingResult | null> {
    try {
      const response = await fetch(
        `${this.NOMINATIM_URL}/search?` +
        `q=${encodeURIComponent(address)}` +
        `&format=json&limit=1`,
        {
          headers: {
            'User-Agent': 'UberCloneApp/1.0', // Required by Nominatim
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
   */
  static async reverseGeocode(lat: number, lon: number): Promise<string | null> {
    try {
      const response = await fetch(
        `${this.NOMINATIM_URL}/reverse?` +
        `lat=${lat}&lon=${lon}&format=json`,
        {
          headers: {
            'User-Agent': 'UberCloneApp/1.0',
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
}
```

### Routing with OSRM (FREE)

```typescript
// services/routing.service.ts

interface RouteResult {
  distance: number; // in meters
  duration: number; // in seconds
  coordinates: Location[];
}

export class RoutingService {
  private static readonly OSRM_URL = 'https://router.project-osrm.org';
  
  /**
   * Get route between two points
   */
  static async getRoute(
    start: Location,
    end: Location
  ): Promise<RouteResult | null> {
    try {
      const response = await fetch(
        `${this.OSRM_URL}/route/v1/driving/` +
        `${start.longitude},${start.latitude};` +
        `${end.longitude},${end.latitude}` +
        `?overview=full&geometries=geojson`
      );
      
      const data = await response.json();
      
      if (data.code === 'Ok' && data.routes && data.routes.length > 0) {
        const route = data.routes[0];
        
        return {
          distance: route.distance,
          duration: route.duration,
          coordinates: route.geometry.coordinates.map(([lon, lat]: [number, number]) => ({
            latitude: lat,
            longitude: lon,
          })),
        };
      }
      
      return null;
    } catch (error) {
      console.error('Routing error:', error);
      return null;
    }
  }
  
  /**
   * Calculate fare based on distance and duration
   */
  static calculateFare(distance: number, duration: number): number {
    const BASE_FARE = 2.50;
    const PER_KM = 1.50;
    const PER_MINUTE = 0.25;
    
    const distanceKm = distance / 1000;
    const durationMinutes = duration / 60;
    
    return BASE_FARE + (distanceKm * PER_KM) + (durationMinutes * PER_MINUTE);
  }
}
```

### Location Search Component

```typescript
// components/map/LocationSearch.tsx
import { useState, useEffect } from 'react';
import { LocationService } from '../../services/location.service';

interface LocationSearchProps {
  placeholder: string;
  onLocationSelect: (location: Location) => void;
}

export const LocationSearch: React.FC<LocationSearchProps> = ({
  placeholder,
  onLocationSelect,
}) => {
  const [query, setQuery] = useState('');
  const [suggestions, setSuggestions] = useState<GeocodingResult[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  
  useEffect(() => {
    const searchLocations = async () => {
      if (query.length < 3) {
        setSuggestions([]);
        return;
      }
      
      setIsLoading(true);
      const result = await LocationService.geocodeAddress(query);
      
      if (result) {
        setSuggestions([result]);
      } else {
        setSuggestions([]);
      }
      
      setIsLoading(false);
    };
    
    const debounce = setTimeout(searchLocations, 500);
    return () => clearTimeout(debounce);
  }, [query]);
  
  const handleSelect = (location: GeocodingResult) => {
    setQuery(location.displayName);
    setSuggestions([]);
    onLocationSelect({
      latitude: location.latitude,
      longitude: location.longitude,
    });
  };
  
  return (
    <div className="relative">
      <input
        type="text"
        value={query}
        onChange={(e) => setQuery(e.target.value)}
        placeholder={placeholder}
        className="input-field"
      />
      
      {isLoading && (
        <div className="absolute right-3 top-3">
          <Spinner size="sm" />
        </div>
      )}
      
      {suggestions.length > 0 && (
        <div className="absolute z-10 w-full mt-1 bg-white rounded-lg shadow-lg border border-gray-200">
          {suggestions.map((suggestion, index) => (
            <button
              key={index}
              onClick={() => handleSelect(suggestion)}
              className="w-full px-4 py-3 text-left hover:bg-gray-50 first:rounded-t-lg last:rounded-b-lg"
            >
              {suggestion.displayName}
            </button>
          ))}
        </div>
      )}
    </div>
  );
};
```

### Alternative Map Tile Providers (All FREE)

```typescript
// You can use different tile providers for different styles:

// 1. OpenStreetMap (Default)
<TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />

// 2. CartoDB (Clean, minimal style)
<TileLayer url="https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}.png" />

// 3. CartoDB Dark (Dark mode)
<TileLayer url="https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}.png" />

// 4. Stamen Terrain (Topographic)
<TileLayer url="https://stamen-tiles.a.ssl.fastly.net/terrain/{z}/{x}/{y}.jpg" />
```

### CSS for Leaflet

```css
/* styles/index.css */

/* Import Leaflet CSS */
@import 'leaflet/dist/leaflet.css';

/* Custom map styles */
.leaflet-container {
  font-family: 'Inter', sans-serif;
}

.leaflet-popup-content-wrapper {
  border-radius: 0.5rem;
  box-shadow: 0 10px 15px -3px rgb(0 0 0 / 0.1);
}

.leaflet-popup-tip {
  box-shadow: 0 3px 14px rgba(0, 0, 0, 0.1);
}
```

---

## Styling & Design System

### Tailwind Configuration

```javascript
// tailwind.config.js
/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#f0f9ff',
          100: '#e0f2fe',
          500: '#0ea5e9',
          600: '#0284c7',
          700: '#0369a1',
        },
        secondary: {
          500: '#8b5cf6',
          600: '#7c3aed',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
      },
      animation: {
        'slide-in': 'slideIn 0.3s ease-out',
        'fade-in': 'fadeIn 0.2s ease-in',
      },
      keyframes: {
        slideIn: {
          '0%': { transform: 'translateY(100%)' },
          '100%': { transform: 'translateY(0)' },
        },
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
      },
    },
  },
  plugins: [],
  darkMode: 'class',
}
```

### Design Tokens

```css
/* styles/index.css */
@tailwind base;
@tailwind components;
@tailwind utilities;

@layer base {
  :root {
    --color-primary: 14 165 233;
    --color-secondary: 139 92 246;
    --color-success: 34 197 94;
    --color-danger: 239 68 68;
    --color-warning: 251 191 36;
    
    --radius-sm: 0.25rem;
    --radius-md: 0.5rem;
    --radius-lg: 1rem;
    
    --shadow-sm: 0 1px 2px 0 rgb(0 0 0 / 0.05);
    --shadow-md: 0 4px 6px -1px rgb(0 0 0 / 0.1);
    --shadow-lg: 0 10px 15px -3px rgb(0 0 0 / 0.1);
  }
  
  .dark {
    --color-bg: 15 23 42;
    --color-text: 248 250 252;
  }
}

@layer components {
  .btn-primary {
    @apply bg-primary-600 text-white px-6 py-3 rounded-lg font-semibold 
           hover:bg-primary-700 transition-colors duration-200 
           focus:outline-none focus:ring-2 focus:ring-primary-500 focus:ring-offset-2;
  }
  
  .card {
    @apply bg-white dark:bg-gray-800 rounded-xl shadow-md p-6 
           border border-gray-200 dark:border-gray-700;
  }
  
  .input-field {
    @apply w-full px-4 py-3 rounded-lg border border-gray-300 
           focus:border-primary-500 focus:ring-2 focus:ring-primary-200 
           transition-all duration-200 outline-none;
  }
}
```

---

## Form Handling & Validation

### React Hook Form + Zod

```typescript
// Example: Ride Request Form
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';

const rideRequestSchema = z.object({
  pickupAddress: z.string().min(5, 'Pickup address is required'),
  dropoffAddress: z.string().min(5, 'Dropoff address is required'),
  pickupLatitude: z.number(),
  pickupLongitude: z.number(),
  dropoffLatitude: z.number(),
  dropoffLongitude: z.number(),
  rideType: z.enum(['STANDARD', 'PREMIUM', 'XL']),
});

type RideRequestFormData = z.infer<typeof rideRequestSchema>;

const RideRequestForm: React.FC = () => {
  const { register, handleSubmit, formState: { errors } } = useForm<RideRequestFormData>({
    resolver: zodResolver(rideRequestSchema),
  });
  
  const onSubmit = async (data: RideRequestFormData) => {
    await rideApi.requestRide(data);
  };
  
  return (
    <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
      <div>
        <input
          {...register('pickupAddress')}
          className="input-field"
          placeholder="Pickup location"
        />
        {errors.pickupAddress && (
          <p className="text-red-500 text-sm mt-1">{errors.pickupAddress.message}</p>
        )}
      </div>
      
      <button type="submit" className="btn-primary w-full">
        Request Ride
      </button>
    </form>
  );
};
```

---

## Performance Optimization

### Code Splitting

```typescript
// routes/AppRoutes.tsx
import { lazy, Suspense } from 'react';

const RiderHome = lazy(() => import('../pages/rider/Home'));
const DriverDashboard = lazy(() => import('../pages/driver/Dashboard'));
const RideHistory = lazy(() => import('../pages/rider/RideHistory'));

export const AppRoutes: React.FC = () => {
  return (
    <Suspense fallback={<Spinner />}>
      <Routes>
        <Route path="/rider/home" element={<RiderHome />} />
        <Route path="/driver/dashboard" element={<DriverDashboard />} />
        <Route path="/ride-history" element={<RideHistory />} />
      </Routes>
    </Suspense>
  );
};
```

### Memoization

```typescript
// Memoize expensive calculations
const MemoizedMapView = React.memo(MapView, (prevProps, nextProps) => {
  return (
    prevProps.center.latitude === nextProps.center.latitude &&
    prevProps.center.longitude === nextProps.center.longitude &&
    prevProps.drivers?.length === nextProps.drivers?.length
  );
});

// Use useMemo for computed values
const totalFare = useMemo(() => {
  return rides.reduce((sum, ride) => sum + ride.fare, 0);
}, [rides]);
```

---

## Testing Strategy

### Unit Tests (Vitest + React Testing Library)

```typescript
// __tests__/components/RideCard.test.tsx
import { render, screen } from '@testing-library/react';
import { RideCard } from '../components/ride/RideCard';

describe('RideCard', () => {
  const mockRide = {
    id: '1',
    pickupAddress: '123 Main St',
    dropoffAddress: '456 Oak Ave',
    fare: 25.50,
    status: 'COMPLETED',
  };
  
  it('should render ride details correctly', () => {
    render(<RideCard ride={mockRide} />);
    
    expect(screen.getByText('123 Main St')).toBeInTheDocument();
    expect(screen.getByText('456 Oak Ave')).toBeInTheDocument();
    expect(screen.getByText('$25.50')).toBeInTheDocument();
  });
});
```

### E2E Tests (Playwright)

```typescript
// e2e/rider-flow.spec.ts
import { test, expect } from '@playwright/test';

test('rider can request a ride', async ({ page }) => {
  await page.goto('http://localhost:5173/login');
  
  // Login
  await page.fill('input[name="email"]', 'rider@test.com');
  await page.fill('input[name="password"]', 'password123');
  await page.click('button[type="submit"]');
  
  // Wait for redirect to home
  await expect(page).toHaveURL(/.*\/home/);
  
  // Request ride
  await page.fill('input[placeholder="Pickup location"]', '123 Main St');
  await page.fill('input[placeholder="Dropoff location"]', '456 Oak Ave');
  await page.click('button:has-text("Request Ride")');
  
  // Verify ride request
  await expect(page.locator('text=Searching for drivers...')).toBeVisible();
});
```

---

## Environment Configuration

### .env.example

```env
# API Configuration
VITE_API_BASE_URL=http://localhost:8080/api/v1
VITE_WS_URL=http://localhost:8080

# Firebase (for push notifications - FREE)
VITE_FIREBASE_API_KEY=your_firebase_api_key
VITE_FIREBASE_AUTH_DOMAIN=your_project.firebaseapp.com
VITE_FIREBASE_PROJECT_ID=your_project_id
VITE_FIREBASE_STORAGE_BUCKET=your_project.appspot.com
VITE_FIREBASE_MESSAGING_SENDER_ID=your_sender_id
VITE_FIREBASE_APP_ID=your_app_id
VITE_FIREBASE_VAPID_KEY=your_vapid_key

# Feature Flags
VITE_ENABLE_SOCIAL_LOGIN=false
VITE_ENABLE_ANALYTICS=true

# Environment
VITE_ENV=development
```

---

## Development Workflow

### Phase 1: Setup & Foundation (Week 1)
- [ ] Initialize Vite + React + TypeScript project
- [ ] Configure Tailwind CSS v4
- [ ] Set up ESLint and Prettier
- [ ] Configure React Router
- [ ] Set up folder structure
- [ ] Create design system (colors, components)

### Phase 2: Authentication (Week 2)
- [ ] Implement login/register pages
- [ ] Set up AuthContext
- [ ] Configure Axios with interceptors
- [ ] Implement JWT token management
- [ ] Create PrivateRoute component
- [ ] Add form validation with Zod

### Phase 3: Rider Features (Week 3-4)
- [ ] Integrate Google Maps
- [ ] Implement geolocation
- [ ] Create ride request flow
- [ ] Set up WebSocket connection
- [ ] Implement real-time tracking
- [ ] Add ride history page
- [ ] Create profile page

### Phase 4: Driver Features (Week 5-6)
- [ ] Create driver dashboard
- [ ] Implement online/offline toggle
- [ ] Add ride request notifications
- [ ] Create ride acceptance flow
- [ ] Implement navigation to pickup
- [ ] Add earnings page
- [ ] Create performance analytics

### Phase 5: Polish & Testing (Week 7-8)
- [ ] Add animations with Framer Motion
- [ ] Implement dark mode
- [ ] Add loading states and error handling
- [ ] Write unit tests (80%+ coverage)
- [ ] Write E2E tests for critical flows
- [ ] Performance optimization
- [ ] Accessibility audit
- [ ] Cross-browser testing

### Phase 6: Deployment (Week 9)
- [ ] Build production bundle
- [ ] Configure environment variables
- [ ] Deploy to Vercel/Netlify
- [ ] Set up CI/CD pipeline
- [ ] Monitor performance with analytics

---

## Accessibility Checklist

- [ ] Semantic HTML elements
- [ ] ARIA labels for interactive elements
- [ ] Keyboard navigation support
- [ ] Focus indicators
- [ ] Color contrast ratios (WCAG AA)
- [ ] Screen reader testing
- [ ] Alt text for images
- [ ] Form labels and error messages

---

## Performance Checklist

- [ ] Code splitting for routes
- [ ] Lazy loading for images
- [ ] Memoization for expensive calculations
- [ ] Debouncing for search inputs
- [ ] Virtual scrolling for long lists
- [ ] Service Worker for offline support
- [ ] Bundle size optimization
- [ ] Lighthouse score > 90

---

## Security Best Practices

- [ ] Store tokens in httpOnly cookies (if possible)
- [ ] Sanitize user inputs
- [ ] Implement CSRF protection
- [ ] Use HTTPS in production
- [ ] Validate all API responses
- [ ] Implement rate limiting on client
- [ ] Secure sensitive data in localStorage
- [ ] Regular dependency updates

---

## Next Steps

1. Review this plan and provide feedback
2. Set up development environment
3. Initialize Vite project with React + TypeScript
4. Begin Phase 1 implementation
5. Schedule regular design reviews

---

**Design Philosophy:** This application prioritizes user experience with smooth animations, intuitive navigation, and real-time updates. The architecture is built for scalability, maintainability, and performance. Every component is designed to be reusable, accessible, and thoroughly tested.
