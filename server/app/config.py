from pydantic_settings import BaseSettings
from functools import lru_cache
import os

# 让 .env 文件路径相对于配置文件所在目录，支持从任意位置启动
_config_dir = os.path.dirname(os.path.abspath(__file__))
_env_file = os.path.join(os.path.dirname(_config_dir), ".env")


class Settings(BaseSettings):
    # LLM配置
    llm_api_key: str = ""
    llm_model: str = "qwen3.6-plus"
    llm_base_url: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"

    # Embedding配置（云端模式）
    embedding_api_key: str = ""
    embedding_model: str = "text-embedding-v4"

    # 向量存储模式: local 或 milvus
    vector_mode: str = "local"

    # 本地模式配置
    local_embedding_data: str = "data/embeddings_v2"
    local_embedding_dim: int = 512

    # Milvus配置
    milvus_host: str = "localhost"
    milvus_port: int = 19530
    milvus_collection: str = "ancient_texts"

    # 云端向量维度
    vector_dim: int = 1024

    # RAG配置
    rag_top_k: int = 3

    # FastAPI
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    # MySQL配置
    mysql_host: str = "localhost"
    mysql_port: int = 3306
    mysql_user: str = "root"
    mysql_password: str = ""
    mysql_database: str = "lingxi_bazi"

    # Redis配置
    redis_host: str = "localhost"
    redis_port: int = 6379
    redis_password: str = ""
    redis_db: int = 0

    # JWT配置
    jwt_secret: str = ""
    jwt_algorithm: str = "HS256"
    jwt_expire_hours: int = 168

    # CORS配置
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    class Config:
        env_file = _env_file
        env_file_encoding = "utf-8"


@lru_cache()
def get_settings() -> Settings:
    return Settings()


def get_jwt_secret() -> str:
    """获取 JWT 密钥，确保非空且非默认值"""
    settings = get_settings()
    if not settings.jwt_secret or settings.jwt_secret == "lingxi-bazi-secret-key":
        raise RuntimeError("JWT_SECRET 环境变量未设置或使用默认值，请设置一个安全的随机密钥")
    return settings.jwt_secret