
from abc import ABC, abstractmethod

class AIImageService(ABC):
    @abstractmethod
    def generate_image(self, dish_name: str, description: str) -> str:
        pass
