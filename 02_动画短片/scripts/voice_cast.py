#!/usr/bin/env python3
"""
《暖灯下的秘密来电》全角色中文神经网络配音引擎 (voice_cast.py)
基于 Microsoft Edge Neural TTS + FFmpeg 棚级人声精细后期处理：
- 8 位角色 + 温情旁白差异化音色与情绪变奏配方
- 自动精准去首尾多余静音、响度均衡、云端老外公专属柔光混响
"""

import asyncio
import json
import os
import subprocess
import sys
import wave
from pathlib import Path

import edge_tts
import imageio_ffmpeg
import numpy as np

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
SAMPLE_RATE = 48000

# 8位角色 + 旁白 差异化音色与情绪配方
VOICE_PROFILES = {
    "王抱抱": {
        "voice": "zh-CN-YunxiNeural",
        "rate": "+2%",
        "pitch": "+2Hz",
        "eq": "highpass=f=85,equalizer=f=240:t=q:w=1.2:g=2.5,equalizer=f=3200:t=q:w=1.5:g=1.5",
        "moods": {
            "normal":   {"rate": "+4%",  "pitch": "+2Hz"},
            "cheerful": {"rate": "+10%", "pitch": "+5Hz"},
            "nervous":  {"rate": "-2%",  "pitch": "+6Hz"},   # 面对puffin心虚停半拍
            "gentle":   {"rate": "+0%",  "pitch": "+0Hz"},
            "excited":  {"rate": "+12%", "pitch": "+7Hz"},
        },
        "desc": "小太阳哥哥/爸爸：温暖阳光、厚道热情、面对puffin略带软萌心虚",
    },
    "puffin": {
        "voice": "zh-CN-XiaoxiaoNeural",
        "rate": "+6%",
        "pitch": "-3Hz",
        "eq": "highpass=f=100,equalizer=f=2800:t=q:w=1.4:g=2.2,equalizer=f=450:t=q:w=1.2:g=-1.0",
        "moods": {
            "normal":   {"rate": "+6%",  "pitch": "-3Hz"},
            "firm":     {"rate": "+8%",  "pitch": "-5Hz"},   # 干脆利落问住王抱抱
            "gentle":   {"rate": "-2%",  "pitch": "-1Hz"},   # 温柔微笑招呼家人
            "amused":   {"rate": "+3%",  "pitch": "+0Hz"},   # 忍笑配合小毛斗
        },
        "desc": "有点泼辣干脆的妈妈/妻子：语速利落清晰、外辣内暖",
    },
    "钱虎虎": {
        "voice": "zh-CN-XiaoyiNeural",
        "rate": "+7%",
        "pitch": "+4Hz",
        "eq": "highpass=f=110,equalizer=f=3600:t=q:w=1.5:g=2.5,equalizer=f=1200:t=q:w=1.4:g=1.2",
        "moods": {
            "normal":   {"rate": "+10%", "pitch": "+4Hz"},
            "proud":    {"rate": "+11%", "pitch": "+8Hz"},   # 爱漂亮得意洋气
            "fierce":   {"rate": "+14%", "pitch": "+6Hz"},   # 略带虎劲护金库
            "shy":      {"rate": "+4%",  "pitch": "+3Hz"},   # 被夸漂亮有点不好意思
            "warm":     {"rate": "+7%",  "pitch": "+2Hz"},
        },
        "desc": "爱漂亮小财迷妹姑：清脆活泼、带点小虎劲又重情义",
    },
    "小毛斗": {
        "voice": "zh-CN-YunxiaNeural",
        "rate": "+6%",
        "pitch": "+9Hz",
        "eq": "highpass=f=120,equalizer=f=2600:t=q:w=1.5:g=2.0,equalizer=f=400:t=q:w=1.3:g=1.2",
        "moods": {
            "normal":   {"rate": "+8%",  "pitch": "+9Hz"},
            "playful":  {"rate": "+13%", "pitch": "+12Hz"},  # 调皮招惹妹姑
            "cry":      {"rate": "-2%",  "pitch": "+15Hz"},  # 被拍后委屈哭唧唧
            "serious":  {"rate": "+3%",  "pitch": "+8Hz"},   # 煞有介事举水滴给老外公打电话
            "happy":    {"rate": "+11%", "pitch": "+11Hz"},
        },
        "desc": "调皮软糯哥哥：机灵鬼马、哭唧唧惹人怜、一本正经演打电话",
    },
    "小小趴": {
        "voice": "zh-TW-HsiaoChenNeural",
        "rate": "-6%",
        "pitch": "+10Hz",
        "eq": "highpass=f=120,equalizer=f=3000:t=q:w=1.5:g=1.5,lowpass=f=9500",
        "moods": {
            "normal":   {"rate": "+1%",  "pitch": "+10Hz"},
            "curious":  {"rate": "+4%",  "pitch": "+12Hz"},  # 乖巧歪头认真问
            "gentle":   {"rate": "+0%",  "pitch": "+9Hz"},   # 轻声安慰顺气
            "earnest":  {"rate": "+3%",  "pitch": "+11Hz"},  # 认真念草本笔记
        },
        "desc": "乖巧爱中医妹妹：柔声细语、清甜真诚、让人一听就心软",
    },
    "波波哥": {
        "voice": "zh-CN-YunjianNeural",
        "rate": "-8%",
        "pitch": "-8Hz",
        "eq": "highpass=f=70,equalizer=f=180:t=q:w=1.1:g=3.0,equalizer=f=2200:t=q:w=1.4:g=1.0,lowpass=f=8500",
        "moods": {
            "normal":   {"rate": "-3%",  "pitch": "-8Hz"},
            "serious":  {"rate": "-4%",  "pitch": "-9Hz"},   # 一本正经接住孩子的话
            "warm":     {"rate": "-2%",  "pitch": "-6Hz"},
            "amused":   {"rate": "+0%",  "pitch": "-5Hz"},
        },
        "desc": "沉稳宽厚爷爷：温润醇厚低沉、爱认真接住孩子的每个小念头",
    },
    "焙焙鸡": {
        "voice": "zh-CN-XiaoxiaoNeural",
        "rate": "-11%",
        "pitch": "-11Hz",
        "eq": "highpass=f=80,equalizer=f=320:t=q:w=1.2:g=2.5,equalizer=f=3500:t=q:w=1.5:g=-1.2,lowpass=f=8000",
        "moods": {
            "normal":   {"rate": "-4%",  "pitch": "-11Hz"},
            "warm":     {"rate": "-5%",  "pitch": "-12Hz"},  # 温柔慈爱招呼全员入镜
            "amused":   {"rate": "-2%",  "pitch": "-9Hz"},
            "tender":   {"rate": "-6%",  "pitch": "-13Hz"},
        },
        "desc": "温柔慈爱奶奶：从容温暖柔和、眼里永远装着一家人",
    },
    "老外公": {
        "voice": "zh-CN-YunyangNeural",
        "rate": "-19%",
        "pitch": "-18Hz",
        "eq": (
            "highpass=f=70,equalizer=f=160:t=q:w=1.0:g=3.5,"
            "equalizer=f=2400:t=q:w=1.5:g=-1.5,lowpass=f=6800,"
            "aecho=0.8:0.75:55|115|185:0.28|0.18|0.10"
        ),
        "moods": {
            "normal":   {"rate": "-11%", "pitch": "-18Hz"},
            "ethereal": {"rate": "-13%", "pitch": "-20Hz"},  # 云端星空慈爱低语
            "chuckle":  {"rate": "-9%",  "pitch": "-16Hz"},  # 含笑轻声欣慰
        },
        "desc": "云端星空老外公：苍老慈祥、缓慢温暖、带轻柔云端星空余韵",
    },
    "旁白": {
        "voice": "zh-CN-XiaoxiaoNeural",
        "rate": "-8%",
        "pitch": "-5Hz",
        "eq": "highpass=f=80,equalizer=f=280:t=q:w=1.2:g=2.0,lowpass=f=9000",
        "moods": {
            "normal":   {"rate": "-8%",  "pitch": "-5Hz"},
            "warm":     {"rate": "-11%", "pitch": "-6Hz"},
            "poetic":   {"rate": "-14%", "pitch": "-7Hz"},
        },
        "desc": "绘本温情旁白：柔和如暖灯光影下的讲故事人",
    },
}


