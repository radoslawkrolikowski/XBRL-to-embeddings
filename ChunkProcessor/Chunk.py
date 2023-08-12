import logging
from Cleaner import *

logger = logging.getLogger()

class Processor:
    def __init__(self):
        pass

    def run(self, elements: list[dict], max_words_in_chunk: int):

        all_chunks_list = []
        current_chunk = []
        current_chunk_length = 0
        last_title = None

        for element in elements:

            element = element.to_dict()

            element_length = get_word_count_in_text(element['text'])

            if is_chunk_title(element):
                last_title = element['text']
                element_text = element['text']
                element_text = remove_spaces(element_text)
            else:
                element_text = f"Title: {last_title}\n"
                element_text += f"Content: {remove_spaces(element['text'])}\n" 

            if can_add_to_chunk(current_chunk_length, element_length, max_words_in_chunk):
                current_chunk.append(element_text)
                current_chunk_length += element_length
                removed_elem_length = remove_preceding_title(current_chunk, last_title, current_chunk_length)
                current_chunk_length -= removed_elem_length
                continue
            else:
                all_chunks_list.append(current_chunk)
                current_chunk = []
                current_chunk_length = 0

        return all_chunks_list

    def overlap_chunks(self, all_chunks_list: list, overlap_size_in_words: int) -> list:
        pass

def remove_preceding_title(current_chunk: list, last_title: str, current_chunk_length: int) -> int:
    removed_elem_length = 0
    if len(current_chunk) > 1:
        if last_title == current_chunk[-2]:
            logger.debug("Removed preceding title : ", current_chunk[-2])
            removed_elem_length = len(current_chunk[-2].split())
            del current_chunk[-2]

    return removed_elem_length

def get_word_count_in_text(chunk_text: str) -> int:
    return len(chunk_text.split())

def can_add_to_chunk(current_chunk_length: int, element_length: int, max_words_in_chunk: int) -> bool:
    return current_chunk_length + element_length <= max_words_in_chunk

def is_chunk_title(chunk: dict) -> bool:
    chunk_type = chunk.get("type", "")
    return chunk_type == "Title"

def is_chunk_uncategorized(chunk: dict) -> bool:
    chunk_type = chunk.get("type", "")
    return chunk_type == "UncategorizedText"