"""
视频相关 Pydantic 模型
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID


class VideoUploadResponse(BaseModel):
    id: UUID
    original_name: str
    storage_path: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class VideoResponse(BaseModel):
    id: UUID
    original_name: str
    duration_seconds: Optional[float]
    resolution_width: Optional[int]
    resolution_height: Optional[int]
    file_size_bytes: Optional[int]
    status: str
    created_at: datetime
    tasks: Optional[List["TaskResponse"]] = None

    class Config:
        from_attributes = True


class TaskResponse(BaseModel):
    id: UUID
    target_language: str
    voice_id: str
    voice_config: Optional[Dict[str, Any]]
    status: str
    progress_percent: int
    result_video_path: Optional[str]
    error_message: Optional[str]
    created_at: datetime
    completed_at: Optional[datetime]

    class Config:
        from_attributes = True


class ProcessVideoRequest(BaseModel):
    target_languages: List[str] = Field(..., min_length=1)
    voice_id: str
    voice_config: Optional[Dict[str, Any]] = None
    subtitle_style: Optional[Dict[str, Any]] = None


class VideoListResponse(BaseModel):
    total: int
    items: List[VideoResponse]
    page: int
    page_size: int
