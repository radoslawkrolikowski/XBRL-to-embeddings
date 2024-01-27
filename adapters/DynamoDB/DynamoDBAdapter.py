import sys
sys.path.append("../..")

import logging
import boto3
from pytz import timezone
from datetime import datetime

from core.ports.nosql import NoSQL
from config.config import LOADED_MILVUS_COLLECTIONS_TABLE_NAME
from config.config import FILING_YEARS_TABLE_NAME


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

    def put_filing_year_for_collection(self, 
        collection_name: str, 
        partition_name: str
    ) -> None:

        year = str(partition_name).replace("Y", "")

        try:
            self.client.put_item(
                TableName=FILING_YEARS_TABLE_NAME,
                Item={
                    'Cik': {"S": collection_name},
                    'Year': {"S": year},
                },
            )
        except Exception as msg:
            logging.info("error adding year to FilingYears table: %s", msg)
