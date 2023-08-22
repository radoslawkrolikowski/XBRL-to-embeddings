from abc import ABC, abstractmethod

class VectorStore(ABC):

    @abstractmethod
    def has_collection(collection_name: str) -> bool:
        pass

    @abstractmethod
    def create_collection(
            self, 
            collection_name: str,
            collection_schema,
            shards_num: int = 2,
        ):
        pass