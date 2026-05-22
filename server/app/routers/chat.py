import uuid
import json
import logging
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sse_starlette.sse import EventSourceResponse

from app.database import get_db
from app.models import User, Profile, ChatSession, ChatMessage
from app.auth import get_current_user
from app.agent import get_agent
from app.vector_search import get_vector_search
from app.services.security_filter import get_security_filter

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/chat", tags=["对话"])


async def _get_profile_data(db: AsyncSession, profile_id: int, user_id: int):
    """根据 profile_id 获取用户档案数据和八字缓存"""
    if not profile_id:
        return None, None
    result = await db.execute(
        select(Profile).where(Profile.id == profile_id, Profile.user_id == user_id)
    )
    profile = result.scalar_one_or_none()
    if not profile:
        return None, None
    profile_data = {
        "name": profile.name,
        "gender": profile.gender,
        "birth_place": profile.birth_place
    }
    return profile_data, profile.bazi_cache


class ChatRequest(BaseModel):
    query: str
    profile_id: int = None
    session_id: str = None


class SessionResponse(BaseModel):
    session_id: str
    status: str

    class Config:
        from_attributes = True


class MessageResponse(BaseModel):
    id: int
    role: str
    content: str
    references: list = None
    created_at: str

    class Config:
        from_attributes = True


@router.post("/sessions", response_model=SessionResponse)
async def create_session(
    profile_id: int = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """创建新会话"""
    session_id = str(uuid.uuid4())

    session = ChatSession(
        session_id=session_id,
        user_id=current_user.id,
        profile_id=profile_id
    )
    db.add(session)
    await db.commit()

    return SessionResponse(session_id=session_id, status="active")


@router.get("/sessions", response_model=list[SessionResponse])
async def list_sessions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户会话列表"""
    result = await db.execute(
        select(ChatSession)
        .where(ChatSession.user_id == current_user.id)
        .order_by(ChatSession.updated_at.desc())
        .limit(20)
    )
    return result.scalars().all()


@router.get("/history/{session_id}", response_model=list[MessageResponse])
async def get_history(
    session_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取会话历史消息"""
    # 验证会话归属
    session_result = await db.execute(
        select(ChatSession).where(
            ChatSession.session_id == session_id,
            ChatSession.user_id == current_user.id
        )
    )
    session = session_result.scalar_one_or_none()
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")

    # 查询消息历史
    result = await db.execute(
        select(ChatMessage)
        .where(ChatMessage.session_id == session.id)
        .order_by(ChatMessage.created_at.asc())
        .limit(100)
    )
    messages = result.scalars().all()

    return [
        MessageResponse(
            id=m.id,
            role=m.role,
            content=m.content,
            references=m.references,
            created_at=m.created_at.isoformat()
        )
        for m in messages
    ]


@router.post("")
async def chat(
    data: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """普通对话"""
    # 安全过滤
    security = get_security_filter()
    data.query = security.sanitize_input(data.query)
    is_valid, error_msg = security.is_valid_query(data.query)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_msg)

    agent = get_agent()
    session_id = data.session_id or str(uuid.uuid4())

    # 获取档案信息（如果有）
    profile_data, bazi_cache = await _get_profile_data(db, data.profile_id, current_user.id)

    try:
        # 使用优化后的 prompt 结构
        response = agent.invoke(
            query=data.query,
            session_id=session_id,
            profile=profile_data,
            bazi_cache=bazi_cache
        )

        # 保存会话
        await _save_message(db, session_id, current_user.id, data.profile_id, data.query, response)

        return {"response": response, "session_id": session_id}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/stream")
async def chat_stream(
    data: ChatRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """流式对话"""
    # 安全过滤
    security = get_security_filter()
    data.query = security.sanitize_input(data.query)
    is_valid, error_msg = security.is_valid_query(data.query)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_msg)

    agent = get_agent()
    session_id = data.session_id or str(uuid.uuid4())

    # 获取档案信息
    profile_data, bazi_cache = await _get_profile_data(db, data.profile_id, current_user.id)

    collected_response = []
    # 保存 profile_id 以便在 generator 中创建新 session 时使用
    saved_profile_id = data.profile_id

    async def generate():
        # 创建独立的 db session，避免依赖注入的 session 在流结束前被关闭
        from app.database import AsyncSessionLocal
        async with AsyncSessionLocal() as db_session:
            try:
                async for event in agent.astream(
                    query=data.query,
                    session_id=session_id,
                    profile=profile_data,
                    bazi_cache=bazi_cache
                ):
                    kind = event.get("event")

                    if kind == "on_chain_start":
                        yield json.dumps({"type": "start", "data": ""}, ensure_ascii=False)

                    elif kind == "on_tool_start":
                        yield json.dumps({"type": "tool_start", "data": "正在查阅古籍..."}, ensure_ascii=False)

                    elif kind == "on_tool_end":
                        yield json.dumps({"type": "tool_end", "data": "查阅完成"}, ensure_ascii=False)

                    elif kind == "on_chat_model_stream":
                        content = event.get("data", {}).get("chunk", {})
                        if hasattr(content, "content"):
                            text = content.content
                            if text:
                                collected_response.append(text)
                                yield json.dumps({"type": "content", "data": text}, ensure_ascii=False)

                    elif kind == "on_chain_end":
                        # 使用独立的 db session 保存消息
                        full_response = "".join(collected_response)
                        await _save_message(db_session, session_id, current_user.id, saved_profile_id, data.query, full_response)
                        yield json.dumps({"type": "done", "data": ""}, ensure_ascii=False)

            except Exception as e:
                logger.error(f"流式对话异常: {e}", exc_info=True)
                yield json.dumps({"type": "error", "data": "服务异常，请稍后重试"}, ensure_ascii=False)

    return EventSourceResponse(generate())


async def _save_message(db: AsyncSession, session_id: str, user_id: int, profile_id: int, query: str, response: str):
    """保存消息到数据库：更新会话 + 写入消息记录"""
    # 查找或创建会话
    result = await db.execute(select(ChatSession).where(ChatSession.session_id == session_id))
    session = result.scalar_one_or_none()

    if session is None:
        session = ChatSession(
            session_id=session_id,
            user_id=user_id,
            profile_id=profile_id,
            last_query=query,
            last_response=response
        )
        db.add(session)
        await db.flush()
    else:
        session.last_query = query
        session.last_response = response

    # 保存用户消息
    db.add(ChatMessage(
        session_id=session.id,
        role="user",
        content=query
    ))

    # 保存助手回复
    db.add(ChatMessage(
        session_id=session.id,
        role="assistant",
        content=response
    ))

    await db.commit()
