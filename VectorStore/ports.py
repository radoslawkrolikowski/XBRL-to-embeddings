from abc import ABC, abstractmethod

class VectorStore(ABC):

    @abstractmethod
    def create_collection(collection_name: str) -> bool:
        pass