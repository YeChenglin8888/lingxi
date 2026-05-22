#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
古籍智能分块脚本 v2
按语义/主题分块，自动提取标签（十神、格局、五行、天干地支等）
"""

import os
import re
import json
from pathlib import Path
from typing import List, Dict, Set, Tuple, Optional
from collections import defaultdict

# 配置
INPUT_DIR = "古籍语料"
OUTPUT_DIR = "data/ancient_texts_v2"

# ==================== 标签体系 ====================

# 天干
TIANGAN = ['甲', '乙', '丙', '丁', '戊', '己', '庚', '辛', '壬', '癸']

# 地支
DIZHI = ['子', '丑', '寅', '卯', '辰', '巳', '午', '未', '申', '酉', '戌', '亥']

# 五行
WUXING = ['金', '木', '水', '火', '土']

# 十神
SHISHEN = [
    '正官', '偏官', '七杀', '正财', '偏财', '正印', '偏印', '枭神',
    '食神', '伤官', '比肩', '劫财', '阳刃', '羊刃', '禄', '刃'
]

# 格局
GEJU = [
    '正官格', '偏官格', '七杀格', '正财格', '偏财格', '正印格', '偏印格',
    '食神格', '伤官格', '建禄格', '羊刃格', '阳刃格',
    '从格', '从财格', '从杀格', '从儿格', '从势格',
    '化格', '化气格', '化木格', '化火格', '化土格', '化金格', '化水格',
    '专旺格', '曲直格', '炎上格', '稼穑格', '从革格', '润下格',
    '伤官见官', '伤官佩印', '财官双美', '食神制杀', '杀印相生',
    '身强', '身弱', '旺', '衰', '休', '囚', '死'
]

# 神煞
SHESHA = [
    '天乙贵人', '贵人', '太极贵人', '天德', '月德', '天德合', '月德合',
    '桃花', '咸池', '红艳', '红鸾', '天喜',
    '驿马', '华盖', '将星', '金舆', '禄神',
    '文昌', '文曲', '学堂', '词馆',
    '羊刃', '飞刃', '血刃', '灾煞', '劫煞', '亡神', '勾煞',
    '孤辰', '寡宿', '孤鸾', '阴差阳错', '十恶大败',
    '魁罡', '国印', '金神', '学堂',
    '空亡', '旬空', '截路空亡',
    '天罗', '地网', '铁蛇', '流霞', '吊客', '披头'
]

# 四柱相关
SIZHU = ['年柱', '月柱', '日柱', '时柱', '年干', '月干', '日干', '时干',
         '年支', '月支', '日支', '时支', '日主', '命主', '元神']

# 大运流年
DAYUN = ['大运', '流年', '小运', '流月', '流日', '运程', '岁运']

# 主题分类
THEMES = {
    '事业': ['官', '杀', '印', '事业', '功名', '仕途', '官运', '升迁', '职位', '权'],
    '财运': ['财', '财星', '财运', '求财', '富', '禄', '钱财', '财源', '经商'],
    '婚姻': ['妻', '夫', '配偶', '婚姻', '姻缘', '夫星', '妻星', '夫妻', '桃花', '感情', '婚运'],
    '子女': ['子', '女', '子女', '儿女', '子星', '女星', '嗣', '后代', '子息'],
    '健康': ['病', '疾', '健康', '身体', '寿', '灾', '祸', '凶', '疾病', '伤灾'],
    '性格': ['性', '情', '性格', '心性', '品行', '为人', '性情', '气质'],
    '六亲': ['父', '母', '兄', '弟', '姐', '妹', '父母', '兄弟', '姐妹', '六亲', '祖', '祖上'],
    '学业': ['印', '学', '考', '文', '科甲', '功名', '读书', '考试', '学业']
}

# 命理术语关键词
BZ_KEYWORDS = [
    '用神', '喜神', '忌神', '仇神', '闲神', '调候', '通关', '病药',
    '格局', '成格', '破格', '格高', '格低', '正格', '变格',
    '生克', '制化', '刑冲', '害合', '冲合', '刑合', '三合', '六合', '三会',
    '藏干', '透干', '通根', '得地', '得令', '得势',
    '长生', '沐浴', '冠带', '临官', '帝旺', '衰', '病', '死', '墓', '绝', '胎', '养',
    '节气', '月令', '提纲', '司令', '当令'
]


# ==================== 标签提取函数 ====================

def extract_tiangan(text: str) -> List[str]:
    """提取天干"""
    found = []
    for tg in TIANGAN:
        # 匹配天干，但排除一些常见词（如"甲天下"中的甲）
        pattern = rf'{tg}[\w\s]{{0,2}}(木|火|土|金|水|日|时|年|月|干|支|生|克|合|化)'
        if re.search(pattern, text) or re.search(rf'[{tg}]', text[:50]):  # 开头可能是标题
            found.append(tg)
    return list(set(found))


def extract_dizhi(text: str) -> List[str]:
    """提取地支"""
    found = []
    for dz in DIZHI:
        if dz in text:
            found.append(dz)
    return list(set(found))


def extract_wuxing(text: str) -> List[str]:
    """提取五行"""
    found = []
    for wx in WUXING:
        # 匹配五行相关表述
        patterns = [
            rf'{wx}旺',
            rf'{wx}衰',
            rf'{wx}多',
            rf'{wx}少',
            rf'{wx}生',
            rf'{wx}克',
            rf'{wx}日',
            rf'{wx}命',
            rf'属{wx}',
            rf'{wx}命',
        ]
        for p in patterns:
            if re.search(p, text):
                found.append(wx)
                break
    return list(set(found))


def extract_shishen(text: str) -> List[str]:
    """提取十神"""
    found = []
    for ss in SHISHEN:
        if ss in text:
            found.append(ss)
    return list(set(found))


def extract_geju(text: str) -> List[str]:
    """提取格局"""
    found = []
    for gj in GEJU:
        if gj in text:
            found.append(gj)
    return list(set(found))


def extract_shesha(text: str) -> List[str]:
    """提取神煞"""
    found = []
    for ss in SHESHA:
        if ss in text:
            found.append(ss)
    return list(set(found))


def extract_themes(text: str) -> List[str]:
    """提取主题"""
    found = []
    for theme, keywords in THEMES.items():
        for kw in keywords:
            if kw in text:
                found.append(theme)
                break
    return list(set(found))


def extract_bz_keywords(text: str) -> List[str]:
    """提取命理术语"""
    found = []
    for kw in BZ_KEYWORDS:
        if kw in text:
            found.append(kw)
    return found


def extract_all_tags(text: str) -> Dict:
    """提取所有标签"""
    return {
        'tiangan': extract_tiangan(text),
        'dizhi': extract_dizhi(text),
        'wuxing': extract_wuxing(text),
        'shishen': extract_shishen(text),
        'geju': extract_geju(text),
        'shesha': extract_shesha(text),
        'themes': extract_themes(text),
        'keywords': extract_bz_keywords(text)[:10]  # 限制关键词数量
    }


# ==================== 语义分块函数 ====================

def detect_section_title(line: str) -> Optional[str]:
    """检测是否是章节/段落标题"""
    line = line.strip()

    # 章节标题模式
    patterns = [
        (r'^论(.+)$', '论'),           # 论X、论X篇
        (r'^(.+)论$', '论'),           # X论
        (r'^(.+)篇$', '篇'),           # X篇
        (r'^(.+)章$', '章'),           # X章
        (r'^卷[一二三四五六七八九十]+', '卷'),  # 卷X
        (r'^第[一二三四五六七八九十]+[篇章部]', '章节'),  # 第X篇/章
        (r'^[一二三四五六七八九十]+[篇章部]', '章节'),  # 一篇/二章
        (r'^序$', '序'),
        (r'^凡例$', '凡例'),
        (r'^目录$', '目录'),
        (r'^附录', '附录'),
        (r'^总论', '总论'),
        (r'^提要', '提要'),
    ]

    for pattern, ptype in patterns:
        match = re.match(pattern, line)
        if match:
            return line

    # 检查是否是短标题行（可能是小节标题）
    if len(line) < 30 and len(line) > 1:
        # 如果行末没有句号，且下一行是正文，可能是标题
        if not line.endswith('。') and not line.endswith('，'):
            # 检查是否包含关键词
            keywords = ['论', '说', '诀', '法', '例', '格', '局', '神', '煞']
            for kw in keywords:
                if kw in line:
                    return line

    return None


def is_meaningful_content(text: str) -> bool:
    """判断是否是有意义的内容（非噪声）"""
    text = text.strip()

    if not text:
        return False

    # 保留短但有意义的内容
    short_meaningful = [
        r'^[明宋清汉唐元周秦魏晋南北朝]+$',  # 朝代
        r'^[一二三四五六七八九十百千]+$',  # 数字
        r'^[金木水火土]+$',  # 五行
        r'^[甲乙丙丁戊己庚辛壬癸]+$',  # 天干
        r'^[子丑寅卯辰巳午未申酉戌亥]+$',  # 地支
        r'^[卷第][一二三四五六七八九十]+$',  # 卷号简写
        r'^基础$', r'^总论$', r'^凡例$',  # 篇章关键词
    ]
    for p in short_meaningful:
        if re.match(p, text):
            return True

    # wiki噪声关键词（这些行确定是噪声）
    wiki_noise_words = [
        '此文档', '未完成', '改善这个页面', '协助改善',
        '原作内容还未录入', '一部分的原作内容',
        '这份文献应', '传统汉字', '简化字', '异体字',
        '校对时应以原文', '机器或人工转换', '不必要的问题',
        '文献应保留其底本', '汉字简化方案', '简化字总表',
        '简化字施行之前', '简化方案实施过程',
        '此作品在全世界', '作者逝世已经超过', '1931年',
        '公有领域', 'Public domain', 'false',
        '此作品來源不明', '歡迎補充', '查證而存有疑慮',
        '可靠來源', '掃描副本', '討論頁', '原創作品',
        '作品創建者', '自行添加此模板', '删除',
        '维基文库', '维基共享', '维基媒体', '资助维基',
        '隐私政策', '免责声明', 'Cookie', '开发者统计',
        '移动版', '特殊页面', '随机页面', '当前的新闻',
        '查看历史', '打印/导出', '图书', '帮助', '搜索',
    ]

    for kw in wiki_noise_words:
        # 精确匹配噪声行（短行包含关键词，或关键词就是整行）
        if text == kw or (kw in text and len(text) <= len(kw) + 15):
            return False

    # 分隔符行
    if re.match(r'^[=\-\─—]+$', text) and len(text) >= 5:
        return False

    # 书名单独一行跳过
    if re.match(r'^《[^》]+》$', text):
        return False

    # 导航按钮
    if re.match(r'^[◀▶]+$', text) or '下一卷' in text or '上一卷' in text:
        return False

    # 作者行保留（但有"作者："的保留，因为后续是正文）
    if text == '作者：':
        return True

    return True


def clean_raw_text(text: str) -> str:
    """全文预清洗：逐行过滤wiki噪声"""
    lines = text.split('\n')
    cleaned = []

    for line in lines:
        stripped = line.strip()
        if is_meaningful_content(stripped):
            cleaned.append(stripped)

    return '\n'.join(cleaned)


def smart_chunk_text(text: str, book_name: str) -> List[Dict]:
    """
    智能分块：先按section标题分段，再在段落内按语义边界细分
    """
    # 先做全文清洗
    text = clean_raw_text(text)

    lines = text.split('\n')
    chunks = []

    current_section = "正文"
    current_content = []
    chunk_id = 0

    def flush_chunk():
        nonlocal chunk_id, current_content
        if not current_content:
            return
        content_text = '\n'.join(current_content).strip()
        if len(content_text) >= 20:
            chunk_id += 1
            tags = extract_all_tags(content_text)
            chunks.append({
                'id': chunk_id,
                'book_name': book_name,
                'section': current_section,
                'content': content_text,
                'length': len(content_text),
                'tags': tags,
                'tag_summary': summarize_tags(tags)
            })
        current_content = []

    def try_split_long_content(content_lines: List[str]) -> List[List[str]]:
        """将过长的内容按语义边界拆分为多个小段"""
        full_text = '\n'.join(content_lines)
        # 如果总长度在合理范围内，不拆分
        if len(full_text) <= 500:
            return [content_lines]

        result = []
        current = []

        for line in content_lines:
            current.append(line)
            joined = '\n'.join(current)

            # 在以下情况断开：
            # 1. 累积超过500字符且当前行以句号等结尾
            # 2. 累积超过800字符强制断开
            if (len(joined) >= 500 and (line.endswith('。') or line.endswith('！') or line.endswith('？'))) \
               or len(joined) >= 800:
                result.append(current)
                current = []

        if current:
            # 把残余合并到上一段（如果上一段不太长）
            if result and len('\n'.join(result[-1])) + len('\n'.join(current)) <= 800:
                result[-1].extend(current)
            else:
                result.append(current)

        return result if result else [content_lines]

    for line in lines:
        stripped = line.strip()
        if not stripped:
            continue

        # 检测章节标题
        section_title = detect_section_title(stripped)
        if section_title:
            flush_chunk()
            current_section = section_title
            continue

        current_content.append(stripped)

        # 累积内容达到阈值时检查是否可以切分
        joined = '\n'.join(current_content)
        if len(joined) >= 500:
            # 尝试按语义边界切分
            sub_blocks = try_split_long_content(current_content)
            if len(sub_blocks) > 1:
                # 保存除最后一块外的所有子块
                for sub in sub_blocks[:-1]:
                    sub_text = '\n'.join(sub).strip()
                    if len(sub_text) >= 20:
                        chunk_id += 1
                        tags = extract_all_tags(sub_text)
                        chunks.append({
                            'id': chunk_id,
                            'book_name': book_name,
                            'section': current_section,
                            'content': sub_text,
                            'length': len(sub_text),
                            'tags': tags,
                            'tag_summary': summarize_tags(tags)
                        })
                current_content = sub_blocks[-1]
            else:
                # 单块超过500字符，在句号处断开
                if stripped.endswith('。') or stripped.endswith('！') or stripped.endswith('？'):
                    flush_chunk()

    # 保存最后一段
    flush_chunk()

    return chunks


def summarize_tags(tags: Dict) -> str:
    """生成标签摘要，便于快速浏览"""
    parts = []

    if tags['tiangan']:
        parts.append(f"天干:{''.join(tags['tiangan'])}")
    if tags['dizhi']:
        parts.append(f"地支:{''.join(tags['dizhi'])}")
    if tags['wuxing']:
        parts.append(f"五行:{''.join(tags['wuxing'])}")
    if tags['shishen']:
        parts.append(f"十神:{','.join(tags['shishen'][:3])}")
    if tags['geju']:
        parts.append(f"格局:{','.join(tags['geju'][:2])}")
    if tags['shesha']:
        parts.append(f"神煞:{','.join(tags['shesha'][:2])}")
    if tags['themes']:
        parts.append(f"主题:{','.join(tags['themes'])}")
    if tags['keywords']:
        parts.append(f"术语:{','.join(tags['keywords'][:3])}")

    return ' | '.join(parts) if parts else '通用'


# ==================== 主处理函数 ====================

def process_book(filepath: str) -> List[Dict]:
    """处理单本书籍"""
    book_name = Path(filepath).stem

    with open(filepath, 'r', encoding='utf-8') as f:
        raw_text = f.read()

    chunks = smart_chunk_text(raw_text, book_name)
    return chunks


def process_all_books():
    """处理所有书籍"""
    input_path = Path(INPUT_DIR)
    output_path = Path(OUTPUT_DIR)
    output_path.mkdir(parents=True, exist_ok=True)

    txt_files = list(input_path.glob('*.txt'))

    print(f"找到 {len(txt_files)} 本书")
    print("=" * 60)

    all_chunks = []
    book_stats = {}

    for filepath in txt_files:
        print(f"\n处理: {filepath.name}")
        chunks = process_book(str(filepath))

        book_name = Path(filepath).stem
        book_stats[book_name] = {
            'total_chunks': len(chunks),
            'total_chars': sum(c['length'] for c in chunks),
            'tag_stats': count_tags(chunks)
        }
        all_chunks.extend(chunks)

        # 保存单本书的JSON
        book_json_path = output_path / f"{book_name}.json"
        with open(book_json_path, 'w', encoding='utf-8') as f:
            json.dump(chunks, f, ensure_ascii=False, indent=2)
        print(f"  -> {len(chunks)} 个语义块")

    # 保存合并文件
    all_json_path = output_path / "all_books_chunks.json"
    with open(all_json_path, 'w', encoding='utf-8') as f:
        json.dump(all_chunks, f, ensure_ascii=False, indent=2)

    # 打印统计
    print("\n" + "=" * 60)
    print("处理完成！统计信息：")
    print("=" * 60)

    for book_name, stats in book_stats.items():
        print(f"\n【{book_name}】")
        print(f"  语义块数: {stats['total_chunks']}")
        print(f"  总字符数: {stats['total_chars']}")
        print(f"  标签分布: ")
        for tag_type, count in sorted(stats['tag_stats'].items(), key=lambda x: -x[1])[:5]:
            print(f"    {tag_type}: {count}")

    # 保存完整统计
    stats_path = output_path / "processing_stats.json"
    with open(stats_path, 'w', encoding='utf-8') as f:
        json.dump({
            'books': book_stats,
            'total_chunks': len(all_chunks),
            'total_chars': sum(c['length'] for c in all_chunks)
        }, f, ensure_ascii=False, indent=2)

    print(f"\n总计: {len(all_chunks)} 个语义块")
    print(f"输出目录: {output_path}")


def count_tags(chunks: List[Dict]) -> Dict[str, int]:
    """统计标签出现次数"""
    tag_counts = defaultdict(int)

    for chunk in chunks:
        tags = chunk['tags']
        for tag_type in ['tiangan', 'dizhi', 'wuxing', 'shishen', 'geju', 'shesha', 'themes']:
            for tag in tags[tag_type]:
                tag_counts[f"{tag_type}:{tag}"] += 1

    return dict(tag_counts)


if __name__ == "__main__":
    process_all_books()