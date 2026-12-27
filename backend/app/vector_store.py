"""Vector store operations (Postgres + pgvector)."""

import psycopg
from app.config import get_settings
from app.embeddings import get_embedding_provider


class VectorStore:
    """Interface to Postgres + pgvector for RAG."""

    def __init__(self):
        settings = get_settings()
        self.db_url = settings.database_url
        self.embedding = get_embedding_provider()

    def _get_connection(self):
        """Get database connection."""
        return psycopg.connect(self.db_url)

    def store_chunk(
        self,
        client_id: str,
        source_url: str,
        title: str,
        chunk_text: str,
    ) -> int:
        """Store a single chunk with embedding."""
        embedding = self.embedding.embed(chunk_text)

        with self._get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO chunks (client_id, source_url, title, chunk_text, embedding)
                    VALUES (%s, %s, %s, %s, %s)
                    ON CONFLICT (client_id, source_url, chunk_text) DO NOTHING
                    RETURNING id
                    """,
                    (client_id, source_url, title, chunk_text, embedding),
                )
                result = cur.fetchone()
                conn.commit()
                return result[0] if result else None

    def store_chunks_batch(
        self,
        client_id: str,
        source_url: str,
        title: str,
        chunks: list[str],
    ) -> list[int]:
        """Store multiple chunks in batch."""
        embeddings = self.embedding.embed_batch(chunks)

        with self._get_connection() as conn:
            with conn.cursor() as cur:
                ids = []
                for chunk_text, embedding in zip(chunks, embeddings):
                    cur.execute(
                        """
                        INSERT INTO chunks (client_id, source_url, title, chunk_text, embedding)
                        VALUES (%s, %s, %s, %s, %s)
                        ON CONFLICT (client_id, source_url, chunk_text) DO NOTHING
                        RETURNING id
                        """,
                        (client_id, source_url, title, chunk_text, embedding),
                    )
                    result = cur.fetchone()
                    if result:
                        ids.append(result[0])
                conn.commit()
                return ids

    def retrieve(
        self,
        client_id: str,
        query: str,
        top_k: int = 5,
    ) -> list[dict]:
        """Retrieve top-k similar chunks for a query."""
        query_embedding = self.embedding.embed(query)

        with self._get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT id, source_url, title, chunk_text,
                           1 - (embedding <=> %s::vector) as similarity
                    FROM chunks
                    WHERE client_id = %s
                    ORDER BY embedding <=> %s::vector
                    LIMIT %s
                    """,
                    (query_embedding, client_id, query_embedding, top_k),
                )
                results = cur.fetchall()

        return [
            {
                "id": row[0],
                "source_url": row[1],
                "title": row[2],
                "text": row[3],
                "similarity": row[4],
            }
            for row in results
        ]

    def save_conversation(
        self,
        client_id: str,
        session_id: str,
        role: str,  # "user" or "assistant"
        content: str,
    ) -> int:
        """Save conversation message."""
        with self._get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO conversations (client_id, session_id, role, content)
                    VALUES (%s, %s, %s, %s)
                    RETURNING id
                    """,
                    (client_id, session_id, role, content),
                )
                conn.commit()
                return cur.fetchone()[0]

    def get_conversation_history(
        self,
        client_id: str,
        session_id: str,
        limit: int = 10,
    ) -> list[dict]:
        """Get conversation history for a session."""
        with self._get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT role, content, created_at
                    FROM conversations
                    WHERE client_id = %s AND session_id = %s
                    ORDER BY created_at DESC
                    LIMIT %s
                    """,
                    (client_id, session_id, limit),
                )
                results = cur.fetchall()

        return [
            {
                "role": row[0],
                "content": row[1],
                "created_at": row[2],
            }
            for row in reversed(results)  # Reverse to chronological order
        ]

    def save_lead(
        self,
        client_id: str,
        name: str,
        contact: str,
        service: str,
        area: str,
        preferred_time: str = None,
        notes: str = None,
    ) -> int:
        """Save a lead."""
        with self._get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO leads (client_id, name, contact, service, area, preferred_time, notes)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                    """,
                    (client_id, name, contact, service, area, preferred_time, notes),
                )
                conn.commit()
                return cur.fetchone()[0]

    def clear_client_chunks(self, client_id: str) -> int:
        """Clear all chunks for a client (for re-ingestion)."""
        with self._get_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "DELETE FROM chunks WHERE client_id = %s",
                    (client_id,),
                )
                conn.commit()
                return cur.rowcount


def get_vector_store() -> VectorStore:
    """Get vector store instance."""
    return VectorStore()
