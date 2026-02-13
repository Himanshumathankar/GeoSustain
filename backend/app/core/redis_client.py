"""
Redis Client for Caching
"""

import redis.asyncio as redis
from typing import Optional, Any
import json
from app.core.config import settings


class RedisClient:
    """Async Redis client wrapper"""
    
    def __init__(self):
        self.client: Optional[redis.Redis] = None
    
    async def initialize(self):
        """Initialize Redis connection"""
        self.client = redis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True
        )
    
    async def close(self):
        """Close Redis connection"""
        if self.client:
            await self.client.close()
    
    async def get(self, key: str) -> Optional[str]:
        """Get value by key"""
        if self.client:
            return await self.client.get(key)
        return None
    
    async def set(self, key: str, value: str, expire: int = 3600) -> bool:
        """Set value with expiration"""
        if self.client:
            await self.client.set(key, value, ex=expire)
            return True
        return False
    
    async def delete(self, key: str) -> bool:
        """Delete key"""
        if self.client:
            await self.client.delete(key)
            return True
        return False
    
    async def get_json(self, key: str) -> Optional[Any]:
        """Get JSON value"""
        value = await self.get(key)
        if value:
            return json.loads(value)
        return None
    
    async def set_json(self, key: str, value: Any, expire: int = 3600) -> bool:
        """Set JSON value"""
        return await self.set(key, json.dumps(value), expire)
    
    async def exists(self, key: str) -> bool:
        """Check if key exists"""
        if self.client:
            return await self.client.exists(key) > 0
        return False
    
    async def incr(self, key: str) -> int:
        """Increment counter"""
        if self.client:
            return await self.client.incr(key)
        return 0
    
    async def expire(self, key: str, seconds: int) -> bool:
        """Set key expiration"""
        if self.client:
            await self.client.expire(key, seconds)
            return True
        return False


# Global Redis client instance
redis_client = RedisClient()
