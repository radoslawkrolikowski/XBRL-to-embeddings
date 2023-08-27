from abc import ABC, abstractmethod
from typing import Tuple

from core.models.filing import Filing


class Bucket(ABC):

    @abstractmethod
    def get_object(self, bucket_name: str, obj_key: str, ungzip: bool = True) -> Tuple[str, FileNotFoundError|None]:
        pass

    @abstractmethod
    def get_filing(self, bucket_name: str, obj_key: str, ungzip: bool = True) -> Tuple[Filing|None, FileNotFoundError|None]:
        pass

