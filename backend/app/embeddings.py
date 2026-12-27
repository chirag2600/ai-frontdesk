"""Embedding abstraction (OpenAI, Gemini)."""

import os
from abc import ABC, abstractmethod
from dotenv import load_dotenv

from openai import OpenAI
import google.generativeai as genai

load_dotenv()
from app.config import get_settings


class EmbeddingProvider(ABC):
    """Abstract base for embedding providers."""

    @abstractmethod
    def embed(self, text: str) -> list[float]:
        """Embed a single text string."""
        pass

    @abstractmethod
    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Embed multiple texts."""
        pass


class OpenAIEmbedding(EmbeddingProvider):
    """OpenAI embeddings."""

    def __init__(self):
        settings = get_settings()
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_embedding_model

    def embed(self, text: str) -> list[float]:
        """Embed single text."""
        response = self.client.embeddings.create(
            input=text,
            model=self.model,
        )
        return response.data[0].embedding

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Embed multiple texts (batched)."""
        response = self.client.embeddings.create(
            input=texts,
            model=self.model,
        )
        return [item.embedding for item in response.data]


class GeminiEmbedding(EmbeddingProvider):
    """Google Gemini embeddings."""

    def __init__(self):
        settings = get_settings()
        genai.configure(api_key=settings.google_api_key)
        self.model = settings.gemini_embedding_model

    def embed(self, text: str) -> list[float]:
        """Embed single text."""
        model = f"models/{self.model}" if not self.model.startswith("models/") else self.model
        result = genai.embed_content(
            model=model,
            content=text,
        )
        return result['embedding']

    def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Embed multiple texts."""
        model = f"models/{self.model}" if not self.model.startswith("models/") else self.model
        embeddings = []
        for text in texts:
            result = genai.embed_content(
                model=model,
                content=text,
            )
            embeddings.append(result['embedding'])
        return embeddings


def get_embedding_provider() -> EmbeddingProvider:
    """Factory: get configured embedding provider."""
    settings = get_settings()

    if settings.llm_provider == "gemini":
        return GeminiEmbedding()
    else:  # openai (default)
        return OpenAIEmbedding()
