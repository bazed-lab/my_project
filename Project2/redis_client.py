import os
import redis
import json
import logging
from typing import Optional, Any

logger = logging.getLogger(__name__)

REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
REDIS_DB = int(os.getenv("REDIS_DB", 0))
REDIS_PASSWORD = os.getenv("REDIS_PASSWORD", None)
CACHE_EXPIRE = int(os.getenv("CACHE_EXPIRE", 60))

_redis_client: Optional[redis.Redis] = None

def get_redis() -> Optional[redis.Redis]:
    global _redis_client
    if _redis_client is None:
        try:
            _redis_client = redis.Redis(
                host=REDIS_HOST,
                port=REDIS_PORT,
                db=REDIS_DB,
                password=REDIS_PASSWORD,
                decode_responses=True
            )
            _redis_client.ping()
            logger.info("Connected to Redis")
        except redis.ConnectionError as e:
            logger.error(f"Redis connection failed: {e}")
            _redis_client = None
    return _redis_client

def cache_get(key: str) -> Optional[Any]:
    """
    Получить значение из кэша по ключу.
    Возвращает десериализованный объект (из JSON) или None, если ключ не найден или произошла ошибка.
    """
    r = get_redis()                               # Получаем клиент Redis (может быть None)
    if r is None:                                  # Если клиента нет (Redis недоступен)
        return None                                 # Не можем получить данные из кэша, возвращаем None
    try:
        data = r.get(key)                          # Выполняем команду GET по ключу
        if data:                                    # Если данные существуют (не None)
            return json.loads(data)                  # Декодируем JSON-строку в Python-объект (словарь, список)
        return None                                  # Если ключ не найден, возвращаем None
    except Exception as e:                           # Любая ошибка Redis (например, таймаут, неверный формат)
        logger.error(f"Redis GET error: {e}")        # Логируем ошибку
        return None                                   # Возвращаем None, чтобы запрос пошёл в БД

def cache_set(key: str, value: Any, expire: int = CACHE_EXPIRE):
    """
    Сохранить значение в кэш с указанным временем жизни.
    value может быть любым объектом, сериализуемым в JSON.
    """
    r = get_redis()
    if r is None:
        return                                       # Если Redis недоступен, ничего не делаем
    try:
        # Сериализуем значение в JSON-строку.
        # Параметр default=str нужен для обработки типов, которые json.dumps не сериализует по умолчанию
        # (например, UUID, datetime). В таком случае они будут преобразованы в строку через str().
        r.setex(key, expire, json.dumps(value, default=str))
    except Exception as e:
        logger.error(f"Redis SET error: {e}")

def cache_delete_pattern(pattern: str):
    """
    Удалить все ключи, соответствующие шаблону (например, 'users:list:*').
    Используется для инвалидации группы связанных кэшей.
    """
    r = get_redis()
    if r is None:
        return
    try:
        # Команда KEYS возвращает список всех ключей, подходящих под шаблон.
        # В продакшене с большим количеством ключей лучше использовать SCAN, но для простоты оставим KEYS.
        keys = r.keys(pattern)
        if keys:                                       # Если нашлись ключи
            r.delete(*keys)                            # Удаляем их все (операция вариативной длины)
    except Exception as e:
        logger.error(f"Redis DELETE pattern error: {e}")