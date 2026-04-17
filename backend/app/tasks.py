"""
Celery 异步任务 - 视频处理
"""
from celery import Celery
from celery.exceptions import SoftTimeLimitExceeded
from loguru import logger
import asyncio

from app.core.config import settings
from app.models.database import async_session_maker
from app.models.video import ProcessingTask, Video, TaskStatus
from app.services.video_processor import video_processor
from app.services.storage import StorageService

# 创建 Celery 应用
celery_app = Celery(
    'drama_translate',
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
    include=['app.tasks']
)

celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=3600,  # 1 小时超时
    task_soft_time_limit=3300,
)


@celery_app.task(bind=True, max_retries=2)
def process_video_task(self, task_id: str, video_id: str, target_lang: str, 
                       voice_id: str, voice_config: dict = None):
    """
    视频处理任务（异步）
    """
    storage_service = StorageService()
    
    async def _process():
        async with async_session_maker() as db:
            try:
                # 更新任务状态：处理中
                task = await db.get(ProcessingTask, task_id)
                if not task:
                    logger.error(f"任务不存在：{task_id}")
                    return
                
                task.status = TaskStatus.PROCESSING.value
                task.progress_percent = 10
                await db.commit()
                
                # 获取视频信息
                video = await db.get(Video, video_id)
                if not video:
                    raise Exception(f"视频不存在：{video_id}")
                
                # 从 MinIO 下载视频到临时文件
                import tempfile
                import os
                
                temp_dir = tempfile.mkdtemp()
                video_path = os.path.join(temp_dir, f"{video.id}.mp4")
                
                # 下载视频（简化实现，实际应从 MinIO 下载）
                # storage_service.download(video.storage_path, video_path)
                # 临时使用本地路径测试
                if not os.path.exists(video_path):
                    # 测试用：创建空文件
                    with open(video_path, 'wb') as f:
                        f.write(b"test video content")
                
                await db.refresh(task)
                task.progress_percent = 20
                await db.commit()
                
                # 执行视频处理
                logger.info(f"开始处理视频：{video_id}, 目标语言：{target_lang}")
                
                # 调用视频处理器
                result = await video_processor.process_video(
                    video_path=video_path,
                    target_lang=target_lang,
                    voice_id=voice_id,
                    voice_config=voice_config,
                    work_dir=temp_dir
                )
                
                await db.refresh(task)
                task.progress_percent = 80
                await db.commit()
                
                if result["success"]:
                    # 上传结果到 MinIO
                    output_filename = f"results/{video_id}/{target_lang}/final.mp4"
                    # storage_service.upload(result["output_path"], output_filename)
                    
                    task.status = TaskStatus.COMPLETED.value
                    task.progress_percent = 100
                    task.result_video_path = output_filename
                    logger.info(f"视频处理完成：{video_id}")
                else:
                    raise Exception(result.get("error", "未知错误"))
                
                await db.commit()
                
            except SoftTimeLimitExceeded:
                logger.error(f"任务超时：{task_id}")
                task.status = TaskStatus.FAILED.value
                task.error_message = "处理超时"
                await db.commit()
                
            except Exception as e:
                logger.error(f"任务失败：{task_id}, {e}")
                task.status = TaskStatus.FAILED.value
                task.error_message = str(e)
                await db.commit()
                
                # 重试逻辑
                if self.request.retries < self.max_retries:
                    raise self.retry(exc=e, countdown=60)
    
    # 运行异步代码
    asyncio.run(_process())


@celery_app.task
def update_task_progress(task_id: str, progress: int):
    """更新任务进度"""
    async def _update():
        async with async_session_maker() as db:
            task = await db.get(ProcessingTask, task_id)
            if task:
                task.progress_percent = progress
                await db.commit()
    
    asyncio.run(_update())
