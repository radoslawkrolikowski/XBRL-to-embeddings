import sys
sys.path.append("../..")

from pymilvus import (
    Index,
    connections,
    CollectionSchema,
    Collection,
    utility,
)

from typing import (
    Tuple,
)

from core.utils.logger import logger
from core.ports.vector_store import VectorStore
from core.models.filing import Filing
from core.models.collection_schema import schema

default_index_params = {
    "index_type": "DISKANN",
    "metric_type": "L2",
    "params": {"nlist": 1024}
}


class Milvus(VectorStore):
    def __init__(self, host: str, port: int) -> None:
        connections.connect(
            alias="default", 
            host=host, 
            port=port,
        )

    def __has_collection(self, collection_name: str) -> bool:
        return utility.has_collection(collection_name)
    
    def __create_collection(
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
    
    def __has_partition(self, collection: Collection, partition_name: str) -> bool:
        return collection.has_partition(partition_name)
    
    def __create_partition(self, collection: Collection, partition_name: str) -> None:
        collection.create_partition(partition_name)

    def create_index(self, collection_name: str, field_name: str, index_params: dict=None) -> None:
        if not index_params:
            index_params = default_index_params
        collection = Collection(collection_name)
        Index(collection, field_name, index_params)

    def list_collections(self) -> list[str]:
        return utility.list_collections()
    
    def get_collection_for_filing(self, filing: Filing) -> Tuple[str, str]:
        collection_name = "CIK" + filing.cik
        partition_name = filing.year

        if not self.__has_collection(collection_name):
            collection = self.__create_collection(collection_name, schema)
            self.__create_partition(collection, partition_name)
        else:
            collection = Collection(collection_name)

            if not self.__has_partition(collection, partition_name):
                self.__create_partition(collection, partition_name)

        return collection_name, partition_name
