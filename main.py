import os
TRANSFORMERS_DIR = "/tmp/transformer_models"
os.environ['TRANSFORMERS_CACHE'] = TRANSFORMERS_DIR

print("MILVUS NODE PORT VAR:")
print(os.getenv('MILVUS_NODE_PORT', None))

from core.Transformers import Embeddings
print("Embeddings imported")
from core.models.command_deps import CommandDepsContainer
print("CommandDepsContainer imported")

from core.Command.CommandFactory import create_command
print("create_command imported")
from config.config import MILVUS_NODE_PORT
print("config imported")

print("COPY MODEL")
Embeddings.copy_model_to_temp_dir()
print("LOADING MODEL")
embedding_model = Embeddings.Model("/tmp/transformer_models")
print("MODEL LOADED")


def lambda_handler(event, context):
    from adapters.Milvus.MilvusAdapter import Milvus
    print("Milvus imported")
    from adapters.S3.S3Adapter import S3
    print("S3 imported")
    print("CONNECTING TO MILVUS")
    vector_store = Milvus("node-private-ip.k8s-dev.xyz", int(MILVUS_NODE_PORT))
    bucket = S3()

    print("START LAMBDA HANDLER")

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

# ----------- TEST ----------- #
# event = {'obj_keys': ['10-K/0000001750/2018/07/a2236183z10-k.htm.gz'], 'vector_store_text_compression': "gzip"}
# lambda_handler(event, None)

# event = {"question": "What are the customers of the company products?", 'vector_store_text_compression': "gzip",
#          "cik": "CIK0000001750", "year": 2018}
# results = lambda_handler(event, None)
# print(results)

# event = {'CIK': '0000001800', 'vector_store_text_compression': "gzip", "start_date": "2018-01", "end_date": "2019-04"}
# lambda_handler(event, None)