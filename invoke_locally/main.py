import sys
sys.path.append("..")

from core.Transformers import Embeddings
from core.models.command_deps import CommandDepsContainer
from adapters.Milvus.MilvusAdapter import Milvus
from adapters.S3.S3Adapter import S3
from core.Command.CommandFactory import create_command

import json

from redis_client import RedisClient


embedding_model = Embeddings.Model(model_name='intfloat/e5-small-v2')
vector_store = Milvus("localhost", 19530)
bucket = S3()

redis = RedisClient(host="127.0.0.1", port=6379)


def lambda_handler(event, context):

    command_deps = CommandDepsContainer()
    command_deps.embedding_model = embedding_model
    command_deps.vector_store = vector_store
    command_deps.bucket = bucket

    command = create_command(
        event,
        command_deps,
    )

    result = command.execute()

    if result:
        return result


event = {"question": "What are the risks associated with the business?", 'vector_store_text_compression': "gzip",
         "cik": "CIK0000001750", "years": [2018]}

results = lambda_handler(event, None)

redis.client.publish("qa", json.dumps(results))

