"""
TTS 语音合成服务 - 支持 Azure Cognitive Services
"""
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
import azure.cognitiveservices.speech as speechsdk
from loguru import logger

from app.core.config import settings


class TTSService(ABC):
    """TTS 服务基类"""
    
    @abstractmethod
    async def synthesize(self, text: str, voice_id: str, 
                         speed: float = 1.0, 
                         pitch: float = 0.0,
                         volume: float = 1.0) -> bytes:
        """合成语音，返回音频数据"""
        pass


class AzureTTSService(TTSService):
    """Azure Cognitive Services TTS"""
    
    def __init__(self, api_key: str, region: str):
        self.api_key = api_key
        self.region = region
        self._speech_config = None
    
    def _get_config(self) -> speechsdk.SpeechConfig:
        """获取语音配置（懒加载）"""
        if self._speech_config is None:
            self._speech_config = speechsdk.SpeechConfig(
                subscription=self.api_key,
                region=self.region
            )
            self._speech_config.set_speech_synthesis_output_format(
                speechsdk.SpeechSynthesisOutputFormat.Audio48Khz192KBitRateMonoMp3
            )
        return self._speech_config
    
    async def synthesize(self, text: str, voice_id: str,
                         speed: float = 1.0,
                         pitch: float = 0.0,
                         volume: float = 1.0) -> bytes:
        """合成语音"""
        if not self.api_key:
            logger.warning("Azure TTS API key 未配置")
            return b""
        
        try:
            config = self._get_config()
            config.speech_synthesis_voice_name = voice_id
            
            # 创建语音合成器
            synthesizer = speechsdk.SpeechSynthesizer(speech_config=config, audio_config=None)
            
            # 构建 SSML（支持语速、音调、音量调节）
            ssml = f"""
            <speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="zh-CN">
                <voice name="{voice_id}">
                    <prosody rate="{speed}" pitch="{pitch}%" volume="{volume}">
                        {text}
                    </prosody>
                </voice>
            </speak>
            """
            
            # 同步调用（Azure SDK 不支持纯异步）
            result = synthesizer.speak_ssml_async(ssml).get()
            
            if result.reason == speechsdk.ResultReason.SynthesizingAudioCompleted:
                return result.audio_data
            else:
                logger.error(f"TTS 合成失败：{result.reason}")
                return b""
                
        except Exception as e:
            logger.error(f"Azure TTS 合成异常：{e}")
            return b""


class ElevenLabsTTSService(TTSService):
    """ElevenLabs TTS（备选方案）"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.elevenlabs.io/v1"
        self.client = httpx.AsyncClient(timeout=60.0)
    
    async def synthesize(self, text: str, voice_id: str,
                         speed: float = 1.0,
                         pitch: float = 0.0,
                         volume: float = 1.0) -> bytes:
        """合成语音"""
        if not self.api_key:
            logger.warning("ElevenLabs API key 未配置")
            return b""
        
        try:
            response = await self.client.post(
                f"{self.base_url}/text-to-speech/{voice_id}",
                headers={
                    "xi-api-key": self.api_key,
                    "Content-Type": "application/json",
                },
                json={
                    "text": text,
                    "model_id": "eleven_multilingual_v2",
                    "voice_settings": {
                        "stability": 0.5,
                        "similarity_boost": 0.75,
                        "speed": speed,
                    }
                }
            )
            response.raise_for_status()
            return response.content
        except Exception as e:
            logger.error(f"ElevenLabs TTS 失败：{e}")
            return b""


class TTSServiceFactory:
    """TTS 服务工厂"""
    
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
        
        # 优先使用 Azure TTS
        if settings.AZURE_TTS_KEY:
            self.service = AzureTTSService(settings.AZURE_TTS_KEY, settings.AZURE_TTS_REGION)
        else:
            self.service = AzureTTSService("", "")
    
    def get_service(self) -> TTSService:
        return self.service


# 全局工厂实例
tts_factory = TTSServiceFactory()
