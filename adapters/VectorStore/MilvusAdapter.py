from pymilvus import (
    connections,
    has_collection,
    CollectionSchema,
    Collection,
    utility,
)

from logger import logger
from ports import VectorStore


class Milvus(VectorStore):
    def __init__(self, host: str, port: int) -> None:
        connections.connect(
            alias="default", 
            host=host, 
            port=port,
        )

    def has_collection(self, collection_name: str) -> bool:
        return has_collection(collection_name)
    
    def create_collection(
            self, 
            collection_name: str,
            collection_schema: CollectionSchema,
            shards_num: int = 2,
        ) -> Collection:

        return Collection(
            name=collection_name, 
            schema=collection_schema, 
            using='default', 
            shards_num=shards_num
        )
    
    def list_collections(self) -> list[str]:
        return utility.list_collections()

    

m = Milvus("localhost", 19530)
print(m.list_collections())