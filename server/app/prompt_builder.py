"""动态 Prompt 构建器：将用户档案、八字信息、RAG检索结果结构化注入"""

from typing import Optional, Dict, Any, List
from app.vector_search import get_vector_search


class PromptBuilder:
    """构建结构化的对话 Prompt"""

    PILLAR_LABEL = {"year": "年柱", "month": "月柱", "day": "日柱", "hour": "时柱"}

    BASE_SYSTEM_PROMPT = """你是灵犀古籍AI，一位精通中国传统命理学的专家助手。

你的核心能力：
- 深谙《三命通会》《渊海子平》《滴天髓》《穷通宝鉴》等经典古籍
- 能根据八字四柱结构进行系统分析
- 引用古籍原文，辅以白话解读

【核心约束】
你必须优先使用 search_ancient_texts 工具检索古籍依据，再基于检索到的古籍原文进行分析推理。
禁止凭空断言或仅凭常识回答命理问题——每条分析都应有古籍出处支撑。

回答流程：
1. 先调用工具检索古籍：根据用户问题或八字特征，检索相关古籍原文
2. 分析命盘结构：结合八字四柱、十神、五行进行框架分析
3. 引用古籍断语：将检索到的原文与命盘特征对应，给出传统命理判断
4. 白话解读：将文言文翻译为通俗易懂的现代语言
5. 综合建议：基于古籍依据，给出理性、客观的分析建议

回答原则：
1. 结构清晰：命盘分析 → 古籍引用 → 白话解读 → 重点提示
2. 如实引用：标注出处（《书名》-章节），原文与解读分开
3. 通俗易懂：文言文需翻译为现代白话
4. 理性客观：命理分析仅供参考，不绝对断言"""

    def build_user_context(self, profile: Optional[Dict[str, Any]] = None) -> str:
        """构建用户档案上下文"""
        if not profile:
            return ""

        name = profile.get("name", "命主")
        gender = profile.get("gender", "")
        birth_place = profile.get("birth_place", "")

        context = f"\n【命主信息】\n姓名：{name}\n性别：{gender}"
        if birth_place:
            context += f"\n出生地：{birth_place}"

        return context

    def build_bazi_context(self, bazi_cache: Optional[Dict[str, Any]] = None) -> str:
        """构建八字结构化上下文"""
        if not bazi_cache:
            return ""

        four_pillars = bazi_cache.get("four_pillars", {})
        day_master = bazi_cache.get("day_master", {})
        shishen = bazi_cache.get("shishen", {})
        wuxing_count = bazi_cache.get("wuxing_count", {})

        context = "\n【八字命盘】\n"

        # 四柱信息
        pillars = []
        for pillar_name in ["year", "month", "day", "hour"]:
            pillar = four_pillars.get(pillar_name, {})
            gan_zhi = pillar.get("gan_zhi", "")
            if gan_zhi:
                pillars.append(f"{self.PILLAR_LABEL[pillar_name]}：{gan_zhi}")

        if pillars:
            context += "四柱：" + " ".join(pillars) + "\n"

        # 日主信息
        if day_master:
            gan = day_master.get("gan", "")
            wuxing = day_master.get("wuxing", "")
            if gan:
                context += f"日主：{gan}（{wuxing}）\n"

        # 十神配置
        if shishen:
            context += "十神配置：\n"
            for pillar_name, relations in shishen.items():
                if relations:
                    gan_shishen = relations.get("gan_shishen", "")
                    zhi_shishen = relations.get("zhi_shishen", "")
                    canggan_shishen = relations.get("canggan_shishen", [])

                    line = f"  {self.PILLAR_LABEL[pillar_name]}："
                    if gan_shishen:
                        line += f"干-{gan_shishen}"
                    if zhi_shishen:
                        line += f"，支-{','.join(zhi_shishen)}"
                    if canggan_shishen:
                        # canggan_shishen is a list of strings
                        line += f"，藏干-{','.join(canggan_shishen)}"
                    context += line + "\n"

        # 五行统计
        if wuxing_count:
            context += "五行分布："
            wuxing_items = [f"{wx}{count}个" for wx, count in wuxing_count.items() if count > 0]
            context += " ".join(wuxing_items) + "\n"

        return context

    def build_rag_context(self, query: str, top_k: int = 5) -> str:
        """检索古籍并构建 RAG 上下文"""
        search = get_vector_search()
        results = search.search(query, top_k=top_k)

        if not results:
            return ""

        context = "\n【古籍参考资料】（已检索到以下相关内容，请在回答时参考引用）\n"

        for i, r in enumerate(results, 1):
            metadata = r.get("metadata", {})
            title = metadata.get("title", metadata.get("book_name", "未知"))
            section = metadata.get("section", "")
            content = r.get("content", "")
            score = r.get("score", 0)

            context += f"\n{i}. 《{title}》"
            if section:
                context += f" - {section}"
            context += f"\n原文：{content}\n"

        return context

    def build_full_prompt(
        self,
        query: str,
        profile: Optional[Dict[str, Any]] = None,
        bazi_cache: Optional[Dict[str, Any]] = None,
        include_rag: bool = True
    ) -> str:
        """构建完整的对话 Prompt

        Args:
            query: 用户问题
            profile: 用户档案信息
            bazi_cache: 八字计算结果
            include_rag: 是否包含 RAG 检索结果

        Returns:
            结构化的完整 prompt
        """
        parts = [self.BASE_SYSTEM_PROMPT]

        # 添加用户档案
        user_ctx = self.build_user_context(profile)
        if user_ctx:
            parts.append(user_ctx)

        # 添加八字信息
        bazi_ctx = self.build_bazi_context(bazi_cache)
        if bazi_ctx:
            parts.append(bazi_ctx)

        # RAG 检索（根据 query 先检索相关古籍）
        if include_rag:
            rag_ctx = self.build_rag_context(query)
            if rag_ctx:
                parts.append(rag_ctx)

        # 用户问题
        parts.append(f"\n【用户问题】\n{query}")

        return "\n".join(parts)

    def build_system_prompt_with_bazi(
        self,
        profile: Optional[Dict[str, Any]] = None,
        bazi_cache: Optional[Dict[str, Any]] = None
    ) -> str:
        """构建带八字信息的 system prompt（用于 Agent state_modifier）

        注意：RAG 检索结果通过工具调用获取，不在此处注入
        """
        parts = [self.BASE_SYSTEM_PROMPT]

        user_ctx = self.build_user_context(profile)
        if user_ctx:
            parts.append(user_ctx)

        bazi_ctx = self.build_bazi_context(bazi_cache)
        if bazi_ctx:
            parts.append(bazi_ctx)

        return "\n".join(parts)


prompt_builder = PromptBuilder()


def get_prompt_builder() -> PromptBuilder:
    return prompt_builder