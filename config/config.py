import os
from adapters.SSM.client import SSM
from dotenv import load_dotenv

load_dotenv()
ssm = SSM()

FILINGS_BUCKET_NAME = os.getenv("FILINGS_BUCKET_NAME", "sec-filings-xbrl-prod20230808172327610200000001")
LOADED_MILVUS_COLLECTIONS_TABLE_NAME = os.getenv("LOADED_MILVUS_COLLECTIONS_TABLE_NAME", "LoadedMilvusCollections")

MILVUS_NODE_PORT = ssm.get_parameter('MILVUS_NODE_PORT')