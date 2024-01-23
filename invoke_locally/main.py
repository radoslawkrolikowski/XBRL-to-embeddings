import sys
sys.path.append("..")

from config.config import EMBEDDING_MODEL
if EMBEDDING_MODEL == "e5-small-v2":
    from core.Transformers.Embeddings import E5SmallV2 as Model
elif EMBEDDING_MODEL == "bge-small-en-v1.5":
    from core.Transformers.Embeddings import BgeSMallEnV15 as Model
else:
    print("Model not supported")
    exit(1)

from core.models.command_deps import CommandDepsContainer
from adapters.Milvus.MilvusAdapter import Milvus
from adapters.S3.S3Adapter import S3
from core.Command.CommandFactory import create_command

import json

from redis_client import RedisClient


embedding_model = Model(f"../transformer_models/{EMBEDDING_MODEL}")
vector_store = Milvus("localhost", 19530)
bucket = S3()

redis = RedisClient(host="127.0.0.1", port=6379)


def lambda_handler(event, context):

    command_deps = CommandDepsContainer()
    command_deps.embedding_model = embedding_model
    command_deps.vector_store = vector_store
    command_deps.bucket = bucket
    command_deps.supabase = None

    command = create_command(
        event,
        command_deps,
    )

    result = command.execute()

    if result:
        return result


# event = {'obj_keys': ['10-K/0000001750/2018/07/a2236183z10-k.htm.gz'], 'vector_store_text_compression': "gzip"}

event = {"question": "What are the risks in aviation industry", 'vector_store_text_compression': "gzip",
         "question_cik": "CIK0000001750", "years": [2018], 'build_prompt': True}

results = lambda_handler(event, None)
print(results)

# redis.client.publish("qa", json.dumps(results))

