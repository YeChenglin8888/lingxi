from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.auth import get_current_user
from app.models import User, Profile
from app.services.bazi_calculator import bazi_calculator
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.database import get_db

router = APIRouter(prefix="/bazi", tags=["八字排盘"])


class BaziCalculateRequest(BaseModel):
    year: int
    month: int
    day: int
    hour: int
    minute: int = 0
    longitude: float = 120.0
    latitude: float = 30.0
    gender: str = "男"
    is_lunar: bool = False
    is_leap_month: bool = False


class BaziCalculateByProfile(BaseModel):
    profile_id: int


@router.post("/calculate")
async def calculate_bazi(
    data: BaziCalculateRequest,
    current_user: User = Depends(get_current_user)
):
    """计算八字排盘"""
    try:
        result = bazi_calculator.calculate(
            year=data.year,
            month=data.month,
            day=data.day,
            hour=data.hour,
            minute=data.minute,
            longitude=data.longitude,
            latitude=data.latitude,
            gender=data.gender,
            is_lunar=data.is_lunar,
            is_leap_month=data.is_leap_month
        )
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"排盘计算失败: {str(e)}")


@router.post("/calculate/profile/{profile_id}")
async def calculate_bazi_by_profile(
    profile_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """根据档案计算八字"""
    result = await db.execute(
        select(Profile)
        .where(Profile.id == profile_id, Profile.user_id == current_user.id)
    )
    profile = result.scalar_one_or_none()

    if profile is None:
        raise HTTPException(status_code=404, detail="档案不存在")

    # 如果有缓存直接返回
    if profile.bazi_cache:
        return profile.bazi_cache

    # 重新计算
    try:
        # 确保 longitude 和 latitude 是 float 类型
        longitude = float(profile.birth_longitude) if isinstance(profile.birth_longitude, str) else profile.birth_longitude
        latitude = float(profile.birth_latitude) if isinstance(profile.birth_latitude, str) else profile.birth_latitude

        bazi_result = bazi_calculator.calculate(
            year=profile.birth_year,
            month=profile.birth_month,
            day=profile.birth_day,
            hour=profile.birth_hour,
            minute=profile.birth_minute,
            longitude=longitude,
            latitude=latitude,
            gender=profile.gender,
            is_lunar=profile.is_lunar,
            is_leap_month=profile.is_leap_month
        )

        # 更新缓存
        profile.bazi_cache = bazi_result
        await db.commit()

        return bazi_result
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"排盘计算失败: {str(e)}")
