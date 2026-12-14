#!/usr/bin/env python3
"""
Generate 01_形象设计/asset_manifest.json with exact file paths, pixel dimensions,
character/expression metadata, game/hub/film usage mapping, and canon notes.
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from PIL import Image

BASE = Path(r"d:\我的坚果云\抱枕一家\抱抱一家·绒绒暖灯企划\01_形象设计")

CHARACTER_META = {
    "wangbaobao": {
        "name": "王抱抱",
        "role": "爸爸 / 丈夫 / 钱虎虎的哥哥 / 儿子",
        "scale_ratio": 1.00,
        "fabric": "浅棕/米驼色不规则毛巾绒",
        "expressions": {
            "hero": ("主立绘·小太阳标准坐姿", "default"),
            "happy": ("小太阳热情抬爪迎接", "happy"),
            "sheepish": ("心虚停半拍微低歪头", "shy"),
        },
    },
    "puffin": {
        "name": "puffin",
        "role": "妈妈 / 妻子 / 钱虎虎的嫂子",
        "scale_ratio": 0.68,
        "fabric": "黑白竖长松软毛绒·蓝绿眼圈·三色大嘴",
        "expressions": {
            "hero": ("主立绘·神气温和立姿", "default"),
            "sassy": ("干脆有点泼辣抬翅（无怒眉）", "crisp"),
            "warm": ("温柔笑迎轻歪头展翅", "gentle"),
        },
    },
    "qianhuhu": {
        "name": "钱虎虎",
        "role": "妹妹 / 姑姑（小毛斗称妹姑） / 钱虎银行小掌柜",
        "scale_ratio": 0.92,
        "fabric": "中国红细密短绒·奶黄胖颊·金色缎面",
        "expressions": {
            "hero": ("主立绘·红短绒与金缎圆牌", "default"),
            "stylish": ("爱漂亮洋气得意（黄虎脸小挎包+金链）", "proud"),
            "banker": ("小财迷双爪抱紧金圆牌记账", "banker"),
            "fierce_cute": ("稍微有点虎俏皮抬爪（无粗怒眉）", "tiger"),
        },
    },
    "xiaomaodou": {
        "name": "小毛斗",
        "role": "哥哥 / 钱虎虎好朋友 / 传家宝守护者",
        "scale_ratio": 0.82,
        "fabric": "浅棕毛巾绒·紧凑圆颊·红绳唯一透明水滴",
        "expressions": {
            "hero": ("主立绘·端坐与胸前红绳透明水滴", "default"),
            "mischievous": ("调皮招惹伸爪试探", "mischief"),
            "aggrieved": ("委屈哭唧唧低头拢爪", "cry"),
            "calling": ("举起唯一红绳水滴搬靠山（胸前无第二件、零发光）", "heirloom"),
        },
    },
    "xiaoxiaopa": {
        "name": "小小趴",
        "role": "乖巧妹妹 / 喜欢中医想做中医",
        "scale_ratio": 0.44,
        "fabric": "小巧蛋形黑白软绒·橙褐眼圈·橙灰黄线嘴·窄黑颈线",
        "expressions": {
            "hero": ("主立绘·圆润乖巧立姿", "default"),
            "listening": ("乖乖歪头好奇倾听", "curious"),
            "reading": ("捧素雅草本手账本认真学中医（无白大褂）", "study"),
            "warm": ("安静陪伴微展小黑翅", "warm"),
        },
    },
    "boboge": {
        "name": "波波哥",
        "role": "爸爸 / 爷爷 / 焙焙鸡的丈夫",
        "scale_ratio": 1.22,
        "fabric": "手作人形毛绒布偶·V0.1外形+V0.2拼色蓝羊绒衫",
        "expressions": {
            "hero": ("主立绘·偏分黑发闭嘴抿笑+中浅蓝藏蓝袖口羊绒衫", "default"),
            "listening": ("一本正经含笑托腮倾听接戏", "curious"),
        },
    },
    "beibeiji": {
        "name": "焙焙鸡",
        "role": "妈妈 / 奶奶 / 波波哥的太太 / 传家宝赠送者",
        "scale_ratio": 1.12,
        "fabric": "手作人形毛绒布偶·V0.1外形细金框眼镜+V0.2冰蓝竖罗纹羊绒衫",
        "expressions": {
            "hero": ("主立绘·细金框眼镜弯眼露齿笑+冰蓝半高领羊绒衫", "default"),
            "beckoning": ("贴心让位温柔招手", "beckoning"),
        },
    },
}

SCENE_META = [
    ("living", "scene_living_room.png", "暖灯客厅与柔软地毯大厅", "客厅主大厅与五角落入口底图"),
    ("bank", "scene_qianhu_bank.png", "钱虎银行迷你柜台", "玩法一《钱虎银行·今日营业》场景底图"),
    ("herbal", "scene_herbal_desk.png", "小小趴的本草小书桌", "玩法二《小小趴·百草寻香》场景底图"),
    ("photo", "scene_photo_studio.png", "暖灯照相馆·全家坐近一点", "自由摆拍与PNG全家福导出场景底图"),
    ("stars", "scene_starry_clouds.png", "云端星光·老外公的温柔夜空", "《云端星光信笺》与第四幕星空意境底图"),
]

KEY_VISUAL_META = [
    ("family_portrait", "全家福主视觉_暖灯之下.png", "16:9 暖灯之下全家福主视觉海报（7位全员齐聚）", ["hub-curator", "film-director", "artbook"]),
    ("scale_chart", "家族身高与比例对照图.png", "16:9 全员身高与相对体量比例对照图（1.22×→0.44×零乱码中宋排版）", ["hub-curator", "film-director", "game-builder"]),
]


def img_info(path: Path) -> dict:
    with Image.open(path) as im:
        return {
            "width": im.width,
            "height": im.height,
            "mode": im.mode,
            "bytes": path.stat().st_size,
        }


def build() -> None:
    manifest = {
        "project": "抱抱一家·绒绒暖灯企划",
        "art_style": "温润手绘绘本×手作毛绒定格 (Warm Tactile Plush Storybook)",
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "base_dir": str(BASE),
        "characters": {},
        "key_visuals": {},
        "scenes": {},
        "game_registry_helper": {
            "REAL_SPRITE_MAP": {},
            "REAL_SCENE_MAP": {},
        },
    }

    for cid, meta in CHARACTER_META.items():
        hero_rel = f"characters/{cid}_hero.png"
        hero_abs = BASE / hero_rel
        char_entry = {
            "id": cid,
            "name": meta["name"],
            "role": meta["role"],
            "scale_ratio": meta["scale_ratio"],
            "fabric": meta["fabric"],
            "hero_portrait": {
                "relative_path": hero_rel,
                "absolute_path": str(hero_abs),
                **(img_info(hero_abs) if hero_abs.exists() else {"missing": True}),
            },
            "sprites": {},
        }
        for expr_key, (label, game_alias) in meta["expressions"].items():
            sp_rel = f"sprites/{cid}_{expr_key}.png"
            sp_abs = BASE / sp_rel
            sp_obj = {
                "expression": expr_key,
                "game_alias": game_alias,
                "label": label,
                "relative_path": sp_rel,
                "absolute_path": str(sp_abs),
                **(img_info(sp_abs) if sp_abs.exists() else {"missing": True}),
            }
            char_entry["sprites"][expr_key] = sp_obj
            if sp_abs.exists():
                game_rel = f"assets/{sp_rel}"
                manifest["game_registry_helper"]["REAL_SPRITE_MAP"][f"{cid}:{expr_key}"] = game_rel
                if game_alias != expr_key:
                    manifest["game_registry_helper"]["REAL_SPRITE_MAP"][f"{cid}:{game_alias}"] = game_rel
        manifest["characters"][cid] = char_entry

    for kvid, fname, desc, consumers in KEY_VISUAL_META:
        kv_rel = f"key_visual/{fname}"
        kv_abs = BASE / kv_rel
        manifest["key_visuals"][kvid] = {
            "id": kvid,
            "title": desc,
            "consumers": consumers,
            "relative_path": kv_rel,
            "absolute_path": str(kv_abs),
            **(img_info(kv_abs) if kv_abs.exists() else {"missing": True}),
        }

    for sid, fname, title, usage in SCENE_META:
        sc_rel = f"scenes/{fname}"
        sc_abs = BASE / sc_rel
        manifest["scenes"][sid] = {
            "id": sid,
            "title": title,
            "usage": usage,
            "relative_path": sc_rel,
            "absolute_path": str(sc_abs),
            **(img_info(sc_abs) if sc_abs.exists() else {"missing": True}),
        }
        if sc_abs.exists():
            manifest["game_registry_helper"]["REAL_SCENE_MAP"][sid] = f"assets/{sc_rel}"

    out = BASE / "asset_manifest.json"
    out.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    # Count missing
    missing = []
    for c in manifest["characters"].values():
        if c["hero_portrait"].get("missing"):
            missing.append(c["hero_portrait"]["relative_path"])
        for s in c["sprites"].values():
            if s.get("missing"):
                missing.append(s["relative_path"])
    for kv in manifest["key_visuals"].values():
        if kv.get("missing"):
            missing.append(kv["relative_path"])
    for sc in manifest["scenes"].values():
        if sc.get("missing"):
            missing.append(sc["relative_path"])
    print(f"Manifest written: {out}")
    print(f"Missing count: {len(missing)} -> {missing}")


if __name__ == "__main__":
    build()
