"""内置音效合成 —— 四个事件各一个 wav，全部用标准库算出来。

为什么自己算：仓库里本来没有 audio 素材，音效一直是静默的，
"声音可以自定义"就变成了空按钮。与其让用户先去找四个文件，
不如先把默认音效发出来，想换再换。

音色取向：短、干、不拖尾。现场是外放大厅，长混响放出去只会糊。
"""
from __future__ import annotations

import math
import random
import struct
import wave
from pathlib import Path

SR = 44100

SOUND_NAMES = ("start", "rolling", "winner", "applause")

# 事件 -> 时长（秒），仅供界面提示用
DURATIONS = {"start": 0.55, "rolling": 0.8, "winner": 1.1, "applause": 1.6}


# ---------------- 基础工具 ----------------

def _apply_fades(samples: list[float], fade_in: float, fade_out: float) -> None:
    n = len(samples)
    if n == 0:
        return
    ni = min(n, max(1, int(SR * fade_in)))
    no = min(n, max(1, int(SR * fade_out)))
    for i in range(ni):
        samples[i] *= i / ni
    for i in range(no):
        samples[n - 1 - i] *= i / no


def _sweep(dur: float, f_from: float, f_to: float, amp: float = 0.9,
           curve: float = 1.6) -> list[float]:
    """相位连续的正弦扫频，避免逐样本改频率带来的咔哒。"""
    n = int(SR * dur)
    out: list[float] = []
    phase = 0.0
    for i in range(n):
        p = i / max(1, n - 1)
        f = f_from + (f_to - f_from) * (p ** curve)
        phase += 2 * math.pi * f / SR
        v = math.sin(phase) + 0.3 * math.sin(2 * phase)
        out.append(v * amp)
    return out


def _write_wav(path: Path, samples: list[float]) -> None:
    peak = max((abs(s) for s in samples), default=0.0)
    scale = (0.95 / peak) if peak > 0.95 else 1.0
    frames = [
        max(-32767, min(32767, int(round(s * scale * 32767))))
        for s in samples
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(struct.pack(f"<{len(frames)}h", *frames))


# ---------------- 四个音效 ----------------

def _gen_start() -> list[float]:
    """抽奖开始：一段上滑的短音，像发令。"""
    out = _sweep(DURATIONS["start"], 220, 880, amp=0.85)
    _apply_fades(out, 0.04, 0.22)
    return out


def _gen_rolling() -> list[float]:
    """滚轮：一串等距咔哒 + 低频抖动，可循环播放。"""
    dur = DURATIONS["rolling"]
    n = int(SR * dur)
    rnd = random.Random(7)
    out = [0.0] * n

    period = int(SR * 0.045)
    click = int(SR * 0.012)
    for start in range(0, n - click, period):
        for k in range(click):
            idx = start + k
            if idx >= n:
                break
            # 噪声脉冲，4ms 内衰减到接近 0，听着是"咔"
            out[idx] += rnd.uniform(-1, 1) * math.exp(-k / (SR * 0.004)) * 0.55

    for i in range(n):
        t = i / SR
        out[i] += 0.10 * math.sin(2 * math.pi * 95 * t) * (0.5 + 0.5 * math.sin(2 * math.pi * 6 * t))

    _apply_fades(out, 0.01, 0.01)
    return out


def _gen_winner() -> list[float]:
    """中奖：三声上行，最后一音留一点尾。"""
    dur = DURATIONS["winner"]
    n = int(SR * dur)
    out = [0.0] * n
    for start_s, length_s, freq in ((0.00, 0.22, 660), (0.20, 0.28, 990), (0.44, 0.60, 1320)):
        s0 = int(SR * start_s)
        s1 = min(n, s0 + int(SR * length_s))
        for idx in range(s0, s1):
            t = (idx - s0) / SR
            env = math.exp(-t / (length_s * 0.45))
            out[idx] += (math.sin(2 * math.pi * freq * t)
                         + 0.35 * math.sin(4 * math.pi * freq * t)) * env
    _apply_fades(out, 0.008, 0.06)
    return out


def _gen_applause() -> list[float]:
    """掌声：一堆错落的噪声脉冲，加一层低频底座。"""
    dur = DURATIONS["applause"]
    n = int(SR * dur)
    rnd = random.Random(11)
    out = [0.0] * n

    for _ in range(720):
        pos = rnd.randrange(0, max(1, n - int(SR * 0.02)))
        amp = rnd.uniform(0.25, 1.0) * (1 - 0.55 * pos / n)
        length = rnd.randint(int(SR * 0.004), int(SR * 0.018))
        for k in range(length):
            idx = pos + k
            if idx >= n:
                break
            out[idx] += rnd.uniform(-1, 1) * amp * math.exp(-k / (length * 0.4))

    for i in range(n):
        t = i / SR
        out[i] += 0.06 * math.sin(2 * math.pi * 70 * t) * math.exp(-t / 0.8)

    _apply_fades(out, 0.03, 0.35)
    return out


_GENERATORS = {
    "start": _gen_start,
    "rolling": _gen_rolling,
    "winner": _gen_winner,
    "applause": _gen_applause,
}


def ensure_default_sounds(target_dir: Path) -> dict[str, Path]:
    """缺哪个补哪个，已存在就跳过。返回 事件 -> wav 路径。"""
    target_dir = Path(target_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    result: dict[str, Path] = {}
    for name in SOUND_NAMES:
        path = target_dir / f"{name}.wav"
        if not path.exists() or path.stat().st_size < 1024:
            _write_wav(path, _GENERATORS[name]())
        result[name] = path
    return result
