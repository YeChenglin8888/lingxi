from pymilvus import MilvusClient
from app.config import get_settings


class MilvusService:
    def __init__(self):
        self.settings = get_settings()
        self.client = MilvusClient(
            uri=f"http://{self.settings.milvus_host}:{self.settings.milvus_port}"
        )
        self.collection_name = self.settings.milvus_collection
        self._ensure_collection()

    def _ensure_collection(self):
        if not self.client.has_collection(self.collection_name):
            self.client.create_collection(
                collection_name=self.collection_name,
                dimension=self.settings.vector_dim,
                auto_id=True,
                metric_type="COSINE"
            )
            print(f"[Milvus] 已创建collection: {self.collection_name}")

    def insert(self, vectors: list, content: list, metadata: list):
        data = [
            {"vector": v, "content": c, "metadata": m}
            for v, c, m in zip(vectors, content, metadata)
        ]
        self.client.insert(collection_name=self.collection_name, data=data)

    def search(self, query_vector: list, top_k: int = 5) -> list:
        results = self.client.search(
            collection_name=self.collection_name,
            data=[query_vector],
            limit=top_k,
            output_fields=["content", "metadata"]
        )
        return results[0] if results else []

    def delete_by_source(self, source: str):
        self.client.delete(
            collection_name=self.collection_name,
            filter=f'metadata["source"] == "{source}"'
        )


milvus_service: MilvusService = None


def get_milvus() -> MilvusService:
    global milvus_service
    if milvus_service is None:
        milvus_service = MilvusService()
    return milvus_service