import os
from dotenv import load_dotenv

load_dotenv()

# FILINGS_BUCKET_NAME = os.getenv("FILINGS_BUCKET_NAME", "sec-filings-xbrl-prod20230808172327610200000001")
FILINGS_BUCKET_NAME = os.getenv("FILINGS_BUCKET_NAME", "sec-filings-xbrl-dev20230712203329631800000001")

LOADED_MILVUS_COLLECTIONS_TABLE_NAME = os.getenv("LOADED_MILVUS_COLLECTIONS_TABLE_NAME", "LoadedMilvusCollections")
MILVUS_NODE_PORT = os.getenv('MILVUS_NODE_PORT', '')
QUEUE_URL = os.getenv('QUEUE_URL', '')
TEMP_LOGS_BUCKET = os.getenv("TEMP_LOGS_BUCKET", "temp-logs-dev20231110180149614900000001")