#!/usr/bin/env python3
"""
《暖灯下的秘密来电》电影级 1080p 30fps 2.5D 动态绘本渲染引擎 (film_renderer.py)
特性：
- 1920×1080, 30fps, H.264 (yuv420p, +faststart), AAC 48kHz 192kbps 立体声
- 非线性缓动 Ken Burns 运镜 + 轻微有机呼吸晃动 (2.5D 定格微动画质感)
- 实时程序化氛围叠加：暖灯金粉浮尘、午后暖阳柔晕、茶杯袅袅轻烟、复古快门柔闪、深蓝星空闪烁与流星、精致纸纹与温暖电影暗角
- 精良开场暖灯片头动画 + 四幕典雅章标 + 温情滚动演职员表（7位主角 + 特别致敬云端老外公）
- 电影级下沿硬字幕条（分角色主题色徽章、防溢出自动换行、丝滑淡入淡出）+ 同步生成标准 .srt 字幕文件
- 音频自动闪避混音器 (BGM Audio Ducking + 拟音精准卡点 + 棚级防削波母带)
"""

from __future__ import annotations

import json
import math
import subprocess
import time
import wave
from dataclasses import dataclass, field
from pathlib import Path

import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
W, H = 1920, 1080
FPS = 30
SR = 48000

FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_REG = r"C:\Windows\Fonts\msyh.ttc"
FONT_KAITI = r"C:\Windows\Fonts\STKAITI.TTF"

SPEAKER_COLORS = {
    "王抱抱": (245, 178, 72),   # 小太阳暖金
    "puffin": (98, 186, 214),   # 蓝绿眼圈清爽蓝
    "钱虎虎": (238, 114, 96),   # 红短绒娇俏珊瑚红
    "小毛斗": (236, 158, 86),   # 浅棕焦糖暖橙
    "小小趴": (132, 206, 156),  # 本草清雅嫩绿
    "波波哥": (136, 186, 232),  # 羊绒衫沉稳蓝
    "焙焙鸡": (176, 214, 240),  # 冰蓝温柔柔光
    "老外公": (250, 228, 154),  # 云端星光暖金
    "全家齐声": (252, 204, 112), # 温暖金合声
    "旁白":   (236, 218, 188),  # 绘本羊皮纸暖米
}


