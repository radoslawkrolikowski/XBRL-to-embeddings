from pymilvus import (
    Milvus,
    connections,
    has_collection,
    CollectionSchema,
    Collection,
    utility,
)

from core.utils.logger import logger
from core.ports.vector_store import VectorStore
from core.models.filing import Filing


class Milvus(VectorStore):
    def __init__(self, host: str, port: int) -> None:
        # connections.connect(
        #     alias="default", 
        #     host=host, 
        #     port=port,
        # )
        self.client = Milvus(host, port)

    def has_collection(self, collection_name: str) -> bool:
        return self.client.has_collection(collection_name)
    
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
        return self.client.list_collections()

    def get_collection_for_filing(self, filing: Filing) -> Collection:
        collection_name = filing.cik
        partition_name = filing.year

        if not self.has_collection(collection_name):
            collection = self.create_collection(collection_name)
            # TODO create a partition
        else:
             _, collection = self.client.get_collection_info(collection_name)
            

        


m = Milvus("localhost", 19530)
print(m.list_collections())