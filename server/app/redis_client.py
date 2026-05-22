import json
import redis
from typing import Optional, Any
from app.config import get_settings


class RedisClient:
    """Redis 缓存客户端"""

    def __init__(self):
        self.settings = get_settings()
        self._client = None
        self._available = None  # 缓存可用性检查结果

    def _check_available(self) -> bool:
        """检查 Redis 是否可用（带超时）"""
        if self._available is not None:
            return self._available
        try:
            import socket
            sock = socket.create_connection(
                (self.settings.redis_host, self.settings.redis_port), timeout=0.5
            )
            sock.close()
            self._available = True
            return True
        except (socket.timeout, ConnectionRefusedError, OSError):
            self._available = False
            return False

    @property
    def client(self) -> redis.Redis:
        if self._client is None:
            self._client = redis.Redis(
                host=self.settings.redis_host,
                port=self.settings.redis_port,
                password=self.settings.redis_password or None,
                db=self.settings.redis_db,
                decode_responses=True,
                socket_connect_timeout=0.5,
                socket_timeout=0.5
            )
        return self._client

    def ping(self) -> bool:
        """测试连接"""
        if not self._check_available():
            return False
        try:
            return self.client.ping()
        except redis.ConnectionError:
            return False

    # Token 缓存
    def set_token(self, user_id: int, token: str, expire: int = 604800) -> bool:
        """缓存用户 Token，默认 7 天过期"""
        key = f"token:user:{user_id}"
        return self.client.setex(key, expire, token)

    def get_token(self, user_id: int) -> Optional[str]:
        """获取用户 Token"""
        key = f"token:user:{user_id}"
        return self.client.get(key)

    def delete_token(self, user_id: int) -> bool:
        """删除用户 Token（登出）"""
        key = f"token:user:{user_id}"
        return bool(self.client.delete(key))

    # 八字结果缓存
    def set_bazi_cache(self, profile_id: int, bazi_data: dict, expire: int = 86400) -> bool:
        """缓存八字计算结果，默认 1 天过期"""
        key = f"bazi:profile:{profile_id}"
        return self.client.setex(key, expire, json.dumps(bazi_data, ensure_ascii=False))

    def get_bazi_cache(self, profile_id: int) -> Optional[dict]:
        """获取八字缓存"""
        key = f"bazi:profile:{profile_id}"
        data = self.client.get(key)
        return json.loads(data) if data else None

    # 对话上下文缓存
    def set_chat_context(self, session_id: str, context: dict, expire: int = 3600) -> bool:
        """缓存对话上下文，默认 1 小时过期"""
        key = f"chat:context:{session_id}"
        return self.client.setex(key, expire, json.dumps(context, ensure_ascii=False))

    def get_chat_context(self, session_id: str) -> Optional[dict]:
        """获取对话上下文"""
        key = f"chat:context:{session_id}"
        data = self.client.get(key)
        return json.loads(data) if data else None

    def append_chat_history(self, session_id: str, role: str, content: str, max_messages: int = 20) -> bool:
        """追加对话历史到 Redis List"""
        key = f"chat:history:{session_id}"
        message = json.dumps({"role": role, "content": content}, ensure_ascii=False)
        self.client.lpush(key, message)
        self.client.ltrim(key, 0, max_messages - 1)
        self.client.expire(key, 86400)  # 1 天过期
        return True

    def get_chat_history(self, session_id: str, limit: int = 20) -> list:
        """获取对话历史"""
        key = f"chat:history:{session_id}"
        messages = self.client.lrange(key, 0, limit - 1)
        return [json.loads(m) for m in reversed(messages)]

    def clear_chat_history(self, session_id: str) -> bool:
        """清除对话历史"""
        key = f"chat:history:{session_id}"
        return bool(self.client.delete(key))

    # 通用缓存
    def set_cache(self, key: str, value: Any, expire: int = 3600) -> bool:
        """设置通用缓存"""
        return self.client.setex(key, expire, json.dumps(value, ensure_ascii=False))

    def get_cache(self, key: str) -> Optional[Any]:
        """获取通用缓存"""
        data = self.client.get(key)
        return json.loads(data) if data else None

    def delete_cache(self, key: str) -> bool:
        """删除缓存"""
        return bool(self.client.delete(key))


redis_client: RedisClient = None


def get_redis() -> RedisClient:
    global redis_client
    if redis_client is None:
        redis_client = RedisClient()
    return redis_client
