import sys
sys.path.append("../..")

from core.unstructured_v2.partition.html import partition_html
from core.ChunkProcessor.Chunk import Processor
from core.Transformers import Embeddings
from core.utils.cleaner import *
from core.ports.vector_store import VectorStore
from core.ports.bucket import Bucket
from core.models.filing import FilingVectorItem
from config.config import FILINGS_BUCKET_NAME
from core.utils.logger import logger

from core.DocumentProcessor.Filing import FilingProcessor


class BulkFilingProcessor(FilingProcessor):
    def __init__(self, 
            embedding_model: Embeddings.Model,
            vector_store: VectorStore,
            bucket: Bucket,
            vector_store_text_compression: str|None,
        ) -> None:
        
        super().__init__(embedding_model, vector_store, bucket, vector_store_text_compression)

    def run(self, cik: str, date_range: tuple[str|None], chunk_size=200):
        form_types = ["10-K", "10-Q", "8-K", "DEF 14A"]
        exclude_files = ["Financial_Report.xlsx"]

        logger.info(f"Start processsing CIK: {cik}")

        collections_created: list = []

        obj_keys = self.bucket.list_objects_for_cik(
            FILINGS_BUCKET_NAME,
            cik,
            form_types,
            exclude_files,
            date_range=date_range,
        )

        for i, obj_key in enumerate(obj_keys):

            logger.info(f"Progress processsing files [{i} / {len(obj_keys)}]")

            filing, err = self.bucket.get_filing(FILINGS_BUCKET_NAME, obj_key)
            if err == FileNotFoundError:
                raise FileNotFoundError(f"{obj_key} file not found in {FILINGS_BUCKET_NAME}")

            data = self.clean_data(filing.data)
            data_chunks = partition_html(text=data)

            collection_name = "CIK" + filing.cik
            partition_names = ["Y" + filing.year]
            _, _, collection_created = self.vector_store.get_or_create_collection(
                collection_name, 
                partition_names,
            )

            if collection_created:
                collections_created.append(collection_name)

            chunk_processor = Processor()
            all_chunks = chunk_processor.run(data_chunks, max_words_in_chunk=chunk_size)

            logger.info(f"Filing divided into {len(all_chunks)} chunks")

            for chunk in all_chunks:

                chunk_text = chunk_processor.chunk_to_string(chunk)
                embedding = self.embedding_model.get_embeddings(chunk_text)
                chunk_text = self.compress_text(chunk_text)
                filing_vector_item = FilingVectorItem(
                    embedding=embedding,
                    chunk_text=chunk_text,
                    year=int(filing.year),
                    form_type=filing.form_type,
                )
                self.insert_to_vector_store(
                    filing_vector_item,
                    collection_name,
                    partition_names[0]
                )

            logger.info(f"Inserted {len(all_chunks)} vectors into collection: " \
                        f"{collection_name}, partition: {partition_names[0]}")
            
        for collection_name in collections_created:
            self.vector_store.create_index(
                collection_name,
                "embedding"
            )

        # TODO flush otherwise ?
