import torch.nn.functional as F
import os

import logging

from torch import Tensor
from transformers import AutoTokenizer, AutoModel

def copy_model_to_temp_dir():
    TRANSFORMERS_DIR = "/tmp/transformer_models"
    os.environ['TRANSFORMERS_CACHE'] = TRANSFORMERS_DIR
    os.makedirs(TRANSFORMERS_DIR, exist_ok=True)
    os.system(f"cp ./transformer_models/e5-small-v2/* {TRANSFORMERS_DIR}/")


class Model:
    def __init__(self, model_name: str) -> None:
        """model_name is the name of the model or the path of the local directory.
        On AWS lambda, model must be stored in writable directory (/tmp).
        """

        logging.info("Loading transformer models")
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
        input_texts = ["query: " + input_text]

        # Tokenize the input texts
        batch_dict = self.tokenizer(input_texts, max_length=max_length, padding=True, truncation=True, return_tensors='pt')

        outputs = self.model(**batch_dict)
        embeddings = self.average_pool(outputs.last_hidden_state, batch_dict['attention_mask'])

        # normalize embeddings
        embeddings = F.normalize(embeddings, p=2, dim=1)
        
        return embeddings[0]
