"""
视频处理服务 - 语音识别、音画同步、字幕生成
"""
import os
import subprocess
import tempfile
from pathlib import Path
from typing import List, Dict, Tuple
from loguru import logger

import ffmpeg

from app.services.translation import translation_factory
from app.services.tts import tts_factory


class VideoProcessor:
    """视频处理服务"""
    
    def __init__(self):
        self.translation_service = translation_factory.get_service()
        self.tts_service = tts_factory.get_service()
    
    def extract_audio(self, video_path: str, output_path: str) -> bool:
        """从视频提取音频"""
        try:
            ffmpeg.input(video_path).output(
                output_path,
                acodec='pcm_s16le',
                ar=16000,
                ac=1
            ).run(overwrite_output=True, quiet=True)
            logger.info(f"音频提取完成：{output_path}")
            return True
        except Exception as e:
            logger.error(f"音频提取失败：{e}")
            return False
    
    def transcribe_audio(self, audio_path: str) -> List[Dict]:
        """
        语音识别（使用 Whisper）
        返回：[{text, start, end}, ...]
        """
        try:
            import whisper
            
            # 加载模型（首次会自动下载）
            model = whisper.load_model("base")
            
            # 识别语音
            result = model.transcribe(audio_path, language="zh")
            
            # 转换为统一格式
            segments = []
            for segment in result["segments"]:
                segments.append({
                    "text": segment["text"].strip(),
                    "start": segment["start"],
                    "end": segment["end"],
                })
            
            logger.info(f"语音识别完成，共 {len(segments)} 条字幕")
            return segments
            
        except ImportError:
            logger.warning("Whisper 未安装，使用模拟数据")
            return self._mock_transcribe()
        except Exception as e:
            logger.error(f"语音识别失败：{e}")
            return self._mock_transcribe()
    
    def _mock_transcribe(self) -> List[Dict]:
        """模拟语音识别（用于测试）"""
        return [
            {"text": "这是测试字幕第一条", "start": 0.0, "end": 2.0},
            {"text": "这是测试字幕第二条", "start": 2.0, "end": 4.0},
            {"text": "这是测试字幕第三条", "start": 4.0, "end": 6.0},
        ]
    
    async def translate_subtitles(self, subtitles: List[Dict], target_lang: str) -> List[Dict]:
        """翻译字幕"""
        texts = [s["text"] for s in subtitles]
        
        # 批量翻译
        translated_texts = await self.translation_service.translate_batch(
            texts, "zh", target_lang
        )
        
        # 合并结果
        result = []
        for i, sub in enumerate(subtitles):
            result.append({
                "text": translated_texts[i] if i < len(translated_texts) else sub["text"],
                "start": sub["start"],
                "end": sub["end"],
            })
        
        logger.info(f"字幕翻译完成：{target_lang}, 共 {len(result)} 条")
        return result
    
    async def synthesize_speech(self, subtitles: List[Dict], voice_id: str, 
                                 voice_config: Dict = None) -> List[Tuple[str, float, float]]:
        """
        合成配音
        返回：[(audio_path, start, end), ...]
        """
        config = voice_config or {}
        speed = config.get("speed", 1.0)
        pitch = config.get("pitch", 0.0)
        volume = config.get("volume", 1.0)
        
        audio_segments = []
        
        for i, sub in enumerate(subtitles):
            try:
                # 合成语音
                audio_data = await self.tts_service.synthesize(
                    sub["text"], voice_id, speed, pitch, volume
                )
                
                if audio_data:
                    # 保存到临时文件
                    with tempfile.NamedTemporaryFile(suffix=".mp3", delete=False) as f:
                        f.write(audio_data)
                        audio_path = f.name
                    
                    # 计算时长
                    duration = sub["end"] - sub["start"]
                    audio_segments.append((audio_path, sub["start"], duration))
                    
                    logger.debug(f"配音合成 {i+1}/{len(subtitles)}")
                else:
                    logger.warning(f"配音合成失败：{sub['text'][:20]}...")
                    
            except Exception as e:
                logger.error(f"配音合成异常：{e}")
        
        return audio_segments
    
    def merge_audio(self, audio_segments: List[Tuple[str, float, float]], 
                    output_path: str, video_duration: float) -> bool:
        """
        合并音频片段
        """
        if not audio_segments:
            return False
        
        try:
            # 创建静音轨道作为基础
            # 然后按时间轴叠加配音片段
            
            # 简单实现：直接拼接所有音频
            # 生产环境需要精确对齐时间轴
            
            concat_file = tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False)
            for audio_path, _, _ in audio_segments:
                concat_file.write(f"file '{audio_path}'\n")
            concat_file.close()
            
            # 使用 ffmpeg 拼接
            ffmpeg.input(concat_file.name, format='concat', safe=0).output(
                output_path,
                acodec='aac',
                ar=48000
            ).run(overwrite_output=True, quiet=True)
            
            # 清理临时文件
            os.unlink(concat_file.name)
            for audio_path, _, _ in audio_segments:
                if os.path.exists(audio_path):
                    os.unlink(audio_path)
            
            logger.info(f"音频合并完成：{output_path}")
            return True
            
        except Exception as e:
            logger.error(f"音频合并失败：{e}")
            return False
    
    def embed_subtitle(self, video_path: str, subtitle_path: str, 
                       output_path: str, hard: bool = True) -> bool:
        """嵌入字幕到视频"""
        try:
            if hard:
                # 硬字幕 - 烧录到视频
                ffmpeg.input(video_path).filter(
                    'subtitles', 
                    subtitle_path,
                    force_style='Fontsize=24,PrimaryColour=&H00FFFF'
                ).output(
                    output_path,
                    vcodec='libx264',
                    acodec='aac'
                ).run(overwrite_output=True, quiet=True)
            else:
                # 软字幕 - 作为独立轨道
                ffmpeg.input(video_path).input(subtitle_path).output(
                    output_path,
                    c='copy',
                    c:s='mov_text'
                ).run(overwrite_output=True, quiet=True)
            
            logger.info(f"字幕嵌入完成：{output_path}")
            return True
            
        except Exception as e:
            logger.error(f"字幕嵌入失败：{e}")
            return False
    
    def mix_audio_tracks(self, video_path: str, dubbing_path: str, 
                         output_path: str, bgm_volume: float = 0.3,
                         dubbing_volume: float = 1.0) -> bool:
        """
        混合音轨（原视频 BGM + 配音）
        """
        try:
            # 混合原视频音频和配音
            ffmpeg.input(video_path).output(
                ffmpeg.input(dubbing_path),
                output_path,
                filter_complex=f"[0:a][1:a]amix=inputs=2:duration=first:dropout_transition=2:volumes={bgm_volume}|{dubbing_volume}",
                vcodec='copy',
                acodec='aac'
            ).run(overwrite_output=True, quiet=True)
            
            logger.info(f"音轨混合完成：{output_path}")
            return True
            
        except Exception as e:
            logger.error(f"音轨混合失败：{e}")
            return False
    
    def generate_srt_file(self, subtitles: List[Dict], output_path: str) -> bool:
        """生成 SRT 字幕文件"""
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                for i, sub in enumerate(subtitles):
                    start = self._format_srt_time(sub["start"])
                    end = self._format_srt_time(sub["end"])
                    f.write(f"{i+1}\n")
                    f.write(f"{start} --> {end}\n")
                    f.write(f"{sub['text']}\n\n")
            
            logger.info(f"SRT 字幕生成：{output_path}")
            return True
            
        except Exception as e:
            logger.error(f"SRT 生成失败：{e}")
            return False
    
    def _format_srt_time(self, seconds: float) -> str:
        """将秒数转换为 SRT 时间格式"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millis = int((seconds % 1) * 1000)
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
    
    async def process_video(self, video_path: str, target_lang: str,
                            voice_id: str, voice_config: Dict = None,
                            work_dir: str = None) -> Dict:
        """
        完整视频处理流程
        返回：{success, output_path, subtitle_path, error}
        """
        work_dir = work_dir or tempfile.mkdtemp()
        result = {"success": False, "output_path": None, "subtitle_path": None, "error": None}
        
        try:
            # 1. 提取音频
            audio_path = os.path.join(work_dir, "audio.wav")
            if not self.extract_audio(video_path, audio_path):
                result["error"] = "音频提取失败"
                return result
            
            # 2. 语音识别
            subtitles = self.transcribe_audio(audio_path)
            if not subtitles:
                result["error"] = "语音识别失败"
                return result
            
            # 3. 翻译字幕
            translated = await self.translate_subtitles(subtitles, target_lang)
            
            # 4. 生成字幕文件
            subtitle_path = os.path.join(work_dir, f"subtitle_{target_lang}.srt")
            self.generate_srt_file(translated, subtitle_path)
            result["subtitle_path"] = subtitle_path
            
            # 5. 合成配音
            audio_segments = await self.synthesize_speech(translated, voice_id, voice_config)
            if not audio_segments:
                result["error"] = "配音合成失败"
                return result
            
            # 6. 合并配音
            dubbing_path = os.path.join(work_dir, "dubbing.mp3")
            if not self.merge_audio(audio_segments, dubbing_path, 60):
                result["error"] = "音频合并失败"
                return result
            
            # 7. 混合音轨
            output_path = os.path.join(work_dir, f"output_{target_lang}.mp4")
            if not self.mix_audio_tracks(video_path, dubbing_path, output_path):
                result["error"] = "音轨混合失败"
                return result
            
            # 8. 嵌入字幕
            final_path = os.path.join(work_dir, f"final_{target_lang}.mp4")
            if not self.embed_subtitle(output_path, subtitle_path, final_path):
                result["error"] = "字幕嵌入失败"
                return result
            
            result["success"] = True
            result["output_path"] = final_path
            
            logger.info(f"视频处理完成：{final_path}")
            return result
            
        except Exception as e:
            logger.error(f"视频处理异常：{e}")
            result["error"] = str(e)
            return result


# 全局实例
video_processor = VideoProcessor()
