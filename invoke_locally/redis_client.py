import redis

class RedisClient:
    def __init__(self, host: str, port: int = 6379) -> None:
        self.client = redis.Redis(
            host=host,
            port=port,
            decode_responses=True,
            password="eYVX7EwVmmxKPCDmwMtyKVge8oLd2t81"
        )
