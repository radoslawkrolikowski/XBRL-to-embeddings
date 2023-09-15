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

    @abstractmethod
    def list_objects(self, bucket_name: str, prefix: str, exlude_files: list[str] = []) -> list[str]:
        pass

    @abstractmethod
    def list_objects_for_cik(
        bucket_name: str,
        cik: str,
        form_types: list[str],
        exlude_files: list[str],
        date_range: tuple[str|None] = (None, None)
    ) -> list[str]:
        pass

