from typing import (
    Union,
    Any,
)

print("Importing Command in VectorizeAndInsertFiling")
from core.ports.command import Command
print("Importing VectorStore in VectorizeAndInsertFiling")
from core.ports.vector_store import VectorStore
print("Importing Bucket in VectorizeAndInsertFiling")
from core.ports.bucket import Bucket
print("Importing FilingProcessor in VectorizeAndInsertFiling")
from core.DocumentProcessor.Filing import FilingProcessor
print("Importing Model in VectorizeAndInsertFiling")
from core.Transformers.Embeddings import Model
print("Model imported in VectorizeAndInsertFiling")

class VectorizeAndInsertFiling(Command):
    def __init__(self, 
        embedding_model: Model,
        vector_store: VectorStore,
        bucket: Bucket,
        event: dict,          
    ) -> None:
        self.embedding_model = embedding_model
        self.vector_store = vector_store
        self.bucket = bucket
        self.event = event

    def execute(self) -> Union[None, Any]:
        obj_keys = self.event['obj_keys']
        vector_store_text_compression = self.event.get("vector_store_text_compression", None)

        filing_processor = FilingProcessor(self.embedding_model, self.vector_store, self.bucket, vector_store_text_compression)
        filing_processor.run(obj_keys, chunk_size=200)