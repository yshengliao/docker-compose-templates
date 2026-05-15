FROM python:3.12-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl ca-certificates git && \
    rm -rf /var/lib/apt/lists/*

# Clone official source
RUN git clone https://github.com/qdrant/mcp-server-qdrant.git .

# Install Python dependencies (加上 --no-deps 可減少不必要套件)
RUN pip install --no-cache-dir -e .

# Install Gemini SDK for Gemini embedding provider
RUN pip install --no-cache-dir google-genai

# Install fastembed for sparse (BM25) vector generation
RUN pip install --no-cache-dir fastembed

# Inject Gemini embedding provider patches
COPY patches/gemini.py        src/mcp_server_qdrant/embeddings/gemini.py
COPY patches/types_patch.py   src/mcp_server_qdrant/embeddings/types.py
COPY patches/factory_patch.py src/mcp_server_qdrant/embeddings/factory.py

# Inject hybrid search patches (overrides upstream qdrant.py & mcp_server.py)
COPY patches/qdrant_patch.py      src/mcp_server_qdrant/qdrant.py
COPY patches/mcp_server_patch.py  src/mcp_server_qdrant/mcp_server.py

# 減少 image 大小
RUN apt-get clean && rm -rf /var/lib/apt/lists/* /tmp/* /root/.cache

# Default entrypoint
ENTRYPOINT ["mcp-server-qdrant"]