"""Mock Redis client for lightweight deployment"""
from typing import Optional, Any, Dict
import json


class MockRedisClient:
    """In-memory Redis simulation"""
    
    def __init__(self):
        # In-memory storage
        self.data: Dict[str, Any] = {}
        self.hash_data: Dict[str, Dict[str, Any]] = {}
        self.redis = self  # Compatibility with real Redis client
    
    async def connect(self):
        """Mock connect"""
        pass
    
    async def disconnect(self):
        """Mock disconnect"""
        pass
    
    async def get(self, key: str) -> Optional[Any]:
        """Get value from memory"""
        value = self.data.get(key)
        if value:
            try:
                return json.loads(value)
            except (json.JSONDecodeError, TypeError):
                return value
        return None
    
    async def set(self, key: str, value: Any, ttl: int = 3600) -> bool:
        """Set value in memory"""
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        self.data[key] = value
        return True
    
    async def setex(self, key: str, ttl: int, value: Any) -> bool:
        """Set value with expiration (ttl ignored in mock)"""
        return await self.set(key, value, ttl)
    
    async def delete(self, *keys: str) -> int:
        """Delete keys from memory"""
        count = 0
        for key in keys:
            if key in self.data:
                del self.data[key]
                count += 1
        return count
    
    async def delete_pattern(self, pattern: str) -> int:
        """Delete all keys matching pattern"""
        import re
        # Convert Redis pattern to regex
        regex_pattern = pattern.replace('*', '.*').replace('?', '.')
        regex = re.compile(f"^{regex_pattern}$")
        
        keys_to_delete = [k for k in self.data.keys() if regex.match(k)]
        for key in keys_to_delete:
            del self.data[key]
        
        return len(keys_to_delete)
    
    async def exists(self, key: str) -> bool:
        """Check if key exists"""
        return key in self.data
    
    async def keys(self, pattern: str) -> list:
        """Get all keys matching pattern"""
        import re
        # Convert Redis pattern to regex
        regex_pattern = pattern.replace('*', '.*').replace('?', '.')
        regex = re.compile(f"^{regex_pattern}$")
        
        return [k for k in self.data.keys() if regex.match(k)]
    
    async def hget(self, name: str, key: str) -> Optional[Any]:
        """Get field from hash"""
        if name not in self.hash_data:
            return None
        
        value = self.hash_data[name].get(key)
        if value:
            try:
                return json.loads(value)
            except (json.JSONDecodeError, TypeError):
                return value
        return None
    
    async def hset(self, name: str, key: str, value: Any) -> bool:
        """Set field in hash"""
        if name not in self.hash_data:
            self.hash_data[name] = {}
        
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        
        self.hash_data[name][key] = value
        return True
    
    async def hgetall(self, name: str) -> dict:
        """Get all fields from hash"""
        if name not in self.hash_data:
            return {}
        
        result = {}
        for key, value in self.hash_data[name].items():
            try:
                result[key] = json.loads(value)
            except (json.JSONDecodeError, TypeError):
                result[key] = value
        return result
    
    async def hdel(self, name: str, key: str) -> bool:
        """Delete field from hash"""
        if name not in self.hash_data:
            return False
        
        if key in self.hash_data[name]:
            del self.hash_data[name][key]
            return True
        return False
    
    async def close(self):
        """Mock close"""
        pass


# Global mock Redis client instance
mock_redis_client = MockRedisClient()