import sys
sys.path.append("../..")

import boto3
print("boto3 imported")
from pytz import timezone
print("pytz imported")
from datetime import datetime
print("datetime imported")

from core.ports.nosql import NoSQL
from config.config import LOADED_MILVUS_COLLECTIONS_TABLE_NAME


class DynamoDBAdapter(NoSQL):
    def __init__(self) -> None:
        self.client = boto3.client("dynamodb")

    def put_loaded_milvus_collection_log(self,
            collection_name: str,
            partition_name: str,
        ) -> None:

        cik_year = f"{collection_name}/{partition_name}"
        created_at = datetime.now(timezone('US/Eastern'))
        created_at = created_at.isoformat()
        
        self.client.put_item(
            TableName=LOADED_MILVUS_COLLECTIONS_TABLE_NAME,
            Item={
                "CikYear": {"S": cik_year},
                "CreatedAt": {"S": created_at},
            }
        )

