import re
from typing import List, Tuple


class SecurityFilter:
    """安全过滤服务：敏感词检测与过滤"""

    def __init__(self):
        self.sensitive_words = self._load_sensitive_words()

    def _load_sensitive_words(self) -> set:
        """加载敏感词库"""
        words = {
            # 政治敏感词（示例，实际应从配置或数据库加载）
            "反动", "颠覆", "分裂",
            # 色情词汇
            "黄色", "色情",
            # 暴力词汇
            "暴力", "恐怖", "杀人",
            # 赌博相关
            "赌博", "博彩", "六合彩",
            # 诈骗相关
            "诈骗", "骗钱", "传销",
        }
        return words

    def check(self, text: str) -> Tuple[bool, List[str]]:
        """检查文本是否包含敏感词

        Returns:
            (is_safe, matched_words) - 是否安全，匹配到的敏感词列表
        """
        matched = []
        text_lower = text.lower()

        for word in self.sensitive_words:
            if word in text_lower:
                matched.append(word)

        return len(matched) == 0, matched

    def is_valid_query(self, query: str) -> Tuple[bool, str]:
        """验证用户查询是否合法

        Returns:
            (is_valid, error_message)
        """
        if not query or not query.strip():
            return False, "查询内容不能为空"

        if len(query) > 2000:
            return False, "查询内容过长，请限制在2000字以内"

        is_safe, matched = self.check(query)
        if not is_safe:
            return False, f"查询包含敏感内容，请修改后重试"

        return True, ""

    def sanitize_input(self, text: str) -> str:
        """清理用户输入，防止注入攻击"""
        # 移除潜在的 HTML 标签
        text = re.sub(r'<[^>]+>', '', text)
        # 移除控制字符
        text = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', text)
        return text.strip()


security_filter: SecurityFilter = None


def get_security_filter() -> SecurityFilter:
    global security_filter
    if security_filter is None:
        security_filter = SecurityFilter()
    return security_filter
