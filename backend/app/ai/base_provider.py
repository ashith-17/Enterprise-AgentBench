from abc import ABC
from abc import abstractmethod

from app.ai.types import ChatRequest
from app.ai.types import ChatResponse


class BaseLLMProvider(ABC):
    """
    Base class for all LLM providers.
    """

    @abstractmethod
    def generate(
        self,
        request: ChatRequest,
    ) -> ChatResponse:
        """
        Generate a complete response.
        """
        raise NotImplementedError

    @abstractmethod
    def stream_generate(
        self,
        request: ChatRequest,
    ):
        """
        Stream response chunks.
        """
        raise NotImplementedError