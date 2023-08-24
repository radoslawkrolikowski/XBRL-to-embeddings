from dataclasses import dataclass

@dataclass
class Filing:
    data: str
    cik: str
    form_type: str
    year: str
    month: str
    obj_key: str
