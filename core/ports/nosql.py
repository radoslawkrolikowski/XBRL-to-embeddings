from abc import ABC, abstractmethod


class NoSQL(ABC):
    @abstractmethod
    def put_loaded_milvus_collection_log(self, collection_name: str, partition_name: str) -> None:
        pass