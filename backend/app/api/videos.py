"""
视频管理 API 路由
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Query
from fastapi.responses import FileResponse
from typing import List as TypingList
from uuid import UUID
import os

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.models.database import get_db
from app.models.user import User
from app.models.video import Video, ProcessingTask, VideoStatus, TaskStatus
from app.schemas.video import (
    VideoUploadResponse, VideoResponse, ProcessVideoRequest, VideoListResponse
)
from app.core.security import get_current_user
from app.core.config import settings
from app.services.storage import StorageService
from app.tasks import process_video_task

router = APIRouter()

storage_service = StorageService()


@router.post("/upload", response_model=VideoUploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_video(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """上传视频"""
    # 验证文件扩展名
    file_ext = os.path.splitext(file.filename)[1].lower()
    if file_ext not in settings.ALLOWED_VIDEO_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"不支持的视频格式，支持的格式：{', '.join(settings.ALLOWED_VIDEO_EXTENSIONS)}"
        )
    
    # 保存文件到存储
    storage_path = await storage_service.save_video(file, current_user.id)
    
    # 创建视频记录
    video = Video(
        user_id=current_user.id,
        original_name=file.filename,
        storage_path=storage_path,
        status=VideoStatus.UPLOADED.value,
    )
    
    db.add(video)
    await db.commit()
    await db.refresh(video)
    
    return VideoUploadResponse(
        id=video.id,
        original_name=video.original_name,
        storage_path=video.storage_path,
        status=video.status,
        created_at=video.created_at,
    )


@router.get("", response_model=VideoListResponse)
async def list_videos(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status_filter: str = Query(None),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取视频列表"""
    # 构建查询
    query = select(Video).where(Video.user_id == current_user.id)
    
    if status_filter:
        query = query.where(Video.status == status_filter)
    
    # 获取总数
    count_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    
    # 分页查询
    query = query.order_by(Video.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(query)
    videos = result.scalars().all()
    
    return VideoListResponse(
        total=total,
        items=[VideoResponse.model_validate(v) for v in videos],
        page=page,
        page_size=page_size,
    )


@router.get("/{video_id}", response_model=VideoResponse)
async def get_video(
    video_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取视频详情"""
    result = await db.execute(
        select(Video).where(Video.id == video_id, Video.user_id == current_user.id)
    )
    video = result.scalar_one_or_none()
    
    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="视频不存在"
        )
    
    return VideoResponse.model_validate(video)


@router.post("/{video_id}/process", response_model=dict)
async def process_video(
    video_id: UUID,
    request: ProcessVideoRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """开始处理视频（翻译 + 配音）"""
    # 验证视频存在且属于当前用户
    result = await db.execute(
        select(Video).where(Video.id == video_id, Video.user_id == current_user.id)
    )
    video = result.scalar_one_or_none()
    
    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="视频不存在"
        )
    
    if video.status != VideoStatus.UPLOADED.value:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="视频当前状态不允许处理"
        )
    
    # 创建处理任务
    tasks = []
    for lang in request.target_languages:
        task = ProcessingTask(
            video_id=video_id,
            target_language=lang,
            voice_id=request.voice_id,
            voice_config=request.voice_config,
            status=TaskStatus.PENDING.value,
        )
        tasks.append(task)
        db.add(task)
    
    # 更新视频状态
    video.status = VideoStatus.PROCESSING.value
    
    await db.commit()
    
    # 触发 Celery 异步任务（每个语种一个任务）
    for task in tasks:
        process_video_task.delay(
            str(task.id),
            str(video_id),
            task.target_language,
            task.voice_id,
            task.voice_config or {}
        )
    
    return {
        "message": "处理任务已创建",
        "video_id": str(video_id),
        "task_count": len(tasks),
        "status": "processing"
    }


@router.get("/{video_id}/tasks", response_model=TypingList)
async def get_video_tasks(
    video_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """获取视频的处理任务列表"""
    result = await db.execute(
        select(ProcessingTask)
        .where(ProcessingTask.video_id == video_id)
        .join(Video)
        .where(Video.user_id == current_user.id)
        .order_by(ProcessingTask.created_at.desc())
    )
    tasks = result.scalars().all()
    
    from app.schemas.video import TaskResponse
    return [TaskResponse.model_validate(t) for t in tasks]


@router.delete("/{video_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_video(
    video_id: UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """删除视频"""
    result = await db.execute(
        select(Video).where(Video.id == video_id, Video.user_id == current_user.id)
    )
    video = result.scalar_one_or_none()
    
    if not video:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="视频不存在"
        )
    
    # 删除文件
    await storage_service.delete_video(video.storage_path)
    
    # 删除数据库记录
    await db.delete(video)
    await db.commit()
    
    return None
