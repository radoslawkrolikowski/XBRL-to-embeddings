from typing import (
    Union,
    Any,
)

from core.ports.command import Command
from core.ports.vector_store import VectorStore
from core.ports.bucket import Bucket
from core.DocumentProcessor.Filing import FilingProcessor
from core.Transformers import Embeddings
from config.config import FILINGS_BUCKET_NAME
from core.utils.logger import logger


class VectorizeAndInsertFiling(Command):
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
        obj_key = self.event['obj_key']
        logger.info(f"Start processsing file: {obj_key}")

        filing, err = self.bucket.get_filing(FILINGS_BUCKET_NAME, obj_key)
        if err == FileNotFoundError:
            raise FileNotFoundError(f"{obj_key} file not found in {FILINGS_BUCKET_NAME}")

        filing_processor = FilingProcessor(self.embedding_model, self.vector_store)
        filing_processor.run(filing, chunk_size=200)