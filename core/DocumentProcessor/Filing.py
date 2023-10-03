import sys
sys.path.append("../..")

print("Importing partition_html in Filing")
from core.unstructured_v2.partition.html import partition_html
print("Importing Processor in Filing")
from core.ChunkProcessor.Chunk import Processor
print("Importing Model in Filing")
from core.Transformers.Embeddings import Model
print("Importing cleaner in Filing")
from core.utils.cleaner import *
print("Importing VectorStore in Filing")
from core.ports.vector_store import VectorStore
print("Importing Bucket in Filing")
from core.ports.bucket import Bucket
print("Importing FilingVectorItem in Filing")
from core.models.filing import FilingVectorItem
print("Importing FILINGS_BUCKET_NAME in Filing")
from config.config import FILINGS_BUCKET_NAME
from core.utils.logger import logger
print("logger imported in Filing")

import gzip
print("gzip imported in Filing")

class FilingProcessor:
    def __init__(self, 
            embedding_model: Model,
            vector_store: VectorStore,
            bucket: Bucket,
            vector_store_text_compression: str|None,
        ) -> None:
        
        self.embedding_model = embedding_model
        self.vector_store = vector_store
        self.bucket = bucket
        self.vector_store_text_compression = vector_store_text_compression

    def run(self, obj_keys: list[str], chunk_size=200):
        collections_created: list = []

        for obj_key in obj_keys:
            logger.info(f"Start processsing file: {obj_key}")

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

    def clean_data(self, data: str) -> str:
        data = remove_tables(data)
        data = remove_new_lines_followed_by_spaces(data)
        data = remove_spaces(data)
        data = remove_special_characters(data)
        return data

    def insert_to_vector_store(self, 
        filing_vector_item: FilingVectorItem,
        collection_name: str,
        partition_name: str
    ) -> None:
        self.vector_store.insert(        
            filing_vector_item,
            collection_name,
            partition_name
        )

    def compress_text(self, text: str) -> str:
        if self.vector_store_text_compression == "gzip":
            return str(gzip.compress(text.encode(), compresslevel=6))
        
        return text