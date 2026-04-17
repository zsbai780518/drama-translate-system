"""
视频数据模型
"""
from sqlalchemy import Column, String, DateTime, ForeignKey, Float, Integer, Text
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from datetime import datetime
from enum import Enum

from app.models.database import Base
import uuid


class VideoStatus(str, Enum):
    """视频状态"""
    UPLOADED = "uploaded"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class TaskStatus(str, Enum):
    """任务状态"""
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class Video(Base):
    """视频表"""
    __tablename__ = "videos"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    original_name = Column(String(255), nullable=False)
    storage_path = Column(String(512), nullable=False)
    duration_seconds = Column(Float, nullable=True)
    resolution_width = Column(Integer, nullable=True)
    resolution_height = Column(Integer, nullable=True)
    file_size_bytes = Column(Integer, nullable=True)
    status = Column(String(20), default=VideoStatus.UPLOADED.value)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关系
    user = relationship("User", back_populates="videos")
    tasks = relationship("ProcessingTask", back_populates="video", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Video {self.original_name}>"


class ProcessingTask(Base):
    """处理任务表"""
    __tablename__ = "processing_tasks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    video_id = Column(UUID(as_uuid=True), ForeignKey("videos.id"), nullable=False, index=True)
    target_language = Column(String(10), nullable=False)
    voice_id = Column(String(100), nullable=False)
    voice_config = Column(JSONB, nullable=True)  # 语速、音调等配置
    status = Column(String(20), default=TaskStatus.PENDING.value)
    progress_percent = Column(Integer, default=0)
    result_video_path = Column(String(512), nullable=True)
    error_message = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)

    # 关系
    video = relationship("Video", back_populates="tasks")

    def __repr__(self):
        return f"<ProcessingTask {self.id} - {self.target_language}>"
