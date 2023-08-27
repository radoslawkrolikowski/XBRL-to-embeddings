import sys
sys.path.append("../..")


import boto3
import botocore.exceptions
from typing import Tuple

import gzip

from core.ports.bucket import Bucket
from core.utils.logger import logger
from core.models.filing import Filing


class S3(Bucket):
    def __init__(self) -> None:
        self.client = boto3.client('s3')

    def get_object(self, bucket_name: str, obj_key: str, ungzip: bool = True) -> Tuple[str, FileNotFoundError|None]:
        try:
            response = self.client.get_object(Bucket=bucket_name, Key=obj_key)
        except botocore.exceptions.ClientError as ex:
            logger.error(f"S3 get object error: {ex.response['Error']['Code']}, for bucket/key: {bucket_name}/{obj_key}")
            return "", FileNotFoundError
        
        if ungzip:
            return gzip.decompress(response['Body'].read()).decode('utf-8'), None

        return response['Body'].read().decode('utf-8'), None
    
    def get_filing(self, bucket_name: str, obj_key: str, ungzip: bool = True) -> Tuple[Filing|None, FileNotFoundError|None]:
        data, err = self.get_object(bucket_name, obj_key)
        if err == FileNotFoundError:
            return None, FileNotFoundError
        
        form_type, cik, year, month, _ = obj_key.split("/")

        return Filing(
            data=data,
            form_type=form_type,
            cik=cik,
            year=year,
            month=month,
            obj_key=obj_key,
        ), None
    