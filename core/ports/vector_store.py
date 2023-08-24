from abc import ABC, abstractmethod
from pymilvus import Collection

from core.models.filing import Filing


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

    @abstractmethod
    def list_collections(self) -> list[str]:
        pass

    @abstractmethod
    def get_collection_for_filing(filing: Filing) -> Collection:
        "Gets or creates the collection and partition for a filing"
        pass