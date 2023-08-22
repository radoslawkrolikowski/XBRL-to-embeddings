import sys
sys.path.append("..")

from core.unstructured_v2.partition.html import partition_html
from core.ChunkProcessor.Chunk import Processor
from core.Transformers import Embeddings
from core.utils.Cleaner import *


embedding_model = Embeddings.Model(model_name='intfloat/e5-small-v2')

files_dir_path = "ChunkProcessor/files"
file_name = "abbot.htm"

file_path = files_dir_path + "/" + file_name

with open(file_path, "r") as f:
    data = f.read()

data = remove_tables(data)
data = remove_new_lines_followed_by_spaces(data)
data = remove_spaces(data)
data = remove_special_characters(data)

data_chunks = partition_html(text=data)

chunk_processor = Processor()
all_chunks = chunk_processor.run(data_chunks, max_words_in_chunk=200)

port=19530

for chunk in all_chunks[:20]:
    chunk_text = chunk_processor.chunk_to_string(chunk)
    embedding = embedding_model.get_embeddings(chunk_text)
    print(embedding)
    break