import os
TRANSFORMERS_DIR = "/tmp/transformer_models"
os.environ['TRANSFORMERS_CACHE'] = TRANSFORMERS_DIR

from core.Transformers import Embeddings
from core.models.command_deps import CommandDepsContainer
from core.Command.CommandFactory import create_command
from config.config import MILVUS_NODE_PORT, QUEUE_URL
from core.utils.event_ecs import create_event

import boto3
sqs = boto3.client('sqs')

# Embeddings.copy_model_to_temp_dir()
# embedding_model = Embeddings.Model("/tmp/transformer_models")
embedding_model = Embeddings.Model("./transformer_models/e5-small-v2")


from adapters.Milvus.MilvusAdapter import Milvus
from adapters.S3.S3Adapter import S3

# vector_store = Milvus("node-private-ip.k8s-dev.xyz", int(MILVUS_NODE_PORT))
vector_store = None
bucket = S3()

command_deps = CommandDepsContainer()
command_deps.embedding_model = embedding_model
command_deps.vector_store = vector_store
command_deps.bucket = bucket

no_messages_counter = 0

while True:

    response = sqs.receive_message(
        QueueUrl=QUEUE_URL, MaxNumberOfMessages=10, WaitTimeSeconds=20
    )

    print("Got %d messages", len(response.get('Messages', [])))

    if not response.get('Messages', None):
        if no_messages_counter > 10:
            break

        no_messages_counter += 1

    for message in response["Messages"]:
        message_body = message["Body"]

        import time
        print("Sleeping ...")
        time.sleep(20)

        # event = create_event(message_body)

        # command = create_command(
        #     event,
        #     command_deps,
        # )

        # command.execute()


        print("Deleting message")

        sqs.delete_message(
            QueueUrl=QUEUE_URL, ReceiptHandle=message["ReceiptHandle"]
        )






# ----------- TEST ----------- #
# event = {'obj_keys': ['10-K/0000001750/2018/07/a2236183z10-k.htm.gz'], 'vector_store_text_compression': "gzip"}
# lambda_handler(event, None)

# event = {"question": "What are the customers of the company products?", 'vector_store_text_compression': "gzip",
#          "cik": "CIK0000001750", "year": 2018}
# results = lambda_handler(event, None)
# print(results)

# event = {'CIK': '0000001800', 'vector_store_text_compression': "gzip", "start_date": "2018-01", "end_date": "2019-04"}
# lambda_handler(event, None)