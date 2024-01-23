import torch.nn.functional as F
import os

import logging
from config.config import EMBEDDING_MODEL
from core.ports.embeddings import Model

from torch import Tensor, no_grad
from transformers import AutoTokenizer, AutoModel


class E5SmallV2(Model):
    def __init__(self, model_name: str) -> None:
        """model_name is the name of the model or the path of the local directory.
        On AWS lambda, model must be stored in writable directory (/tmp).
        """
        logging.info("Loading transformer model: e5-small-v2")
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModel.from_pretrained(model_name)

    def average_pool(self,
                    last_hidden_states: Tensor,
                    attention_mask: Tensor) -> Tensor:
        
        last_hidden = last_hidden_states.masked_fill(~attention_mask[..., None].bool(), 0.0)
        return last_hidden.sum(dim=1) / attention_mask.sum(dim=1)[..., None]

    def get_embeddings(self, input_text: str, max_length: int=512):
        # Each input text should start with "query: " or "passage: ".
        # For tasks other than retrieval, you can simply use the "query: " prefix.
        input_texts = [input_text]

        # Tokenize the input texts
        batch_dict = self.tokenizer(input_texts, max_length=max_length, padding=True, truncation=True, return_tensors='pt')

        outputs = self.model(**batch_dict)
        embeddings = self.average_pool(outputs.last_hidden_state, batch_dict['attention_mask'])

        # normalize embeddings
        embeddings = F.normalize(embeddings, p=2, dim=1)
        
        return embeddings[0]
    
    def get_embeddings_for_query(self, query: str, max_length: int = 512):
        query = "query: " + query
        return super().get_embeddings_for_query(query, max_length)()

    @classmethod
    def copy_model_to_temp_dir(cls):
        os.makedirs(os.getenv('TRANSFORMERS_CACHE'), exist_ok=True)
        os.system(f"cp ./transformer_models/{EMBEDDING_MODEL}/* {os.getenv('TRANSFORMERS_CACHE')}/")


class BgeSMallEnV15(Model):
    def __init__(self, model_name: str) -> None:
        """model_name is the name of the model or the path of the local directory.
        On AWS lambda, model must be stored in writable directory (/tmp).
        """
        logging.info("Loading transformer model: bge-small-v1.5")
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModel.from_pretrained(model_name)
        self.model.eval()

    def average_pool(self,
                    last_hidden_states: Tensor,
                    attention_mask: Tensor) -> Tensor:
        
        last_hidden = last_hidden_states.masked_fill(~attention_mask[..., None].bool(), 0.0)
        return last_hidden.sum(dim=1) / attention_mask.sum(dim=1)[..., None]

    def get_embeddings(self, input_text: str, max_length: int=512):
        # for s2p(short query to long passage) retrieval task, add an instruction to query
        # (not add instruction for passages)
        input_texts = [input_text]

        # Tokenize the input texts
        encoded_input = self.tokenizer(input_texts, max_length=max_length, padding=True, truncation=True, return_tensors='pt')

        with no_grad():
            model_output = self.model(**encoded_input)
            # Perform pooling. In this case, cls pooling.
            embeddings = model_output[0][:, 0]

        # normalize embeddings
        embeddings = F.normalize(embeddings, p=2, dim=1)
        
        return embeddings[0]

    def get_embeddings_for_query(self, query: str, max_length: int = 512):
        query = "Represent this sentence for searching relevant passages: " + query
        return super().get_embeddings_for_query(query, max_length)()

    @classmethod
    def copy_model_to_temp_dir():
        os.makedirs(os.getenv('TRANSFORMERS_CACHE'), exist_ok=True)
        os.system(f"cp ./transformer_models/{EMBEDDING_MODEL}/* {os.getenv('TRANSFORMERS_CACHE')}/")

