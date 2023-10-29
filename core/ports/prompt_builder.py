from abc import ABC, abstractmethod


class PromptBuilder(ABC):
    @abstractmethod
    def __new__(self, question: str, context: list[str]) -> str:
        pass