from abc import ABC, abstractmethod

from typing import (
    Tuple,
)

from core.models.filing import Filing


class VectorStore(ABC):

    @abstractmethod
    def get_collection_for_filing(self, filing: Filing) -> Tuple[str, str]:
        """Returns the collection and partition name, creates a collection
            and a partition if they do not exist.
        """
        pass

    @abstractmethod
    def list_collections(self) -> list[str]:
        pass