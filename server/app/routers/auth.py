import hashlib
import logging
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models import User
from app.auth import create_token, get_current_user

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["认证"])


class WechatLoginRequest(BaseModel):
    code: str
    nickname: str = ""
    avatar_url: str = ""


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    nickname: str


class UserProfile(BaseModel):
    id: int
    openid: str
    nickname: str
    avatar_url: Optional[str] = None

    class Config:
        from_attributes = True


@router.post("/login/wechat", response_model=TokenResponse)
async def wechat_login(
    request: WechatLoginRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    微信小程序登录

    注意：实际项目中需要调用微信 API 获取 openid
    这里使用 code 的 SHA256 模拟 openid，仅用于开发测试
    """
    # 使用 SHA256 替代 MD5，提高安全性
    mock_openid = hashlib.sha256(request.code.encode()).hexdigest()

    # 查找或创建用户
    result = await db.execute(select(User).where(User.openid == mock_openid))
    user = result.scalar_one_or_none()

    if user is None:
        user = User(
            openid=mock_openid,
            nickname=request.nickname or "用户",
            avatar_url=request.avatar_url
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)

    # 更新用户信息
    if request.nickname:
        user.nickname = request.nickname
    if request.avatar_url:
        user.avatar_url = request.avatar_url
    await db.commit()

    # 生成token
    token = create_token({"sub": str(user.id)})

    return TokenResponse(
        access_token=token,
        user_id=user.id,
        nickname=user.nickname
    )


@router.post("/login/dev", response_model=TokenResponse)
async def dev_login(db: AsyncSession = Depends(get_db)):
    """
    开发环境登录（固定测试用户，避免每次创建新用户）
    """
    test_openid = "dev_test_user"

    result = await db.execute(select(User).where(User.openid == test_openid))
    user = result.scalar_one_or_none()

    if user is None:
        user = User(
            openid=test_openid,
            nickname="测试用户"
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)

    token = create_token({"sub": str(user.id)})

    return TokenResponse(
        access_token=token,
        user_id=user.id,
        nickname=user.nickname
    )


@router.get("/me", response_model=UserProfile)
async def get_me(
    current_user: User = Depends(get_current_user)
):
    """获取当前用户信息"""
    return UserProfile(
        id=current_user.id,
        openid=current_user.openid,
        nickname=current_user.nickname,
        avatar_url=current_user.avatar_url
    )
