# VeloCity - Ride Hailing Platform

A distributed ride-hailing platform built with **Spring Boot Microservices** and **React**.

## Repositories

| Service | Description | Link |
|---------|-------------|------|
| **Backend** | Spring Boot 3.2 Microservices (5 services) | [View Repository →](https://github.com/Jaan-Mustafa/VeloCity-backend) |
| **Frontend** | React 19 + TypeScript SPA | [View Repository →](https://github.com/Jaan-Mustafa/VeloCity-fe) |

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        Frontend                              │
│                   React 19 + TypeScript                      │
└─────────────────────────────┬───────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────┐
│                     API Gateway (:5000)                      │
└─────────────────────────────┬───────────────────────────────┘
                              │
      ┌───────────┬───────────┼───────────┬───────────┐
      ▼           ▼           ▼           ▼           ▼
 ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐ ┌─────────┐
 │  User   │ │ Driver  │ │  Ride   │ │ Payment │ │  Notif  │
 │ :8081   │ │ :8082   │ │ :8083   │ │ :8084   │ │ :8085   │
 └─────────┘ └─────────┘ └─────────┘ └─────────┘ └─────────┘
```

## Tech Stack

**Backend:** Java 21, Spring Boot 3.2, PostgreSQL 15, Redis 7, JWT

**Frontend:** React 19, TypeScript, TailwindCSS, React Query, Zustand

## Features

- Real-time driver matching using Redis geospatial indexing
- Live ride tracking with periodic location updates
- Wallet-based payment system with atomic transactions
- JWT authentication with refresh token rotation
- 5 independent microservices with REST APIs
