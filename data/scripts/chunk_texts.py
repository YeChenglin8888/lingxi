#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
古籍文本处理脚本
功能：清洗原始文本 -> 分块 -> JSON化 -> 向量化
"""

import os
import re
import json
from pathlib import Path
from typing import List, Dict, Optional

# 配置
INPUT_DIR = "古籍语料"
OUTPUT_DIR = "data/ancient_texts"
CHUNK_SIZE = 500  # 设计文档要求：每条原文Chunk限制500字符
MIN_CHUNK_SIZE = 50  # 最小chunk大小，太短的片段不单独成块

# 维基文库噪声模式
WIKI_NOISE_PATTERNS = [
    r'此文档未完成',
    r'一部分的原作内容还未录入',
    r'请尽量协助改善这个页面',
    r'这份文献应全部或部分使用传统汉字',
    r'而非简化字',
    r'校对时应以原文为准',
    r'特别注意简化字与繁体字之间的一对多的对应关系',
    r'异体字的使用',
    r'如果无法直接校对原文',
    r'请勿进行机器或人工转换',
    r'以避免产生不必要的问题',
    r'一般而言，文献应保留其底本所使用的汉字',
    r'中国大陆自\d+年起分批推行',
    r'汉字简化方案',
    r'于\d+年发表',
    r'简化字总表',
    r'新加坡于\d+年颁行',
    r'简体字表',
    r'\d+年起完全采用中国大陆简化字方案',
    r'简化字施行之前的文献',
    r'如\d+年前的文献',
    r'未施行简化字的地区文献',
    r'以及\d+年\d+月\d+日',
    r'联合国大会\d+号决议',
    r'之前的联合国文件',
    r'通常应保留使用传统汉字',
    r'在汉字简化方案实施过程中出现的只有部分汉字被简化的文档',
    r'如中华人民共和国和蒙古人民共和国边界条约等',
    r'通常应以原文形式保存',
    r'作者：',
    r'编辑',
    r'讨论',
    r'阅读',
    r'查看历史',
    r'工具',
    r'特殊页面',
    r'打印/导出',
    r'创建账户',
    r'登录',
    r'导航',
    r'首页',
    r'随机页面',
    r'当前的新闻',
    r'图书',
    r'维基文库',
    r'帮助',
    r'资助维基文库',
    r'搜索',
    r'本页面最后编辑于',
    r'维基媒体基金会',
    r'隐私政策',
    r'关于维基文库',
    r'免责声明',
    r'代码',
    r'开发者统计',
    r'Cookie声明',
    r'移动版视图',
    r'此作品在全世界都属于公有领域',
    r'因为著作权已经过期',
    r'作者逝世于\d+年以上',
    r'在作者所在国以及美国',
    r'请注意其中少数作品可能在某些国家不受著作权保护',
    r'在受著作权保护的国家使用这些作品',
    r'可能需要获得许可',
    r'维基文库',
]

def clean_text(text: str) -> str:
    """清洗文本，去除维基文库的噪声"""
    lines = text.split('\n')
    cleaned_lines = []

    for line in lines:
        line = line.strip()
        if not line:
            continue

        # 检查是否是噪声行
        is_noise = False
        for pattern in WIKI_NOISE_PATTERNS:
            if re.search(pattern, line):
                is_noise = True
                break

        # 检查是否是短噪声（链接、编辑按钮等）
        if len(line) < 30 and re.search(r'^[\[\]（）\s·：:]+$', line):
            is_noise = True

        if not is_noise:
            cleaned_lines.append(line)

    return '\n'.join(cleaned_lines)


def detect_chapters(text: str, book_name: str) -> List[Dict]:
    """
    检测章节边界并分块
    返回：[{chapter: 章节名, content: 内容, start_line: 起始行}]
    """
    chapters = []
    lines = text.split('\n')

    # 章节标题模式
    chapter_patterns = [
        r'^卷[一二三四五六七八九十百零]+',  # 卷一、卷二等
        r'^第[一二三四五六七八九十百零]+[篇章部集]',  # 第一篇、第二章等
        r'^[一二三四五六七八九十百零]+[篇章部集]',  # 一篇、二章等
        r'^序$',
        r'^序言$',
        r'^前言$',
        r'^自序$',
        r'^目录$',
        r'^绪论$',
        r'^凡例$',
        r'^[上中下][篇章部]',  # 上篇、中篇、下篇
        r'^附录',
    ]

    current_chapter = "正文"
    current_content = []

    for line in lines:
        line_stripped = line.strip()

        # 检查是否是新章节开始
        is_new_chapter = False
        new_chapter_name = None

        for pattern in chapter_patterns:
            match = re.match(pattern, line_stripped)
            if match:
                is_new_chapter = True
                new_chapter_name = line_stripped
                break

        # 特殊处理：如果行很短且可能是章节标题
        if len(line_stripped) < 20 and line_stripped and not current_content:
            # 可能是章节标题，但还没内容
            pass

        if is_new_chapter and current_content:
            # 保存当前章节
            chapters.append({
                'chapter': current_chapter,
                'content': '\n'.join(current_content)
            })
            current_chapter = new_chapter_name
            current_content = []
        else:
            current_content.append(line)

    # 保存最后一个章节
    if current_content:
        chapters.append({
            'chapter': current_chapter,
            'content': '\n'.join(current_content)
        })

    return chapters


def chunk_content(content: str, max_size: int = CHUNK_SIZE, min_size: int = MIN_CHUNK_SIZE) -> List[str]:
    """
    将内容分块，每块不超过max_size字符
    尝试按句子/段落边界分割，避免在句子中间断开
    """
    chunks = []

    # 先按段落分割
    paragraphs = re.split(r'\n+', content)

    current_chunk = ""
    for para in paragraphs:
        para = para.strip()
        if not para:
            continue

        # 如果当前段落本身就超过限制，需要按句子分割
        if len(para) > max_size:
            # 按句子分割（中文句号、问号、感叹号等）
            sentences = re.split(r'[。！？；：]', para)
            for sent in sentences:
                sent = sent.strip()
                if not sent:
                    continue

                if len(current_chunk) + len(sent) + 1 <= max_size:
                    current_chunk += sent + '。'
                else:
                    if current_chunk and len(current_chunk) >= min_size:
                        chunks.append(current_chunk.strip())
                    current_chunk = sent + '。'
        else:
            # 段落不长，尝试合并
            if len(current_chunk) + len(para) + 1 <= max_size:
                current_chunk += '\n' + para if current_chunk else para
            else:
                if current_chunk and len(current_chunk) >= min_size:
                    chunks.append(current_chunk.strip())
                current_chunk = para

    # 保存最后一个chunk
    if current_chunk and len(current_chunk) >= min_size:
        chunks.append(current_chunk.strip())

    return chunks


def process_book(filepath: str) -> List[Dict]:
    """
    处理单本书籍，返回chunk列表
    每个chunk格式：{book_name, chapter, content, chunk_id}
    """
    book_name = Path(filepath).stem

    # 读取原始文本
    with open(filepath, 'r', encoding='utf-8') as f:
        raw_text = f.read()

    # 清洗文本
    cleaned_text = clean_text(raw_text)

    # 如果清洗后内容太少，可能是格式问题
    if len(cleaned_text) < 100:
        print(f"警告: {book_name} 清洗后内容过少，保留原始内容")
        cleaned_text = raw_text

    # 检测章节
    chapters = detect_chapters(cleaned_text, book_name)

    # 生成chunks
    all_chunks = []
    chunk_id = 0

    for chapter in chapters:
        chapter_name = chapter['chapter']
        chapter_content = chapter['content']

        # 分块
        content_chunks = chunk_content(chapter_content)

        for chunk_text in content_chunks:
            chunk_id += 1
            all_chunks.append({
                'id': chunk_id,
                'book_name': book_name,
                'chapter': chapter_name,
                'content': chunk_text,
                'length': len(chunk_text)
            })

    return all_chunks


def process_all_books():
    """处理所有书籍"""
    input_path = Path(INPUT_DIR)
    output_path = Path(OUTPUT_DIR)
    output_path.mkdir(parents=True, exist_ok=True)

    # 查找所有txt文件
    txt_files = list(input_path.glob('*.txt'))

    print(f"找到 {len(txt_files)} 本书")
    print("=" * 50)

    all_chunks = []
    book_stats = {}

    for filepath in txt_files:
        print(f"\n处理: {filepath.name}")
        chunks = process_book(str(filepath))

        book_name = Path(filepath).stem
        book_stats[book_name] = {
            'total_chunks': len(chunks),
            'total_chars': sum(c['length'] for c in chunks)
        }
        all_chunks.extend(chunks)

        # 单本书的JSON
        book_json_path = output_path / f"{book_name}.json"
        with open(book_json_path, 'w', encoding='utf-8') as f:
            json.dump(chunks, f, ensure_ascii=False, indent=2)
        print(f"  -> {len(chunks)} 个chunks, 保存到 {book_json_path}")

    # 合并所有书籍的JSON
    all_json_path = output_path / "all_books_chunks.json"
    with open(all_json_path, 'w', encoding='utf-8') as f:
        json.dump(all_chunks, f, ensure_ascii=False, indent=2)

    # 统计信息
    print("\n" + "=" * 50)
    print("处理完成！统计信息：")
    print("=" * 50)

    total_chunks = 0
    total_chars = 0
    for book_name, stats in book_stats.items():
        print(f"  {book_name}: {stats['total_chunks']} chunks, {stats['total_chars']} 字符")
        total_chunks += stats['total_chunks']
        total_chars += stats['total_chars']

    print(f"\n总计: {total_chunks} chunks, {total_chars} 字符")
    print(f"输出目录: {output_path}")

    # 保存统计信息
    stats_path = output_path / "processing_stats.json"
    with open(stats_path, 'w', encoding='utf-8') as f:
        json.dump({
            'books': book_stats,
            'total': {
                'chunks': total_chunks,
                'chars': total_chars
            }
        }, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    process_all_books()