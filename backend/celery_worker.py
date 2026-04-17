"""
Celery Worker 启动入口
"""
from app.tasks import celery_app

if __name__ == "__main__":
    celery_app.start()
