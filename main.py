# print("START IMPORT")
# from core.Transformers import Embeddings
# print("1")
# from core.models.command_deps import CommandDepsContainer
# print("2")
# from adapters.Milvus.MilvusAdapter import Milvus
# print("3")
# from adapters.S3.S3Adapter import S3
# print("4")
# from core.Command.CommandFactory import create_command
# print("5")

# print("LOAD MODEL")
# embedding_model = Embeddings.Model("./transformer_models/e5-small-v2")
# # vector_store = Milvus("localhost", 19530)
# print("BUCKET ADAPTER")
# bucket = S3()

import os

def lambda_handler(event, context):
    print("START HANDLER FUNCTION")
    print(os.getcwd())
    print(os.listdir())
    return event


    # command_deps = CommandDepsContainer()
    # command_deps.embedding_model = embedding_model
    # command_deps.vector_store = vector_store
    # command_deps.bucket = bucket

    # command = create_command(
    #     event,
    #     command_deps,
    # )

    # result = command.execute()

    # if result:
    #     return result

# ----------- TEST ----------- #
# event = {'obj_keys': ['10-K/0000001750/2018/07/a2236183z10-k.htm.gz'], 'vector_store_text_compression': "gzip"}
# lambda_handler(event, None)

# event = {"question": "What are the customers of the company products?", 'vector_store_text_compression': "gzip",
#          "cik": "CIK0000001750", "year": 2018}
# results = lambda_handler(event, None)
# print(results)

# event = {'CIK': '0000001750', 'vector_store_text_compression': "gzip", "start_date": "2018-01", "end_date": "2019-04"}
# lambda_handler(event, None)