import pytest
import pathlib

from core.ChunkProcessor.Chunk import Processor
from core.unstructured_v2.partition.html import partition_html
from core.utils.cleaner import *


@pytest.fixture
def get_input_chunks() -> list[dict]:

    dir = pathlib.Path(__file__).resolve().as_posix()
    files_dir_path =  "/".join(dir.split("/")[:-1]) + "/files"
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

    chunk = all_chunks[6]

    target_chunk = [{'Title': 'Established Pharmaceutical Products\n', 'Content': 'These products include a broad line of branded generic pharmaceuticals manufactured worldwide and marketed and sold outside the United States in emerging markets. These products are generally sold directly to wholesalers, distributors, government agencies, health care facilities, pharmacies, and independent retailers from Abbott-owned distribution centers and public warehouses, depending on the market served. Certain products are co-marketed or co-promoted with, or licensed from, other companies.\n'}, {'Title': 'Established Pharmaceutical Products\n', 'Content': 'As used throughout the text of this report on Form 10-K, the term "Abbott" refers to Abbott Laboratories, an Illinois corporation, or Abbott Laboratories and its consolidated subsidiaries, as the context requires.\n'}, {'Title': 'Established Pharmaceutical Products\n', 'Content': 'The principal products included in the broad therapeutic area portfolios of the Established Pharmaceutical Products segment are:\n'}, {'Title': 'Established Pharmaceutical Products\n', 'Content': 'gastroenterology products, including Creon, for the treatment of pancreatic exocrine insufficiency associated with several underlying conditions, including cystic fibrosis and chronic pancreatitis; Duspatal and Dicetel, for the treatment of irritable bowel syndrome or biliary spasm; Heptral, Transmetil, and Samyr, for the treatment of intrahepatic cholestasis (associated with liver disease) or depressive symptoms; and Duphalac, for regulation of the physiological rhythm of the colon;\n'}]

    assert chunk == target_chunk, "Chunk mismatch"
