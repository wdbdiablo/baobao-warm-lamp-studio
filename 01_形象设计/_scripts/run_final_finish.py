#!/usr/bin/env python3
"""
Final art-finisher pass for 《抱抱一家 · 绒绒暖灯企划》:
1. Extract & polish final 4 expression sprites (puffin_warm, qianhuhu_fierce_cute,
   qianhuhu_stylish, wangbaobao_sheepish).
2. Apply all @canon-verifier (#50 & #60) pure-PIL P1 & P2 polishes:
   - puffin_hero & puffin_sassy & puffin_warm: tight violet matte (fixes tail-foot jagged notch,
     removes dark purple ground shadow between puffin_warm's feet) + full lower-belly pink/magenta neutralizer.
   - xiaoxiaopa (all 4 sprites): luminance-preserving warm-ivory lower-belly green-bounce neutralizer
     + tight_flood on xiaoxiaopa_reading (fixes right-wing/book-spine belly notch & book corner while
     protecting the green leaf icon on the kraft notebook).
   - qianhuhu_hero (+ fierce_cute / stylish): clean 1-2px greenish rim under cream-yellow paws.
   - beibeiji_hero: hue-aware green despill eliminating 1px lilac edge on ice-blue sleeves + warm cream shoe soles.
3. Re-compose affected characters/*_hero.png gallery cards and key_visual/家族身高与比例对照图.png
   (with Boboge shifted cleanly clear of the 0.40x left tick label).
4. Rebuild 01_形象设计/asset_manifest.json and verify 0 missing files.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

BASE = Path(r"d:\我的坚果云\抱枕一家\抱抱一家·绒绒暖灯企划\01_形象设计")
BRAIN = Path(r"C:\Users\bobo\.gemini\antigravity\brain\b8314bac-11ac-4664-8293-3c54c686f27e")
sys.path.insert(0, str(Path(__file__).parent))

from process_sprites import process_one
from compose_scale_chart import compose_from_sprites
import build_manifest


def ensure_raw_expr(name: str, brain_filename: str) -> Path:
    dst = BASE / "_raw" / "expr" / f"{name}_raw.jpg"
    if not dst.exists():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(BRAIN / brain_filename, dst)
    return dst


def main() -> None:
    # Ensure final 4 raw files exist in _raw/expr
    ensure_raw_expr("puffin_warm", "puffin_welcoming_sprite_1797194094792.jpg")
    ensure_raw_expr("qianhuhu_fierce_cute", "qianhuhu_feisty_sprite_1797194245069.jpg")
    ensure_raw_expr("qianhuhu_stylish", "qianhuhu_stylish_bag_1797194138041.jpg")
    ensure_raw_expr("wangbaobao_sheepish", "wangbaobao_sheepish_sprite_1797194208435.jpg")

    JOBS = [
        # --- Final 4 new expression sprites ---
        (
            "puffin_warm",
            BASE / "_raw" / "expr" / "puffin_warm_raw.jpg",
            False,
            dict(mode="violet", global_despill=True, tight_flood=True, remove_bottom_violet_shadow=True, puffin_belly_fix=True),
        ),
        (
            "qianhuhu_fierce_cute",
            BASE / "_raw" / "expr" / "qianhuhu_fierce_cute_raw.jpg",
            False,
            dict(mode="green", global_despill=True, paw_bottom_fix=True),
        ),
        (
            "qianhuhu_stylish",
            BASE / "_raw" / "expr" / "qianhuhu_stylish_raw.jpg",
            False,
            dict(mode="green", global_despill=True, paw_bottom_fix=True),
        ),
        (
            "wangbaobao_sheepish",
            BASE / "_raw" / "expr" / "wangbaobao_sheepish_raw.jpg",
            False,
            dict(mode="green", global_despill=True),
        ),
        # --- P1-1: Puffin hero & sassy ---
        (
            "puffin_hero",
            BASE / "_raw" / "hero" / "puffin_hero_raw.jpg",
            True,
            dict(mode="violet", global_despill=True, tight_flood=True, puffin_belly_fix=True),
        ),
        (
            "puffin_sassy",
            BASE / "_raw" / "expr" / "puffin_sassy_raw.jpg",
            False,
            dict(mode="violet", global_despill=True, tight_flood=True, puffin_belly_fix=True),
        ),
        # --- P1-2: Xiaoxiaopa all 4 sprites ---
        (
            "xiaoxiaopa_hero",
            BASE / "_raw" / "hero" / "xiaoxiaopa_hero_raw.jpg",
            True,
            dict(mode="green", global_despill=True, xiaoxiaopa_belly_fix=True),
        ),
        (
            "xiaoxiaopa_listening",
            BASE / "_raw" / "expr" / "xiaoxiaopa_listening_raw.jpg",
            False,
            dict(mode="green", global_despill=True, xiaoxiaopa_belly_fix=True),
        ),
        (
            "xiaoxiaopa_reading",
            BASE / "_raw" / "expr" / "xiaoxiaopa_reading_raw.jpg",
            False,
            dict(
                mode="green",
                global_despill=False,
                tight_flood=True,
                xiaoxiaopa_belly_fix=True,
                protect_rect=(675, 610, 800, 760),
            ),
        ),
        (
            "xiaoxiaopa_warm",
            BASE / "_raw" / "expr" / "xiaoxiaopa_warm_raw.jpg",
            False,
            dict(mode="green", global_despill=True, xiaoxiaopa_belly_fix=True),
        ),
        # --- P2: Qianhuhu hero & Beibeiji hero ---
        (
            "qianhuhu_hero",
            BASE / "_raw" / "hero" / "qianhuhu_hero_raw.jpg",
            True,
            dict(mode="green", global_despill=True, paw_bottom_fix=True),
        ),
        (
            "beibeiji_hero",
            BASE / "_raw" / "hero" / "beibeiji_hero_raw.jpg",
            True,
            dict(mode="green", global_despill=True, beibeiji_polish=True),
        ),
    ]

    for name, raw_path, is_hero, kwargs in JOBS:
        hero_out = (BASE / "characters" / f"{name}.png") if is_hero else None
        info = process_one(
            raw_path,
            sprite_out=BASE / "sprites" / f"{name}.png",
            hero_out=hero_out,
            qa_out=BASE / "_raw" / "qa" / f"{name}_qa.png",
            protect_holes=False,
            canvas_size=1024,
            **kwargs,
        )
        tag = "HERO+CARD" if is_hero else "SPRITE   "
        print(f"OK {tag} {name:24s} cov={info['fg_coverage']:.3f} semi={info['semi_edge_ratio']:.4f}")

    # Re-compose Family Height & Scale Chart with refreshed clean hero sprites & fixed Boboge margin
    scale_dst = BASE / "key_visual" / "家族身高与比例对照图.png"
    compose_from_sprites(BASE / "sprites", scale_dst, width=1920, height=1080)

    # Rebuild asset_manifest.json
    build_manifest.build()


if __name__ == "__main__":
    main()
