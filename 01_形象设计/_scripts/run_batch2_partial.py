#!/usr/bin/env python3
import shutil
import sys
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from process_sprites import process_one

BRAIN = Path(r"C:\Users\bobo\.gemini\antigravity\brain\b8314bac-11ac-4664-8293-3c54c686f27e")
BASE = Path(r"d:\我的坚果云\抱枕一家\抱抱一家·绒绒暖灯企划\01_形象设计")

SCENES = [
    ("scene_living_room.png",  BRAIN / "storybook_diorama_living_room_bg_1797190017865.jpg"),
    ("scene_qianhu_bank.png",  BRAIN / "mini_family_bank_counter_bg_1797190019834.jpg"),
    ("scene_herbal_desk.png",  BRAIN / "herbal_study_diorama_bg_1797190021647.jpg"),
    ("scene_photo_studio.png", BRAIN / "storybook_family_studio_background_1797190018394.jpg"),
    ("scene_starry_clouds.png",BRAIN / "dreamy_storybook_night_sky_1797190019526.jpg"),
]

for name, src in SCENES:
    dst = BASE / "scenes" / name
    dst.parent.mkdir(parents=True, exist_ok=True)
    im = Image.open(src).convert("RGB")
    im.save(dst, "PNG", optimize=True)
    print(f"SCENE OK {name:24s} {im.size}")

# (sprite_name, src_jpg, mode, protect_holes, global_despill)
EXPRS = [
    ("wangbaobao_happy",      BRAIN / "wangbaobao_welcome_sprite_v2_1797192136824.jpg",           "green",  False, True),
    ("puffin_sassy",          BRAIN / "puffin_spirited_question_sprite_1797192261740.jpg",        "violet", False, True),
    ("qianhuhu_banker",       BRAIN / "qianhuhu_treasure_keeper_sprite_clean_1797193294060.jpg",  "green",  False, True),
    ("xiaomaodou_mischievous",BRAIN / "xiaomaodou_tease_meigu_1797192945141.jpg",                 "green",  False, True),
    ("xiaomaodou_aggrieved",  BRAIN / "xiaomaodou_expr_weiqu_1797192729771.jpg",                  "green",  False, True),
    ("xiaomaodou_calling",    BRAIN / "xiaomaodou_call_grandpa_sprite_1797191902554.jpg",         "green",  False, True),
    ("xiaoxiaopa_listening",  BRAIN / "xiaoxiaopa_listening_curiously_v2_1797193736546.jpg",      "green",  False, True),
    ("xiaoxiaopa_reading",    BRAIN / "xiaoxiaopa_reading_notebook_1797192782251.jpg",            "green",  False, False),
    ("xiaoxiaopa_warm",       BRAIN / "xiaoxiaopa_quiet_companionship_sprite_1797193528369.jpg",  "green",  False, True),
    ("boboge_listening",      BRAIN / "boboge_listening_amused_sprite_1797192937964.jpg",         "green",  False, True),
    ("beibeiji_beckoning",    BRAIN / "beibeiji_beckon_sprite_1797194052657.jpg",                 "green",  False, True),
]

for name, src, mode, protect_holes, global_despill in EXPRS:
    raw_dst = BASE / "_raw" / "expr" / f"{name}_raw.jpg"
    raw_dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, raw_dst)
    info = process_one(
        raw_dst,
        sprite_out=BASE / "sprites" / f"{name}.png",
        hero_out=None,
        qa_out=BASE / "_raw" / "qa" / f"{name}_qa.png",
        mode=mode,
        protect_holes=protect_holes,
        global_despill=global_despill,
        canvas_size=1024,
    )
    print(f"SPRITE OK {name:24s} cov={info['fg_coverage']:.3f} semi={info['semi_edge_ratio']:.4f}")
