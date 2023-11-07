from typing import (
    Union,
    Any,
)

from core.ports.command import Command
from core.ports.vector_store import VectorStore
from core.ports.bucket import Bucket
from core.DocumentProcessor.Question import QuestionProcessor
from core.Transformers.Embeddings import Model 
from core.utils.logger import logger
from core.PromptBuilder.builder import GenericQAPromptBuilder


class VectorizeAndSearchQuestion(Command):
    def __init__(self, 
        embedding_model: Model,
        vector_store: VectorStore,
        bucket: Bucket,
        event: dict,          
    ) -> None:
        self.embedding_model = embedding_model
        self.vector_store = vector_store
        self.bucket = bucket
        self.event = event

    def execute(self) -> Union[None, Any]:
        question = self.event['question']
        collection_name = self.event['question_cik']
        collection_name = "CIK" + collection_name if "CIK" not in collection_name else collection_name
        partition_names = ["Y" + str(x) for x in self.event['years']]
        vector_store_text_compression = self.event.get("vector_store_text_compression", None)
        build_prompt = self.event.get("build_prompt", False)

        logger.info("Start processsing question")

        question_processor = QuestionProcessor(self.embedding_model, self.vector_store, vector_store_text_compression)
        results = question_processor.run(question, collection_name, partition_names, top_k=5)

        if build_prompt:
            return {
                'prompt': GenericQAPromptBuilder(results['question'], results['docs']),
                'obj_keys': results['obj_keys'],
                'titles': results['titles']
            }
        
        return results