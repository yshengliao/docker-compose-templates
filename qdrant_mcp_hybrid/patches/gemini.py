import os

from google import genai

from mcp_server_qdrant.embeddings.base import EmbeddingProvider

# Gemini embedding-2-preview outputs 3072-dimensional vectors by default.
_DEFAULT_VECTOR_SIZE = 3072


class GeminiEmbeddingProvider(EmbeddingProvider):
    """
    Gemini Embedding provider using the google-genai SDK.

    Requires the GEMINI_API_KEY environment variable to be set.
    """

    def __init__(self, model_name: str):
        self.model_name = model_name
        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            raise ValueError(
                "GEMINI_API_KEY environment variable is required "
                "for the Gemini embedding provider."
            )
        self._client = genai.Client(api_key=api_key)

    async def embed_documents(self, documents: list[str]) -> list[list[float]]:
        """Embed a list of documents into vectors."""
        result = self._client.models.embed_content(
            model=self.model_name,
            contents=documents,
        )
        return [list(emb.values) for emb in result.embeddings]

    async def embed_query(self, query: str) -> list[float]:
        """Embed a query into a vector."""
        result = self._client.models.embed_content(
            model=self.model_name,
            contents=[query],
        )
        return list(result.embeddings[0].values)

    def get_vector_name(self) -> str:
        """Return the name of the vector for the Qdrant collection."""
        # e.g. "models/gemini-embedding-2-preview" → "gemini-embedding-2-preview"
        return self.model_name.split("/")[-1].lower()

    def get_vector_size(self) -> int:
        """Get the size of the vector for the Qdrant collection."""
        return _DEFAULT_VECTOR_SIZE
