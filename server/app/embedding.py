import json
import numpy as np
from pathlib import Path
from openai import OpenAI
from sentence_transformers import SentenceTransformer
from app.config import get_settings


class LocalEmbedding:
    """本地Embedding（加载已有数据）"""

    def __init__(self, settings):
        self.settings = settings
        self.data_path = Path(settings.local_embedding_data)
        self.model_name = "BAAI/bge-small-zh-v1.5"

        # 加载embedding模型
        self.model = SentenceTransformer(self.model_name)
        self._load_data()

    def _load_data(self):
        embeddings_file = self.data_path / "embeddings.npy"
        self.embeddings = np.load(str(embeddings_file))
        print(f"[Local] 已加载embeddings: shape={self.embeddings.shape}")

        full_data_file = self.data_path / "full_chunks_with_embeddings.json"
        with open(full_data_file, 'r', encoding='utf-8') as f:
            self.chunks = json.load(f)
        print(f"[Local] 已加载chunks: {len(self.chunks)} 条")

        metadata_file = self.data_path / "chunk_metadata.json"
        with open(metadata_file, 'r', encoding='utf-8') as f:
            self.metadata = json.load(f)

    def embed_single(self, text: str) -> list:
        return self.model.encode(text).tolist()

    def embed_batch(self, texts: list) -> list:
        return self.model.encode(texts).tolist()

    def search(self, query: str, top_k: int) -> list:
        query_vec = self.model.encode(query)
        similarities = self._cosine_similarity(query_vec, self.embeddings)
        top_indices = np.argsort(similarities)[::-1][:top_k]

        results = []
        for idx in top_indices:
            chunk = self.chunks[idx]
            results.append({
                "id": chunk["id"],
                "content": chunk["content"],
                "book_name": chunk["book_name"],
                "section": chunk.get("section", ""),
                "tag_summary": chunk.get("tag_summary", ""),
                "score": float(similarities[idx])
            })
        return results

    def _cosine_similarity(self, query_vec, embeddings):
        query_norm = query_vec / np.linalg.norm(query_vec)
        embeddings_norm = embeddings / np.linalg.norm(embeddings, axis=1, keepdims=True)
        return np.dot(embeddings_norm, query_norm)


class CloudEmbedding:
    """云端DashScope Embedding"""

    def __init__(self, settings):
        self.settings = settings
        self.client = OpenAI(
            api_key=settings.embedding_api_key,
            base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
        )

    def embed_single(self, text: str) -> list:
        response = self.client.embeddings.create(
            model=self.settings.embedding_model,
            input=text,
            dimensions=self.settings.vector_dim
        )
        return response.data[0].embedding

    def embed_batch(self, texts: list) -> list:
        response = self.client.embeddings.create(
            model=self.settings.embedding_model,
            input=texts,
            dimensions=self.settings.vector_dim
        )
        return [item.embedding for item in response.data]


class EmbeddingService:
    def __init__(self):
        self.settings = get_settings()
        if self.settings.vector_mode == "local":
            self._impl = LocalEmbedding(self.settings)
        else:
            self._impl = CloudEmbedding(self.settings)

    def embed_single(self, text: str) -> list:
        return self._impl.embed_single(text)

    def embed_batch(self, texts: list) -> list:
        return self._impl.embed_batch(texts)

    def search(self, query: str, top_k: int = None) -> list:
        """仅local模式支持直接search"""
        if hasattr(self._impl, 'search'):
            return self._impl.search(query, top_k or self.settings.rag_top_k)
        raise NotImplementedError("Cloud模式请使用VectorSearchService.search()")


embedding_service: EmbeddingService = None


def get_embedding() -> EmbeddingService:
    global embedding_service
    if embedding_service is None:
        embedding_service = EmbeddingService()
    return embedding_service