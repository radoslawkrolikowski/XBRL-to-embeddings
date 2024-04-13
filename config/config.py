import os
from dotenv import load_dotenv

load_dotenv()

FILINGS_BUCKET_NAME = os.getenv("FILINGS_BUCKET_NAME", "sec-filings-xbrl-prod20230808172327610200000001")
# FILINGS_BUCKET_NAME = os.getenv("FILINGS_BUCKET_NAME", "sec-filings-xbrl-dev20230712203329631800000001")
LOADED_MILVUS_COLLECTIONS_TABLE_NAME = os.getenv("LOADED_MILVUS_COLLECTIONS_TABLE_NAME", "LoadedMilvusCollections")
FILING_YEARS_TABLE_NAME = os.getenv("FILING_YEARS_TABLE_NAME", "FilingYears")

QUEUE_URL = os.getenv('QUEUE_URL', 'filings-obj-keys-dev')
TEMP_LOGS_BUCKET = os.getenv("TEMP_LOGS_BUCKET", "temp-logs-dev20231110180149614900000001")

SUPABASE_URL = os.getenv('SUPABASE_URL', 'https://ngvempnmkehnnpygbzet.supabase.co')

MILVUS_NODE_PORT = os.getenv('MILVUS_NODE_PORT', '')

ADD_PASSAGE_INSTRUCTION_TO_FILING_CHUNK=True
EMBEDDING_MODEL="e5-small-v2"

DISABLE_VECTOR_STORE_COMPRESSION=True
