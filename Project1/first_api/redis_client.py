import redis
from fastapi import HTTPException, Request, status
from typing import Optional

try:
    redis_client = redis.Redis(
        host='localhost',
        port=6379,
        db=0,
        decode_responses=True,
        socket_connect_timeout=2
    )
    redis_client.ping()
except redis.ConnectionError:
    raise RuntimeError(
        "\n Redis сервер не запущен!\n"
    )

RATE_LIMIT = 7
RATE_LIMIT_WINDOW = 60
RATE_LIMIT_BAN = 300

def get_client_identifier(request: Request, user_id: Optional[str] = None) -> str:
    if user_id:
        return f"user:{user_id}"
    forwarded = request.headers.get("X-Forwarded-For")
    if forwarded:
        ip = forwarded.split(",")[0]
    else:
        ip = request.client.host if request.client else "unknown"
    return f"ip:{ip}"

def rate_limit(request: Request, user_id: Optional[str] = None):
    client_id = get_client_identifier(request, user_id)
    count_key = f"rate:count:{client_id}"
    ban_key = f"rate:ban:{client_id}"

    if redis_client.exists(ban_key):
        ttl = redis_client.ttl(ban_key)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Слишком много запросов. Попробуйте позже через {ttl} секунд."
        )

    pipe = redis_client.pipeline()
    pipe.incr(count_key)
    pipe.expire(count_key, RATE_LIMIT_WINDOW)
    result = pipe.execute()
    current_count = result[0]

    if current_count > RATE_LIMIT:
        redis_client.setex(ban_key, RATE_LIMIT_BAN, "banned")
        redis_client.delete(count_key)
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Превышен лимит запросов. Вы заблокированы на {RATE_LIMIT_BAN} секунд."
        )

    return current_count

def cache_get(key: str) -> Optional[str]:
    return redis_client.get(key)

def cache_set(key: str, value: str, expire: int = 60):
    redis_client.setex(key, expire, value)

def cache_delete(key: str):
    redis_client.delete(key)