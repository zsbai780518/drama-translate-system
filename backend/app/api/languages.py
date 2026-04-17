"""
语种和声优配置 API 路由
"""
from fastapi import APIRouter, Depends

from app.core.security import get_current_user
from app.models.user import User

router = APIRouter()


# 支持的语种列表
SUPPORTED_LANGUAGES = {
    "en": {"name": "英语", "native_name": "English"},
    "es": {"name": "西班牙语", "native_name": "Español"},
    "pt": {"name": "葡萄牙语", "native_name": "Português"},
    "fr": {"name": "法语", "native_name": "Français"},
    "de": {"name": "德语", "native_name": "Deutsch"},
    "ru": {"name": "俄语", "native_name": "Русский"},
    "ja": {"name": "日语", "native_name": "日本語"},
    "ko": {"name": "韩语", "native_name": "한국어"},
    "th": {"name": "泰语", "native_name": "ไทย"},
    "vi": {"name": "越南语", "native_name": "Tiếng Việt"},
    "ar": {"name": "阿拉伯语", "native_name": "العربية"},
    "tr": {"name": "土耳其语", "native_name": "Türkçe"},
    "id": {"name": "印尼语", "native_name": "Bahasa Indonesia"},
    "ms": {"name": "马来语", "native_name": "Bahasa Melayu"},
    "hi": {"name": "印地语", "native_name": "हिन्दी"},
    "zh": {"name": "中文", "native_name": "中文"},
}

# 声优配置示例
VOICE_PROFILES = {
    "zh-CN": [
        {"id": "zh-CN-XiaoxiaoNeural", "name": "晓晓", "gender": "female", "style": "温柔"},
        {"id": "zh-CN-YunxiNeural", "name": "云希", "gender": "male", "style": "沉稳"},
        {"id": "zh-CN-YunjianNeural", "name": "云健", "gender": "male", "style": "激情"},
        {"id": "zh-CN-XiaoyiNeural", "name": "晓伊", "gender": "female", "style": "可爱"},
    ],
    "en-US": [
        {"id": "en-US-JennyNeural", "name": "Jenny", "gender": "female", "style": "friendly"},
        {"id": "en-US-GuyNeural", "name": "Guy", "gender": "male", "style": "professional"},
        {"id": "en-US-AriaNeural", "name": "Aria", "gender": "female", "style": "cheerful"},
        {"id": "en-US-DavisNeural", "name": "Davis", "gender": "male", "style": "calm"},
    ],
    "ja-JP": [
        {"id": "ja-JP-NanamiNeural", "name": "七海", "gender": "female", "style": "温柔"},
        {"id": "ja-JP-KeitaNeural", "name": "庆太", "gender": "male", "style": "沉稳"},
    ],
    "ko-KR": [
        {"id": "ko-KR-SunHiNeural", "name": "SunHi", "gender": "female", "style": "明亮"},
        {"id": "ko-KR-InJoonNeural", "name": "InJoon", "gender": "male", "style": "温暖"},
    ],
}


@router.get("/languages")
async def get_supported_languages(
    current_user: User = Depends(get_current_user),
):
    """获取支持的语种列表"""
    return {
        "languages": [
            {"code": code, **info}
            for code, info in SUPPORTED_LANGUAGES.items()
        ],
        "total": len(SUPPORTED_LANGUAGES),
    }


@router.get("/voices")
async def get_voice_profiles(
    language: str = None,
    current_user: User = Depends(get_current_user),
):
    """获取声优列表"""
    if language:
        # 返回指定语种的声优
        voices = VOICE_PROFILES.get(language, [])
    else:
        # 返回所有声优
        voices = []
        for lang_code, lang_voices in VOICE_PROFILES.items():
            for voice in lang_voices:
                voices.append({**voice, "language": lang_code})
    
    return {
        "voices": voices,
        "total": len(voices),
    }
