from typing import (
    Union,
    Any,
)

from core.ports.command import Command
from core.ports.vector_store import VectorStore
from core.ports.bucket import Bucket
from core.DocumentProcessor.BulkFiling import BulkFilingProcessor
from core.Transformers import Embeddings


class BulkVectorizeAndInsertFiling(Command):
    def __init__(self, 
        embedding_model: Embeddings.Model,
        vector_store: VectorStore,
        bucket: Bucket,
        event: dict,          
    ) -> None:
        self.embedding_model = embedding_model
        self.vector_store = vector_store
        self.bucket = bucket
        self.event = event

    def execute(self) -> Union[None, Any]:
        cik = self.event['CIK']

        filing_processor = BulkFilingProcessor(self.embedding_model, self.vector_store, self.bucket)
        filing_processor.run(cik, chunk_size=200)