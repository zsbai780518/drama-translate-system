"""
文件存储服务（MinIO）
"""
import os
import uuid
from typing import BinaryIO
from fastapi import UploadFile
from minio import Minio
from minio.error import S3Error

from app.core.config import settings


class StorageService:
    """MinIO 存储服务"""
    
    def __init__(self):
        self.client = Minio(
            settings.MINIO_ENDPOINT,
            access_key=settings.MINIO_ACCESS_KEY,
            secret_key=settings.MINIO_SECRET_KEY,
            secure=settings.MINIO_SECURE,
        )
        self.bucket = settings.MINIO_BUCKET
        self._ensure_bucket()
    
    def _ensure_bucket(self):
        """确保存储桶存在"""
        if not self.client.bucket_exists(self.bucket):
            self.client.make_bucket(self.bucket)
    
    async def save_video(self, file: UploadFile, user_id: uuid.UUID) -> str:
        """保存视频文件"""
        # 生成唯一文件名
        file_ext = os.path.splitext(file.filename)[1]
        object_name = f"videos/{user_id}/{uuid.uuid4()}{file_ext}"
        
        # 上传到 MinIO
        try:
            # 读取文件内容
            content = await file.read()
            
            # 上传
            from io import BytesIO
            self.client.put_object(
                self.bucket,
                object_name,
                BytesIO(content),
                len(content),
                content_type=file.content_type or "video/mp4",
            )
            
            return object_name
        except S3Error as e:
            raise Exception(f"文件上传失败：{str(e)}")
    
    async def delete_video(self, object_name: str):
        """删除视频文件"""
        try:
            self.client.remove_object(self.bucket, object_name)
        except S3Error:
            pass  # 文件不存在时忽略
    
    def get_video_url(self, object_name: str, expires: int = 3600) -> str:
        """获取视频下载 URL（预签名）"""
        return self.client.presigned_get_object(
            self.bucket,
            object_name,
            expires=3600,
        )
