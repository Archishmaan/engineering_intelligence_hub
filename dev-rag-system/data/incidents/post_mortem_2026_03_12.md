# Incident Post-Mortem: Auth Service Outage (March 12, 2026)

**Severity:** Sev-1
**Duration:** 45 minutes
**Impact:** 100% of users were unable to log in or load their profiles.

## Timeline
* **10:15 AM:** Alerts triggered for high latency on the API Gateway. 
* **10:18 AM:** Redis node went out of memory (OOM) and crashed due to a misconfigured eviction policy.
* **10:20 AM:** The Auth Service correctly fell back to PostgreSQL for profile lookups.
* **10:22 AM:** A "thundering herd" of cache misses overwhelmed PostgreSQL. The database connection pool (maxed at 20 connections) was exhausted instantly.
* **10:25 AM:** Auth Service pods began crashing due to unhandled database timeout exceptions.
* **11:00 AM:** Redis was restarted with an updated `allkeys-lru` eviction policy, and the Auth Service pods were cycled. System recovered.

## Root Cause
The Redis crash forced all traffic to PostgreSQL, which was not provisioned with a large enough connection pool to handle the entire read load natively.

## Action Items
1. [DONE] Change Redis eviction policy to `allkeys-lru`.
2. [DONE] Increase PostgreSQL connection pool `maxconn` from 20 to 100 in `database.py`.
3. [TODO] Implement a circuit breaker in the Auth Service to shed load if database query times exceed 500ms.