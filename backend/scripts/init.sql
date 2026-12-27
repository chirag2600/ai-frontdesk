-- Initialize pgvector extension and tables

CREATE EXTENSION IF NOT EXISTS vector;

-- Chunks table (vectors for RAG)
CREATE TABLE IF NOT EXISTS chunks (
    id SERIAL PRIMARY KEY,
    client_id VARCHAR(255) NOT NULL,
    source_url VARCHAR(2048),
    title VARCHAR(255),
    chunk_text TEXT NOT NULL,
    embedding vector(3072),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT uk_chunks_client_url UNIQUE (client_id, source_url, chunk_text)
);

CREATE INDEX idx_chunks_client_id ON chunks(client_id);
-- Note: Gemini embeddings are 3072 dims, which exceeds ivfflat/hnsw limits (2000)
-- Using plain vector search for now; in production use 1536 dims (OpenAI) or halfvec quantization

-- Conversations table (session history)
CREATE TABLE IF NOT EXISTS conversations (
    id SERIAL PRIMARY KEY,
    client_id VARCHAR(255) NOT NULL,
    session_id VARCHAR(255) NOT NULL,
    role VARCHAR(10) NOT NULL,  -- "user" or "assistant"
    content TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_conversations_client_session ON conversations(client_id, session_id);

-- Leads table (captured lead info)
CREATE TABLE IF NOT EXISTS leads (
    id SERIAL PRIMARY KEY,
    client_id VARCHAR(255) NOT NULL,
    name VARCHAR(255) NOT NULL,
    contact VARCHAR(255) NOT NULL,
    service VARCHAR(255),
    area VARCHAR(255),
    preferred_time VARCHAR(255),
    notes TEXT,
    saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    sheet_row_id INT,
    webhook_status VARCHAR(50) DEFAULT 'pending',  -- pending, success, failed
    webhook_error TEXT
);

CREATE INDEX idx_leads_client_id ON leads(client_id);
CREATE INDEX idx_leads_webhook_status ON leads(webhook_status);

-- Usage logs table (token counting)
CREATE TABLE IF NOT EXISTS usage_logs (
    id SERIAL PRIMARY KEY,
    client_id VARCHAR(255) NOT NULL,
    session_id VARCHAR(255),
    tokens_in INT,
    tokens_out INT,
    cost_usd DECIMAL(10, 4),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_usage_logs_client_id ON usage_logs(client_id);
CREATE INDEX idx_usage_logs_created_at ON usage_logs(created_at);

-- Dead-letter table for failed webhook sends
CREATE TABLE IF NOT EXISTS webhook_dead_letter (
    id SERIAL PRIMARY KEY,
    client_id VARCHAR(255) NOT NULL,
    lead_id INT REFERENCES leads(id),
    webhook_url VARCHAR(2048),
    payload JSONB,
    error_message TEXT,
    retry_count INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_retry_at TIMESTAMP
);

CREATE INDEX idx_dead_letter_client_id ON webhook_dead_letter(client_id);
CREATE INDEX idx_dead_letter_retry_count ON webhook_dead_letter(retry_count);
