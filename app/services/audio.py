"""音效管理器。

基于 pygame.mixer 的一个轻量封装，优雅降级：
- pygame 未安装时所有方法均静默返回
- 音效文件不存在时跳过播放
- 支持全局音量控制
"""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)

# 音效文件期望的相对路径（相对于 assets/music/）
DEFAULT_SOUND_FILES = {
    "start": "start.wav",
    "rolling": "rolling.wav",
    "winner": "winner.wav",
    "applause": "applause.wav",
}


class AudioManager:
    """抽奖音效管理器。

    用法：
        audio = AudioManager()
        audio.play("start")     # 开始抽奖
        audio.play("rolling")   # 滚动
        audio.play("winner")    # 中奖
    """

    def __init__(
        self,
        music_dir: str | Path = "assets/music",
        files: dict[str, str] | None = None,
    ) -> None:
        self._music_dir = Path(music_dir)
        self._files = dict(files or DEFAULT_SOUND_FILES)
        self._volume: float = 0.7
        self._muted: bool = False
        self._mixer = None

        try:
            import pygame
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            self._mixer = pygame.mixer
        except ImportError:
            logger.info("pygame 未安装 — 音效已禁用")
        except Exception as e:
            logger.warning(f"pygame 初始化失败 — 音效已禁用: {e}")

    # ---------------- 控制 ----------------

    @property
    def available(self) -> bool:
        return self._mixer is not None

    @property
    def volume(self) -> float:
        return self._volume

    @volume.setter
    def volume(self, v: float) -> None:
        self._volume = max(0.0, min(1.0, v))
        if self._mixer:
            self._mixer.music.set_volume(self._volume)

    @property
    def muted(self) -> bool:
        return self._muted

    @muted.setter
    def muted(self, value: bool) -> None:
        self._muted = value

    # ---------------- 播放 ----------------

    def play(self, sound_name: str) -> bool:
        """播放一个音效是否成功。"""
        if self._muted or not self.available:
            return False
        filename = self._files.get(sound_name)
        if not filename:
            return False
        path = self._music_dir / filename
        if not path.exists():
            return False
        try:
            snd = self._mixer.Sound(str(path))
            snd.set_volume(self._volume)
            snd.play()
            return True
        except Exception as e:
            logger.warning(f"播放音效 {sound_name} 失败: {e}")
            return False

    def stop_all(self) -> None:
        if self.available:
            self._mixer.stop()


# 全局默认实例
_default_manager: Optional[AudioManager] = None


def get_audio_manager(**kwargs) -> AudioManager:
    """获取全局 AudioManager 单例。"""
    global _default_manager
    if _default_manager is None:
        _default_manager = AudioManager(**kwargs)
    return _default_manager
