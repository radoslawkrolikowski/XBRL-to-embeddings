import sys
sys.path.append("../..")

import pathlib

from core.unstructured_v2.partition.html import partition_html
from core.ChunkProcessor.Chunk import Processor
from core.ports.embeddings import Model
from core.utils.cleaner import *
from core.ports.vector_store import VectorStore
from core.ports.bucket import Bucket
from core.ports.nosql import NoSQL
from core.models.filing import FilingVectorItem
from config.config import FILINGS_BUCKET_NAME, ADD_PASSAGE_INSTRUCTION_TO_FILING_CHUNK
from core.utils.logger import logger
from adapters.Supabase.SupabaseAdapter import Supabase
from core.DocumentProcessor.utils import get_cik_ticker_name_map, get_allowed_ciks

import gzip
import zlib


class FilingProcessor:
    def __init__(self, 
            embedding_model: Model,
            vector_store: VectorStore,
            bucket: Bucket,
            supabase: Supabase|None,
            nosql: NoSQL|None,
            vector_store_text_compression: str|None,
        ) -> None:
        
        self.embedding_model = embedding_model
        self.vector_store = vector_store
        self.bucket = bucket
        self.supabase = supabase
        self.nosql = nosql
        self.vector_store_text_compression = vector_store_text_compression

        self.cik_ticker_name_map = None

        if self.supabase:
            dir = pathlib.Path(__file__).resolve().as_posix()
            files_dir_path =  "/".join(dir.split("/")[:-1]) + "/data/"
            self.cik_ticker_name_map = get_cik_ticker_name_map(files_dir_path + "company_tickers.json")

        self.allowed_ciks = get_allowed_ciks(files_dir_path + "snp500-v2.csv")

    def run(self, obj_keys: list[str], chunk_size=200):
        collections_created: list = []
        existing_collections: list = []
        ciks_years: dict = {}

        unique_ciks: list = []

        for obj_key in obj_keys:
            logger.info(f"Start processsing file: {obj_key}")

            filing, err = self.bucket.get_filing(FILINGS_BUCKET_NAME, obj_key)
            if err == FileNotFoundError:
                raise FileNotFoundError(f"{obj_key} file not found in {FILINGS_BUCKET_NAME}")
            
            # Limit embeddings to only CIKs in snp500-v2.csv file !!!
            if filing.cik not in self.allowed_ciks:
                logger.info(f"Skipping CIK: {filing.cik}, not in snp500-v2.csv file")
                continue

            data = self.clean_data(filing.data)
            data_chunks = partition_html(text=data)

            collection_name = "CIK" + filing.cik
            partition_names = ["Y" + filing.year]
            _, _, collection_created = self.vector_store.get_or_create_collection(
                collection_name, 
                partition_names,
            )

            if collection_created:
                self.vector_store.create_index(
                    collection_name,
                    "embedding"
            )

            ciks_years.setdefault(collection_name, []).append(filing.year)

            if collection_created:
                collections_created.append(collection_name)
            else:
                existing_collections.append(collection_name)

            chunk_processor = Processor()
            all_chunks = chunk_processor.run(data_chunks, max_words_in_chunk=chunk_size)

            logger.info(f"Filing divided into {len(all_chunks)} chunks")

            for chunk in all_chunks:

                chunk_text = chunk_processor.chunk_to_string(chunk)
                if ADD_PASSAGE_INSTRUCTION_TO_FILING_CHUNK:
                    chunk_text = "passage: " + chunk_text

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
            
            cik = filing.cik.replace("CIK", '').lstrip('0')
            if cik not in unique_ciks:
                unique_ciks.append(cik)

        # for collection_name in existing_collections:
            # FLUSH ?
            # pass

        if self.supabase:
            self.insert_company_name_to_supabase(unique_ciks)

        if self.nosql:
            self.insert_collection_year(ciks_years)

    def insert_collection_year(self, ciks_years):
        for cik, years in ciks_years.items():
            for year in years:
                logger.info("Adding %s:%s cik:year to FilingYears table", cik, year)
                self.nosql.put_filing_year_for_collection(cik, year)

    def insert_company_name_to_supabase(self, unique_ciks):
        for cik in unique_ciks:
            company_details = self.cik_ticker_name_map.get(cik, None)
            if not company_details:
                logger.warning("company details not inserted to Supabase, missing ticker and name for cik: %s", cik)
                continue

            logger.info("adding CIK: %s to supabase company_names_embeddings table", cik)
            self.supabase.insert("company_names_embeddings", {
                    "CIK": cik,
                    "ticker": company_details['ticker'],
                    "name": company_details['name']
                })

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
