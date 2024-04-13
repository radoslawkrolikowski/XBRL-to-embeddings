import os
TRANSFORMERS_DIR = "/tmp/transformer_models"
os.environ['TRANSFORMERS_CACHE'] = TRANSFORMERS_DIR

from config.config import EMBEDDING_MODEL
if EMBEDDING_MODEL == "e5-small-v2":
    from core.Transformers.Embeddings import E5SmallV2 as Model
elif EMBEDDING_MODEL == "bge-small-en-v1.5":
    from core.Transformers.Embeddings import BgeSMallEnV15 as Model
else:
    print("Model not supported")
    exit(1)

from core.models.command_deps import CommandDepsContainer
from core.Command.CommandFactory import create_command
from config.config import MILVUS_NODE_PORT, QUEUE_URL, EMBEDDING_MODEL
from core.utils.event_ecs import create_event
from adapters.SSM.client import SSM
from adapters.Supabase.SupabaseAdapter import Supabase

import logging
import json
import boto3
sqs = boto3.client('sqs')

embedding_model = Model(f"./transformer_models/{EMBEDDING_MODEL}")

from adapters.Milvus.MilvusAdapter import Milvus
from adapters.S3.S3Adapter import S3
from adapters.DynamoDB.DynamoDBAdapter import DynamoDBAdapter

# vector_store = Milvus("node-private-ip.k8s-dev.xyz", int(MILVUS_NODE_PORT))
vector_store = Milvus("34.203.209.90", 32650)
nosql = DynamoDBAdapter()
bucket = S3()

ssm = SSM()
__supabase_api_key = ssm.get_parameter("SUPABASE_API_KEY", with_decryption=True)

supabase = Supabase(__supabase_api_key)

command_deps = CommandDepsContainer()
command_deps.embedding_model = embedding_model
command_deps.vector_store = vector_store
command_deps.bucket = bucket
command_deps.supabase = supabase
command_deps.nosql = nosql

no_messages_counter = 0
no_messages_threshold = 30

while True:

    response = sqs.receive_message(
        QueueUrl=QUEUE_URL, MaxNumberOfMessages=10, WaitTimeSeconds=20
    )

    messages = response.get('Messages', [])

    if not messages:
        if no_messages_counter > no_messages_threshold:
            logging.info("No more messages. Stopping the app ...")
            break

        no_messages_counter += 1

    logging.info("%d messages received on attempt: [ %d / %d ]", len(messages), no_messages_counter, no_messages_threshold)

    for i, message in enumerate(messages):
        logging.info("Start processing message: [ %d / %d ]", i+1, len(messages))

        message_body = message["Body"]
        message_json = json.loads(message_body)
        receipt_handle = message['ReceiptHandle']

        if message_json.get("CIK", None):
            sqs.change_message_visibility(
                QueueUrl=QUEUE_URL,
                ReceiptHandle=receipt_handle,
                VisibilityTimeout=60*60*1
            )

        event = create_event(message_json)

        command = create_command(
            event,
            command_deps,
        )

        command.execute()

        sqs.delete_message(
            QueueUrl=QUEUE_URL, ReceiptHandle=receipt_handle
        )

        logging.info("Processing of message [ %d / %d ] finished", i+1, len(messages))





# ----------- TEST ----------- #
# event = {"obj_keys": ["10-K/0000001750/2018/07/a2236183z10-k.htm.gz"], "vector_store_text_compression": "gzip"}
# lambda_handler(event, None)

# event = {"question": "What are the customers of the company products?", 'vector_store_text_compression': "gzip",
#          "cik": "CIK0000001750", "year": 2018}
# results = lambda_handler(event, None)
# print(results)

# event = {'CIK': '0000001800', 'vector_store_text_compression': "gzip", "start_date": "2018-01", "end_date": "2019-04"}
# lambda_handler(event, None)