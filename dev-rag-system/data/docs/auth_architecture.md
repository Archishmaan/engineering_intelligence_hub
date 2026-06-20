# Authentication Service Architecture

## Overview
The Auth Service handles user login, session management, and profile retrieval for the main application. It uses a microservices architecture and communicates via REST APIs.

## Components
1. **API Gateway:** Routes external requests to the Auth Service.
2. **Auth Service (FastAPI/Python):** The core business logic layer. Issues JWTs (JSON Web Tokens) with a 15-minute expiration.
3. **Primary Database (PostgreSQL):** Stores permanent user records, password hashes (Argon2), and role-based access control (RBAC) maps.
4. **Session Cache (Redis):** Stores active refresh tokens and caches frequently accessed user profiles to reduce database load.

## Caching Strategy
User profiles are cached in Redis with a TTL (Time To Live) of 1 hour. On cache miss, the service queries PostgreSQL and writes the result back to Redis. If Redis is unreachable, the system falls back directly to PostgreSQL.