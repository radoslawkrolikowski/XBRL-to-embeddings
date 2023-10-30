from dataclasses import dataclass
from torch import Tensor
from numpy import int8


@dataclass
class Filing:
    data: str
    cik: str
    form_type: str
    year: str
    month: str
    obj_key: str


@dataclass
class FilingVectorItem:
    embedding: Tensor
    chunk_text: str
    year: int
    form_type: str
    page: int
    obj_key: str

    def to_list(self) -> list[list]:
        return [
            [self.form_type],
            [int8(self.year)],
            [self.chunk_text],
            [self.embedding.detach().cpu().numpy()],
            [int8(self.page)],
            [self.obj_key]
        ]