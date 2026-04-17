"""
使用记录数据模型
"""
from sqlalchemy import Column, String, DateTime, ForeignKey, Float, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime

from app.models.database import Base
import uuid


class UsageRecord(Base):
    """使用记录表"""
    __tablename__ = "usage_records"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    video_id = Column(UUID(as_uuid=True), ForeignKey("videos.id"), nullable=True)
    action_type = Column(String(50), nullable=False)  # upload/translate/tts/export
    language = Column(String(10), nullable=True)
    duration_seconds = Column(Float, nullable=True)
    credit_cost = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    # 关系
    user = relationship("User", back_populates="usage_records")

    def __repr__(self):
        return f"<UsageRecord {self.user_id} - {self.action_type}>"
