import os
import psycopg2
from psycopg2 import pool
from redis import Redis

# PostgreSQL Connection Pool
# MAX_CONNECTIONS was increased from 20 to 100 after the March 12th outage.
db_pool = psycopg2.pool.SimpleConnectionPool(
    minconn=5,
    maxconn=100,
    dsn=os.getenv("DATABASE_URL")
)

# Redis Client with fallback configuration
redis_client = Redis(
    host=os.getenv("REDIS_HOST", "localhost"),
    port=6379,
    socket_timeout=2.0,  # Fail fast if Redis hangs
    retry_on_timeout=False
)

def get_user_profile(user_id: int) -> dict:
    """Fetches user profile, checking Redis cache before hitting Postgres."""
    try:
        cached_profile = redis_client.get(f"user:{user_id}")
        if cached_profile:
            return eval(cached_profile)  # In production, use json.loads
    except Exception as e:
        print(f"Redis cache missed or unavailable: {e}")

    # Fallback to Database
    conn = db_pool.getconn()
    try:
        with conn.cursor() as cur:
            cur.execute("SELECT id, username, email FROM users WHERE id = %s", (user_id,))
            user = cur.fetchone()
            if user:
                profile = {"id": user[0], "username": user[1], "email": user[2]}
                # Attempt to heal cache
                try:
                    redis_client.setex(f"user:{user_id}", 3600, str(profile))
                except:
                    pass
                return profile
    finally:
        db_pool.putconn(conn)