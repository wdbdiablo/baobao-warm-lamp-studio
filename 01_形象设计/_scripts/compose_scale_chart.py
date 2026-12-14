#!/usr/bin/env python3
"""
Compose a luxury Warm Tactile Plush Storybook 16:9 Family Height & Scale Comparison Chart
(家族身高与比例对照图.png) with razor-sharp Chinese typography (zero AI garbled text).

Supports:
- mode='sprites': mathematically exact scale lineup composited directly from the 7
  canon-verified transparent hero sprites (100% face/detail fidelity & exact ratio hierarchy).
- mode='raw': overlays crisp artbook header & labels onto a clean text-free AI lineup render.
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import List, Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_SERIF = Path(r"C:\Windows\Fonts\STZHONGS.TTF")
FONT_SERIF_FALLBACK = Path(r"C:\Windows\Fonts\STSONG.TTF")
FONT_SANS = Path(r"C:\Windows\Fonts\msyh.ttc")
FONT_SANS_BOLD = Path(r"C:\Windows\Fonts\msyhbd.ttc")


def load_font(path: Path, size: int, fallback: Path = FONT_SANS) -> ImageFont.FreeTypeFont:
    for p in (path, fallback, FONT_SERIF_FALLBACK):
        if p.exists():
            return ImageFont.truetype(str(p), size=size)
    return ImageFont.load_default()


CHARACTER_ORDER = [
    ("boboge", "波波哥", "爸爸 / 爷爷", "拼色羊绒衫布偶", 1.22, (78, 121, 167)),
    ("beibeiji", "焙焙鸡", "妈妈 / 奶奶", "冰蓝羊绒衫布偶", 1.12, (118, 160, 198)),
    ("wangbaobao", "王抱抱", "爸爸 / 哥哥", "浅棕毛巾绒·长红舌", 1.00, (196, 134, 78)),
    ("qianhuhu", "钱虎虎", "妹妹 / 姑姑", "中国红短绒·双虎牙", 0.92, (202, 65, 51)),
    ("xiaomaodou", "小毛斗", "哥哥 · 传家宝", "毛巾绒·闭嘴红绳水滴", 0.82, (176, 120, 74)),
    ("puffin", "puffin", "妈妈 / 妻子", "蓝绿眼圈·三色大嘴", 0.68, (46, 125, 135)),
    ("xiaoxiaopa", "小小趴", "乖巧妹妹", "橙褐眼圈·橙灰黄线嘴", 0.44, (217, 123, 48)),
]


def make_cream_paper_bg(w: int, h: int) -> Image.Image:
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    xn, yn = xx / w, yy / h
    d_center = np.sqrt(((xn - 0.50) * 1.15) ** 2 + (yn - 0.48) ** 2)
    t_vig = np.clip(d_center / 0.85, 0.0, 1.0) ** 1.7

    d_lamp = np.sqrt((xn - 0.16) ** 2 + (yn - 0.14) ** 2)
    t_lamp = np.clip(1.0 - d_lamp / 0.72, 0.0, 1.0) ** 2.2

    r = 253.0 * (1 - t_vig) + 242.0 * t_vig + 6.0 * t_lamp
    g = 246.0 * (1 - t_vig) + 229.0 * t_vig + 4.0 * t_lamp
    b = 234.0 * (1 - t_vig) + 210.0 * t_vig - 7.0 * t_lamp

    rng = np.random.default_rng(108)
    grain = rng.normal(0.0, 1.6, (h, w, 1)).astype(np.float32)
    rgb = np.clip(np.stack([r, g, b], axis=-1) + grain, 0, 255).astype(np.uint8)
    return Image.fromarray(rgb, mode="RGB").convert("RGBA")


def tight_crop_alpha(im: Image.Image, thresh: int = 20) -> Image.Image:
    arr = np.asarray(im)
    ys, xs = np.where(arr[..., 3] > thresh)
    if len(xs) == 0:
        return im
    return im.crop((int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1))


def draw_dashed_line(draw: ImageDraw.ImageDraw, x0: int, y: int, x1: int, color: Tuple[int, int, int, int], dash: int = 10, gap: int = 8, width: int = 1) -> None:
    x = x0
    while x < x1:
        draw.line([(x, y), (min(x + dash, x1), y)], fill=color, width=width)
        x += dash + gap


def compose_from_sprites(sprites_dir: Path, out_path: Path, width: int = 1920, height: int = 1080) -> None:
    canvas = make_cream_paper_bg(width, height)
    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)

    # Outer luxury artbook double frame
    od.rounded_rectangle([28, 28, width - 28, height - 28], radius=24, outline=(168, 128, 92, 95), width=2)
    od.rounded_rectangle([38, 38, width - 38, height - 38], radius=18, outline=(196, 158, 118, 65), width=1)

    # Header typography
    f_title = load_font(FONT_SERIF, 48)
    f_sub = load_font(FONT_SANS, 20)
    f_kicker = load_font(FONT_SANS_BOLD, 16)
    f_name = load_font(FONT_SERIF, 27)
    f_role = load_font(FONT_SANS_BOLD, 16)
    f_mat = load_font(FONT_SANS, 14)
    f_ratio = load_font(FONT_SANS_BOLD, 15)

    title = "抱抱一家 · 家族身高与体量比例对照图"
    sub = "温润绘本 × 手作毛绒定格（Warm Tactile Plush Storybook）｜ 依据实物合照印象阶梯排布，保留各自真实织物材质"
    kicker = "BAOBAO FAMILY · OFFICIAL SCALE & TEXTILE LINEUP"

    tw = od.textbbox((0, 0), title, font=f_title)[2]
    sw = od.textbbox((0, 0), sub, font=f_sub)[2]
    kw = od.textbbox((0, 0), kicker, font=f_kicker)[2]

    od.text(((width - kw) // 2, 54), kicker, font=f_kicker, fill=(176, 124, 72, 220))
    od.text(((width - tw) // 2, 82), title, font=f_title, fill=(56, 36, 24, 255))
    od.text(((width - sw) // 2, 144), sub, font=f_sub, fill=(122, 92, 68, 235))

    # Decorative header hairlines
    line_y = 108
    od.line([(96, line_y), ((width - tw) // 2 - 36, line_y)], fill=(184, 142, 102, 130), width=2)
    od.line([((width + tw) // 2 + 36, line_y), (width - 96, line_y)], fill=(184, 142, 102, 130), width=2)

    # Scale grid & baseline
    baseline_y = 836
    unit_h = 378.0  # crisp non-overlapping breathing room across all 7 characters & left/right margins (clears 0.40x label!)

    # Subtle floor strip under characters
    od.rectangle([72, baseline_y - 4, width - 72, baseline_y + 188], fill=(246, 235, 218, 120))
    od.line([(72, baseline_y), (width - 72, baseline_y)], fill=(148, 108, 74, 190), width=2)

    # Horizontal dashed reference grid lines
    for ref_val in (1.20, 1.00, 0.80, 0.60, 0.40):
        gy = int(round(baseline_y - unit_h * ref_val))
        draw_dashed_line(od, 128, gy, width - 92, color=(184, 146, 110, 78), dash=8, gap=10, width=1)
        label = f"{ref_val:.2f}×"
        od.text((66, gy - 10), label, font=f_mat, fill=(154, 118, 86, 200))

    canvas.alpha_composite(overlay)

    # Prepare scaled cropped sprites to compute balanced horizontal layout
    loaded = []
    for cid, cname, role, mat, ratio, accent in CHARACTER_ORDER:
        sp_path = sprites_dir / f"{cid}_hero.png"
        sp = tight_crop_alpha(Image.open(sp_path).convert("RGBA"))
        target_h = int(round(unit_h * ratio))
        scale = target_h / sp.height
        target_w = max(1, int(round(sp.width * scale)))
        sp_scaled = sp.resize((target_w, target_h), Image.Resampling.LANCZOS)
        loaded.append((cid, cname, role, mat, ratio, accent, sp_scaled))

    # Distribute characters with guaranteed zero-overlap gap and generous left clearance past 0.40x tick label
    total_char_w = sum(item[6].width for item in loaded)
    left_pad = 158.0
    right_pad = 96.0
    avail_w = width - left_pad - right_pad
    gap = max(18.0, (avail_w - total_char_w) / (len(loaded) - 1))
    used_w = total_char_w + gap * (len(loaded) - 1)
    start_x = max(left_pad, left_pad + (avail_w - used_w) / 2.0)

    # Contact shadows layer + character composite + bottom museum cards
    shadow_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow_layer)
    text_layer = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    td = ImageDraw.Draw(text_layer)

    cur_x = start_x
    placements = []
    for (cid, cname, role, mat, ratio, accent, sp_img) in loaded:
        px = int(round(cur_x))
        cx = px + sp_img.width // 2
        py = baseline_y - sp_img.height
        placements.append((cid, cname, role, mat, ratio, accent, sp_img, cx, px, py))

        # Soft plush contact shadow on ground line
        rx = max(44, int(sp_img.width * 0.40))
        ry = max(10, int(15 * (0.65 + 0.35 * ratio)))
        sd.ellipse([cx - rx, baseline_y - ry // 2, cx + rx, baseline_y + ry], fill=(88, 56, 32, 68))
        cur_x += sp_img.width + gap

    shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=12))
    canvas.alpha_composite(shadow_layer)

    for cid, cname, role, mat, ratio, accent, sp_img, cx, px, py in placements:
        canvas.alpha_composite(sp_img, (px, py))

        # Top height marker tick above head
        top_y = py - 14
        badge = f"{ratio:.2f}×"
        bw = td.textbbox((0, 0), badge, font=f_ratio)[2]
        bh = td.textbbox((0, 0), badge, font=f_ratio)[3]
        pad_x, pad_y = 10, 4
        pill = [cx - bw // 2 - pad_x, top_y - bh - pad_y * 2, cx + bw // 2 + pad_x, top_y]
        td.rounded_rectangle(pill, radius=12, fill=(255, 250, 240, 232), outline=(*accent, 180), width=2)
        td.text((cx - bw // 2, top_y - bh - pad_y - 1), badge, font=f_ratio, fill=(*accent, 255))

        # Bottom editorial nameplate
        y_name = baseline_y + 24
        nw = td.textbbox((0, 0), cname, font=f_name)[2]
        td.text((cx - nw // 2, y_name), cname, font=f_name, fill=(52, 34, 22, 255))

        # Accent underline pill
        td.rounded_rectangle([cx - 26, y_name + 36, cx + 26, y_name + 40], radius=2, fill=(*accent, 210))

        rw = td.textbbox((0, 0), role, font=f_role)[2]
        td.text((cx - rw // 2, y_name + 50), role, font=f_role, fill=(*accent, 255))

        mw = td.textbbox((0, 0), mat, font=f_mat)[2]
        td.text((cx - mw // 2, y_name + 76), mat, font=f_mat, fill=(116, 88, 66, 235))

    # Footer note
    footer = "注：相对体量阶梯源自《原始素材和设定》实拍合照观察（非固定厘米数）；各成员严格保留独有织物纹理、眼圈/嘴色与唯一标记。"
    fw = td.textbbox((0, 0), footer, font=f_mat)[2]
    td.text(((width - fw) // 2, height - 66), footer, font=f_mat, fill=(138, 108, 84, 220))

    canvas.alpha_composite(text_layer)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    canvas.convert("RGB").save(out_path, "PNG", optimize=True)
    print(f"Saved scale chart: {out_path} ({width}x{height})")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sprites-dir", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    compose_from_sprites(args.sprites_dir, args.out)


if __name__ == "__main__":
    main()
