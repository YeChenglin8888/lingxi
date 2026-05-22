#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
古籍文本向量化脚本
使用 sentence-transformers 对chunk文本进行向量化
"""

import os
import json
import numpy as np
from pathlib import Path
from typing import List, Dict
import time

# 配置
INPUT_DIR = "data/ancient_texts_v2"  # 使用v2语义分块结果
OUTPUT_DIR = "data/embeddings_v2"

# Embedding模型选择
# 推荐中文模型：
# 1. BAAI/bge-small-zh-v1.5 (快速，维度512)
# 2. BAAI/bge-large-zh-v1.5 (更准确，维度1024)
# 3. shibing624/text2vec-base-chinese (中等，维度768)
EMBEDDING_MODEL = "BAAI/bge-small-zh-v1.5"

# 是否使用本地模型（如果为False，需要配置OpenAI API）
USE_LOCAL_MODEL = True


def load_chunks(filepath: str) -> List[Dict]:
    """加载JSON格式的chunks"""
    with open(filepath, 'r', encoding='utf-8') as f:
        return json.load(f)


def get_embeddings_local(texts: List[str], model_name: str) -> np.ndarray:
    """使用本地模型获取embeddings"""
    from sentence_transformers import SentenceTransformer

    print(f"加载模型: {model_name}")
    model = SentenceTransformer(model_name)

    print(f"开始向量化 {len(texts)} 个文本块...")
    embeddings = model.encode(texts, show_progress_bar=True, batch_size=32)

    return embeddings


def get_embeddings_openai(texts: List[str]) -> np.ndarray:
    """使用OpenAI API获取embeddings（需要配置API key）"""
    import openai

    embeddings = []
    batch_size = 100

    for i in range(0, len(texts), batch_size):
        batch = texts[i:i + batch_size]
        response = openai.Embedding.create(
            model="text-embedding-3-large",
            input=batch
        )
        batch_embeddings = [item['embedding'] for item in response['data']]
        embeddings.extend(batch_embeddings)
        print(f"已处理 {min(i + batch_size, len(texts))}/{len(texts)} 个文本块")

    return np.array(embeddings)


def process_embeddings():
    """处理所有书籍的embeddings"""
    input_path = Path(INPUT_DIR)
    output_path = Path(OUTPUT_DIR)
    output_path.mkdir(parents=True, exist_ok=True)

    # 加载所有chunks
    all_chunks_file = input_path / "all_books_chunks.json"
    if not all_chunks_file.exists():
        # 如果没有合并文件，遍历单本书的JSON
        all_chunks = []
        for json_file in input_path.glob('*.json'):
            if json_file.name == "processing_stats.json":
                continue
            chunks = load_chunks(str(json_file))
            all_chunks.extend(chunks)
    else:
        all_chunks = load_chunks(str(all_chunks_file))

    print(f"总共有 {len(all_chunks)} 个文本块")
    print(f"使用模型: {EMBEDDING_MODEL}")

    # 提取文本内容
    texts = [chunk['content'] for chunk in all_chunks]

    # 获取embeddings
    start_time = time.time()

    if USE_LOCAL_MODEL:
        embeddings = get_embeddings_local(texts, EMBEDDING_MODEL)
    else:
        embeddings = get_embeddings_openai(texts)

    elapsed_time = time.time() - start_time
    print(f"向量化完成，耗时 {elapsed_time:.2f} 秒")
    print(f"Embedding维度: {embeddings.shape[1]}")

    # 保存embeddings为numpy格式
    embeddings_file = output_path / "embeddings.npy"
    np.save(str(embeddings_file), embeddings)
    print(f"Embeddings已保存到: {embeddings_file}")

    # 保存chunk元数据（不含content，减小文件大小）
    metadata = []
    for chunk in all_chunks:
        metadata.append({
            'id': chunk['id'],
            'book_name': chunk['book_name'],
            'section': chunk.get('section', chunk.get('chapter', '正文')),  # v2用section, v1用chapter
            'length': chunk['length'],
            'tag_summary': chunk.get('tag_summary', '')
        })

    metadata_file = output_path / "chunk_metadata.json"
    with open(metadata_file, 'w', encoding='utf-8') as f:
        json.dump({
            'model': EMBEDDING_MODEL,
            'dimension': embeddings.shape[1],
            'total_chunks': len(all_chunks),
            'chunks': metadata
        }, f, ensure_ascii=False, indent=2)
    print(f"元数据已保存到: {metadata_file}")

    # 同时保存带content的完整版本（用于RAG检索时获取原文）
    full_data_file = output_path / "full_chunks_with_embeddings.json"
    full_data = []
    for i, chunk in enumerate(all_chunks):
        full_data.append({
            'id': chunk['id'],
            'book_name': chunk['book_name'],
            'section': chunk.get('section', chunk.get('chapter', '正文')),
            'content': chunk['content'],
            'tags': chunk.get('tags', {}),
            'tag_summary': chunk.get('tag_summary', ''),
            'embedding': embeddings[i].tolist()  # 转为list以便JSON序列化
        })

    with open(full_data_file, 'w', encoding='utf-8') as f:
        json.dump(full_data, f, ensure_ascii=False)

    print(f"完整数据已保存到: {full_data_file}")
    print(f"文件大小: {os.path.getsize(full_data_file) / 1024 / 1024:.2f} MB")

    return embeddings


if __name__ == "__main__":
    process_embeddings()