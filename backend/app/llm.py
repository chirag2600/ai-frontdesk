"""Provider-agnostic LLM interface (OpenAI, Gemini)."""

import os
from typing import Optional
from abc import ABC, abstractmethod

from openai import OpenAI, AsyncOpenAI
import google.generativeai as genai

from app.config import get_settings


class LLMProvider(ABC):
    """Abstract base for LLM providers."""

    @abstractmethod
    def chat_completion(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> dict:
        """Synchronous chat completion."""
        pass

    @abstractmethod
    async def chat_completion_stream(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> str:
        """Streaming chat completion (yields text chunks)."""
        pass


class OpenAIProvider(LLMProvider):
    """OpenAI GPT models."""

    def __init__(self):
        settings = get_settings()
        self.client = OpenAI(api_key=settings.openai_api_key)
        self.async_client = AsyncOpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_model

    def chat_completion(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> dict:
        """OpenAI chat completion."""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return {
            "content": response.choices[0].message.content,
            "tokens_in": response.usage.prompt_tokens,
            "tokens_out": response.usage.completion_tokens,
        }

    async def chat_completion_stream(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> str:
        """OpenAI streaming chat completion."""
        full_text = ""

        stream = await self.async_client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            stream=True,
        )

        async for chunk in stream:
            if chunk.choices[0].delta.content:
                text = chunk.choices[0].delta.content
                full_text += text
                yield text

        return full_text


class GeminiProvider(LLMProvider):
    """Google Gemini models."""

    def __init__(self):
        settings = get_settings()
        genai.configure(api_key=settings.google_api_key)
        self.model_name = settings.gemini_model
        self.model = genai.GenerativeModel(self.model_name)

    def chat_completion(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> dict:
        """Gemini chat completion."""
        response = self.model.generate_content(
            messages,
            generation_config=genai.types.GenerationConfig(
                temperature=temperature,
                max_output_tokens=max_tokens,
            ),
            stream=False,
        )

        # Note: Gemini doesn't return token counts easily; estimate
        return {
            "content": response.text,
            "tokens_in": len(str(messages)) // 4,  # Rough estimate
            "tokens_out": len(response.text) // 4,
        }

    async def chat_completion_stream(
        self,
        messages: list[dict],
        temperature: float = 0.7,
        max_tokens: int = 1000
    ) -> str:
        """Gemini streaming chat completion."""
        full_text = ""

        response = self.model.generate_content(
            messages,
            generation_config=genai.types.GenerationConfig(
                temperature=temperature,
                max_output_tokens=max_tokens,
            ),
            stream=True,
        )

        for chunk in response:
            if chunk.text:
                full_text += chunk.text
                yield chunk.text

        return full_text


def get_llm_provider() -> LLMProvider:
    """Factory: get configured LLM provider."""
    settings = get_settings()

    if settings.llm_provider == "gemini":
        return GeminiProvider()
    else:  # openai (default)
        return OpenAIProvider()
