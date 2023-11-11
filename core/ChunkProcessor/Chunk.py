import logging
from core.utils.cleaner import *

logger = logging.getLogger()

class Processor:
    def __init__(self) -> None:
        pass

    def run(self, elements: list[dict], max_words_in_chunk: int):

        all_chunks_list = []
        current_chunk = []
        current_chunk_length = 0
        last_title = None

        for element in elements:

            element = element.to_dict()
            page_number = element['metadata']['page_number']
            element_dict = {'Page': page_number}

            if is_chunk_title(element):
                last_title = element['text']
                element_dict["Title"] = remove_spaces(element['text'])
                element_length = get_word_count_in_text(element_dict["Title"])
            else:
                element_dict["Title"] = f"{last_title}\n"
                content = remove_spaces(element['text'])
                if not content: continue
                element_dict["Content"] = f"{content}\n" 
                element_length = get_word_count_in_text(element_dict["Title"] + element_dict["Content"])

            if can_add_to_chunk(current_chunk_length, element_length, max_words_in_chunk):
                current_chunk.append(element_dict)
                current_chunk_length += element_length
                removed_elem_length = remove_preceding_title_with_no_content(current_chunk, last_title)
                current_chunk_length -= removed_elem_length
                continue
            else:
                all_chunks_list.append(current_chunk)
                current_chunk = [element_dict]
                current_chunk_length = element_length

        return all_chunks_list

    def overlap_chunks(self, all_chunks_list: list, overlap_size_in_words: int) -> list:
        "add to last or first element in the chunk following or preceding element's content respectively if they have the same title"
        raise NotImplementedError
    
    def chunk_to_string(self, chunk: list) -> str:
        return "\n".join(["Title: " + x["Title"].strip() + ", Content: " + x.get("Content", "").strip() for x in chunk])


def remove_preceding_title_with_no_content(current_chunk: list, last_title: str) -> int:
    removed_elem_length = 0
    if len(current_chunk) > 1:
        if ((last_title == current_chunk[-2]["Title"]) and not (current_chunk[-2].get("Content", '')).strip()) \
                or not current_chunk[-2].get("Content", '').strip():
            # logging.debug("Removed preceding title : ", current_chunk[-2])
            removed_elem_length = get_word_count_in_text(current_chunk[-2]["Title"] + current_chunk[-2].get("Content", ""))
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