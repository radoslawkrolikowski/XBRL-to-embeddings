from abc import ABC, abstractmethod


class NoSQL(ABC):
    @abstractmethod
    def put_loaded_milvus_collection_log(self, collection_name: str, partition_name: str) -> None:
        pass

    @abstractmethod
    def put_filing_year_for_collection(self, collection_name: str, partition_name: str) -> None:
        pass
    
