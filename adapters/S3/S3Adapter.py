import sys
sys.path.append("../..")

import re
import boto3
import json
import botocore.exceptions
from typing import Tuple, Generator
from datetime import datetime, timedelta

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
    
    def list_objects(self, bucket_name: str, prefix: str, exlude_files: list[str] = []) -> list[str]:
        response = self.client.list_objects_v2(
            Bucket=bucket_name,
            Prefix=prefix,
            MaxKeys=1000,
        )

        obj_keys = []
    
        if not response.get("Contents", None):
            return []

        for item in response['Contents']:
            for file in exlude_files:
                if file not in item['Key'] and item['Key'] not in obj_keys:
                    obj_keys.append(item['Key'])

        return obj_keys
    

    def list_objects_for_cik(self,
        bucket_name: str,
        cik: str,
        form_types: list[str],
        exlude_files: list[str],
        date_range: tuple[str|None] = (None, None)
        ) -> list[str]:

        all_obj_keys = []
        for form_type in form_types:
            prefix = f"{form_type}/{cik}"
            obj_keys = self.list_objects(bucket_name, prefix, exlude_files)

            if date_range[0] or date_range[1]:
                for obj_key in obj_keys:
                    filing_date = re.findall("\/(\d{4}\/\d{1,2})\/", obj_key)
                    if len(filing_date) <= 0:
                        continue
                    
                    filing_date = datetime.strptime(filing_date[0], "%Y/%m")
                    start_date = datetime.strptime(date_range[0], "%Y-%m") if date_range[0] else datetime.now() - timedelta(days=365*30)
                    end_date = datetime.strptime(date_range[1], "%Y-%m") if date_range[1] else datetime.now() + timedelta(days=1)

                    if filing_date >= end_date or filing_date <= start_date:
                        continue

                    all_obj_keys.append(obj_key)

            else:
                all_obj_keys.extend(obj_keys)

        return all_obj_keys
    
    def put_object(self, bucket_name: str, obj_key: str, data: dict) -> None:
        self.client.put_object(
            Bucket=bucket_name,
            Body=json.dumps(data),
            Key=obj_key,
        )

    def delete_object(self, bucket_name: str, obj_key: str) -> None:
        self.client.delete_object(
            Bucket=bucket_name,
            Key=obj_key
        )
