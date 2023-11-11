import sys
sys.path.append("../..")

import gzip
import re

from core.Transformers.Embeddings import Model 
from core.utils.cleaner import *
from core.ports.vector_store import VectorStore
from core.models.question import QuestionVectorItem
from core.utils.logger import logger


class QuestionProcessor:
    def __init__(self, 
            embedding_model: Model,
            vector_store: VectorStore,
            vector_store_text_compression: str|None,
        ) -> None:
        
        self.embedding_model = embedding_model
        self.vector_store = vector_store
        self.vector_store_text_compression = vector_store_text_compression

    def run(self, question: str, collection_name: str, partition_names: list[str], top_k: int=5) -> dict:
    
        # TODO: infer CIK year from the question
        # Or get all the info from the event (user provided)
        # Check if the CIK and year exists (here or in front-end/api)

        question = self.clean_data(question)
        question = "query: " + question

        self.vector_store.get_or_create_collection(
            collection_name, 
            partition_names,
        )

        embedding = self.embedding_model.get_embeddings(question)
        question_vector_item = QuestionVectorItem(
            embedding=[embedding.detach().cpu().numpy()],
            field="embedding",
            output_fields=["chunk_text", "obj_key"],
            collection_name=collection_name,
            partition_names=partition_names,
        )
        
        results = self.search_vector_store(question_vector_item, top_k)
        docs = [self.decompress_text(doc).replace("passage: ", "") for doc in results['docs']]
        titles = self.get_doc_titles(docs)

        return {
            "question": question.replace('query: ', ''),
            "docs": docs,
            "obj_keys": results['obj_keys'],
            "titles": titles,
        }


    def clean_data(self, data: str) -> str:
        data = remove_spaces(data)
        data = remove_special_characters(data)
        return data

    def search_vector_store(self, question_vector_item: QuestionVectorItem, top_k: int) -> list[str]:
        return self.vector_store.search(
            question_vector_item,
            top_k,
        )
    
    def decompress_text(self, text: str) -> str:
        if self.vector_store_text_compression == "gzip":
            return gzip.decompress(eval(text)).decode()
        
        return text
    
    def get_doc_titles(self, docs: list[str]) -> list[str]:
        titles = []

        for doc in docs:
            section_titles = re.findall(r"Title: (.*?), Content:", doc)
            section_titles = section_titles if section_titles else [""]
            titles.append(section_titles[0])

        return titles