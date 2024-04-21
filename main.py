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
from config.config import MILVUS_NODE_PORT

Model.copy_model_to_temp_dir()
embedding_model = Model("/tmp/transformer_models")

from adapters.Milvus.MilvusAdapter import Milvus
from adapters.S3.S3Adapter import S3

vector_store = Milvus("node-private-ip.k8s-dev.xyz", int(MILVUS_NODE_PORT))

bucket = S3()


def lambda_handler(event, context):

    command_deps = CommandDepsContainer()
    command_deps.embedding_model = embedding_model
    command_deps.vector_store = vector_store
    command_deps.bucket = bucket
    command_deps.supabase = None
    command_deps.nosql = None

    command = create_command(
        event,
        command_deps,
    )

    if not command:
        print("No command provided, request finished.")
        return

    result = command.execute()

    if result:
        return result

# ----------- TEST ----------- #
# event = {'obj_keys': ['10-K/0000001750/2018/07/a2236183z10-k.htm.gz'], 'vector_store_text_compression': "gzip"}
# lambda_handler(event, None)

# event = {"question": "What are the risks in aviation industry", 'vector_store_text_compression': "gzip",
#          "question_cik": "CIK0000001750", "years": [2018], 'build_prompt': True}
# results = lambda_handler(event, None)
# print(results)

# event = {'CIK': '0000001800', 'vector_store_text_compression': "gzip", "start_date": "2018-01", "end_date": "2019-04"}
# lambda_handler(event, None)