"""
Patched qdrant.py — Hybrid Search (Dense + Sparse) with RRF Fusion.

Replaces upstream src/mcp_server_qdrant/qdrant.py to add:
- fastembed SparseTextEmbedding (BM25) alongside Gemini Dense vectors
- Dual-vector upsert in store()
- Prefetch + RRF fusion in search()
"""

import logging
import os
import uuid
from typing import Any

from pydantic import BaseModel
from qdrant_client import AsyncQdrantClient, models

from mcp_server_qdrant.embeddings.base import EmbeddingProvider
from mcp_server_qdrant.settings import METADATA_PATH

logger = logging.getLogger(__name__)

Metadata = dict[str, Any]
ArbitraryFilter = dict[str, Any]

# Sparse vector field name used in the collection
SPARSE_VECTOR_NAME = "bm25"


class Entry(BaseModel):
    """
    A single entry in the Qdrant collection.
    """

    content: str
    metadata: Metadata | None = None


class QdrantConnector:
    """
    Encapsulates the connection to a Qdrant server and all the methods to interact with it.
    Extended with Hybrid Search support (Dense + Sparse vectors).

    :param qdrant_url: The URL of the Qdrant server.
    :param qdrant_api_key: The API key to use for the Qdrant server.
    :param collection_name: The name of the default collection to use.
    :param embedding_provider: The embedding provider to use for dense vectors.
    :param qdrant_local_path: The path to the storage directory for the Qdrant client.
    :param field_indexes: Payload field indexes to create on the collection.
    :param sparse_model_name: The fastembed sparse model name (default: Qdrant/bm25).
    :param sparse_cache_dir: Cache directory for fastembed model weights.
    """

    def __init__(
        self,
        qdrant_url: str | None,
        qdrant_api_key: str | None,
        collection_name: str | None,
        embedding_provider: EmbeddingProvider,
        qdrant_local_path: str | None = None,
        field_indexes: dict[str, models.PayloadSchemaType] | None = None,
        sparse_model_name: str | None = None,
        sparse_cache_dir: str | None = None,
    ):
        self._qdrant_url = qdrant_url.rstrip("/") if qdrant_url else None
        self._qdrant_api_key = qdrant_api_key
        self._default_collection_name = collection_name
        self._embedding_provider = embedding_provider
        self._client = AsyncQdrantClient(
            location=qdrant_url, api_key=qdrant_api_key, path=qdrant_local_path
        )
        self._field_indexes = field_indexes

        # Initialize sparse embedding model (fastembed)
        sparse_model = sparse_model_name or os.environ.get(
            "SPARSE_EMBEDDING_MODEL", "Qdrant/bm25"
        )
        cache_dir = sparse_cache_dir or os.environ.get(
            "FASTEMBED_CACHE_PATH", "/app/models_cache"
        )
        logger.info(
            "Initializing sparse embedding model: %s (cache: %s)",
            sparse_model,
            cache_dir,
        )
        from fastembed import SparseTextEmbedding

        self._sparse_model = SparseTextEmbedding(
            model_name=sparse_model, cache_dir=cache_dir
        )
        logger.info("Sparse embedding model ready.")

    async def get_collection_names(self) -> list[str]:
        """
        Get the names of all collections in the Qdrant server.
        :return: A list of collection names.
        """
        response = await self._client.get_collections()
        return [collection.name for collection in response.collections]

    async def store(self, entry: Entry, *, collection_name: str | None = None):
        """
        Store some information in the Qdrant collection with both dense and sparse vectors.
        :param entry: The entry to store in the Qdrant collection.
        :param collection_name: The name of the collection to store the information in.
        """
        collection_name = collection_name or self._default_collection_name
        assert collection_name is not None
        await self._ensure_collection_exists(collection_name)

        # Dense embedding (Gemini)
        embeddings = await self._embedding_provider.embed_documents([entry.content])
        vector_name = self._embedding_provider.get_vector_name()

        # Sparse embedding (BM25)
        sparse_embeddings = list(self._sparse_model.embed([entry.content]))
        sparse_vector = models.SparseVector(
            indices=sparse_embeddings[0].indices.tolist(),
            values=sparse_embeddings[0].values.tolist(),
        )

        # Upsert with both dense and sparse vectors
        payload = {"document": entry.content, METADATA_PATH: entry.metadata}
        await self._client.upsert(
            collection_name=collection_name,
            points=[
                models.PointStruct(
                    id=uuid.uuid4().hex,
                    vector={
                        vector_name: embeddings[0],
                        SPARSE_VECTOR_NAME: sparse_vector,
                    },
                    payload=payload,
                )
            ],
        )

    async def search(
        self,
        query: str,
        *,
        collection_name: str | None = None,
        limit: int = 10,
        query_filter: models.Filter | None = None,
    ) -> list[Entry]:
        """
        Hybrid search: Dense (Gemini) + Sparse (BM25) with RRF fusion.
        :param query: The query to use for the search.
        :param collection_name: The name of the collection to search in.
        :param limit: The maximum number of entries to return.
        :param query_filter: The filter to apply to the query.
        :return: A list of entries found.
        """
        collection_name = collection_name or self._default_collection_name
        collection_exists = await self._client.collection_exists(collection_name)
        if not collection_exists:
            return []

        # Dense query vector (Gemini)
        query_vector = await self._embedding_provider.embed_query(query)
        vector_name = self._embedding_provider.get_vector_name()

        # Sparse query vector (BM25)
        sparse_embeddings = list(self._sparse_model.embed([query]))
        sparse_query = models.SparseVector(
            indices=sparse_embeddings[0].indices.tolist(),
            values=sparse_embeddings[0].values.tolist(),
        )

        # Prefetch limit: retrieve more candidates per branch for better RRF fusion
        prefetch_limit = max(limit * 2, 20)

        # Hybrid search with RRF (Reciprocal Rank Fusion)
        search_results = await self._client.query_points(
            collection_name=collection_name,
            prefetch=[
                models.Prefetch(
                    query=query_vector,
                    using=vector_name,
                    filter=query_filter,
                    limit=prefetch_limit,
                ),
                models.Prefetch(
                    query=sparse_query,
                    using=SPARSE_VECTOR_NAME,
                    filter=query_filter,
                    limit=prefetch_limit,
                ),
            ],
            query=models.FusionQuery(fusion=models.Fusion.RRF),
            limit=limit,
            query_filter=query_filter,
        )

        return [
            Entry(
                content=result.payload["document"],
                metadata=result.payload.get("metadata"),
            )
            for result in search_results.points
        ]

    async def _ensure_collection_exists(self, collection_name: str):
        """
        Ensure that the collection exists with both dense and sparse vector configs.
        :param collection_name: The name of the collection to ensure exists.
        """
        collection_exists = await self._client.collection_exists(collection_name)
        if not collection_exists:
            vector_size = self._embedding_provider.get_vector_size()
            vector_name = self._embedding_provider.get_vector_name()

            logger.info(
                "Creating collection '%s' with dense (%s, %d-dim) + sparse (%s) vectors",
                collection_name,
                vector_name,
                vector_size,
                SPARSE_VECTOR_NAME,
            )

            await self._client.create_collection(
                collection_name=collection_name,
                vectors_config={
                    vector_name: models.VectorParams(
                        size=vector_size,
                        distance=models.Distance.COSINE,
                    )
                },
                sparse_vectors_config={
                    SPARSE_VECTOR_NAME: models.SparseVectorParams(
                        modifier=models.Modifier.IDF,
                    )
                },
            )

            # Create payload indexes if configured
            if self._field_indexes:
                for field_name, field_type in self._field_indexes.items():
                    await self._client.create_payload_index(
                        collection_name=collection_name,
                        field_name=field_name,
                        field_schema=field_type,
                    )

            # Always create indexes for common metadata filter fields
            for meta_field in ("metadata.category", "metadata.source", "metadata.document_id"):
                try:
                    await self._client.create_payload_index(
                        collection_name=collection_name,
                        field_name=meta_field,
                        field_schema=models.PayloadSchemaType.KEYWORD,
                    )
                except Exception:
                    # Index may already exist via field_indexes config
                    pass

            logger.info("Collection '%s' created successfully.", collection_name)
