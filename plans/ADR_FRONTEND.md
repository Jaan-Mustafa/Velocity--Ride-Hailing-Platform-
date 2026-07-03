# Architectural Decision Records (ADR) - VeloCity Frontend

## Document Information

**Project**: VeloCity - Ride-Hailing Application Frontend  
**Version**: 1.0.0  
**Last Updated**: 2026-01-31  
**Status**: Active  
**Purpose**: Document significant architectural decisions including problem statements, options considered, rationale, and trade-offs.

---

## Executive Summary

This document captures the key architectural decisions made for the VeloCity frontend system. Each decision follows a structured format documenting the context, problem statement, options considered, decision rationale, and trade-offs accepted. These decisions form the foundation of a modern, performant, and user-friendly ride-hailing web application.

### Key Decisions Overview

| ADR | Decision | Impact | Status |
|-----|----------|--------|--------|
| ADR-F001 | React 18 with TypeScript | High | Accepted |
| ADR-F002 | Vite as Build Tool | Medium | Accepted |
| ADR-F003 | Tailwind CSS for Styling | High | Accepted |
| ADR-F004 | Zustand for State Management | High | Accepted |
| ADR-F005 | TanStack Query for Server State | High | Accepted |
| ADR-F006 | React Router v6 for Routing | Medium | Accepted |
| ADR-F007 | Leaflet for Maps (Free Alternative) | High | Accepted |
| ADR-F008 | Socket.IO for Real-Time Communication | High | Accepted |
| ADR-F009 | React Hook Form + Zod for Forms | Medium | Accepted |
| ADR-F010 | Axios for HTTP Client | Medium | Accepted |
| ADR-F011 | Firebase FCM for Push Notifications | Medium | Accepted |
| ADR-F012 | Component-Based Architecture | High | Accepted |
| ADR-F013 | Mobile-First Responsive Design | High | Accepted |
| ADR-F014 | Code Splitting and Lazy Loading | Medium | Accepted |
| ADR-F015 | Accessibility-First Approach | Medium | Accepted |

---

## Table of Contents