def load_font(path: str, size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.truetype(FONT_REG, size)


def ease_in_out_sine(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 0.5 * (1.0 - math.cos(math.pi * t))


def ease_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 1.0 - (1.0 - t) ** 3


def ease_in_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 4 * t * t * t if t < 0.5 else 1 - ((-2 * t + 2) ** 3) / 2


# ───────────────────────── Audio Mixing & Ducking ─────────────────────────

def read_wav_stereo(path: Path) -> np.ndarray:
    with wave.open(str(path), "rb") as wf:
        sr = wf.getframerate()
        ch = wf.getnchannels()
        raw = wf.readframes(wf.getnframes())
    data = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
    if ch == 1:
        data = np.stack([data, data], axis=1)
    else:
        data = data.reshape(-1, ch)[:, :2]
    if sr != SR:
        # Simple linear resample fallback if needed
        x_old = np.linspace(0, 1, len(data))
        new_len = int(len(data) * SR / sr)
        x_new = np.linspace(0, 1, new_len)
        data = np.stack([np.interp(x_new, x_old, data[:, 0]), np.interp(x_new, x_old, data[:, 1])], axis=1).astype(np.float32)
    return data


def write_wav_stereo(path: Path, data: np.ndarray) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    clipped = np.clip(np.nan_to_num(data, nan=0.0), -0.98, 0.98)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())


def mix_film_audio(
    total_dur_s: float,
    bgm_wav: Path,
    voice_events: list[dict],
    sfx_events: list[dict],
    out_master_wav: Path,
    bgm_gain_db: float = -1.5,
    duck_db: float = -8.5,
) -> Path:
    """
    Studio mix:
    - Places all dialogue clips cleanly into voice stem
    - Computes smooth sidechain ducking envelope from dialogue activity
    - Ducks BGM smoothly during speech and lifts warmly during pauses
    - Places SFX cues precisely with individual gain
    - Masters stereo WAV with soft warm limiting and verified headroom
    """
    n_total = int(math.ceil(total_dur_s * SR))
    voice_stem = np.zeros((n_total, 2), dtype=np.float32)
    sfx_stem = np.zeros((n_total, 2), dtype=np.float32)

    # Voice activity mask for ultra-clean musical ducking
    duck_mask = np.zeros(n_total, dtype=np.float32)
    lookahead = int(0.18 * SR)
    tail_hold = int(0.32 * SR)

    for ev in voice_events:
        wav_p = Path(ev["wav"])
        if not wav_p.exists():
            continue
        clip = read_wav_stereo(wav_p)
        gain = 10.0 ** (ev.get("gain_db", 0.0) / 20.0)
        idx = int(ev["start_s"] * SR)
        end = min(n_total, idx + len(clip))
        if idx < n_total and end > idx:
            voice_stem[idx:end] += clip[: end - idx] * gain
            m_s = max(0, idx - lookahead)
            m_e = min(n_total, end + tail_hold)
            duck_mask[m_s:m_e] = 1.0

    # Smooth ducking envelope using block-downsampled Gaussian-like moving average (~260ms)
    step = 480  # 10ms blocks
    blocks = duck_mask[::step]
    win = 28  # 280ms smooth window
    kernel = np.hanning(win * 2 + 1).astype(np.float32)
    kernel /= kernel.sum()
    smooth_blocks = np.convolve(blocks, kernel, mode="same")
    x_blk = np.linspace(0, len(smooth_blocks) - 1, n_total, dtype=np.float32)
    smooth_env = np.interp(x_blk, np.arange(len(smooth_blocks), dtype=np.float32), smooth_blocks).astype(np.float32)

    bgm = read_wav_stereo(bgm_wav)
    if len(bgm) < n_total:
        pad = np.zeros((n_total - len(bgm), 2), dtype=np.float32)
        bgm = np.vstack([bgm, pad])
    else:
        bgm = bgm[:n_total]

    bgm_base = 10.0 ** (bgm_gain_db / 20.0)
    duck_factor = 10.0 ** (duck_db / 20.0)
    bgm_gain_curve = bgm_base * (1.0 - smooth_env * (1.0 - duck_factor))
    bgm_ducked = bgm * bgm_gain_curve[:, None]

    # Place SFX events
    for ev in sfx_events:
        wav_p = Path(ev["wav"])
        if not wav_p.exists():
            continue
        clip = read_wav_stereo(wav_p)
        gain = 10.0 ** (ev.get("gain_db", -4.0) / 20.0)
        idx = int(ev["start_s"] * SR)
        end = min(n_total, idx + len(clip))
        if idx < n_total and end > idx:
            sfx_stem[idx:end] += clip[: end - idx] * gain

    master = bgm_ducked + voice_stem + sfx_stem

    # End fade out over last 2.0s
    fade_n = min(int(2.0 * SR), n_total // 4)
    master[-fade_n:] *= np.linspace(1.0, 0.0, fade_n, dtype=np.float32)[:, None]

    # Transparent cinema mastering limiter (target peak <= -1.2 dBFS)
    peak = float(np.max(np.abs(master))) if len(master) else 0.0
    if peak > 0.85:
        master = np.tanh(master * (0.95 / peak) * 1.15) / math.tanh(1.15) * 0.87
    else:
        master = np.tanh(master * 1.05) / math.tanh(1.05) * 0.90

    write_wav_stereo(out_master_wav, master)
    return out_master_wav


# ───────────────────────── SRT Subtitle Generator ─────────────────────────

def fmt_srt_time(seconds: float) -> str:
    ms = int(round(max(0.0, seconds) * 1000))
    h = ms // 3600000
    ms %= 3600000
    m = ms // 60000
    ms %= 60000
    s = ms // 1000
    ms %= 1000
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def export_srt(subtitles: list[dict], out_srt: Path) -> None:
    lines = []
    for i, sub in enumerate(subtitles, 1):
        spk = sub.get("speaker", "")
        txt = sub["text"]
        display = f"{spk}：{txt}" if spk and spk != "旁白" else txt
        lines.append(str(i))
        lines.append(f"{fmt_srt_time(sub['start_s'])} --> {fmt_srt_time(sub['end_s'])}")
        lines.append(display)
        lines.append("")
    out_srt.parent.mkdir(parents=True, exist_ok=True)
    out_srt.write_text("\n".join(lines), encoding="utf-8")


# ───────────────────────── Visual Compositing Helpers ─────────────────────────

def build_vignette_mask(w: int = W, h: int = H, strength: float = 0.28) -> np.ndarray:
    """Warm subtle cinematic vignette multiplier (H, W, 3) float32."""
    y = np.linspace(-1.0, 1.0, h, dtype=np.float32)[:, None]
    x = np.linspace(-1.0, 1.0, w, dtype=np.float32)[None, :]
    r2 = (x * x * 0.82) + (y * y * 1.05)
    v = 1.0 - strength * np.clip((r2 - 0.38) / 1.15, 0.0, 1.0) ** 1.4
    # Slightly warmer edges than pure black
    out = np.empty((h, w, 3), dtype=np.float32)
    out[:, :, 0] = v
    out[:, :, 1] = v * (1.0 - 0.03 * (1.0 - v))
    out[:, :, 2] = v * (1.0 - 0.08 * (1.0 - v))
    return out


def build_paper_grain(w: int = W, h: int = H, seed: int = 99) -> np.ndarray:
    """Delicate tactile storybook paper grain offset [-3.5, +3.5] uint8 scale."""
    rng = np.random.default_rng(seed)
    small = rng.normal(0.0, 2.4, (h // 2, w // 2, 1)).astype(np.float32)
    # Bilinear upscale via repeat for soft fiber texture
    grain = np.repeat(np.repeat(small, 2, axis=0), 2, axis=1)
    return grain


def wrap_chinese_text(text: str, font: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    """Smart Chinese wrapping keeping punctuation off line starts."""
    lines: list[str] = []
    cur = ""
    no_start = set("，。！？、；：”’）》】…—")
    for ch in text:
        cand = cur + ch
        bbox = font.getbbox(cand)
        w = bbox[2] - bbox[0]
        if w <= max_width or not cur:
            cur = cand
        else:
            if ch in no_start:
                lines.append(cand)
                cur = ""
            else:
                lines.append(cur)
                cur = ch
    if cur:
        lines.append(cur)
    return lines


def prerender_subtitle_plate(speaker: str, text: str) -> tuple[np.ndarray, np.ndarray]:
    """
    Pre-render one cinema-grade lower-third subtitle card to RGB float32 + Alpha float32 (H_plate, W, ...).
    Returns (rgb_plate, alpha_plate, y_offset) packed into full-width strip for ultra-fast NumPy blending!
    """
    strip_h = 190
    img = Image.new("RGBA", (W, strip_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    font_txt = load_font(FONT_BOLD, 38)
    font_spk = load_font(FONT_BOLD, 30)

    is_narrator = (speaker in ("", "旁白"))
    max_txt_w = 1320 if not is_narrator else 1440
    lines = wrap_chinese_text(text, font_txt, max_txt_w)
    if len(lines) > 2:
        font_txt = load_font(FONT_BOLD, 33)
        lines = wrap_chinese_text(text, font_txt, max_txt_w + 80)

    line_heights = []
    line_widths = []
    for ln in lines:
        bb = font_txt.getbbox(ln)
        line_widths.append(bb[2] - bb[0])
        line_heights.append(bb[3] - bb[1])

    txt_block_w = max(line_widths) if line_widths else 100
    line_gap = 12
    txt_block_h = sum(line_heights) + line_gap * max(0, len(lines) - 1)

    badge_w = 0
    badge_gap = 0
    if not is_narrator:
        sbb = font_spk.getbbox(speaker)
        badge_w = (sbb[2] - sbb[0]) + 34
        badge_gap = 20

    pad_x = 40
    pad_y = 22
    pill_w = min(W - 140, badge_w + badge_gap + txt_block_w + pad_x * 2)
    pill_h = max(78, txt_block_h + pad_y * 2)

    px0 = (W - pill_w) // 2
    py0 = (strip_h - pill_h) // 2 - 8
    px1 = px0 + pill_w
    py1 = py0 + pill_h

    # Soft shadow behind pill
    shadow = Image.new("RGBA", (W, strip_h), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shadow)
    sdraw.rounded_rectangle([px0 - 2, py0 + 6, px1 + 2, py1 + 8], radius=26, fill=(14, 10, 8, 125))
    shadow = shadow.filter(ImageFilter.GaussianBlur(10))
    img = Image.alpha_composite(img, shadow)
    draw = ImageDraw.Draw(img)

    # Frosted warm dark espresso glass pill + delicate golden rim
    accent = SPEAKER_COLORS.get(speaker, (240, 214, 165))
    bg_color = (26, 20, 17, 198) if speaker != "老外公" else (16, 24, 44, 206)
    border_color = (*accent, 145)
    draw.rounded_rectangle([px0, py0, px1, py1], radius=24, fill=bg_color, outline=border_color, width=2)

    cursor_x = px0 + pad_x
    if not is_narrator:
        bh = 44
        by0 = py0 + (pill_h - bh) // 2
        draw.rounded_rectangle([cursor_x, by0, cursor_x + badge_w, by0 + bh], radius=14, fill=(*accent, 235))
        sbb = font_spk.getbbox(speaker)
        sw = sbb[2] - sbb[0]
        sh = sbb[3] - sbb[1]
        tx = cursor_x + (badge_w - sw) // 2 - sbb[0]
        ty = by0 + (bh - sh) // 2 - sbb[1] - 1
        draw.text((tx, ty), speaker, font=font_spk, fill=(32, 22, 16, 255))
        cursor_x += badge_w + badge_gap

    # Draw dialogue lines centered vertically inside pill
    cur_y = py0 + (pill_h - txt_block_h) // 2
    for ln, lw, lh in zip(lines, line_widths, line_heights):
        bb = font_txt.getbbox(ln)
        lx = cursor_x if not is_narrator else (W - lw) // 2
        ly = cur_y - bb[1]
        # Crisp subtle drop shadow + warm ivory white text
        draw.text((lx + 2, ly + 2), ln, font=font_txt, fill=(10, 8, 6, 180))
        txt_col = (255, 249, 236, 255) if speaker != "老外公" else (255, 246, 212, 255)
        draw.text((lx, ly), ln, font=font_txt, fill=txt_col)
        cur_y += lh + line_gap

    arr = np.asarray(img, dtype=np.float32)
    rgb = arr[:, :, :3]
    alpha = arr[:, :, 3:4] / 255.0
    return rgb, alpha


def prerender_chapter_badge(act_label: str, act_title: str) -> tuple[np.ndarray, np.ndarray]:
    """Subtle poetic top-left storybook chapter badge auto-fitted to exact text width."""
    strip_h = 130
    f_small = load_font(FONT_REG, 24)
    f_big = load_font(FONT_KAITI, 40)
    w_small = f_small.getbbox(act_label)[2] - f_small.getbbox(act_label)[0]
    w_big = f_big.getbbox(act_title)[2] - f_big.getbbox(act_title)[0]
    box_right = min(700, max(280, 66 + max(w_small, w_big) + 46))

    img = Image.new("RGBA", (720, strip_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    draw.rounded_rectangle([24, 20, box_right, 108], radius=18, fill=(28, 21, 16, 178), outline=(245, 206, 134, 155), width=2)
    draw.rectangle([42, 36, 48, 92], fill=(245, 194, 102, 235))
    draw.text((66, 28), act_label, font=f_small, fill=(248, 214, 146, 242))
    draw.text((64, 56), act_title, font=f_big, fill=(255, 249, 236, 255))

    arr = np.asarray(img, dtype=np.float32)
    return arr[:, :, :3], arr[:, :, 3:4] / 255.0


# ───────────────────────── Procedural Atmospheric Particles ─────────────────────────

class AtmosphereLayer:
    """Lightweight vectorized real-time particle & glow renderer (warm dust, sunbeam, stars, meteors, steam)."""

    def __init__(self, seed: int = 2026):
        rng = np.random.default_rng(seed)
        # Warm dust motes (52 glowing golden bokeh specks)
        self.n_dust = 52
        self.dust_x = rng.uniform(0, W, self.n_dust).astype(np.float32)
        self.dust_y = rng.uniform(0, H, self.n_dust).astype(np.float32)
        self.dust_vx = rng.uniform(-8.0, 11.0, self.n_dust).astype(np.float32)
        self.dust_vy = rng.uniform(-16.0, -5.0, self.n_dust).astype(np.float32)
        self.dust_r = rng.uniform(3.0, 11.5, self.n_dust).astype(np.float32)
        self.dust_ph = rng.uniform(0, 2 * math.pi, self.n_dust).astype(np.float32)
        self.dust_spd = rng.uniform(0.7, 1.8, self.n_dust).astype(np.float32)

        # Twinkling stars for Act IV & credits (140 stars)
        self.n_stars = 140
        self.star_x = rng.uniform(40, W - 40, self.n_stars).astype(np.float32)
        self.star_y = rng.uniform(30, H * 0.72, self.n_stars).astype(np.float32)
        self.star_r = rng.choice([2.0, 2.5, 3.5, 5.0, 7.0], size=self.n_stars, p=[0.42, 0.25, 0.18, 0.10, 0.05]).astype(np.float32)
        self.star_ph = rng.uniform(0, 2 * math.pi, self.n_stars).astype(np.float32)
        self.star_spd = rng.uniform(1.2, 3.2, self.n_stars).astype(np.float32)

        # Precompute reusable soft radial glow sprites at crisp discrete radii (10x faster than per-frame ix_!)
        self.sprites: dict[int, np.ndarray] = {}
        for r in (2, 3, 4, 5, 6, 8, 10, 13, 18, 28, 42, 56):
            yy, xx = np.mgrid[-r : r + 1, -r : r + 1].astype(np.float32) / max(r, 1)
            self.sprites[r] = np.exp(-(xx * xx + yy * yy) * 4.5).astype(np.float32)[:, :, None]
        self._sprite_keys = sorted(self.sprites.keys())

        # Precompute warm upper-right lamp/sunlight soft halo (H, W, 3)
        gy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
        gx = np.linspace(0, 1, W, dtype=np.float32)[None, :]
        d2 = ((gx - 0.80) * 1.1) ** 2 + ((gy - 0.14) * 1.4) ** 2
        glow = np.exp(-d2 * 3.8)
        self.sun_halo = np.stack([glow * 46.0, glow * 32.0, glow * 14.0], axis=2).astype(np.float32)

        # Center warm lamp halo for opening title
        dc2 = ((gx - 0.50) * 1.35) ** 2 + ((gy - 0.42) * 1.55) ** 2
        cg = np.exp(-dc2 * 4.2)
        self.center_lamp = np.stack([cg * 145.0, cg * 98.0, cg * 42.0], axis=2).astype(np.float32)

    def _stamp_glow(self, frame: np.ndarray, cx: float, cy: float, radius: float, color: tuple[float, float, float], intensity: float) -> None:
        if intensity <= 0.02:
            return
        # Pick nearest precomputed sprite radius for ultra-fast slice addition
        r = min(self._sprite_keys, key=lambda k: abs(k - radius))
        ix, iy = int(round(cx)), int(round(cy))
        x0, x1 = max(0, ix - r), min(W, ix + r + 1)
        y0, y1 = max(0, iy - r), min(H, iy + r + 1)
        if x0 >= x1 or y0 >= y1:
            return
        sx0 = x0 - (ix - r)
        sy0 = y0 - (iy - r)
        sp = self.sprites[r][sy0 : sy0 + (y1 - y0), sx0 : sx0 + (x1 - x0)]
        col = np.array(color, dtype=np.float32) * intensity
        frame[y0:y1, x0:x1] += sp * col

    def apply(self, frame: np.ndarray, mode: str, t_global: float, t_local: float, flash_at: float | None = None) -> None:
        """Apply additive cinematic atmospheric glow & particles in-place on float32 frame [0..255]."""
        if mode in ("warm_dust", "sunbeam", "cozy_tea", "comic_pop"):
            # Gentle breathing warm light glow
            pulse = 0.72 + 0.28 * math.sin(t_global * 0.85)
            halo_scale = 0.95 if mode == "sunbeam" else 0.58
            frame += self.sun_halo * (pulse * halo_scale)

            # Floating golden warm dust motes
            count = self.n_dust if mode in ("warm_dust", "sunbeam") else 32
            for i in range(count):
                x = (self.dust_x[i] + self.dust_vx[i] * t_global + 16.0 * math.sin(t_global * 0.5 + self.dust_ph[i])) % W
                y = (self.dust_y[i] + self.dust_vy[i] * t_global) % H
                tw = 0.5 + 0.5 * math.sin(t_global * self.dust_spd[i] + self.dust_ph[i])
                self._stamp_glow(frame, x, y, self.dust_r[i], (255.0, 214.0, 130.0), 0.14 + 0.26 * tw)

        if mode == "cozy_tea":
            # Soft rising warm tea steam wisps near lower-center
            for k in range(6):
                phase = (t_global * 0.35 + k * 0.17) % 1.0
                sx = W * 0.50 + math.sin(t_global * 1.4 + k * 1.3) * 48.0 + (k - 2.5) * 28.0
                sy = H * 0.72 - phase * 220.0
                alpha = math.sin(phase * math.pi) * 0.14
                self._stamp_glow(frame, sx, sy, 34.0 + phase * 24.0, (255.0, 245.0, 228.0), alpha)

        if mode == "starry_night":
            # Subtle luminous twinkling stars harmonizing with wool-felt starry sky
            for i in range(0, self.n_stars, 2):
                tw = 0.25 + 0.75 * (0.5 + 0.5 * math.sin(t_global * self.star_spd[i] + self.star_ph[i]))
                col = (255.0, 236.0, 178.0) if (i % 3 == 0) else (225.0, 238.0, 255.0)
                self._stamp_glow(frame, self.star_x[i], self.star_y[i], self.star_r[i] * 1.5, col, 0.16 + 0.34 * tw)

            # Graceful shooting star every ~8.5 seconds across upper twilight sky
            cycle = t_global % 8.5
            if 1.6 <= cycle <= 2.75:
                p = (cycle - 1.6) / 1.15
                hx = W * (0.16 + 0.60 * p)
                hy = H * (0.09 + 0.22 * p)
                fade = math.sin(p * math.pi)
                for seg in range(12):
                    sp = seg / 12.0
                    sx = hx - sp * 125.0
                    sy = hy - sp * 48.0
                    self._stamp_glow(frame, sx, sy, (1.0 - sp) * 7.0 + 2.0, (255.0, 242.0, 195.0), fade * (1.0 - sp) * 0.52)

        if flash_at is not None:
            dt = t_local - flash_at
            if 0.0 <= dt <= 0.55:
                # Warm vintage camera flash bloom
                f_int = math.exp(-dt / 0.11) * 165.0
                frame[:, :, 0] += f_int
                frame[:, :, 1] += f_int * 0.96
                frame[:, :, 2] += f_int * 0.85


# ───────────────────────── Ken Burns 2.5D Camera ─────────────────────────

def get_camera_frame(
    src_img: Image.Image,
    progress: float,
    t_local: float,
    motion: str = "zoom_in",
    zoom_start: float | None = None,
    zoom_end: float | None = None,
) -> np.ndarray:
    """
    Smooth eased 2.5D camera crop & resize from high-res source image to 1920x1080 float32.
    Adds gentle organic stop-motion micro-breathing so still illustrations feel alive.
    """
    e = ease_in_out_sine(progress)
    sw, sh = src_img.size

    presets = {
        "zoom_in":        (1.02, 1.13, 0.50, 0.50, 0.50, 0.48),
        "zoom_out":       (1.14, 1.02, 0.50, 0.48, 0.50, 0.50),
        "pan_right":      (1.10, 1.11, 0.44, 0.50, 0.56, 0.50),
        "pan_left":       (1.10, 1.11, 0.56, 0.50, 0.44, 0.50),
        "push_left":      (1.03, 1.14, 0.53, 0.50, 0.46, 0.47),
        "push_right":     (1.03, 1.14, 0.47, 0.50, 0.54, 0.47),
        "pan_up":         (1.10, 1.12, 0.50, 0.55, 0.50, 0.44),
        "pan_down":       (1.10, 1.12, 0.50, 0.44, 0.50, 0.55),
        "gentle_breathe": (1.03, 1.08, 0.50, 0.50, 0.50, 0.49),
        "gentle_bounce":  (1.09, 1.02, 0.50, 0.49, 0.50, 0.50),
        "star_drift":     (1.04, 1.12, 0.48, 0.53, 0.52, 0.45),
        "star_pullback":  (1.12, 1.02, 0.50, 0.47, 0.50, 0.51),
    }
    z0, z1, x0, y0, x1, y1 = presets.get(motion, presets["zoom_in"])
    if zoom_start is not None:
        z0 = zoom_start
    if zoom_end is not None:
        z1 = zoom_end

    # Subtle living breathing drift (0.14% sway) + cute comic bounce on S04
    breath_x = 0.0014 * math.sin(t_local * 0.9)
    breath_y = 0.0011 * math.cos(t_local * 0.72)
    if motion == "gentle_bounce" and t_local < 1.2:
        decay = math.exp(-t_local * 4.5)
        breath_y += 0.008 * math.sin(t_local * 26.0) * decay
        breath_x += 0.004 * math.cos(t_local * 21.0) * decay
    z = z0 + (z1 - z0) * e + 0.0025 * math.sin(t_local * 0.6)
    cx = x0 + (x1 - x0) * e + breath_x
    cy = y0 + (y1 - y0) * e + breath_y

    # Fit 16:9 crop inside source preserving aspect ratio
    src_ar = sw / sh
    tgt_ar = W / H
    if src_ar >= tgt_ar:
        base_h = sh
        base_w = sh * tgt_ar
    else:
        base_w = sw
        base_h = sw / tgt_ar

    cw = base_w / z
    ch = base_h / z
    left = cx * sw - cw * 0.5
    top = cy * sh - ch * 0.5
    left = max(0.0, min(sw - cw, left))
    top = max(0.0, min(sh - ch, top))

    cropped = src_img.crop((left, top, left + cw, top + ch)).resize((W, H), Image.Resampling.BILINEAR)
    return np.array(cropped, dtype=np.float32, copy=True)


# ───────────────────────── Opening Title & End Credits ─────────────────────────

def render_opening_title_frame(
    t: float,
    dur: float,
    atm: AtmosphereLayer,
    title_plate: tuple[np.ndarray, np.ndarray],
    sub_plate: tuple[np.ndarray, np.ndarray],
    bg_peek: np.ndarray | None = None,
) -> np.ndarray:
    """Warm cozy lamp lighting up + calligraphic title card."""
    # Base cozy deep warm charcoal-umber backdrop
    frame = np.zeros((H, W, 3), dtype=np.float32)
    frame[:, :, 0] = 22.0
    frame[:, :, 1] = 16.0
    frame[:, :, 2] = 14.0

    # Lamp blooms on smoothly starting at t=0.25s
    lamp_p = ease_out_cubic((t - 0.20) / 1.8)
    lamp_breathe = 1.0 + 0.05 * math.sin(t * 2.2)
    if bg_peek is not None:
        # Soft blurred warm hint of family living room emerging under lamp glow
        frame = frame * (1.0 - 0.34 * lamp_p) + bg_peek * (0.34 * lamp_p)

    frame += atm.center_lamp * (lamp_p * lamp_breathe * 1.15)
    atm.apply(frame, "warm_dust", t, t)

    # Fade in title & subtitle smoothly, fade out gently near end
    out_fade = 1.0 - ease_in_out_sine((t - (dur - 1.1)) / 1.0)
    a_title = ease_out_cubic((t - 0.75) / 1.1) * out_fade
    a_sub = ease_out_cubic((t - 1.55) / 1.0) * out_fade

    trgb, ta = title_plate
    srgb, sa = sub_plate
    if a_title > 0.01:
        a = ta * a_title
        frame = frame * (1.0 - a) + trgb * a
    if a_sub > 0.01:
        a = sa * a_sub
        frame = frame * (1.0 - a) + srgb * a

    return frame


def build_title_plates(title: str, subtitle: str, series: str) -> tuple[tuple[np.ndarray, np.ndarray], tuple[np.ndarray, np.ndarray]]:
    img1 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d1 = ImageDraw.Draw(img1)
    f_series = load_font(FONT_REG, 32)
    f_title = load_font(FONT_KAITI, 108)

    # Top series badge with crisp shadow
    sbb = f_series.getbbox(series)
    sw = sbb[2] - sbb[0]
    sx = (W - sw) // 2
    d1.text((sx + 2, 320), series, font=f_series, fill=(28, 16, 8, 165))
    d1.text((sx, 318), series, font=f_series, fill=(255, 224, 162, 250))

    # Main title with warm golden soft glow behind it
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dg = ImageDraw.Draw(glow)
    tbb = f_title.getbbox(title)
    tw = tbb[2] - tbb[0]
    tx = (W - tw) // 2 - tbb[0]
    ty = 398
    dg.text((tx, ty), title, font=f_title, fill=(255, 198, 96, 175))
    glow = glow.filter(ImageFilter.GaussianBlur(14))
    img1 = Image.alpha_composite(img1, glow)
    d1 = ImageDraw.Draw(img1)
    d1.text((tx + 3, ty + 4), title, font=f_title, fill=(36, 20, 8, 170))
    d1.text((tx, ty), title, font=f_title, fill=(255, 248, 228, 255))

    # Decorative golden warm divider
    d1.line([(W // 2 - 210, 548), (W // 2 + 210, 548)], fill=(245, 204, 126, 200), width=2)
    d1.ellipse([W // 2 - 5, 543, W // 2 + 5, 553], fill=(255, 232, 168, 245))

    img2 = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d2 = ImageDraw.Draw(img2)
    f_sub = load_font(FONT_REG, 36)
    ubb = f_sub.getbbox(subtitle)
    uw = ubb[2] - ubb[0]
    ux = (W - uw) // 2
    d2.text((ux + 2, 584), subtitle, font=f_sub, fill=(24, 14, 8, 165))
    d2.text((ux, 582), subtitle, font=f_sub, fill=(255, 244, 220, 248))

    a1 = np.asarray(img1, dtype=np.float32)
    a2 = np.asarray(img2, dtype=np.float32)
    return (a1[:, :, :3], a1[:, :, 3:4] / 255.0), (a2[:, :, :3], a2[:, :, 3:4] / 255.0)


def build_credits_canvas() -> Image.Image:
    """Build tall transparent RGBA credits scroll canvas listing all 7 leads + starry tribute to 老外公."""
    ch = 2250
    img = Image.new("RGBA", (W, ch), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    f_hdr = load_font(FONT_KAITI, 66)
    f_sec = load_font(FONT_BOLD, 32)
    f_role = load_font(FONT_REG, 32)
    f_name = load_font(FONT_BOLD, 38)
    f_tribute = load_font(FONT_KAITI, 46)
    f_note = load_font(FONT_REG, 30)

    def draw_center(y: int, text: str, font, fill):
        bb = font.getbbox(text)
        tw = bb[2] - bb[0]
        d.text(((W - tw) // 2 - bb[0], y), text, font=font, fill=fill)

    y = 80
    draw_center(y, "暖灯下的秘密来电", f_hdr, (255, 244, 214, 255))
    y += 96
    draw_center(y, "抱抱一家 · 绒绒暖灯企划 · 原创有声绘本微动画", f_note, (226, 208, 174, 220))
    y += 90
    d.line([(W // 2 - 220, y), (W // 2 + 220, y)], fill=(240, 204, 130, 150), width=2)
    y += 68

    draw_center(y, "— 领衔主演 · 抱抱一家七位毛绒家人 —", f_sec, (245, 212, 138, 245))
    y += 78

    cast = [
        ("王抱抱", "温暖的小太阳爸爸与哥哥", SPEAKER_COLORS["王抱抱"]),
        ("puffin", "干脆又温柔的妈妈与妻子", SPEAKER_COLORS["puffin"]),
        ("钱虎虎", "爱漂亮又小财迷的钱虎银行行长", SPEAKER_COLORS["钱虎虎"]),
        ("小毛斗", "调皮又挂念着传家宝的哥哥", SPEAKER_COLORS["小毛斗"]),
        ("小小趴", "乖巧爱学中医的小妹妹", SPEAKER_COLORS["小小趴"]),
        ("波波哥", "沉稳幽默、一本正经接戏的爸爸与爷爷", SPEAKER_COLORS["波波哥"]),
        ("焙焙鸡", "贴心让出半个位置、送出透明水滴的妈妈与奶奶", SPEAKER_COLORS["焙焙鸡"]),
    ]
    for name, role, col in cast:
        # Two-column balanced layout around center
        nbb = f_name.getbbox(name)
        nw = nbb[2] - nbb[0]
        d.text((W // 2 - 60 - nw, y), name, font=f_name, fill=(*col, 255))
        d.text((W // 2 - 24, y + 6), "·", font=f_role, fill=(240, 214, 156, 200))
        d.text((W // 2 + 12, y + 6), role, font=f_role, fill=(246, 240, 228, 240))
        y += 76

    y += 64
    d.line([(W // 2 - 180, y), (W // 2 + 180, y)], fill=(245, 222, 152, 145), width=2)
    y += 76

    draw_center(y, "★ 特别致敬 · 云端星空里的老外公 ★", f_tribute, (255, 234, 162, 255))
    y += 86
    draw_center(y, "“云端星光里，一直笑着看大家的老外公”", f_tribute, (246, 236, 212, 240))
    y += 68
    draw_center(y, "愿这盏绒绒暖灯，永远照亮挤在一起的一家人。", f_tribute, (248, 238, 216, 245))

    y += 135
    draw_center(y, "— 制作团队 —", f_sec, (216, 204, 184, 215))
    y += 64
    draw_center(y, "编剧与设定统筹：抱抱一家叙事组   |   美术与定格绘本：抱抱一家视觉组", f_note, (226, 222, 214, 215))
    y += 52
    draw_center(y, "配音导演、原创情感配乐与 2.5D 电影后期：抱抱一家动画组", f_note, (226, 222, 214, 215))
    y += 125
    draw_center(y, "暖灯常亮 · 抱抱一家", f_hdr, (255, 242, 206, 255))
    return img


def build_starry_backdrop() -> np.ndarray:
    """Rich deep twilight-indigo starry sky gradient for scrolling end credits."""
    y = np.linspace(0.0, 1.0, H, dtype=np.float32)[:, None]
    r = 10.0 + 18.0 * (y ** 1.6)
    g = 15.0 + 24.0 * (y ** 1.4)
    b = 34.0 + 38.0 * (y ** 1.2)
    bg = np.stack([np.broadcast_to(r, (H, W)), np.broadcast_to(g, (H, W)), np.broadcast_to(b, (H, W))], axis=2).astype(np.float32)
    # Soft warm horizon glow at bottom (warm lamp home down below the clouds)
    gx = np.linspace(-1.0, 1.0, W, dtype=np.float32)[None, :]
    horizon = np.exp(-((y - 1.02) / 0.24) ** 2) * np.exp(-(gx / 0.85) ** 2)
    bg[:, :, 0] += horizon * 72.0
    bg[:, :, 1] += horizon * 44.0
    bg[:, :, 2] += horizon * 18.0
    return bg


# ───────────────────────── Master Film Renderer ─────────────────────────

def render_film(
    plan: dict,
    master_wav: Path,
    out_mp4: Path,
    crf: int = 18,
    preset: str = "medium",
) -> None:
    """
    Render complete 1080p 30fps cinema MP4 from a timeline plan JSON/dict:
      plan = {
        "title": "暖灯下的秘密来电",
        "subtitle": "抱抱一家 · 绒绒暖灯有声绘本微动画",
        "series": "抱抱一家 · 绒绒暖灯企划",
        "intro_dur": 6.0,
        "credits_dur": 15.0,
        "shots": [
          {
            "id": "shot_01",
            "image": ".../shot_01.png",
            "start_s": 6.0,
            "end_s": 18.5,
            "motion": "zoom_in",
            "atmosphere": "warm_dust",
            "transition": "dissolve",  # dissolve | warm_dip
            "trans_dur": 0.8,
            "act_badge": ["第一幕", "钱虎银行开张啦"],  # optional
            "flash_at": None,  # optional local seconds for camera flash
          }, ...
        ],
        "subtitles": [
          {"speaker": "钱虎虎", "text": "...", "start_s": 7.0, "end_s": 10.5}, ...
        ],
      }
    """
    t0 = time.time()
    intro_dur = float(plan.get("intro_dur", 6.0))
    credits_dur = float(plan.get("credits_dur", 15.0))
    shots = plan["shots"]
    subtitles = plan.get("subtitles", [])

    last_shot_end = max(s["end_s"] for s in shots) if shots else intro_dur
    total_dur = last_shot_end + credits_dur
    total_frames = int(round(total_dur * FPS))

    print(f"[Renderer] Starting 1080p@{FPS}fps render: {total_dur:.2f}s ({total_frames} frames) -> {out_mp4.name}")

    # Load all shot images into RGB PIL Images once (with brief retry for cloud-sync lock resilience)
    shot_imgs: list[Image.Image] = []
    for s in shots:
        for _attempt in range(6):
            try:
                with Image.open(s["image"]) as _raw:
                    im = _raw.convert("RGB")
                break
            except PermissionError:
                time.sleep(0.3)
        else:
            with Image.open(s["image"]) as _raw:
                im = _raw.convert("RGB")
        shot_imgs.append(im)

    # Soft blurred warm peek of shot 01 for opening title
    bg_peek = None
    if shot_imgs:
        peek_im = shot_imgs[0].resize((W, H), Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(24))
        bg_peek = np.asarray(peek_im, dtype=np.float32)

    title_plate, sub_plate = build_title_plates(
        plan.get("title", "暖灯下的秘密来电"),
        plan.get("subtitle", "抱抱一家 · 绒绒暖灯有声绘本微动画"),
        plan.get("series", "抱抱一家 · 绒绒暖灯企划"),
    )

    # Pre-render subtitle plates
    sub_plates = []
    for sub in subtitles:
        rgb, alpha = prerender_subtitle_plate(sub.get("speaker", ""), sub["text"])
        sub_plates.append((sub["start_s"], sub["end_s"], rgb, alpha))

    # Pre-render chapter badges
    act_badges = {}
    for idx, s in enumerate(shots):
        if s.get("act_badge"):
            lbl, ttl = s["act_badge"]
            act_badges[idx] = prerender_chapter_badge(lbl, ttl)

    vignette = build_vignette_mask(W, H, strength=0.26)
    grain = build_paper_grain(W, H)
    atm = AtmosphereLayer(seed=2026)

    # Pre-render credits backdrop & tall credits scroll image
    credits_bg = build_starry_backdrop()
    credits_img = build_credits_canvas()
    credits_arr = np.asarray(credits_img, dtype=np.float32)
    credits_h = credits_arr.shape[0]

    out_mp4.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        FFMPEG, "-y", "-hide_banner", "-loglevel", "warning",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-pix_fmt", "rgb24",
        "-s", f"{W}x{H}",
        "-r", str(FPS),
        "-i", "-",
        "-i", str(master_wav),
        "-map", "0:v:0",
        "-map", "1:a:0",
        "-c:v", "libx264",
        "-preset", preset,
        "-crf", str(crf),
        "-profile:v", "high",
        "-level:v", "4.1",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        "-c:a", "aac",
        "-b:a", "192k",
        "-ar", str(SR),
        "-ac", "2",
        "-shortest",
        str(out_mp4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    assert proc.stdin is not None

    sub_y0 = H - 190 - 22  # Safe lower-third subtitle zone (never clipped!)

    try:
        for f_idx in range(total_frames):
            t = f_idx / FPS

            if t < intro_dur:
                frame = render_opening_title_frame(t, intro_dur, atm, title_plate, sub_plate, bg_peek)
                # Blend smoothly into Shot 01 during last 0.8s of intro
                if shots and t > intro_dur - 0.8:
                    mix = ease_in_out_sine((t - (intro_dur - 0.8)) / 0.8)
                    s0 = shots[0]
                    f0 = get_camera_frame(shot_imgs[0], 0.0, 0.0, s0.get("motion", "zoom_in"))
                    atm.apply(f0, s0.get("atmosphere", "warm_dust"), t, 0.0)
                    frame = frame * (1.0 - mix) + f0 * mix

            elif t < last_shot_end:
                # Find active shot index
                cur_idx = len(shots) - 1
                for i, s in enumerate(shots):
                    if s["start_s"] <= t < s["end_s"]:
                        cur_idx = i
                        break
                s = shots[cur_idx]
                s_dur = max(0.1, s["end_s"] - s["start_s"])
                t_loc = t - s["start_s"]
                prog = t_loc / s_dur

                frame = get_camera_frame(
                    shot_imgs[cur_idx],
                    prog,
                    t_loc,
                    s.get("motion", "zoom_in"),
                    s.get("zoom_start"),
                    s.get("zoom_end"),
                )
                atm.apply(frame, s.get("atmosphere", "warm_dust"), t, t_loc, flash_at=s.get("flash_at"))

                # Smooth cross-dissolve or warm dip from previous shot
                tdur = float(s.get("trans_dur", 0.75))
                if cur_idx > 0 and t_loc < tdur:
                    prev_s = shots[cur_idx - 1]
                    prev_dur = max(0.1, prev_s["end_s"] - prev_s["start_s"])
                    prev_frame = get_camera_frame(
                        shot_imgs[cur_idx - 1],
                        1.0,
                        prev_dur + t_loc,
                        prev_s.get("motion", "zoom_in"),
                        prev_s.get("zoom_start"),
                        prev_s.get("zoom_end"),
                    )
                    atm.apply(prev_frame, prev_s.get("atmosphere", "warm_dust"), t, prev_dur + t_loc)
                    ttype = s.get("transition", "dissolve")
                    if ttype == "warm_dip":
                        # Dip smoothly through cozy warm amber-twilight midpoint
                        p = t_loc / tdur
                        dip_col = np.array([32.0, 22.0, 16.0], dtype=np.float32) if s.get("atmosphere") != "starry_night" else np.array([12.0, 18.0, 36.0], dtype=np.float32)
                        if p < 0.5:
                            w_dip = ease_in_out_sine(p * 2.0)
                            frame = prev_frame * (1.0 - w_dip) + dip_col * w_dip
                        else:
                            w_dip = ease_in_out_sine((p - 0.5) * 2.0)
                            frame = dip_col * (1.0 - w_dip) + frame * w_dip
                    else:
                        w_mix = ease_in_out_sine(t_loc / tdur)
                        frame = prev_frame * (1.0 - w_mix) + frame * w_mix

                # Subtle chapter badge during first 3.6s of an act-opening shot
                if cur_idx in act_badges and 0.4 <= t_loc <= 4.2:
                    brgb, ba = act_badges[cur_idx]
                    if t_loc < 1.0:
                        bfade = ease_out_cubic((t_loc - 0.4) / 0.6)
                    elif t_loc > 3.4:
                        bfade = 1.0 - ease_in_out_sine((t_loc - 3.4) / 0.8)
                    else:
                        bfade = 1.0
                    a = ba * bfade
                    bh, bw = brgb.shape[:2]
                    roi = frame[36 : 36 + bh, 42 : 42 + bw]
                    frame[36 : 36 + bh, 42 : 42 + bw] = roi * (1.0 - a) + brgb * a

            else:
                # Scrolling starry end credits
                ct = t - last_shot_end
                frame = credits_bg.copy()
                atm.apply(frame, "starry_night", t, ct)

                # Smooth dissolve from last shot into starry credits over 1.2s
                if shots and ct < 1.2:
                    last_s = shots[-1]
                    last_f = get_camera_frame(shot_imgs[-1], 1.0, last_s["end_s"] - last_s["start_s"], last_s.get("motion", "star_drift"))
                    atm.apply(last_f, last_s.get("atmosphere", "starry_night"), t, ct)
                    w_c = ease_in_out_sine(ct / 1.2)
                    frame = last_f * (1.0 - w_c) + frame * w_c

                # Scroll credits smoothly upward, resting gently on final greeting
                scroll_p = min(1.0, max(0.0, (ct - 0.5) / max(1.0, credits_dur - 3.0)))
                max_scroll = credits_h - H + 120
                y_scroll = int(round(-H * 0.25 + scroll_p * (max_scroll + H * 0.25)))
                # Visible window in credits canvas
                src_y0 = max(0, y_scroll)
                src_y1 = min(credits_h, y_scroll + H)
                dst_y0 = max(0, -y_scroll)
                dst_y1 = dst_y0 + (src_y1 - src_y0)
                if src_y1 > src_y0:
                    c_rgb = credits_arr[src_y0:src_y1, :, :3]
                    c_a = credits_arr[src_y0:src_y1, :, 3:4] / 255.0
                    # Soft top & bottom fade mask for cinema credits polish
                    c_fade = 1.0
                    if ct < 1.4:
                        c_fade *= ease_out_cubic((ct - 0.4) / 1.0)
                    if ct > credits_dur - 2.2:
                        c_fade *= max(0.0, 1.0 - ease_in_out_sine((ct - (credits_dur - 2.2)) / 2.0))
                    a = c_a * c_fade
                    frame[dst_y0:dst_y1] = frame[dst_y0:dst_y1] * (1.0 - a) + c_rgb * a

                # Final cozy fade to deep night starlight in last 1.6s
                if ct > credits_dur - 1.6:
                    end_f = 1.0 - ease_in_out_sine((ct - (credits_dur - 1.6)) / 1.6)
                    frame *= end_f

            # Apply warm storybook paper grain & cinematic vignette in-place
            frame *= vignette
            frame += grain

            # Composite active subtitle with smooth 0.16s fade-in/fade-out
            for st_s, en_s, srgb, sa in sub_plates:
                if st_s <= t <= en_s:
                    sf = 1.0
                    if t - st_s < 0.16:
                        sf = ease_out_cubic((t - st_s) / 0.16)
                    elif en_s - t < 0.16:
                        sf = ease_out_cubic((en_s - t) / 0.16)
                    a = sa * sf
                    roi = frame[sub_y0 : sub_y0 + 190]
                    frame[sub_y0 : sub_y0 + 190] = roi * (1.0 - a) + srgb * a
                    break

            rgb_u8 = np.clip(frame, 0, 255).astype(np.uint8)
            proc.stdin.write(rgb_u8.tobytes())

            if (f_idx + 1) % (FPS * 10) == 0 or f_idx == total_frames - 1:
                elapsed = time.time() - t0
                pct = (f_idx + 1) / total_frames * 100.0
                fps_eff = (f_idx + 1) / max(elapsed, 0.01)
                print(f"  [Render] {f_idx + 1:5d}/{total_frames} ({pct:5.1f}%) | {elapsed:5.1f}s elapsed | {fps_eff:4.1f} fps")

    finally:
        proc.stdin.close()
        ret = proc.wait()
        if ret != 0:
            raise RuntimeError(f"FFmpeg render failed with exit code {ret}")

    print(f"[Renderer] DONE! {out_mp4} ({out_mp4.stat().st_size / (1024 * 1024):.2f} MB) in {time.time() - t0:.1f}s")


# ───────────────────────── Phase 1 End-to-End Smoke Test ─────────────────────────

def run_smoke_test() -> None:
    """Verify full 1080p MP4 pipeline end-to-end: Ken Burns + dust + subtitles + ducked BGM + Chinese TTS."""
    base = Path(r"d:\我的坚果云\抱枕一家\抱抱一家·绒绒暖灯企划\02_动画短片")
    preview_dir = base / "preview"
    preview_dir.mkdir(parents=True, exist_ok=True)

    # Create two cozy warm placeholder test plates for the smoke test
    s1 = preview_dir / "smoke_shot1.png"
    s2 = preview_dir / "smoke_shot2.png"
    for p, c_top, c_bot in [
        (s1, (242, 198, 134), (168, 108, 62)),
        (s2, (24, 34, 68), (12, 18, 42)),
    ]:
        yy = np.linspace(0, 1, 1080, dtype=np.float32)[:, None, None]
        arr = (np.array(c_top, dtype=np.float32) * (1 - yy) + np.array(c_bot, dtype=np.float32) * yy)
        arr = np.broadcast_to(arr, (1080, 1920, 3)).astype(np.uint8)
        Image.fromarray(arr).save(p)

    v1 = base / "audio" / "voices" / "audition" / "audition_03_钱虎虎.wav"
    v2 = base / "audio" / "voices" / "audition" / "audition_08_老外公.wav"
    bgm = base / "audio" / "bgm" / "bgm_4act_preview.wav"
    sfx_lamp = base / "audio" / "sfx" / "lamp_warm_on.wav"
    sfx_chime = base / "audio" / "sfx" / "night_chime.wav"

    plan = {
        "title": "暖灯下的秘密来电",
        "subtitle": "技术管线端到端试映测试 (1080p 30fps)",
        "series": "抱抱一家 · 绒绒暖灯企划",
        "intro_dur": 3.5,
        "credits_dur": 4.0,
        "shots": [
            {
                "id": "smoke_01",
                "image": str(s1),
                "start_s": 3.5,
                "end_s": 9.0,
                "motion": "zoom_in",
                "atmosphere": "warm_dust",
                "act_badge": ["第一幕", "暖灯午后试映"],
            },
            {
                "id": "smoke_02",
                "image": str(s2),
                "start_s": 9.0,
                "end_s": 18.5,
                "motion": "star_drift",
                "atmosphere": "starry_night",
                "transition": "warm_dip",
                "trans_dur": 0.9,
                "act_badge": ["第四幕", "云端星空试映"],
            },
        ],
        "subtitles": [
            {"speaker": "钱虎虎", "text": "漂亮是要漂亮，可钱虎银行的账，一分一厘都要算清楚！", "start_s": 4.0, "end_s": 8.4},
            {"speaker": "老外公", "text": "呵呵……好孩子，都在呢。暖灯亮着，一家人热热闹闹的，老外公都听得见。", "start_s": 9.5, "end_s": 18.1},
        ],
    }

    master_wav = preview_dir / "smoke_master.wav"
    mix_film_audio(
        total_dur_s=22.5,
        bgm_wav=bgm,
        voice_events=[
            {"wav": str(v1), "start_s": 4.0},
            {"wav": str(v2), "start_s": 9.5},
        ],
        sfx_events=[
            {"wav": str(sfx_lamp), "start_s": 0.15, "gain_db": -3.0},
            {"wav": str(sfx_chime), "start_s": 8.8, "gain_db": -4.0},
        ],
        out_master_wav=master_wav,
    )
    export_srt(plan["subtitles"], preview_dir / "smoke_test.srt")
    out_mp4 = preview_dir / "smoke_test_1080p.mp4"
    render_film(plan, master_wav, out_mp4, crf=20, preset="fast")


if __name__ == "__main__":
    run_smoke_test()
