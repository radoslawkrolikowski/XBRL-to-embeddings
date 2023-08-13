import pytest
from ChunkProcessor.Chunk import Processor
from unstructured_v2.partition.html import partition_html
from Cleaner import *


@pytest.fixture
def get_input_chunks() -> list[dict]:
    files_dir_path = "files"
    file_name = "abbot.htm"
    file_path = files_dir_path + "/" + file_name

    with open(file_path, "r") as f:
        data = f.read()

    data = remove_tables(data)
    data = remove_new_lines_followed_by_spaces(data)
    data = remove_spaces(data)
    data = remove_special_characters(data)

    return partition_html(text=data)

def test_chunk_processor(get_input_chunks):
    chunk_processor = Processor()
    get_input_chunks = get_input_chunks[:200]
    all_chunks = chunk_processor.run(get_input_chunks, max_words_in_chunk=200)

    for chunk in all_chunks:
        print(chunk)
        print("#" * 90)
    

