"""音效管理器。

基于 pygame.mixer 的轻量封装，优雅降级：
- pygame 没装、没有音频设备 → 所有方法静默返回 False，界面照常跑
- 音效文件不存在 → 跳过这一声，不报错
- 每个事件可以指向用户自己的音频文件，留空就用内置音效

改了三点：Sound 缓存（旧实现每次都重新解码文件，滚动音一响就卡一下）、
滚动音循环播放（长滚动不会响完就静音）、按设置里的路径取文件。
"""
from __future__ import annotations

import logging
from pathlib import Path
from typing import Dict, Optional

from .sound_synth import SOUND_NAMES, ensure_default_sounds

logger = logging.getLogger(__name__)

# 内置音效文件名（放在 assets/music/<name>.wav）
DEFAULT_SOUND_FILES = {name: f"{name}.wav" for name in SOUND_NAMES}

AUDIO_SUFFIXES = (".wav", ".mp3", ".ogg", ".flac")


class AudioManager:
    """抽奖音效管理器。

    用法：
        audio = AudioManager()
        audio.configure(enabled=True, volume=0.6, overrides={"winner": r"D:\\ding.wav"})
        audio.play("start")      # 开始抽奖
        audio.play("rolling")    # 滚动（循环）
        audio.release("rolling") # 落定，停循环
        audio.play("winner")     # 中奖
    """

    def __init__(
        self,
        music_dir: str | Path = "assets/music",
        files: dict[str, str] | None = None,
    ) -> None:
        self._music_dir = Path(music_dir)
        self._files = dict(files or DEFAULT_SOUND_FILES)
        self._volume: float = 0.6
        self._muted: bool = False
        self._enabled: bool = True
        self._loop_rolling: bool = True
        self._overrides: Dict[str, Optional[str]] = {}
        self._builtin: Dict[str, Path] = {}
        self._cache: Dict[str, tuple[float, object]] = {}
        self._channels: Dict[str, object] = {}
        self._mixer = None

        try:
            import pygame
            pygame.mixer.init(frequency=44100, size=-16, channels=2, buffer=512)
            self._mixer = pygame.mixer
        except ImportError:
            logger.info("pygame 未安装 — 音效已禁用")
        except Exception as e:
            logger.warning(f"pygame 初始化失败 — 音效已禁用: {e}")

    # ---------------- 配置 ----------------

    def configure(
        self,
        *,
        enabled: bool = True,
        volume: float = 0.6,
        overrides: Optional[Dict[str, Optional[str]]] = None,
        loop_rolling: bool = True,
    ) -> None:
        """把设置里的音效项灌进来。设置页保存后会再调一次。"""
        self._enabled = bool(enabled)
        self.volume = volume
        self._overrides = dict(overrides or {})
        self._loop_rolling = bool(loop_rolling)
        if not self._enabled:
            self.release_all()

    @property
    def available(self) -> bool:
        return self._mixer is not None

    @property
    def enabled(self) -> bool:
        return self._enabled and not self._muted and self.available

    @property
    def volume(self) -> float:
        return self._volume

    @volume.setter
    def volume(self, v: float) -> None:
        self._volume = max(0.0, min(1.0, float(v)))

    @property
    def muted(self) -> bool:
        return self._muted

    @muted.setter
    def muted(self, value: bool) -> None:
        self._muted = bool(value)
        if self._muted:
            self.release_all()

    # ---------------- 找文件 ----------------

    def builtin_dir(self) -> Path:
        return self._music_dir

    def ensure_builtin(self) -> Dict[str, Path]:
        """内置音效按需生成，只做一次。"""
        if not self._builtin:
            try:
                self._builtin = ensure_default_sounds(self._music_dir)
            except Exception as e:
                logger.warning(f"内置音效生成失败: {e}")
                self._builtin = {}
        return self._builtin

    def sound_path(self, name: str) -> Optional[Path]:
        """用户指定了就用用户的，否则用内置。"""
        override = (self._overrides.get(name) or "").strip()
        if override:
            p = Path(override).expanduser()
            if not p.is_absolute():
                p = Path.cwd() / p
            return p
        builtin = self.ensure_builtin().get(name)
        if builtin:
            return builtin
        filename = self._files.get(name)
        return self._music_dir / filename if filename else None

    # ---------------- 播放 ----------------

    def _sound(self, path: Path):
        """带缓存的 Sound。文件被换掉（mtime 变）就重新加载。"""
        key = str(path)
        try:
            mtime = path.stat().st_mtime
        except OSError:
            return None
        cached = self._cache.get(key)
        if cached and cached[0] == mtime:
            return cached[1]
        try:
            snd = self._mixer.Sound(str(path))
        except Exception as e:
            logger.warning(f"加载音效失败 {path}: {e}")
            return None
        self._cache[key] = (mtime, snd)
        return snd

    def play(self, sound_name: str) -> bool:
        """播放一个音效是否成功。rolling 会循环，直到 release()。"""
        if not self.enabled:
            return False
        path = self.sound_path(sound_name)
        if path is None or not path.exists():
            return False
        snd = self._sound(path)
        if snd is None:
            return False
        try:
            snd.set_volume(self._volume)
            if sound_name == "rolling" and self._loop_rolling:
                self.release(sound_name)
                self._channels[sound_name] = snd.play(loops=-1)
            else:
                snd.play()
            return True
        except Exception as e:
            logger.warning(f"播放音效 {sound_name} 失败: {e}")
            return False

    def preview(self, sound_name: str) -> bool:
        """试听：滚动音也只听一遍，不循环。"""
        if not self.available:
            return False
        path = self.sound_path(sound_name)
        if path is None or not path.exists():
            return False
        snd = self._sound(path)
        if snd is None:
            return False
        try:
            snd.set_volume(self._volume)
            snd.play()
            return True
        except Exception as e:
            logger.warning(f"试听 {sound_name} 失败: {e}")
            return False

    def release(self, sound_name: str) -> None:
        ch = self._channels.pop(sound_name, None)
        if ch is not None:
            try:
                ch.stop()
            except Exception:
                pass

    def release_all(self) -> None:
        for name in list(self._channels):
            self.release(name)

    def stop_all(self) -> None:
        self.release_all()
        if self.available:
            try:
                self._mixer.stop()
            except Exception:
                pass


# 全局默认实例
_default_manager: Optional[AudioManager] = None


def get_audio_manager(**kwargs) -> AudioManager:
    """获取全局 AudioManager 单例。"""
    global _default_manager
    if _default_manager is None:
        _default_manager = AudioManager(**kwargs)
    return _default_manager


def configure_from_settings(settings, audio: Optional[AudioManager] = None) -> AudioManager:
    """把 AppContext.settings.audio 灌进管理器，返回同一个实例。"""
    mgr = audio or get_audio_manager()
    a = getattr(settings, "audio", None)
    if a is None:
        return mgr
    mgr.configure(
        enabled=a.enabled,
        volume=a.volume / 100.0,
        overrides=a.overrides(),
        loop_rolling=getattr(a, "loop_rolling", True),
    )
    return mgr
