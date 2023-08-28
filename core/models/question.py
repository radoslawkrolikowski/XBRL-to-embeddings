from dataclasses import dataclass
from numpy import ndarray

@dataclass
class QuestionVectorItem:
    embedding: ndarray
    field: str
    output_fields: list[str]
    collection_name: str
    partition_names: list[str]
