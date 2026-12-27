FROM python:3.12.16-slim@sha256:5b5fe805d367f8f5a359ded6ab2652b7f9a206453ee6ee789c0045ba6ec15016
WORKDIR /app
# Pin upstream source because the local patches replace internal modules.
ARG MCP_QDRANT_REF=f161fe03b3f577dfae09d999039d57f76e6ff216
RUN apt-get update && apt-get install -y --no-install-recommends curl ca-certificates git \
    && rm -rf /var/lib/apt/lists/* \
    && git init && git remote add origin https://github.com/qdrant/mcp-server-qdrant.git \
    && git fetch --depth=1 origin "$MCP_QDRANT_REF" && git checkout --detach FETCH_HEAD \
    && test "$(git rev-parse HEAD)" = "$MCP_QDRANT_REF"
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY patches/gemini.py src/mcp_server_qdrant/embeddings/gemini.py
COPY patches/types_patch.py src/mcp_server_qdrant/embeddings/types.py
COPY patches/factory_patch.py src/mcp_server_qdrant/embeddings/factory.py
COPY patches/qdrant_patch.py src/mcp_server_qdrant/qdrant.py
COPY patches/mcp_server_patch.py src/mcp_server_qdrant/mcp_server.py
# Install after patching so the installed package actually contains the patches.
RUN pip install --no-cache-dir --no-deps . && pip check
ENTRYPOINT ["mcp-server-qdrant"]
