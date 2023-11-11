from abc import ABC, abstractmethod

from typing import (
    Tuple,
)

from core.models.filing import FilingVectorItem
from core.models.question import QuestionVectorItem


class VectorStore(ABC):

    @abstractmethod
    def get_or_create_collection(self, collection_name: str, partition_names: list[str]) -> Tuple[str, list[str], bool]:
        """Returns the collection, partition name, and boolean indicating whether the collection was created.
           It creates a collection and a partition if they do not exist.
        """
        pass

    @abstractmethod
    def list_collections(self) -> list[str]:
        pass

    @abstractmethod
    def insert(self, 
        filing_vector_item: FilingVectorItem,
        collection_name: str,
        partition_name: str
    ) -> None:
        pass

    @abstractmethod
    def create_index(self, collection_name: str, field_name: str, index_params: dict=None) -> None:
        pass

    @abstractmethod
    def search(self, question_vector_item: QuestionVectorItem, top_k: int) -> list[str]:
        pass

    @abstractmethod
    def disconnect(self) -> None:
        pass