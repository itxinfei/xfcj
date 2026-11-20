"""音效系统：内置音效合成、路径解析、设置迁移。"""
from __future__ import annotations

import wave
from pathlib import Path

import pytest

from app.core.settings import AudioSettings, Settings, _migrate_audio_keys
from app.services.audio import AudioManager
from app.services.sound_synth import SOUND_NAMES, ensure_default_sounds


class TestBuiltinSounds:
    def test_生成四个内置音效(self, tmp_path: Path):
        result = ensure_default_sounds(tmp_path)
        assert set(result) == set(SOUND_NAMES)
        for name, path in result.items():
            assert path.exists(), name
            assert path.stat().st_size > 1024, f"{name} 太小，可能是空文件"

    def test_生成的是可读的_wav(self, tmp_path: Path):
        result = ensure_default_sounds(tmp_path)
        with wave.open(str(result["winner"]), "rb") as w:
            assert w.getnchannels() == 1
            assert w.getsampwidth() == 2
            assert w.getframerate() == 44100
            assert w.getnframes() > 44100 * 0.5   # 至少半秒

    def test_已存在就不重写(self, tmp_path: Path):
        first = ensure_default_sounds(tmp_path)
        mtime = first["start"].stat().st_mtime
        ensure_default_sounds(tmp_path)
        assert first["start"].stat().st_mtime == mtime

    def test_坏文件会被补回(self, tmp_path: Path):
        result = ensure_default_sounds(tmp_path)
        result["rolling"].write_bytes(b"")
        ensure_default_sounds(tmp_path)
        assert result["rolling"].stat().st_size > 1024


class TestSoundPath:
    def test_默认走内置(self, tmp_path: Path):
        mgr = AudioManager(music_dir=tmp_path)
        path = mgr.sound_path("winner")
        assert path is not None and path.exists()
        assert path.parent == tmp_path

    def test_自定义文件优先(self, tmp_path: Path):
        custom = tmp_path / "my.wav"
        custom.write_bytes(b"RIFF")
        mgr = AudioManager(music_dir=tmp_path)
        mgr.configure(overrides={"winner": str(custom)})
        assert mgr.sound_path("winner") == custom

    def test_相对路径按当前目录解析(self, tmp_path: Path, monkeypatch):
        monkeypatch.chdir(tmp_path)
        (tmp_path / "ding.wav").write_bytes(b"RIFF")
        mgr = AudioManager(music_dir=tmp_path)
        mgr.configure(overrides={"start": "ding.wav"})
        assert mgr.sound_path("start") == tmp_path / "ding.wav"

    def test_空字符串当作没填(self, tmp_path: Path):
        mgr = AudioManager(music_dir=tmp_path)
        mgr.configure(overrides={"winner": "   "})
        assert mgr.sound_path("winner").parent == tmp_path


class TestPlayback:
    def test_关闭音效就不播(self, tmp_path: Path):
        mgr = AudioManager(music_dir=tmp_path)
        mgr.configure(enabled=False)
        assert mgr.play("winner") is False

    def test_静音就不播(self, tmp_path: Path):
        mgr = AudioManager(music_dir=tmp_path)
        mgr.configure(enabled=True)
        mgr.muted = True
        assert mgr.play("winner") is False

    def test_文件不存在不抛异常(self, tmp_path: Path):
        mgr = AudioManager(music_dir=tmp_path)
        mgr.configure(overrides={"winner": str(tmp_path / "missing.wav")})
        assert mgr.play("winner") is False

    def test_音量被夹在_0_1(self, tmp_path: Path):
        mgr = AudioManager(music_dir=tmp_path)
        mgr.volume = 3.0
        assert mgr.volume == 1.0
        mgr.volume = -1
        assert mgr.volume == 0.0


class TestAudioSettings:
    def test_四个事件都能覆盖(self):
        a = AudioSettings(
            sound_start="a.wav", sound_rolling="b.wav",
            sound_winner="c.wav", sound_applause="d.wav",
        )
        assert a.overrides() == {
            "start": "a.wav", "rolling": "b.wav",
            "winner": "c.wav", "applause": "d.wav",
        }

    def test_旧键迁移(self):
        raw = {"audio": {"roll_sound": "r.wav", "win_sound": "w.wav", "volume": 40}}
        out = _migrate_audio_keys(raw)
        assert out["audio"]["sound_rolling"] == "r.wav"
        assert out["audio"]["sound_winner"] == "w.wav"
        assert "roll_sound" not in out["audio"]
        assert out["audio"]["volume"] == 40

    def test_旧键不会把整份设置打回默认(self):
        raw = Settings().to_json_dict()
        raw["audio"] = {"roll_sound": "r.wav", "volume": 35, "enabled": True}
        out = Settings.model_validate(raw)
        assert out.audio.volume == 35
        assert out.audio.enabled is True

    def test_旧的_enabled_false_能读进来(self):
        assert AudioSettings(enabled=False).enabled is False


class TestRoundTrip:
    @staticmethod
    def _repo(data=None):
        class _Repo:
            def __init__(self, d):
                self.data = d

            def load_settings(self):
                return self.data

            def save_settings(self, s):
                self.data = s

        return _Repo(data)

    def test_四个音效路径能存能读(self):
        s = Settings()
        s.audio.sound_start = r"D:\a.wav"
        s.audio.sound_rolling = "b.mp3"
        s.audio.sound_winner = r"D:\c.ogg"
        s.audio.sound_applause = None
        s.audio.volume = 42
        repo = self._repo()
        s.save(repo)

        back = Settings.load(repo)
        assert back.audio.sound_start == r"D:\a.wav"
        assert back.audio.sound_rolling == "b.mp3"
        assert back.audio.sound_winner == r"D:\c.ogg"
        assert back.audio.sound_applause is None
        assert back.audio.volume == 42

    def test_旧文件里只剩_roll_sound_也能被迁移(self):
        raw = Settings().to_json_dict()
        raw["audio"] = {"roll_sound": "old_roll.wav", "win_sound": "old_win.wav"}
        back = Settings.load(self._repo(raw))
        assert back.audio.sound_rolling == "old_roll.wav"
        assert back.audio.sound_winner == "old_win.wav"
