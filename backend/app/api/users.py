"""
用户 API 路由
"""
from fastapi import APIRouter, Depends
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.database import get_db
from app.models.user import User, Subscription
from app.schemas.user import UserResponse, SubscriptionResponse
from app.core.security import get_current_user

router = APIRouter()


@router.get("/profile", response_model=UserResponse)
async def get_user_profile(
    current_user: User = Depends(get_current_user),
):
    """获取用户个人资料"""
    return current_user


@router.get("/subscription", response_model=SubscriptionResponse)
async def get_subscription(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取用户订阅信息"""
    result = await db.execute(
        select(Subscription).where(Subscription.user_id == current_user.id)
    )
    subscription = result.scalar_one_or_none()
    
    if not subscription:
        # 返回默认免费订阅信息
        return SubscriptionResponse(
            id=UUID(int=0),
            plan_type="free",
            start_date=current_user.created_at.date(),
            end_date=current_user.created_at.date(),
            status="active",
            auto_renew=False,
        )
    
    return SubscriptionResponse.model_validate(subscription)


@router.get("/usage")
async def get_usage_stats(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取用户使用统计"""
    from app.models.usage import UsageRecord
    from sqlalchemy import func
    
    # 统计总处理时长
    result = await db.execute(
        select(func.sum(UsageRecord.duration_seconds)).where(
            UsageRecord.user_id == current_user.id
        )
    )
    total_duration = result.scalar() or 0
    
    # 统计处理视频数量
    result = await db.execute(
        select(func.count()).where(
            UsageRecord.user_id == current_user.id,
            UsageRecord.action_type == "process"
        )
    )
    total_videos = result.scalar() or 0
    
    return {
        "total_duration_seconds": total_duration,
        "total_videos_processed": total_videos,
        "membership_level": current_user.membership_level,
    }
