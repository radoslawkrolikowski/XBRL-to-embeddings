import logging
from core.utils.cleaner import *

logger = logging.getLogger()

class Processor:
    def __init__(self) -> None:
        pass

    def run(self, elements: list[dict], max_words_in_chunk: int):

        all_chunks_list = []
        current_chunk = []
        current_chunk_len_words = 0
        current_chunk_len_chars = 0
        last_title = None

        for element in elements:

            element = element.to_dict()
            page_number = element['metadata']['page_number']
            element_dict = {'Page': page_number}

            if is_chunk_title(element):
                last_title = element['text']
                element_dict["Title"] = remove_spaces(element['text'])
                element_len_words = get_word_count_in_text(element_dict["Title"])
                element_len_chars = get_char_count(element_dict)
            else:
                element_dict["Title"] = f"{last_title}\n"
                content = remove_spaces(element['text'])
                if not content: continue
                element_dict["Content"] = f"{content}\n" 
                element_len_words = get_word_count_in_text(element_dict["Title"] + element_dict["Content"])
                element_len_chars = get_char_count(element_dict)

            if can_add_to_chunk(current_chunk_len_words, element_len_words, max_words_in_chunk, current_chunk_len_chars, element_len_chars):
                current_chunk.append(element_dict)
                current_chunk_len_words += element_len_words
                current_chunk_len_chars += element_len_chars

                removed_elem_len_words, removed_elem_len_chars = remove_preceding_title_with_no_content(current_chunk, last_title)
                current_chunk_len_words -= removed_elem_len_words
                current_chunk_len_chars -= removed_elem_len_chars
                continue
            else:
                all_chunks_list.append(current_chunk)
                char_count = get_char_count(element_dict) 

                if char_count > 4500:
                    forward_title = element_dict.get("Title", last_title)
                    forward_content = element_dict.get("Content", "")
                    for chunk in split_text_into_chunks(forward_content, 4500 if char_count//2 > 4500 else char_count//2):
                        all_chunks_list.append([{"Title": forward_title, "Content": chunk}])

                else:
                    current_chunk = [element_dict]
                    current_chunk_len_words = element_len_words
                    current_chunk_len_chars = element_len_chars

        return all_chunks_list

    def overlap_chunks(self, all_chunks_list: list, overlap_size_in_words: int) -> list:
        "add to last or first element in the chunk following or preceding element's content respectively if they have the same title"
        raise NotImplementedError
    
    def chunk_to_string(self, chunk: list) -> str:
        return "\n".join(["Title: " + x["Title"].strip() + ", Content: " + x.get("Content", "").strip() for x in chunk])


def remove_preceding_title_with_no_content(current_chunk: list, last_title: str) -> int:
    removed_elem_len_words = 0
    removed_elem_len_chars = 0
    if len(current_chunk) > 1:
        if ((last_title == current_chunk[-2]["Title"]) and not (current_chunk[-2].get("Content", '')).strip()) \
                or not current_chunk[-2].get("Content", '').strip():
            # logging.debug("Removed preceding title : ", current_chunk[-2])
            removed_elem_len_words = get_word_count_in_text(current_chunk[-2]["Title"] + current_chunk[-2].get("Content", ""))
            removed_elem_len_chars = len(current_chunk[-2]["Title"] + current_chunk[-2].get("Content", ""))
            del current_chunk[-2]

    return removed_elem_len_words, removed_elem_len_chars

def split_text_into_chunks(text: str, max_chars: int):
    start = 0
    end = 0
    while start + max_chars  < len(text) and end != -1:
        end = text.rfind(" ", start, start + max_chars + 1)
        yield text[start:end]
        start = end +1
    yield text[start:]

def get_word_count_in_text(chunk_text: str) -> int:
    return len(chunk_text.split())

def get_char_count(element: dict) -> int:
    return len(element.get("Title", "") + element.get("Content", ""))

def can_add_to_chunk(chunk_len_words: int, element_len_words: int, max_words_in_chunk: int, chunk_len_chars: int, element_len_chars: int) -> bool:
    return (chunk_len_words + element_len_words <= max_words_in_chunk) and \
        (chunk_len_chars + element_len_chars < 5000)

def is_chunk_title(chunk: dict) -> bool:
    chunk_type = chunk.get("type", "")
    return chunk_type == "Title"

def is_chunk_uncategorized(chunk: dict) -> bool:
    chunk_type = chunk.get("type", "")
    return chunk_type == "UncategorizedText"