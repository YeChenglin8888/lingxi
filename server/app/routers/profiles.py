import logging
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.models import User, Profile
from app.auth import get_current_user
from app.services.bazi_calculator import bazi_calculator

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/profiles", tags=["档案管理"])


class ProfileCreate(BaseModel):
    name: Optional[str] = None
    gender: str
    birth_year: int
    birth_month: int
    birth_day: int
    birth_hour: int
    birth_minute: int = 0
    birth_longitude: str
    birth_latitude: str
    birth_place: Optional[str] = None
    is_lunar: bool = False
    is_leap_month: bool = False


class ProfileUpdate(BaseModel):
    name: Optional[str] = None
    gender: Optional[str] = None
    birth_year: Optional[int] = None
    birth_month: Optional[int] = None
    birth_day: Optional[int] = None
    birth_hour: Optional[int] = None
    birth_minute: Optional[int] = None
    birth_longitude: Optional[str] = None
    birth_latitude: Optional[str] = None
    birth_place: Optional[str] = None
    is_lunar: Optional[bool] = None
    is_leap_month: Optional[bool] = None


class ProfileResponse(BaseModel):
    id: int
    user_id: int
    name: Optional[str]
    gender: str
    birth_year: int
    birth_month: int
    birth_day: int
    birth_hour: int
    birth_minute: int
    birth_longitude: str
    birth_latitude: str
    birth_place: Optional[str]
    is_lunar: bool
    bazi_cache: Optional[dict]

    class Config:
        from_attributes = True


@router.post("", response_model=ProfileResponse)
async def create_profile(
    data: ProfileCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """创建命主档案"""
    profile = Profile(
        user_id=current_user.id,
        name=data.name,
        gender=data.gender,
        birth_year=data.birth_year,
        birth_month=data.birth_month,
        birth_day=data.birth_day,
        birth_hour=data.birth_hour,
        birth_minute=data.birth_minute,
        birth_longitude=data.birth_longitude,
        birth_latitude=data.birth_latitude,
        birth_place=data.birth_place,
        is_lunar=data.is_lunar,
        is_leap_month=data.is_leap_month
    )

    # 计算八字并缓存
    try:
        bazi_result = bazi_calculator.calculate(
            year=data.birth_year,
            month=data.birth_month,
            day=data.birth_day,
            hour=data.birth_hour,
            minute=data.birth_minute,
            longitude=float(data.birth_longitude),
            latitude=float(data.birth_latitude),
            gender=data.gender,
            is_lunar=data.is_lunar,
            is_leap_month=data.is_leap_month
        )
        profile.bazi_cache = bazi_result
    except Exception as e:
        logger.warning(f"创建档案时排盘失败 (user_id={current_user.id}): {e}")
        # 排盘失败不阻塞创建，profile.bazi_cache 保持 None

    db.add(profile)
    await db.commit()
    await db.refresh(profile)

    return profile


@router.get("", response_model=List[ProfileResponse])
async def list_profiles(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取用户的档案列表"""
    result = await db.execute(
        select(Profile)
        .where(Profile.user_id == current_user.id)
        .order_by(Profile.created_at.desc())
    )
    return result.scalars().all()


@router.get("/{profile_id}", response_model=ProfileResponse)
async def get_profile(
    profile_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取档案详情"""
    result = await db.execute(
        select(Profile)
        .where(Profile.id == profile_id, Profile.user_id == current_user.id)
    )
    profile = result.scalar_one_or_none()

    if profile is None:
        raise HTTPException(status_code=404, detail="档案不存在")

    return profile


@router.put("/{profile_id}", response_model=ProfileResponse)
async def update_profile(
    profile_id: int,
    data: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """更新档案"""
    result = await db.execute(
        select(Profile)
        .where(Profile.id == profile_id, Profile.user_id == current_user.id)
    )
    profile = result.scalar_one_or_none()

    if profile is None:
        raise HTTPException(status_code=404, detail="档案不存在")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(profile, key, value)

    # 重新计算八字
    if any(k in update_data for k in ["birth_year", "birth_month", "birth_day",
                                        "birth_hour", "birth_minute", "birth_longitude",
                                        "birth_latitude", "is_lunar", "is_leap_month"]):
        try:
            bazi_result = bazi_calculator.calculate(
                year=profile.birth_year,
                month=profile.birth_month,
                day=profile.birth_day,
                hour=profile.birth_hour,
                minute=profile.birth_minute,
                longitude=float(profile.birth_longitude),
                latitude=float(profile.birth_latitude),
                gender=profile.gender,
                is_lunar=profile.is_lunar,
                is_leap_month=profile.is_leap_month
            )
            profile.bazi_cache = bazi_result
        except Exception as e:
            logger.warning(f"更新档案时重新排盘失败 (profile_id={profile.id}): {e}")

    await db.commit()
    await db.refresh(profile)

    return profile


@router.delete("/{profile_id}")
async def delete_profile(
    profile_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """删除档案"""
    result = await db.execute(
        select(Profile)
        .where(Profile.id == profile_id, Profile.user_id == current_user.id)
    )
    profile = result.scalar_one_or_none()

    if profile is None:
        raise HTTPException(status_code=404, detail="档案不存在")

    await db.delete(profile)
    await db.commit()

    return {"message": "删除成功"}
