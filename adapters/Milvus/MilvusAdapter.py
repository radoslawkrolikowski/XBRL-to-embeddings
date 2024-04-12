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
from core.models.question import QuestionVectorItem
from core.models.collection_schema import schema
from adapters.DynamoDB.DynamoDBAdapter import DynamoDBAdapter

default_index_params = {
    "index_type": "DISKANN",
    "metric_type": "L2",
    "params": {"nlist": 1024}
}

default_search_params = {"metric_type": "L2"}

dynamo_db = DynamoDBAdapter()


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
        collection = self.__get_collection_from_cache(collection_name)
        Index(collection, field_name, index_params)
        logger.info(f"Created index for field {field_name} in {collection_name} collection")

    def list_collections(self) -> list[str]:
        return utility.list_collections()
    
    def get_or_create_collection(self, collection_name: str, partition_names: list[str]) -> Tuple[str, list[str], bool]:
        collection_created = False

        if not self.__has_collection(collection_name):
            collection = self.__create_collection(collection_name, schema)
            for partition_name in partition_names:
                self.__create_partition(collection, partition_name)
            logger.info(f"Created {collection_name} collection and {partition_name} partition")
            collection_created = True
        else:
            collection = Collection(collection_name)

            for partition_name in partition_names:
                if not self.__has_partition(collection, partition_name):
                    self.__create_partition(collection, partition_name)

        self.__add_to_collection_cache(collection_name, collection)

        return collection_name, partition_names, collection_created
    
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

    def search(self, question_vector_item: QuestionVectorItem, top_k: int, search_params: dict=None) -> list[str]:
        if not search_params:
            search_params = default_search_params

        collection = self.__get_collection_from_cache(question_vector_item.collection_name)

        logger.info(f"Loading the partition {question_vector_item.partition_names}" +
                    f", of a collection {question_vector_item.collection_name}")
        collection.load(partition_names=question_vector_item.partition_names)

        for partition_name in question_vector_item.partition_names:
            dynamo_db.put_loaded_milvus_collection_log(
                collection_name=question_vector_item.collection_name,
                partition_name=partition_name,
            )

        logger.info(f"Inserted loaded parition log for collection: {question_vector_item.collection_name},"
                    + f"paritions: {question_vector_item.partition_names}")

        results = collection.search(
            data=question_vector_item.embedding, 
            anns_field=question_vector_item.field, 
            param=search_params, 
            limit=top_k, 
            output_fields=question_vector_item.output_fields, 
            consistency_level="Eventually",
            partition_names=question_vector_item.partition_names,
        )

        try:
            collection.release()
        except Exception as err:
            logger.warning(f"Could not release the collection: {question_vector_item.collection_name}, error: {err}")

        logger.info(f"Collection: {question_vector_item.collection_name}, has been released")

        docs, obj_keys = [],[]

        for hits in results:
            for hit in hits:
                docs.append(hit.entity.get("chunk_text"))
                obj_keys.append(hit.entity.get("obj_key"))
                
        return {
            'docs': docs,
            'obj_keys': obj_keys
        }

        # return [hit.entity.get("chunk_text") for hits in results for hit in hits]

         
    def disconnect(self) -> None:
        connections.disconnect("default")