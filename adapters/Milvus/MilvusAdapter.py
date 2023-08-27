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
    Dict,
)

from core.utils.logger import logger
from core.ports.vector_store import VectorStore
from core.models.filing import FilingVectorItem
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

        self.__collection_cache: Dict[str, Collection] = {}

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

    def __add_to_collection_cache(self, collection_name: str, collection: Collection) -> None:
        self.__collection_cache[collection_name] = collection

    def __get_collection_from_cache(self, collection_name: str) -> Collection:
        return self.__collection_cache[collection_name]
    
    def __remove_collection_from_cache(self, collection_name: str) -> Collection:
        del self.__collection_cache[collection_name]

    def create_index(self, collection_name: str, field_name: str, index_params: dict=None) -> None:
        if not index_params:
            index_params = default_index_params
        collection = Collection(collection_name)
        Index(collection, field_name, index_params)
        logger.info(f"Created index for field {field_name} in {collection_name} collection")

    def list_collections(self) -> list[str]:
        return utility.list_collections()
    
    def get_or_create_collection(self, collection_name: str, partition_name: str) -> Tuple[str, str]:
        # TODO - return boolean indicating whether colleciton was created
        # then use it after insert, when creating new index or flushing

        if not self.__has_collection(collection_name):
            collection = self.__create_collection(collection_name, schema)
            self.__create_partition(collection, partition_name)
            logger.info(f"Created {collection_name} collection and {partition_name} partition")
        else:
            collection = Collection(collection_name)

            if not self.__has_partition(collection, partition_name):
                self.__create_partition(collection, partition_name)

        self.__add_to_collection_cache(collection_name, collection)

        return collection_name, partition_name
    
    def insert(self, 
        filing_vector_item: FilingVectorItem,
        collection_name: str,
        partition_name: str
    ) -> None:
        
        collection = self.__get_collection_from_cache(collection_name)
        collection.insert(
            filing_vector_item.to_list(),
            partition_name=partition_name,
        )