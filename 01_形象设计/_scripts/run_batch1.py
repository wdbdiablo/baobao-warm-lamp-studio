#!/usr/bin/env python3
import shutil
import sys
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from process_sprites import process_one
from compose_scale_chart import compose_from_sprites

BRAIN = Path(r"C:\Users\bobo\.gemini\antigravity\brain\b8314bac-11ac-4664-8293-3c54c686f27e")
BASE = Path(r"d:\我的坚果云\抱枕一家\抱抱一家·绒绒暖灯企划\01_形象设计")

SOURCES = [
    ("wangbaobao", BRAIN / "wangbaobao_hero_raw_v2_1797184468033.jpg", "green", False),
    ("puffin",     BRAIN / "puffin_hero_raw_v2_1797184859550.jpg",     "violet", False),
    ("qianhuhu",   BRAIN / "qianhuhu_hero_raw_cleanbg_1797182789234.jpg", "green", False),
    ("xiaomaodou", BRAIN / "xiaomaodou_hero_raw_v2_1797184011152.jpg", "green", False),
    ("xiaoxiaopa", BRAIN / "xiaoxiaopa_hero_raw_clean_1797184486808.jpg", "green", False),
    ("boboge",     BRAIN / "boboge_hero_raw_v3_1797185822277.jpg",     "green", False),
    ("beibeiji",   BRAIN / "beibeiji_hero_raw_v2_1797186298778.jpg",   "green", False),
]

for cid, src, mode, protect_holes in SOURCES:
    raw_dst = BASE / "_raw" / "hero" / f"{cid}_hero_raw.jpg"
    raw_dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, raw_dst)
    info = process_one(
        raw_dst,
        sprite_out=BASE / "sprites" / f"{cid}_hero.png",
        hero_out=BASE / "characters" / f"{cid}_hero.png",
        qa_out=BASE / "_raw" / "qa" / f"{cid}_hero_qa.png",
        mode=mode,
        protect_holes=protect_holes,
        canvas_size=1024,
    )
    print(f"OK {cid:12s} cov={info['fg_coverage']:.3f} semi={info['semi_edge_ratio']:.4f}")

# Save Family Key Visual Poster as lossless PNG
kv_src = BRAIN / "family_key_visual_warm_lamp_v1_1797186499857.jpg"
kv_dst = BASE / "key_visual" / "全家福主视觉_暖灯之下.png"
kv_im = Image.open(kv_src).convert("RGB")
kv_im.save(kv_dst, "PNG", optimize=True)
print(f"OK KV Portrait: {kv_dst} {kv_im.size}")

# Copy AI raw scale lineup for comparison
lineup_raw_dst = BASE / "_raw" / "key_visual" / "家族身高与比例对照图_raw.jpg"
lineup_raw_dst.parent.mkdir(parents=True, exist_ok=True)
shutil.copy2(BRAIN / "family_height_scale_lineup_raw_v2_1797187273367.jpg", lineup_raw_dst)

# Compose mathematically exact 7-sprite scale chart
scale_dst = BASE / "key_visual" / "家族身高与比例对照图.png"
compose_from_sprites(BASE / "sprites", scale_dst, width=1920, height=1080)