1. [ADR-F001: React 18 with TypeScript](#adr-f001-react-18-with-typescript)
2. [ADR-F002: Vite as Build Tool](#adr-f002-vite-as-build-tool)
3. [ADR-F003: Tailwind CSS for Styling](#adr-f003-tailwind-css-for-styling)
4. [ADR-F004: Zustand for State Management](#adr-f004-zustand-for-state-management)
5. [ADR-F005: TanStack Query for Server State](#adr-f005-tanstack-query-for-server-state)
6. [ADR-F006: React Router v6 for Routing](#adr-f006-react-router-v6-for-routing)
7. [ADR-F007: Leaflet for Maps](#adr-f007-leaflet-for-maps-free-alternative)
8. [ADR-F008: Socket.IO for Real-Time Communication](#adr-f008-socketio-for-real-time-communication)
9. [ADR-F009: React Hook Form + Zod](#adr-f009-react-hook-form--zod-for-forms)
10. [ADR-F010: Axios for HTTP Client](#adr-f010-axios-for-http-client)
11. [ADR-F011: Firebase FCM for Push Notifications](#adr-f011-firebase-fcm-for-push-notifications)
12. [ADR-F012: Component-Based Architecture](#adr-f012-component-based-architecture)
13. [ADR-F013: Mobile-First Responsive Design](#adr-f013-mobile-first-responsive-design)
14. [ADR-F014: Code Splitting and Lazy Loading](#adr-f014-code-splitting-and-lazy-loading)
15. [ADR-F015: Accessibility-First Approach](#adr-f015-accessibility-first-approach)

---

## ADR-F001: React 18 with TypeScript

### Status
**ACCEPTED** - 2026-01-15

### Context
Need a modern, performant frontend framework that supports component reusability, has strong community support, and provides type safety for large-scale applications. The framework must handle complex state management, real-time updates, and provide excellent developer experience.

### Problem Statement
**Which frontend framework and language should we use to build a scalable, maintainable, and performant ride-hailing web application?**

### Options Considered

#### Option 1: React 18 with TypeScript ✅ **CHOSEN**
**Pros:**
- Most popular frontend library (huge ecosystem)
- Concurrent features for better UX (Suspense, Transitions)
- Strong TypeScript support
- Excellent developer tools (React DevTools)
- Large talent pool (easy hiring)
- Mature ecosystem (libraries for everything)
- Virtual DOM for efficient updates
- Hooks for clean, reusable logic

**Cons:**
- Requires additional libraries for routing, state management
- Learning curve for TypeScript
- Bundle size can be large without optimization
- Need to make architectural decisions (state management, routing)

#### Option 2: Vue 3 with TypeScript
**Pros:**
- Easier learning curve than React
- Built-in state management (Pinia)
- Built-in routing (Vue Router)
- Smaller bundle size
- Good TypeScript support

**Cons:**
- Smaller ecosystem than React
- Smaller talent pool
- Less corporate backing
- Fewer job opportunities for developers

#### Option 3: Angular with TypeScript
**Pros:**
- Full-featured framework (everything included)
- Strong TypeScript support (built with TypeScript)
- Opinionated (fewer decisions to make)
- Good for large enterprise apps

**Cons:**
- Steeper learning curve
- More verbose code
- Larger bundle size
- Slower development speed
- Declining popularity

#### Option 4: Svelte
**Pros:**
- Smallest bundle size
- No virtual DOM (compiles to vanilla JS)
- Simple syntax
- Fast performance

**Cons:**
- Smaller ecosystem
- Smaller talent pool
- Less mature
- Fewer libraries and tools

### Decision
We will use **React 18 with TypeScript** for the frontend application.

### Rationale
- **Ecosystem**: Largest ecosystem with libraries for every need
- **Talent Pool**: Easy to find React developers
- **Performance**: Concurrent features improve UX (Suspense, Transitions)
- **Type Safety**: TypeScript catches errors at compile time
- **Community**: Huge community for support and resources
- **Corporate Backing**: Maintained by Meta (Facebook)
- **Future-Proof**: React Server Components coming soon

### Trade-offs Accepted

**Flexibility vs Opinionation**
- **Accepted**: Need to choose libraries for routing, state management, forms
- **Gained**: Flexibility to choose best-in-class libraries for each need

**Learning Curve vs Type Safety**
- **Accepted**: TypeScript has learning curve
- **Gained**: Catch errors at compile time, better IDE support, self-documenting code

**Bundle Size vs Features**
- **Accepted**: Larger bundle size than Svelte
- **Mitigation**: Code splitting, lazy loading, tree shaking
- **Gained**: Rich ecosystem and features

### Consequences

**Positive:**
- Access to huge ecosystem of libraries
- Easy to find developers
- Excellent developer experience with TypeScript
- Strong community support
- Future-proof with React 18 features

**Negative:**
- Need to choose and integrate multiple libraries
- TypeScript learning curve for team
- Requires optimization for bundle size
- Need to stay updated with React best practices

**Neutral:**
- Need to establish coding standards
- Requires proper TypeScript configuration
- Need to choose state management solution
- Regular updates to dependencies

### Implementation Notes

**TypeScript Configuration:**
```json
{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true
  }
}
```

**React 18 Features to Use:**
- **Concurrent Rendering**: Automatic batching, transitions
- **Suspense**: For code splitting and data fetching
- **useTransition**: For non-urgent updates
- **useDeferredValue**: For expensive computations
- **useId**: For accessible form IDs

### Related Decisions
- [ADR-F002: Vite as Build Tool](#adr-f002-vite-as-build-tool)
- [ADR-F004: Zustand for State Management](#adr-f004-zustand-for-state-management)
- [ADR-F005: TanStack Query for Server State](#adr-f005-tanstack-query-for-server-state)

---

## ADR-F002: Vite as Build Tool

### Status
**ACCEPTED** - 2026-01-15

### Context
Need a fast, modern build tool that provides excellent developer experience with instant hot module replacement (HMR), fast builds, and optimized production bundles.

### Problem Statement
**Which build tool should we use to provide fast development experience and optimized production builds?**

### Options Considered

#### Option 1: Vite ✅ **CHOSEN**
**Pros:**
- Extremely fast dev server (instant startup)
- Lightning-fast HMR (hot module replacement)
- Native ES modules in development
- Optimized production builds (Rollup)
- Simple configuration
- Built-in TypeScript support
- Modern by default (ES2020+)

**Cons:**
- Newer than webpack (less mature)
- Smaller plugin ecosystem than webpack
- Some legacy libraries may have issues

#### Option 2: Create React App (webpack)
**Pros:**
- Official React toolchain
- Zero configuration
- Mature and stable
- Large ecosystem

**Cons:**
- Slow dev server startup (30+ seconds)
- Slow HMR (several seconds)
- Difficult to customize
- Outdated dependencies
- Being deprecated by React team

#### Option 3: Next.js
**Pros:**
- Full-featured framework
- Server-side rendering
- API routes
- Image optimization

**Cons:**
- Overkill for SPA
- More complex than needed
- Opinionated structure
- Larger bundle size

#### Option 4: Webpack (manual setup)
**Pros:**
- Most mature
- Largest plugin ecosystem
- Highly configurable

**Cons:**
- Complex configuration
- Slow dev server
- Slow builds
- Requires expertise

### Decision
We will use **Vite 5.x** as our build tool.

### Rationale
- **Speed**: Instant dev server startup (<1 second vs 30+ seconds for CRA)
- **HMR**: Lightning-fast hot module replacement (<50ms)
- **Modern**: Built for modern browsers (ES2020+)
- **Simple**: Minimal configuration needed
- **Optimized**: Excellent production builds with Rollup
- **TypeScript**: Built-in TypeScript support

### Trade-offs Accepted

**Maturity vs Speed**
- **Accepted**: Newer tool (less mature than webpack)
- **Gained**: 10x faster development experience

**Plugin Ecosystem vs Simplicity**
- **Accepted**: Smaller plugin ecosystem than webpack
- **Gained**: Simpler configuration, most needs covered

### Consequences

**Positive:**
- Instant dev server startup
- Lightning-fast HMR (changes reflect immediately)
- Better developer experience
- Faster builds
- Simpler configuration

**Negative:**
- Some legacy libraries may need configuration
- Smaller plugin ecosystem
- Team needs to learn Vite-specific patterns

**Neutral:**
- Need to configure for specific needs
- Regular updates to stay current
- May need polyfills for older browsers

### Implementation Notes

**Vite Configuration:**
```typescript
// vite.config.ts
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

export default defineConfig({
  plugins: [react()],
  server: {
    port: 3000,
    open: true
  },
  build: {
    outDir: 'dist',
    sourcemap: true,
    rollupOptions: {
      output: {
        manualChunks: {
          'react-vendor': ['react', 'react-dom', 'react-router-dom'],
          'map-vendor': ['leaflet', 'react-leaflet'],
        }
      }
    }
  }
})
```

### Performance Metrics
- **Dev Server Startup**: <1 second (vs 30+ seconds for CRA)
- **HMR**: <50ms (vs 2-5 seconds for webpack)
- **Production Build**: 20-30 seconds (similar to webpack)

### Related Decisions
- [ADR-F001: React 18 with TypeScript](#adr-f001-react-18-with-typescript)
- [ADR-F014: Code Splitting and Lazy Loading](#adr-f014-code-splitting-and-lazy-loading)

---

## ADR-F003: Tailwind CSS for Styling

### Status
**ACCEPTED** - 2026-01-16

### Context
Need a scalable, maintainable styling solution that enables rapid UI development, ensures consistency, and produces optimized CSS bundles.

### Problem Statement
**Which CSS approach should we use to style components efficiently while maintaining consistency and performance?**

### Options Considered

#### Option 1: Tailwind CSS v4 ✅ **CHOSEN**
**Pros:**
- Utility-first approach (rapid development)
- No CSS file bloat (only used classes in production)
- Consistent design system (spacing, colors, typography)
- Responsive design built-in
- Dark mode support
- Excellent documentation
- Large community
- JIT compiler (instant compilation)

**Cons:**
- HTML can look cluttered with many classes
- Learning curve for utility classes
- Need to configure design tokens
- Can be verbose for complex styles

#### Option 2: CSS Modules
**Pros:**
- Scoped styles (no global conflicts)
- Familiar CSS syntax
- Good for component-based architecture

**Cons:**
- Need to write custom CSS for everything
- No design system out of the box
- Larger CSS bundles
- Inconsistent styling without discipline

#### Option 3: Styled Components (CSS-in-JS)
**Pros:**
- Component-scoped styles
- Dynamic styling with props
- No class name conflicts

**Cons:**
- Runtime overhead (styles generated at runtime)
- Larger bundle size
- Slower performance
- Complex debugging

#### Option 4: Material-UI / Chakra UI
**Pros:**
- Pre-built components
- Consistent design system
- Accessibility built-in

**Cons:**
- Opinionated design (hard to customize)
- Larger bundle size
- Less flexibility
- Learning curve for component API

### Decision
We will use **Tailwind CSS v4** for all styling.

### Rationale
- **Speed**: Rapid UI development with utility classes
- **Consistency**: Built-in design system (spacing, colors, typography)
- **Performance**: Only used classes in production bundle
- **Responsive**: Mobile-first responsive design built-in
- **Maintainability**: No CSS file bloat, easy to refactor
- **Flexibility**: Can customize design tokens

### Trade-offs Accepted

**HTML Verbosity vs Development Speed**
- **Accepted**: HTML can have many classes
- **Gained**: 3x faster UI development

**Learning Curve vs Consistency**
- **Accepted**: Team needs to learn utility classes
- **Gained**: Consistent design system automatically

**Customization vs Convention**
- **Accepted**: Need to configure design tokens
- **Gained**: Flexible design system

### Consequences

**Positive:**
- Rapid UI development
- Consistent design system
- Small CSS bundle (only used classes)
- Responsive design built-in
- Easy to maintain and refactor

**Negative:**
- HTML can look cluttered
- Learning curve for utility classes
- Need to configure design tokens
- Can be verbose for complex styles

**Neutral:**
- Need to establish naming conventions
- Requires proper configuration
- Need to document design system
- Regular updates to stay current

### Implementation Notes

**Tailwind Configuration:**
```javascript
// tailwind.config.js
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

**Component Example:**
```tsx
// Button component with Tailwind
export const Button: React.FC<ButtonProps> = ({ children, variant = 'primary' }) => {
  const baseClasses = 'px-6 py-3 rounded-lg font-semibold transition-colors duration-200 focus:outline-none focus:ring-2 focus:ring-offset-2';
  
  const variantClasses = {
    primary: 'bg-primary-600 text-white hover:bg-primary-700 focus:ring-primary-500',
    secondary: 'bg-secondary-600 text-white hover:bg-secondary-700 focus:ring-secondary-500',
    outline: 'border-2 border-primary-600 text-primary-600 hover:bg-primary-50',
  };
  
  return (
    <button className={`${baseClasses} ${variantClasses[variant]}`}>
      {children}
    </button>
  );
};
```

### Design System
- **Colors**: Primary, secondary, success, danger, warning
- **Spacing**: 4px base unit (0.25rem)
- **Typography**: Inter font family, responsive sizes
- **Breakpoints**: sm (640px), md (768px), lg (1024px), xl (1280px)
- **Shadows**: sm, md, lg, xl
- **Border Radius**: sm (0.25rem), md (0.5rem), lg (1rem)

### Related Decisions
- [ADR-F001: React 18 with TypeScript](#adr-f001-react-18-with-typescript)
- [ADR-F013: Mobile-First Responsive Design](#adr-f013-mobile-first-responsive-design)

---

## ADR-F004: Zustand for State Management

### Status
**ACCEPTED** - 2026-01-16

### Context
Need a simple, performant state management solution for client-side state (UI state, user preferences) that doesn't require excessive boilerplate and integrates well with React hooks.

### Problem Statement
**Which state management library should we use for managing client-side application state?**

### Options Considered

#### Option 1: Zustand ✅ **CHOSEN**
**Pros:**
- Minimal boilerplate (simple API)
- No providers needed (direct store access)
- TypeScript support excellent
- Small bundle size (~1KB)
- Hooks-based API
- DevTools support
- Can use outside React components

**Cons:**
- Less mature than Redux
- Smaller ecosystem
- Fewer middleware options
- Less documentation than Redux

#### Option 2: Redux Toolkit
**Pros:**
- Industry standard
- Huge ecosystem
- Excellent DevTools
- Time-travel debugging
- Middleware ecosystem

**Cons:**
- More boilerplate than Zustand
- Steeper learning curve
- Requires providers
- Larger bundle size (~10KB)
- Can be overkill for simple apps

#### Option 3: React Context API
**Pros:**
- Built into React
- No external dependencies
- Simple for small apps

**Cons:**
- Performance issues with frequent updates
- Requires providers (provider hell)
- No DevTools
- Difficult to optimize

#### Option 4: Jotai / Recoil
**Pros:**
- Atomic state management
- Fine-grained reactivity
- Good performance

**Cons:**
- More complex mental model
- Smaller community
- Less mature
- Learning curve

### Decision
We will use **Zustand** for client-side state management.

### Rationale
- **Simplicity**: Minimal boilerplate, easy to learn
- **Performance**: No unnecessary re-renders
- **TypeScript**: Excellent TypeScript support
- **Size**: Tiny bundle size (~1KB)
- **Flexibility**: Can use outside React components
- **DevTools**: Good debugging experience

### Trade-offs Accepted

**Ecosystem vs Simplicity**
- **Accepted**: Smaller ecosystem than Redux
- **Gained**: Much simpler API, less boilerplate

**Maturity vs Performance**
- **Accepted**: Less mature than Redux
- **Gained**: Better performance, smaller bundle

### Consequences

**Positive:**
- Minimal boilerplate code
- Easy to learn and use
- Excellent performance
- Small bundle size
- Good TypeScript support

**Negative:**
- Smaller ecosystem than Redux
- Less documentation
- Fewer middleware options
- Team needs to learn new library

**Neutral:**
- Need to establish patterns
- Requires proper store organization
- Need to document state structure

### Implementation Notes

**Store Definition:**
```typescript
// stores/authStore.ts
import { create } from 'zustand';
import { devtools, persist } from 'zustand/middleware';

interface User {
  id: string;
  name: string;
  email: string;
  role: 'RIDER' | 'DRIVER';
}

interface AuthState {
  user: User | null;
  accessToken: string | null;
  isAuthenticated: boolean;
  login: (user: User, token: string) => void;
  logout: () => void;
}

export const useAuthStore = create<AuthState>()(
  devtools(
    persist(
      (set) => ({
        user: null,
        accessToken: null,
        isAuthenticated: false,
        login: (user, token) => set({ user, accessToken: token, isAuthenticated: true }),
        logout: () => set({ user: null, accessToken: null, isAuthenticated: false }),
      }),
      {
        name: 'auth-storage',
      }
    )
  )
);
```

**Usage in Component:**
```typescript
// components/Header.tsx
import { useAuthStore } from '../stores/authStore';

export const Header: React.FC = () => {
  const { user, logout } = useAuthStore();
  
  return (
    <header>
      <span>Welcome, {user?.name}</span>
      <button onClick={logout}>Logout</button>
    </header>
  );
};
```

**Store Organization:**
```
stores/
├── authStore.ts      # Authentication state
├── rideStore.ts      # Current ride state
├── uiStore.ts        # UI state (modals, toasts)
└── driverStore.ts    # Driver-specific state
```

### State Categories
1. **Auth State**: User, tokens, authentication status
2. **Ride State**: Current ride, ride history
3. **UI State**: Modals, toasts, loading states
4. **Driver State**: Driver status, location, earnings

### Related Decisions
- [ADR-F001: React 18 with TypeScript](#adr-f001-react-18-with-typescript)
- [ADR-F005: TanStack Query for Server State](#adr-f005-tanstack-query-for-server-state)

---

## ADR-F005: TanStack Query for Server State

### Status
**ACCEPTED** - 2026-01-16

### Context
Need a robust solution for managing server state (data fetching, caching, synchronization) that handles loading states, error handling, and cache invalidation automatically.

### Problem Statement
**How should we manage server state (API data) efficiently with proper caching, loading states, and error handling?**

### Options Considered

#### Option 1: TanStack Query (React Query) ✅ **CHOSEN**
**Pros:**
- Automatic caching and cache invalidation
- Background refetching
- Optimistic updates
- Pagination and infinite scroll support
- Excellent DevTools
- TypeScript support
- Handles loading and error states
- Request deduplication

**Cons:**
- Learning curve
- Additional dependency
- Need to understand caching strategies
- Can be overkill for simple apps

#### Option 2: SWR
**Pros:**
- Simple API
- Automatic revalidation
- Built-in cache
- Small bundle size

**Cons:**
- Less features than React Query
- Weaker TypeScript support
- Less flexible caching
- Smaller ecosystem

#### Option 3: Apollo Client (for GraphQL)
**Pros:**
- Excellent for GraphQL
- Normalized cache
- Optimistic updates

**Cons:**
- Overkill for REST APIs
- Larger bundle size
- Complex setup
- We're using REST, not GraphQL

#### Option 4: Manual with useEffect
**Pros:**
- No dependencies
- Full control

**Cons:**
- Need to implement caching manually
- Need to handle loading/error states manually
- No request deduplication
- Lots of boilerplate

### Decision
We will use **TanStack Query (React Query) v5** for server state management.

### Rationale
- **Caching**: Automatic caching with configurable strategies
- **Performance**: Background refetching, request deduplication
- **DX**: Excellent developer experience with DevTools
- **Features**: Pagination, infinite scroll, optimistic updates
- **TypeScript**: Excellent TypeScript support
- **Maintenance**: Handles loading/error states automatically

### Trade-offs Accepted

**Complexity vs Features**
- **Accepted**: Learning curve for caching strategies
- **Gained**: Automatic caching, refetching, error handling

**Bundle Size vs Functionality**
- **Accepted**: Additional ~13KB to bundle
- **Gained**: Comprehensive server state management

### Consequences

**Positive:**
- Automatic caching and cache invalidation
- Background refetching for fresh data
- Excellent developer experience
- Handles loading/error states
- Request deduplication

**Negative:**
- Learning curve for team
- Need to understand caching strategies
- Additional dependency
- Need to configure properly

**Neutral:**
- Need to establish query key conventions
- Requires proper error handling
- Need to document caching strategies

### Implementation Notes

**Query Client Setup:**
```typescript
// lib/queryClient.ts
import { QueryClient } from '@tanstack/react-query';

export const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5 * 60 * 1000, // 5 minutes
      cacheTime: 10 * 60 * 1000, // 10 minutes
      refetchOnWindowFocus: false,
      retry: 1,
    },
  },
});
```

**Custom Hook Example:**
```typescript
// hooks/useRideHistory.ts
import { useQuery } from '@tanstack/react-query';
import { rideApi } from '../api/ride.api';

export const useRideHistory = (userId: string) => {
  return useQuery({
    queryKey: ['rides', 'history', userId],
    queryFn: () => rideApi.getHistory(userId),
    staleTime: 5 * 60 * 1000, // 5 minutes
    enabled: !!userId, // Only fetch if userId exists
  });
};

// Usage in component
const RideHistory: React.FC = () => {
  const { data: rides, isLoading, error } = useRideHistory(userId);
  
  if (isLoading) return <Spinner />;
  if (error) return <ErrorMessage error={error} />;
  
  return (
    <div>
      {rides.map(ride => <RideCard key={ride.id} ride={ride} />)}
    </div>
  );
};
```

**Mutation Example:**
```typescript
// hooks/useRequestRide.ts
import { useMutation, useQueryClient } from '@tanstack/react-query';
import { rideApi } from '../api/ride.api';

export const useRequestRide = () => {
  const queryClient = useQueryClient();
  
  return useMutation({
    mutationFn: rideApi.requestRide,
    onSuccess: () => {
      // Invalidate and refetch rides
      queryClient.invalidateQueries({ queryKey: ['rides'] });
    },
    onError: (error) => {
      console.error('Failed to request ride:', error);
    },
  });
};
```

### Query Key Conventions
```typescript
// Query keys should be hierarchical
['rides'] // All rides
['rides', 'history'] // Ride history
['rides', 'history', userId] // Specific user's ride history
['rides', rideId] // Specific ride
['drivers', 'nearby', { lat, lon }] // Nearby drivers
```

### Caching Strategies
1. **Ride History**: 5 minutes stale time (rarely changes)
2. **Current Ride**: 10 seconds stale time (changes frequently)
3. **User Profile**: 10 minutes stale time (rarely changes)
4. **Nearby Drivers**: 5 seconds stale time (changes very frequently)

### Related Decisions
- [ADR-F001: React 18 with TypeScript](#adr-f001-react-18-with-typescript)
- [ADR-F004: Zustand for State Management](#adr-f004-zustand-for-state-management)
- [ADR-F010: Axios for HTTP Client](#adr-f010-axios-for-http-client)

---

## ADR-F006: React Router v6 for Routing

### Status
**ACCEPTED** - 2026-01-17

### Context
Need a robust routing solution for single-page application navigation with support for nested routes, protected routes, and code splitting.

### Problem Statement
**Which routing library should we use for client-side navigation?**

### Options Considered

#### Option 1: React Router v6 ✅ **CHOSEN**
**Pros:**
- Industry standard for React routing
- Declarative routing
- Nested routes support
- Code splitting support
- TypeScript support
- Hooks-based API (useNavigate, useParams)
- Large community

**Cons:**
- Larger bundle size than alternatives
- Breaking changes from v5 to v6
- Can be complex for simple apps

#### Option 2: TanStack Router
**Pros:**
- Type-safe routing
- Built-in data loading
- Smaller bundle size
- Modern API

**Cons:**
- Newer, less mature
- Smaller community
- Less documentation
- Learning curve

#### Option 3: Wouter
**Pros:**
- Tiny bundle size (~1KB)
- Simple API
- Hooks-based

**Cons:**
- Limited features
- No nested routes
- Smaller community
- Less suitable for complex apps

### Decision
We will use **React Router v6** for all client-side routing.

### Rationale
- **Standard**: Industry standard for React routing
- **Features**: Nested routes, protected routes, code splitting
- **Community**: Large community and extensive documentation
- **TypeScript**: Good TypeScript support
- **Hooks**: Modern hooks-based API

### Trade-offs Accepted

**Bundle Size vs Features**
- **Accepted**: Larger bundle size (~10KB)
- **Gained**: Comprehensive routing features

**Complexity vs Simplicity**
- **Accepted**: More complex than minimal routers