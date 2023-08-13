from unstructured_v2.partition.html import partition_html
from ChunkProcessor.Chunk import Processor
from embeddings import get_embeddings
from Cleaner import *

files_dir_path = "files"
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

for chunk in all_chunks[:20]:
    chunk_text = "\n".join(["Title: " + x["Title"] + ", Content: " + x.get("Content", "") for x in chunk])
    embedding = get_embeddings(chunk_text)
    print(embedding)
    break