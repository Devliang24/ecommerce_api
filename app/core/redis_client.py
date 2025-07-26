import json
import redis.asyncio as redis
from typing import Optional, Any
from app.core.config import settings


class RedisClient:
    def __init__(self):
        self.redis: Optional[redis.Redis] = None
    
    async def connect(self):
        """Connect to Redis"""
        self.redis = redis.from_url(
            settings.REDIS_URL,
            encoding="utf-8",
            decode_responses=True
        )
    
    async def disconnect(self):
        """Disconnect from Redis"""
        if self.redis:
            await self.redis.close()
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from Redis"""
        if not self.redis:
            await self.connect()
        
        value = await self.redis.get(key)
        if value:
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        return None
    
    async def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        """Set value in Redis with TTL"""
        if not self.redis:
            await self.connect()
        
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        
        return await self.redis.setex(key, ttl, value)
    
    async def delete(self, key: str) -> bool:
        """Delete key from Redis"""
        if not self.redis:
            await self.connect()
        
        return bool(await self.redis.delete(key))
    
    async def delete_pattern(self, pattern: str) -> int:
        """Delete all keys matching pattern"""
        if not self.redis:
            await self.connect()
        
        keys = await self.redis.keys(pattern)
        if keys:
            return await self.redis.delete(*keys)
        return 0
    
    async def exists(self, key: str) -> bool:
        """Check if key exists"""
        if not self.redis:
            await self.connect()
        
        return bool(await self.redis.exists(key))
    
    async def hget(self, name: str, key: str) -> Optional[Any]:
        """Get field from hash"""
        if not self.redis:
            await self.connect()
        
        value = await self.redis.hget(name, key)
        if value:
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return value
        return None
    
    async def hset(self, name: str, key: str, value: Any) -> bool:
        """Set field in hash"""
        if not self.redis:
            await self.connect()
        
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        
        return bool(await self.redis.hset(name, key, value))
    
    async def hgetall(self, name: str) -> dict:
        """Get all fields from hash"""
        if not self.redis:
            await self.connect()
        
        data = await self.redis.hgetall(name)
        result = {}
        for key, value in data.items():
            try:
                result[key] = json.loads(value)
            except json.JSONDecodeError:
                result[key] = value
        return result
    
    async def hdel(self, name: str, key: str) -> bool:
        """Delete field from hash"""
        if not self.redis:
            await self.connect()
        
        return bool(await self.redis.hdel(name, key))


# Global Redis client instance
redis_client = RedisClient()