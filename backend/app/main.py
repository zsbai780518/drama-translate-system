"""
国内短剧多语种翻译配音系统 - FastAPI 后端入口
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api import auth, videos, users, languages

# Create FastAPI application
app = FastAPI(
    title=settings.PROJECT_NAME,
    description="国内短剧多语种自动翻译配音系统 API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/v1/auth", tags=["认证"])
app.include_router(videos.router, prefix="/api/v1/videos", tags=["视频管理"])
app.include_router(users.router, prefix="/api/v1/user", tags=["用户"])
app.include_router(languages.router, prefix="/api/v1", tags=["语种配置"])


@app.get("/")
async def root():
    """健康检查"""
    return {
        "name": settings.PROJECT_NAME,
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
