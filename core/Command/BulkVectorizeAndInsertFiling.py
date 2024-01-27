from typing import (
    Union,
    Any,
)

from core.ports.command import Command
from core.ports.vector_store import VectorStore
from core.ports.bucket import Bucket
from core.ports.nosql import NoSQL
from core.DocumentProcessor.BulkFiling import BulkFilingProcessor
from core.ports.embeddings import Model
from adapters.Supabase.SupabaseAdapter import Supabase


class BulkVectorizeAndInsertFiling(Command):
    def __init__(self, 
        embedding_model: Model,
        vector_store: VectorStore,
        bucket: Bucket,
        supabase: Supabase|None,
        nosql: NoSQL|None,
        event: dict,          
    ) -> None:
        self.embedding_model = embedding_model
        self.vector_store = vector_store
        self.bucket = bucket
        self.supabase = supabase
        self.nosql = nosql
        self.event = event

    def execute(self) -> Union[None, Any]:
        cik = self.event['CIK']
        date_range = (
            self.event.get('start_date', None),
            self.event.get('end_date', None)
        )        

        vector_store_text_compression = self.event.get("vector_store_text_compression", "gzip")

        filing_processor = BulkFilingProcessor(self.embedding_model, self.vector_store, self.bucket, self.supabase, self.nosql, vector_store_text_compression)
        filing_processor.run(cik, date_range, chunk_size=200)