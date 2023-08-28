# Driver actors' ports
from abc import ABC, abstractmethod
from typing import (
    Union,
    Any,
)

from core.Transformers import Embeddings
from core.ports.vector_store import VectorStore
from core.ports.bucket import Bucket


class Command(ABC):
    @abstractmethod
    def __init__(self, 
        embedding_model: Embeddings.Model,
        vector_store: VectorStore,
        bucket: Bucket,
        event: dict,       
    ) -> None:
        pass

    @abstractmethod
    def execute(self) -> Union[None, Any]:
        pass