from typing import Annotated, Optional, Dict, Any
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langchain_core.messages import SystemMessage, HumanMessage
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver
from app.config import get_settings
from app.vector_search import get_vector_search
from app.prompt_builder import get_prompt_builder


@tool
def search_ancient_texts(query: Annotated[str, "搜索查询，例如：财星、官杀格局、日主强弱"]) -> str:
    """搜索古籍知识库，查找与命理相关的古籍原文。用于解答八字命理问题。"""
    service = get_vector_search()
    results = service.search(query, top_k=5)

    if not results:
        return "未找到相关古籍内容。"

    output = "【检索到相关古籍内容】\n\n"
    for i, r in enumerate(results, 1):
        metadata = r.get("metadata", {})
        title = metadata.get("title", metadata.get("book_name", "未知"))
        section = metadata.get("section", "")
        content = r.get("content", "")
        score = r.get("score", 0)

        output += f"--- 引用 {i} ---\n"
        output += f"出处：《{title}》"
        if section:
            output += f" - {section}"
        output += f"\n原文：{content}\n"
        output += f"相关度：{score:.3f}\n\n"

    return output


class AgentService:
    def __init__(self):
        self.settings = get_settings()
        self.llm = ChatOpenAI(
            api_key=self.settings.llm_api_key,
            base_url=self.settings.llm_base_url,
            model=self.settings.llm_model,
            streaming=True
        )

        self.tools = [search_ancient_texts]
        self.prompt_builder = get_prompt_builder()
        self.memory = MemorySaver()

        # 基础 agent（无八字上下文）
        self.base_agent = create_react_agent(
            self.llm,
            self.tools,
            state_modifier=self.prompt_builder.BASE_SYSTEM_PROMPT,
            checkpointer=self.memory
        )

    def _build_messages(
        self,
        query: str,
        profile: Optional[Dict[str, Any]] = None,
        bazi_cache: Optional[Dict[str, Any]] = None
    ) -> list:
        """构建消息列表：SystemMessage + 用户问题

        如果有八字信息，先进行 RAG 检索，将结果注入到上下文
        """
        messages = []

        # 1. 构建 System Message（包含八字信息）
        system_content = self.prompt_builder.build_system_prompt_with_bazi(profile, bazi_cache)
        messages.append(SystemMessage(content=system_content))

        # 2. 如果有八字，先 RAG 检索相关内容
        rag_content = ""
        if bazi_cache:
            # 根据八字特点构建检索词
            search_keywords = self._extract_search_keywords(bazi_cache, query)
            if search_keywords:
                rag_content = self.prompt_builder.build_rag_context(search_keywords)

        # 3. 构建用户消息（包含 RAG 内容）
        user_content = query
        if rag_content:
            user_content = rag_content + f"\n\n【用户问题】\n{query}"
        messages.append(HumanMessage(content=user_content))

        return messages

    def _extract_search_keywords(self, bazi_cache: Dict[str, Any], query: str) -> str:
        """从八字和问题中提取检索关键词"""
        keywords = []

        # 从问题中提取关键词
        keywords.append(query)

        # 从八字中提取关键特征
        four_pillars = bazi_cache.get("four_pillars", {})
        day_master = bazi_cache.get("day_master", {})

        if day_master:
            gan = day_master.get("gan", "")
            wuxing = day_master.get("wuxing", "")
            if gan:
                keywords.append(f"{gan}日主")
            if wuxing:
                keywords.append(f"{wuxing}命")

        # 合并关键词
        return " ".join(keywords[:3])  # 最多3个关键词

    async def astream(
        self,
        query: str,
        session_id: str = "default",
        profile: Optional[Dict[str, Any]] = None,
        bazi_cache: Optional[Dict[str, Any]] = None
    ):
        """流式对话"""
        config = {"configurable": {"thread_id": session_id}}
        messages = self._build_messages(query, profile, bazi_cache)

        async for event in self.agent.astream_events(
            {"messages": messages},
            version="v2",
            config=config
        ):
            yield event

    def invoke(
        self,
        query: str,
        session_id: str = "default",
        profile: Optional[Dict[str, Any]] = None,
        bazi_cache: Optional[Dict[str, Any]] = None
    ) -> str:
        """同步对话"""
        config = {"configurable": {"thread_id": session_id}}
        messages = self._build_messages(query, profile, bazi_cache)

        # 动态创建带上下文的 agent
        system_prompt = self.prompt_builder.build_system_prompt_with_bazi(profile, bazi_cache)
        agent = create_react_agent(
            self.llm,
            self.tools,
            state_modifier=system_prompt,
            checkpointer=self.memory
        )

        result = agent.invoke(
            {"messages": messages},
            config=config
        )
        return result["messages"][-1].content

    @property
    def agent(self):
        """兼容旧代码的 agent 属性"""
        return self.base_agent


agent_service: AgentService = None


def get_agent() -> AgentService:
    global agent_service
    if agent_service is None:
        agent_service = AgentService()
    return agent_service