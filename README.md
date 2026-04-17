# 国内短剧多语种翻译配音系统

> 一站式短剧视频多语种本地化智能处理平台

## 🎯 核心功能

- ✅ 视频上传与预处理（支持 MP4/MOV/AVI，最大 2GB）
- ✅ 多语种字幕翻译（30+ 语种，DeepL/阿里云）
- ✅ AI 声优配音（Azure TTS/ElevenLabs，多音色多情感）
- ✅ 音画同步校准（自动对齐时间轴）
- ✅ 批量视频处理（Celery 异步任务队列）
- ✅ 会员订阅体系（免费/基础/专业/企业版）

## 🚀 快速开始

### 环境要求

- Docker & Docker Compose
- Node.js 18+ (本地开发前端)
- Python 3.10+ (本地开发后端)

### 一键启动开发环境

```bash
cd 短剧多语种翻译系统
docker-compose -f docker-compose.dev.yml up -d
```

访问：
- 前端：http://localhost:3000
- 后端 API: http://localhost:8000
- API 文档：http://localhost:8000/docs
- MinIO 控制台：http://localhost:9001

### 项目结构

```
短剧多语种翻译系统/
├── backend/                 # Python FastAPI 后端
│   ├── app/
│   │   ├── api/            # API 路由
│   │   ├── core/           # 核心配置
│   │   ├── models/         # 数据模型
│   │   ├── schemas/        # Pydantic 模型
│   │   ├── services/       # 业务服务
│   │   └── main.py         # 应用入口
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/               # React 前端
│   ├── src/
│   │   ├── components/     # 组件
│   │   ├── pages/          # 页面
│   │   ├── services/       # API 调用
│   │   ├── stores/         # 状态管理
│   │   └── App.tsx
│   ├── package.json
│   └── Dockerfile
├── docker-compose.dev.yml  # 开发环境配置
└── 技术方案.md             # 详细技术文档
```

## 核心功能

- ✅ 视频上传与预处理
- ✅ 多语种字幕翻译（30+ 语种）
- ✅ AI 声优配音（多音色多情感）
- ✅ 音画同步校准
- ✅ 批量处理
- ✅ 会员订阅体系

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | React 18 + TypeScript + Ant Design 5 |
| 后端 | Python FastAPI + SQLAlchemy |
| 数据库 | PostgreSQL 15 |
| 缓存 | Redis 7 |
| 文件存储 | MinIO |
| 语音识别 | Whisper |
| 翻译 | DeepL / 阿里云翻译 |
| TTS | Azure Cognitive Services |

## 开发文档

详细技术方案请查看 [技术方案.md](./技术方案.md)
