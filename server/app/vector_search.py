from typing import List
from app.config import get_settings
from app.embedding import get_embedding
from app.milvus_client import get_milvus


class VectorSearchService:
    def __init__(self):
        self.settings = get_settings()
        self.embedding = get_embedding()

        if self.settings.vector_mode == "milvus":
            self.milvus = get_milvus()

    def search(self, query: str, top_k: int = None) -> List[dict]:
        """向量检索"""
        if top_k is None:
            top_k = self.settings.rag_top_k

        if self.settings.vector_mode == "local":
            # 本地模式：直接使用embedding服务
            return self.embedding.search(query, top_k)
        else:
            # Milvus模式：生成query向量 + Milvus检索
            query_vector = self.embedding.embed_single(query)
            results = self.milvus.search(query_vector, top_k)

            search_results = []
            for hit in results:
                entity = hit.get("entity", {})
                search_results.append({
                    "id": str(hit.get("id", "")),
                    "content": entity.get("content", ""),
                    "metadata": entity.get("metadata", {}),
                    "score": hit.get("distance", 0)
                })
            return search_results

    def index_document(self, content: str, title: str = "", source: str = ""):
        """文档索引（仅Milvus模式可用）"""
        if self.settings.vector_mode != "milvus":
            raise NotImplementedError("文档索引仅支持milvus模式")

        from app.document_chunker import get_chunker
        chunker = get_chunker()
        chunks = chunker.chunk(content, title, source)

        if not chunks:
            return

        texts = [c["content"] for c in chunks]
        vectors = self.embedding.embed_batch(texts)

        metadatas = []
        for i, c in enumerate(chunks):
            metadatas.append({
                "title": c["title"],
                "section": c["section"],
                "source": c["source"],
                "chunk_index": i,
                "total_chunks": len(chunks)
            })

        self.milvus.insert(vectors, texts, metadatas)
        print(f"[Milvus] 已索引 {len(chunks)} 个chunk")


vector_search_service: VectorSearchService = None


def get_vector_search() -> VectorSearchService:
    global vector_search_service
    if vector_search_service is None:
        vector_search_service = VectorSearchService()
    return vector_search_service