def read_wav_float(path: Path) -> tuple[np.ndarray, int]:
    with wave.open(str(path), "rb") as wf:
        sr = wf.getframerate()
        ch = wf.getnchannels()
        sw = wf.getsampwidth()
        raw = wf.readframes(wf.getnframes())
    if sw == 2:
        data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    elif sw == 4:
        data = np.frombuffer(raw, dtype=np.int32).astype(np.float32) / 2147483648.0
    else:
        raise ValueError(f"Unsupported sample width {sw}")
    if ch > 1:
        data = data.reshape(-1, ch)
    else:
        data = data[:, None]
    return data, sr


def write_wav_float(path: Path, data: np.ndarray, sr: int = SAMPLE_RATE) -> None:
    if data.ndim == 1:
        data = np.stack([data, data], axis=1)
    clipped = np.clip(data, -0.99, 0.99)
    pcm = (clipped * 32767.0).astype(np.int16)
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(pcm.shape[1])
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def trim_and_normalize_voice(
    wav_path: Path,
    target_rms_db: float = -18.0,
    keep_lead_s: float = 0.04,
    keep_tail_s: float = 0.08,
    is_ethereal: bool = False,
) -> float:
    """Trim excessive edge-tts silence, normalize voice RMS smoothly, return duration in seconds."""
    data, sr = read_wav_float(wav_path)
    mono = np.mean(np.abs(data), axis=1)
    peak = float(np.max(mono)) if len(mono) else 0.0
    if peak < 1e-5:
        return len(mono) / sr

    thresh = max(peak * 0.012, 0.003)
    active = np.where(mono > thresh)[0]
    if len(active) > 0:
        start = max(0, int(active[0]) - int(keep_lead_s * sr))
        tail = keep_tail_s + (0.45 if is_ethereal else 0.0)
        end = min(len(mono), int(active[-1]) + int(tail * sr))
        data = data[start:end]

    # Measure RMS over active frames so short pauses don't skew volume
    mono_t = np.mean(data, axis=1)
    active_samples = mono_t[np.abs(mono_t) > thresh * 0.8]
    if len(active_samples) > 100:
        rms = float(np.sqrt(np.mean(active_samples ** 2)))
    else:
        rms = float(np.sqrt(np.mean(mono_t ** 2)) + 1e-9)

    target_rms = 10.0 ** (target_rms_db / 20.0)
    gain = min(target_rms / max(rms, 1e-6), 4.0)
    data = data * gain

    # Soft limiter for clean headroom (never clips)
    data = np.tanh(data * 1.05) / np.tanh(1.05) * 0.92

    # Subtle 12ms fade in/out to prevent clicks
    fade_in = min(int(0.012 * sr), len(data) // 4)
    fade_out = min(int(0.025 * sr), len(data) // 4)
    if fade_in > 0:
        data[:fade_in] *= np.linspace(0.0, 1.0, fade_in)[:, None]
    if fade_out > 0:
        data[-fade_out:] *= np.linspace(1.0, 0.0, fade_out)[:, None]

    write_wav_float(wav_path, data, sr)
    return len(data) / sr


async def synth_line(
    speaker: str,
    text: str,
    out_wav: Path,
    mood: str = "normal",
    rate_override: str | None = None,
    pitch_override: str | None = None,
    pan: float = 0.0,
) -> dict:
    """
    Synthesize one Chinese dialogue line to 48kHz stereo WAV.
    pan: -0.35 (left) to +0.35 (right) for gentle cinematic soundstage width.
    """
    profile = VOICE_PROFILES.get(speaker, VOICE_PROFILES["旁白"])
    mood_cfg = profile["moods"].get(mood, profile["moods"].get("normal", {}))
    voice = profile["voice"]
    rate = rate_override or mood_cfg.get("rate", profile["rate"])
    pitch = pitch_override or mood_cfg.get("pitch", profile["pitch"])
    eq = profile["eq"]

    out_wav.parent.mkdir(parents=True, exist_ok=True)
    tmp_mp3 = out_wav.with_suffix(".raw.mp3")

    # Retry edge-tts up to 3 times for reliability
    last_err = None
    for attempt in range(3):
        try:
            comm = edge_tts.Communicate(text=text, voice=voice, rate=rate, pitch=pitch)
            await comm.save(str(tmp_mp3))
            if tmp_mp3.exists() and tmp_mp3.stat().st_size > 200:
                break
        except Exception as e:
            last_err = e
            await asyncio.sleep(0.8 * (attempt + 1))
    else:
        raise RuntimeError(f"edge-tts failed for {speaker} ({text}): {last_err}")

    # Apply studio EQ & gentle panning to 48kHz stereo WAV
    pan_clamped = max(-0.35, min(0.35, pan))
    left_g = np.sqrt(0.5 * (1.0 - pan_clamped)) * 1.414
    right_g = np.sqrt(0.5 * (1.0 + pan_clamped)) * 1.414
    pan_filter = f"pan=stereo|c0={left_g:.3f}*c0|c1={right_g:.3f}*c0"
    af = f"{eq},{pan_filter}"

    cmd = [
        FFMPEG, "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(tmp_mp3),
        "-af", af,
        "-ar", str(SAMPLE_RATE),
        "-ac", "2",
        "-c:a", "pcm_s16le",
        str(out_wav),
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if tmp_mp3.exists():
        tmp_mp3.unlink()
    if res.returncode != 0:
        raise RuntimeError(f"ffmpeg voice postprocess failed: {res.stderr}")

    is_ethereal = (speaker == "老外公")
    target_db = -19.5 if is_ethereal else -17.5
    dur = trim_and_normalize_voice(out_wav, target_rms_db=target_db, is_ethereal=is_ethereal)
    return {
        "speaker": speaker,
        "mood": mood,
        "voice": voice,
        "rate": rate,
        "pitch": pitch,
        "duration": round(dur, 3),
        "path": str(out_wav),
        "text": text,
    }


async def run_audition(out_dir: Path) -> None:
    """Synthesize audition lines for all 8 characters + narrator to verify differentiation."""
    samples = [
        ("王抱抱", "cheerful", "哈哈，别急别急，哥哥先答应下来，咱们一起想办法！"),
        ("puffin", "firm",     "抱抱，你先站住说说，这么多事你准备先办哪一件？"),
        ("钱虎虎", "proud",    "漂亮是要漂亮，可钱虎银行的账，一分一厘都要算清楚！"),
        ("小毛斗", "cry",      "呜呜呜……妹姑欺负我！老外公，你听我说嘛……"),
        ("小小趴", "gentle",   "哥哥别哭呀，我刚在笔记里看到，喝一口暖暖的陈皮桂花茶，心里就会顺气一点点。"),
        ("波波哥", "serious",  "嗯……小毛斗说得很有道理，那爷爷先听听，老外公在电话里是怎么说的？"),
        ("焙焙鸡", "warm",     "来来来，往奶奶这边再靠紧一点，谁都别落在镜头外头呀。"),
        ("老外公", "ethereal", "呵呵……好孩子，都在呢。暖灯亮着，一家人热热闹闹的，老外公都听得见。"),
    ]
    results = []
    for i, (spk, mood, text) in enumerate(samples, 1):
        wav = out_dir / f"audition_{i:02d}_{spk}.wav"
        info = await synth_line(spk, text, wav, mood=mood)
        results.append(info)
        print(f"  [{i:02d}] {spk:4s} ({mood:8s} | {info['voice']:22s}) -> {info['duration']:5.2f}s | OK")

    manifest = out_dir / "audition_manifest.json"
    manifest.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Audition complete! Saved {len(results)} voice samples to {out_dir}")


if __name__ == "__main__":
    base = Path(r"d:\我的坚果云\抱枕一家\抱抱一家·绒绒暖灯企划\02_动画短片\audio\voices\audition")
    asyncio.run(run_audition(base))
