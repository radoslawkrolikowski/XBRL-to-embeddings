
# from chunk_text import chunks
from TextSpliter import RecursiveCharacterTextSplitter

from unstructured_v2.partition.html import partition_html

from Cleaner import remove_tables

files_dir_path = "files"
file_name = "abbot.htm"

file_path = files_dir_path + "/" + file_name

with open(file_path, "r") as f:
    data = f.read()

data = remove_tables(data)

data_list = partition_html(text=data)
for d in data_list[:500]:
    ch = d.to_dict()
    ch_type = ch.get("type", "")
    if ch_type == "UncategorizedText":
        print(ch)
        print("#" * 90)