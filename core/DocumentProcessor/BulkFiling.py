import sys
sys.path.append("../..")

import json
import signal

from core.unstructured_v2.partition.html import partition_html
from core.ChunkProcessor.Chunk import Processor
from core.ports.embeddings import Model
from core.utils.cleaner import *
from core.ports.vector_store import VectorStore
from core.ports.bucket import Bucket
from core.models.filing import FilingVectorItem
from core.ports.nosql import NoSQL
from config.config import FILINGS_BUCKET_NAME, TEMP_LOGS_BUCKET
from core.utils.logger import logger
from adapters.Supabase.SupabaseAdapter import Supabase

from core.DocumentProcessor.Filing import FilingProcessor


class BulkFilingProcessor(FilingProcessor):
    def __init__(self,
            embedding_model: Model,
            vector_store: VectorStore,
            bucket: Bucket,
            supabase: Supabase|None,
            nosql: NoSQL|None,
            vector_store_text_compression: str|None,
        ) -> None:
        
        super().__init__(embedding_model, vector_store, bucket, supabase, nosql, vector_store_text_compression)

        signal.signal(signal.SIGINT, self.exit_gracefully)
        signal.signal(signal.SIGTERM, self.exit_gracefully)

        self.obj_keys_start_log = {}

    def run(self, cik: str, date_range: tuple[str|None], chunk_size=200):
        form_types = ["10-K", "10-Q", "DEF 14A"]
        exclude_files = ["Financial_Report.xlsx"]

        logger.info(f"Start processsing CIK: {cik}")

        collections_created: list = []
        ciks_years: dict = {}

        obj_keys = self.bucket.list_objects_for_cik(
            FILINGS_BUCKET_NAME,
            cik,
            form_types,
            exclude_files,
            date_range=date_range,
        )

        if not obj_keys:
            logger.info(f"No obj keys found in S3 for CIK: {cik}")
            return

        obj_keys_start_log, not_found_error = self.bucket.get_object(TEMP_LOGS_BUCKET, cik, ungzip=False)
        if not_found_error:
            obj_keys_start_index = 0
        else:
            obj_keys_start_log = json.loads(obj_keys_start_log)
            obj_keys_start_index = int(obj_keys_start_log.get('start_index', 0))


        for i in range(obj_keys_start_index, len(obj_keys)):

            logger.info(f"Progress processsing files [{i+1} / {len(obj_keys)}]")

            self.obj_keys_start_log['start_index'] = i
            self.last_cik = cik
            obj_key = obj_keys[i]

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
                # collections_created.append(collection_name)

                self.vector_store.create_index(
                    collection_name,
                    "embedding"
                )

            ciks_years.setdefault(collection_name, []).append(filing.year)

            chunk_processor = Processor()
            all_chunks = chunk_processor.run(data_chunks, max_words_in_chunk=chunk_size)

            logger.info(f"Filing divided into {len(all_chunks)} chunks")

            for chunk in all_chunks:

                chunk_text = chunk_processor.chunk_to_string(chunk)
                chunk_text = "passage: \n" + chunk_text
                
                embedding = self.embedding_model.get_embeddings(chunk_text)
                chunk_text = self.compress_text(chunk_text)
                filing_vector_item = FilingVectorItem(
                    embedding=embedding,
                    chunk_text=chunk_text,
                    year=int(filing.year),
                    form_type=filing.form_type,
                    obj_key=obj_key
                )
                self.insert_to_vector_store(
                    filing_vector_item,
                    collection_name,
                    partition_names[0]
                )

            logger.info(f"Inserted {len(all_chunks)} vectors into collection: " \
                        f"{collection_name}, partition: {partition_names[0]}")
            
        # for collection_name in collections_created:
        #     self.vector_store.create_index(
        #         collection_name,
        #         "embedding"
        #     )
        

        if self.supabase:
            cik_trimmed = filing.cik.replace("CIK", '').lstrip('0')
            company_details = self.cik_ticker_name_map.get(cik_trimmed, None)
            if not company_details:
                logger.warning("company details not inserted to Supabase, missing ticker and name for cik: %s", cik_trimmed)
            else:
                logger.info("adding CIK: %s to supabase company_names_embeddings table", cik_trimmed)
                self.supabase.insert("company_names_embeddings", {
                    "CIK": cik_trimmed,
                    "ticker": company_details['ticker'],
                    "name": company_details['name']
                })

        if self.nosql:
            self.insert_collection_year(ciks_years)

        self.bucket.delete_object(TEMP_LOGS_BUCKET, cik)

    def exit_gracefully(self, *args):
        logger.warning("SIGTERM received - exiting gracefully")
        self.bucket.put_object(TEMP_LOGS_BUCKET, self.last_cik, self.obj_keys_start_log)
        self.vector_store.disconnect()
        sys.exit(1)