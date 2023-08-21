from pymilvus import (
    connections,
)

from logger import logger
from ports import VectorStore


class Milvus(VectorStore):
    def __init__(self, host: str, port: int) -> None:
        pass

    def create_collection(collection_name: str) -> bool:
        pass