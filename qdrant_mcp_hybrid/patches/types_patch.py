# Modified from mcp-server-qdrant (Apache-2.0) to add the Gemini provider type.
from enum import Enum


class EmbeddingProviderType(Enum):
    FASTEMBED = "fastembed"
    GEMINI = "gemini"
