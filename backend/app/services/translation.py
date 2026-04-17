"""
翻译服务 - 支持 DeepL 和阿里云翻译
"""
from abc import ABC, abstractmethod
from typing import List, Dict
import httpx
from loguru import logger

from app.core.config import settings


class TranslationResult:
    """翻译结果"""
    def __init__(self, source_text: str, translated_text: str, source_lang: str, target_lang: str):
        self.source_text = source_text
        self.translated_text = translated_text
        self.source_lang = source_lang
        self.target_lang = target_lang


class TranslationService(ABC):
    """翻译服务基类"""
    
    @abstractmethod
    async def translate(self, text: str, source_lang: str, target_lang: str) -> str:
        pass
    
    @abstractmethod
    async def translate_batch(self, texts: List[str], source_lang: str, target_lang: str) -> List[str]:
        pass


class DeepLTranslationService(TranslationService):
    """DeepL 翻译服务"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.deepl.com/v2/translate"
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def translate(self, text: str, source_lang: str, target_lang: str) -> str:
        """翻译单条文本"""
        if not self.api_key:
            logger.warning("DeepL API key 未配置，返回原文")
            return text
        
        try:
            # 映射语言代码到 DeepL 格式
            deepl_target = self._map_language(target_lang)
            
            response = await self.client.post(
                self.base_url,
                headers={"Authorization": f"DeepL-Auth-Key {self.api_key}"},
                data={
                    "text": text,
                    "source_lang": self._map_source_lang(source_lang),
                    "target_lang": deepl_target,
                }
            )
            response.raise_for_status()
            result = response.json()
            return result["translations"][0]["text"]
        except Exception as e:
            logger.error(f"DeepL 翻译失败：{e}")
            return text
    
    async def translate_batch(self, texts: List[str], source_lang: str, target_lang: str) -> List[str]:
        """批量翻译"""
        if not texts:
            return []
        
        if not self.api_key:
            logger.warning("DeepL API key 未配置，返回原文")
            return texts
        
        try:
            deepl_target = self._map_language(target_lang)
            
            response = await self.client.post(
                self.base_url,
                headers={"Authorization": f"DeepL-Auth-Key {self.api_key}"},
                data={
                    "text": texts,
                    "source_lang": self._map_source_lang(source_lang),
                    "target_lang": deepl_target,
                }
            )
            response.raise_for_status()
            result = response.json()
            return [t["text"] for t in result["translations"]]
        except Exception as e:
            logger.error(f"DeepL 批量翻译失败：{e}")
            return texts
    
    def _map_language(self, lang: str) -> str:
        """映射语言代码到 DeepL 格式"""
        mapping = {
            'en': 'EN-US', 'es': 'ES', 'pt': 'PT-BR', 'fr': 'FR',
            'de': 'DE', 'ru': 'RU', 'ja': 'JA', 'ko': 'KO',
            'th': 'TH', 'vi': 'VI', 'ar': 'AR', 'tr': 'TR',
            'id': 'ID', 'ms': 'MS', 'hi': 'HI', 'zh': 'ZH',
        }
        return mapping.get(lang, 'EN-US')
    
    def _map_source_lang(self, lang: str) -> str:
        """映射源语言代码"""
        mapping = {
            'zh': 'ZH', 'en': 'EN', 'es': 'ES', 'pt': 'PT',
            'fr': 'FR', 'de': 'DE', 'ru': 'RU', 'ja': 'JA',
            'ko': 'KO', 'th': 'TH', 'vi': 'VI', 'ar': 'AR',
        }
        return mapping.get(lang, 'ZH')


class AlibabaTranslationService(TranslationService):
    """阿里云机器翻译服务"""
    
    def __init__(self, access_key_id: str, access_key_secret: str):
        self.access_key_id = access_key_id
        self.access_key_secret = access_key_secret
        self.endpoint = "https://mt.cn-hangzhou.aliyuncs.com"
        self.client = httpx.AsyncClient(timeout=30.0)
    
    async def translate(self, text: str, source_lang: str, target_lang: str) -> str:
        """翻译单条文本"""
        # TODO: 实现阿里云签名和 API 调用
        logger.warning("阿里云翻译服务待实现")
        return text
    
    async def translate_batch(self, texts: List[str], source_lang: str, target_lang: str) -> List[str]:
        """批量翻译"""
        results = []
        for text in texts:
            result = await self.translate(text, source_lang, target_lang)
            results.append(result)
        return results


class TranslationServiceFactory:
    """翻译服务工厂"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance
    
    def __init__(self):
        if self._initialized:
            return
        self._initialized = True
        
        # 初始化翻译服务
        if settings.DEEPL_API_KEY:
            self.service = DeepLTranslationService(settings.DEEPL_API_KEY)
        else:
            # 默认使用 DeepL（即使没有 key 也能降级返回原文）
            self.service = DeepLTranslationService("")
    
    def get_service(self) -> TranslationService:
        return self.service


# 全局工厂实例
translation_factory = TranslationServiceFactory()
