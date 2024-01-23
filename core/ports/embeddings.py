from abc import abstractmethod, abstractclassmethod

class Model:
    @abstractmethod
    def __init__(self, model_name: str) -> None:
        pass

    @abstractmethod
    def get_embeddings(self, input_text: str, max_length: int=512):
        pass

    @abstractmethod
    def get_embeddings_for_query(self, query: str, max_length: int=512):
        pass

    @abstractclassmethod
    def copy_model_to_temp_dir():
        pass