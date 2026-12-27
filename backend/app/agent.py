"""LangGraph agent for RAG + lead capture."""

import json
import re
import asyncio
from datetime import datetime
from typing import Optional
from langgraph.graph import Graph
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

from app.llm import get_llm_provider
from app.vector_store import get_vector_store
from app.config import load_client_config
from app.lead import LeadValidator, get_lead_automation


SYSTEM_PROMPT = """You are a helpful assistant for a local service business.

Your purpose:
1. Answer questions ONLY from the business's knowledge base (provided content)
2. Provide helpful, friendly responses with citations [title](url)
3. Detect when users want to book or capture their details as a lead
4. Never make up information about pricing, services, or policies

Important rules:
- Only answer questions covered in the knowledge base
- If unsure, say "I'm not sure" and offer to pass their question to the team
- Include citations for all facts from the knowledge base
- Be friendly and professional
- Never ask for passwords, card numbers, or health information
- Refuse unrelated requests politely

When you detect buying intent (booking, pricing inquiry, availability check), naturally guide the conversation toward capturing their details:
- Name
- Contact (phone or email)
- Service interested in
- Area/location
- Preferred date/time
- Any notes

Always be clear when collecting lead information, and ask permission before saving.
"""

BUYING_INTENT_KEYWORDS = [
    "book", "booking", "schedule", "scheduling",
    "price", "pricing", "cost", "how much",
    "available", "availability", "when",
    "need cleaning", "want cleaning", "looking for",
    "appointment", "reserve", "confirm",
]


class RAGAgent:
    """Agent for RAG with tool calling."""

    def __init__(self, client_id: str, session_id: str):
        self.client_id = client_id
        self.session_id = session_id
        self.llm = get_llm_provider()
        self.vector_store = get_vector_store()
        self.config = load_client_config(client_id)
        self.conversation_history = []
        self.lead_automation = get_lead_automation(client_id)
        self.lead_data = {}

    def detect_buying_intent(self, text: str) -> bool:
        """Detect if message shows buying intent."""
        lower_text = text.lower()
        return any(keyword in lower_text for keyword in BUYING_INTENT_KEYWORDS)

    def load_history(self):
        """Load conversation history from DB."""
        history = self.vector_store.get_conversation_history(
            self.client_id,
            self.session_id,
            limit=10,
        )
        self.conversation_history = history

    def _build_context(self, query: str) -> str:
        """Retrieve relevant chunks and build context."""
        chunks = self.vector_store.retrieve(
            self.client_id,
            query,
            top_k=5,
        )

        context = "Knowledge Base:\n"
        for chunk in chunks:
            context += f"\n{chunk['title']} ({chunk['source_url']}):\n{chunk['text']}\n"

        return context, chunks

    def extract_citations(self, response: str, chunks: list) -> list[dict]:
        """Extract citations from response based on retrieved chunks."""
        citations = []
        seen_sources = set()

        for chunk in chunks:
            # Check if this chunk's content appears in response
            chunk_text = chunk['text'][:100]  # First 100 chars
            if chunk_text.lower() in response.lower():
                source = {
                    "title": chunk['title'],
                    "url": chunk['source_url'],
                }
                if chunk['source_url'] not in seen_sources:
                    citations.append(source)
                    seen_sources.add(chunk['source_url'])

        return citations

    async def chat(self, user_message: str) -> dict:
        """Process a chat message and return response with citations."""
        # Build context from vector store
        context, chunks = self._build_context(user_message)

        # Build messages for LLM
        messages = [
            SystemMessage(content=SYSTEM_PROMPT + "\n\n" + context),
        ]

        # Add conversation history
        for msg in self.conversation_history:
            if msg['role'] == 'user':
                messages.append(HumanMessage(content=msg['content']))
            else:
                messages.append(AIMessage(content=msg['content']))

        # Add current user message
        messages.append(HumanMessage(content=user_message))

        # Get response from LLM (normalize roles)
        normalized_messages = []
        for m in messages:
            role = m.type
            if role == "human":
                role = "user"
            elif role == "ai":
                role = "assistant"
            normalized_messages.append({"role": role, "content": m.content})

        response = self.llm.chat_completion(
            normalized_messages,
            temperature=0.7,
            max_tokens=1000,
        )

        answer = response['content']
        citations = self.extract_citations(answer, chunks)

        # Save to conversation history
        self.vector_store.save_conversation(
            self.client_id,
            self.session_id,
            "user",
            user_message,
        )
        self.vector_store.save_conversation(
            self.client_id,
            self.session_id,
            "assistant",
            answer,
        )

        return {
            "response": answer,
            "citations": citations,
            "tokens_in": response['tokens_in'],
            "tokens_out": response['tokens_out'],
        }

    async def chat_stream(self, user_message: str):
        """Stream chat response."""
        context, chunks = self._build_context(user_message)

        messages = [
            SystemMessage(content=SYSTEM_PROMPT + "\n\n" + context),
        ]

        for msg in self.conversation_history:
            if msg['role'] == 'user':
                messages.append(HumanMessage(content=msg['content']))
            else:
                messages.append(AIMessage(content=msg['content']))

        messages.append(HumanMessage(content=user_message))

        # Normalize roles for LLM
        normalized_messages = []
        for m in messages:
            role = m.type
            if role == "human":
                role = "user"
            elif role == "ai":
                role = "assistant"
            normalized_messages.append({"role": role, "content": m.content})

        full_response = ""
        async for chunk in self.llm.chat_completion_stream(
            normalized_messages,
            temperature=0.7,
            max_tokens=1000,
        ):
            full_response += chunk
            yield chunk

        citations = self.extract_citations(full_response, chunks)

        # Save to history
        self.vector_store.save_conversation(
            self.client_id,
            self.session_id,
            "user",
            user_message,
        )
        self.vector_store.save_conversation(
            self.client_id,
            self.session_id,
            "assistant",
            full_response,
        )

        # Yield citations as final message
        yield f"\n\n📎 Sources: {json.dumps(citations)}"


def get_agent(client_id: str, session_id: str) -> RAGAgent:
    """Get RAG agent for client and session."""
    agent = RAGAgent(client_id, session_id)
    agent.load_history()
    return agent
