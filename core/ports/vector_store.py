from abc import ABC, abstractmethod

from torch import Tensor
from typing import (
    Tuple,
)

from core.models.filing import Filing


class VectorStore(ABC):

    @abstractmethod
    def get_or_create_collection(self, collection_name: str, partition_name: str) -> Tuple[str, str]:
        """Returns the collection and partition name, creates a collection
            and a partition if they do not exist.
        """
        pass

    @abstractmethod
    def list_collections(self) -> list[str]:
        pass

    @abstractmethod
    def insert(self, 
        embedding: Tensor,
        filing: Filing,
        collection_name: str,
        partition_name: str
    ) -> None:
        pass