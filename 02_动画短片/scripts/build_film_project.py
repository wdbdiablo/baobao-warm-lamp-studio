#!/usr/bin/env python3
"""
《暖灯下的秘密来电》全片音频工程、精准时间轴、混音与字幕总控脚本 (build_film_project.py)
严格对齐《微动画分镜剧本_暖灯下的秘密来电.md》：
1. 生成全部 14 种拟音 SFX
2. 合成全片 16 镜全部角色配音（含 S13 四人齐声立体声合唱！）
3. 根据每句配音实际毫秒时长精确编排时间轴与运镜/氛围/快门闪光卡点
4. 按实际四幕边界合成无缝立体声四幕原声配乐 (bgm_full_score.wav)
5. 自动闪避 (Audio Ducking) 混音输出棚级立体声总轨 (master_mix.wav)
6. 导出精准同步的 字幕_暖灯下的秘密来电.srt 与 timeline_plan.json
7. 支持传入 `--render` 直接一键渲染最终 1080p 30fps 成片 MP4！
"""

from __future__ import annotations

import asyncio
import json
import sys
import wave
from pathlib import Path

import numpy as np

SCRIPTS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS_DIR))

from bgm_sfx_engine import SR, compose_full_score, generate_all_sfx
from film_renderer import export_srt, mix_film_audio, read_wav_stereo, render_film, write_wav_stereo
from voice_cast import synth_line

BASE_DIR = SCRIPTS_DIR.parent
SHOTS_DIR = BASE_DIR / "shots"
AUDIO_DIR = BASE_DIR / "audio"
VOICES_DIR = AUDIO_DIR / "voices"
BGM_DIR = AUDIO_DIR / "bgm"
SFX_DIR = AUDIO_DIR / "sfx"

# ───────────────────────── Complete 16-Shot Script Definition ─────────────────────────
# Each line: (line_id, speaker, mood, text, pause_after_s, pan)
# Special speaker "全家齐声" synthesizes 4 layered family voices!

SHOT_SPECS = [
    # ========== 第一幕 · 午后暖灯与钱虎银行开张 ==========
    {
        "id": "S01",
        "act": 1,
        "title": "午后暖灯的客厅定场",
        "act_badge": ["第一幕", "午后暖灯与钱虎银行"],
        "motion": "zoom_in",
        "zoom_start": 1.00, "zoom_end": 1.09,
        "atmosphere": "sunbeam",
        "transition": "dissolve",
        "trans_dur": 0.9,
        "lead_s": 1.1,
        "tail_s": 1.2,
        "min_dur": 9.5,
        "sfx": [("soft_breeze", 0.3, -6.0)],
        "lines": [
            ("S01_01", "焙焙鸡", "tender", "每个慢悠悠的午后，只要客厅里那盏暖灯一亮起来呀，抱抱一家的热闹故事，就准时开场了。", 0.5, 0.0, "旁白"),
        ],
    },
    {
        "id": "S02",
        "act": 1,
        "title": "钱虎银行·洋气行长开张",
        "motion": "push_right",
        "zoom_start": 1.02, "zoom_end": 1.10,
        "atmosphere": "warm_dust",
        "transition": "dissolve",
        "trans_dur": 0.75,
        "lead_s": 0.7,
        "tail_s": 0.9,
        "min_dur": 12.0,
        "sfx": [("abacus_clack", 0.35, -3.5), ("coins_clink", 6.2, -5.5)],
        "lines": [
            ("S02_01", "钱虎虎", "proud", "钱虎银行，今日正式营业啦！哼哼，你看我今天这身小包搭得洋不洋气？", 0.55, 0.12, "钱虎虎"),
            ("S02_02", "钱虎虎", "normal", "不过嘛……漂亮是要漂亮，小金库的账，也得一笔一笔算清楚才行！", 0.4, 0.12, "钱虎虎"),
        ],
    },
    {
        "id": "S03",
        "act": 1,
        "title": "调皮小毛斗喊妹姑存古怪宝贝",
        "motion": "pan_right",
        "zoom_start": 1.06, "zoom_end": 1.09,
        "atmosphere": "warm_dust",
        "transition": "dissolve",
        "trans_dur": 0.65,
        "lead_s": 0.65,
        "tail_s": 0.85,
        "min_dur": 11.5,
        "sfx": [("plush_plop", 0.25, -4.5), ("coins_clink", 3.6, -5.0)],
        "lines": [
            ("S03_01", "小毛斗", "playful", "妹姑！大客户来啦！我要存两件压箱底的超级宝贝——一颗亮晶晶大纽扣，还有一片超级香的橘子皮！", 0.45, -0.18, "小毛斗"),
            ("S03_02", "小毛斗", "playful", "存到明天早上，能给我生出两颗水果糖当利息吗？", 0.35, -0.15, "小毛斗"),
        ],
    },
    {
        "id": "S04",
        "act": 1,
        "title": "稍微有点虎的轻拍与委屈哭唧唧",
        "motion": "gentle_bounce",
        "zoom_start": 1.09, "zoom_end": 1.02,
        "atmosphere": "comic_pop",
        "transition": "dissolve",
        "trans_dur": 0.55,
        "lead_s": 0.45,
        "tail_s": 0.7,
        "min_dur": 10.5,
        "sfx": [],
        "line_sfx": {"S04_01": [("soft_pat", 0.56, -2.0)]},  # Lands right on "轻轻拍你一下"
        "lines": [
            ("S04_01", "钱虎虎", "fierce", "好啊小毛斗，存橘子皮还要利息就算了，还偷扯我的洋气小包！轻轻拍你一下，看你还敢不敢糊弄行长！", 0.45, 0.18, "钱虎虎"),
            ("S04_02", "小毛斗", "cry", "呜呜呜……我就逗你一下嘛，妹姑真凶……我的脑门儿都拍扁啦……", 0.35, -0.18, "小毛斗"),
        ],
    },

    # ========== 第二幕 · 传家宝秘密来电与小太阳的大包大揽 ==========
    {
        "id": "S05",
        "act": 2,
        "title": "传家宝搬靠山名场面",
        "act_badge": ["第二幕", "传家宝来电与小太阳"],
        "motion": "zoom_in",
        "zoom_start": 1.00, "zoom_end": 1.11,
        "atmosphere": "warm_dust",
        "transition": "warm_dip",
        "trans_dur": 0.85,
        "lead_s": 0.9,
        "tail_s": 1.0,
        "min_dur": 13.5,
        "sfx": [("pendant_rustle", 0.35, -2.0)],
        "lines": [
            ("S05_01", "小毛斗", "serious", "咳咳……喂——老外公！信号好着呢吗？你听我说嘛！", 0.55, -0.06, "小毛斗"),
            ("S05_02", "小毛斗", "serious", "妹姑不仅不收我的宝贝橘子皮，刚刚还拍了我一下！老外公你评评理，快替小毛斗撑撑腰呀！", 0.45, -0.06, "小毛斗"),
        ],
    },
    {
        "id": "S06",
        "act": 2,
        "title": "爷爷奶奶与妹姑的温柔默契接戏",
        "motion": "pan_right",
        "zoom_start": 1.05, "zoom_end": 1.08,
        "atmosphere": "warm_dust",
        "transition": "dissolve",
        "trans_dur": 0.7,
        "lead_s": 0.65,
        "tail_s": 0.85,
        "min_dur": 13.0,
        "sfx": [("plush_plop", 0.25, -7.0)],
        "lines": [
            ("S06_01", "波波哥", "serious", "哦？接通啦？……那小毛斗，你顺便替爷爷问问老外公，刚才究竟是谁先伸爪去扯虎虎的小包的？", 0.45, -0.15, "波波哥"),
            ("S06_02", "焙焙鸡", "amused", "对呀，讲事情得有头有尾，老外公最公道了，听完肯定笑呢。", 0.4, 0.14, "焙焙鸡"),
            ("S06_03", "钱虎虎", "fierce", "就是就是！外公才不会偏心捣蛋鬼呢！", 0.35, 0.22, "钱虎虎"),
        ],
    },
    {
        "id": "S07",
        "act": 2,
        "title": "小太阳王抱抱热心出场大包大揽",
        "motion": "zoom_out",
        "zoom_start": 1.11, "zoom_end": 1.02,
        "atmosphere": "sunbeam",
        "transition": "dissolve",
        "trans_dur": 0.65,
        "lead_s": 0.6,
        "tail_s": 0.8,
        "min_dur": 13.5,
        "sfx": [("plush_plop", 0.2, -3.5)],
        "lines": [
            ("S07_01", "王抱抱", "cheerful", "哈哈哈，都别委屈啦！爸爸来当和事佬——小毛斗的纽扣爸爸替你存个特级金卡，虎虎想添的新丝带哥哥也给补进小金库！", 0.22, 0.0, "王抱抱"),
            ("S07_02", "王抱抱", "excited", "等会儿咱们再泡壶热茶、把全家福也一块儿拍了，全包在我身上！", 0.42, 0.0, "王抱抱"),
            ("S07_03", "钱虎虎", "proud", "真的呀？哥哥说话算话，不许反悔哦！", 0.35, 0.20, "钱虎虎"),
        ],
    },
    {
        "id": "S08",
        "act": 2,
        "title": "puffin 干脆利落一句问住",
        "motion": "zoom_in",
        "zoom_start": 1.01, "zoom_end": 1.09,
        "atmosphere": "comic_pop",
        "transition": "dissolve",
        "trans_dur": 0.55,
        "lead_s": 0.6,
        "tail_s": 0.85,
        "min_dur": 10.5,
        "sfx": [("marimba_ding", 0.22, -3.0)],
        "lines": [
            ("S08_01", "puffin", "firm", "抱抱，停一下。你刚刚一口气答应了四件事——特级金卡、新丝带、泡热茶、拍全家福。", 0.45, 0.08, "puffin"),
            ("S08_02", "puffin", "firm", "你先说说，准备从哪一件开始办呀？", 0.4, 0.08, "puffin"),
        ],
    },
    {
        "id": "S09",
        "act": 2,
        "title": "王抱抱心虚停半拍的憨萌反差",
        "motion": "pan_left",
        "zoom_start": 1.06, "zoom_end": 1.08,
        "atmosphere": "warm_dust",
        "transition": "dissolve",
        "trans_dur": 0.65,
        "lead_s": 0.75,
        "tail_s": 1.0,
        "min_dur": 10.5,
        "sfx": [("pendant_rustle", 0.3, -6.5)],
        "lines": [
            ("S09_01", "王抱抱", "nervous", "呃……puffin……我刚刚……好像是答应得有一点点快了哈。要不……咱们列个顺序？", 0.55, -0.15, "王抱抱"),
            ("S09_02", "puffin", "gentle", "知道就好，一会儿我陪你一件一件理顺。", 0.45, 0.16, "puffin"),
        ],
    },

    # ========== 第三幕 · 小小趴的顺气小法子与暖灯全家福 ==========
    {
        "id": "S10",
        "act": 3,
        "title": "小小趴捧着小笔记乖巧献策",
        "act_badge": ["第三幕", "百草顺气与暖灯全家福"],
        "motion": "zoom_in",
        "zoom_start": 1.00, "zoom_end": 1.09,
        "atmosphere": "cozy_tea",
        "transition": "warm_dip",
        "trans_dur": 0.9,
        "lead_s": 0.95,
        "tail_s": 1.0,
        "min_dur": 13.5,
        "sfx": [("book_turn", 0.35, -3.5), ("teacup_clink", 5.8, -4.5)],
        "lines": [
            ("S10_01", "小小趴", "earnest", "爸爸妈妈别急呀……我刚才翻小本子记过，陈皮配一点点桂花，泡出来的热茶香香的，最适合午后顺气啦。", 0.55, 0.0, "小小趴"),
            ("S10_02", "小小趴", "gentle", "虽然中医的学问我还好多不懂，还要慢慢再学一点……可是大家先喝一口暖茶，小别扭就不见啦。", 0.45, 0.0, "小小趴"),
        ],
    },
    {
        "id": "S11",
        "act": 3,
        "title": "小小趴暖心夸赞，妹姑与小毛斗笑颜和好",
        "motion": "zoom_in",
        "zoom_start": 1.01, "zoom_end": 1.08,
        "atmosphere": "warm_dust",
        "transition": "dissolve",
        "trans_dur": 0.75,
        "lead_s": 0.5,
        "tail_s": 0.7,
        "min_dur": 11.5,
        "sfx": [],
        "line_sfx": {"S11_02": [("stamp_thud", 0.44, -2.5), ("candy_wrapper", 0.72, -3.5)]},
        "lines": [
            ("S11_01", "小小趴", "gentle", "姑姑，你今天背的黄色小包真的特别好看，金圆牌也亮晶晶的！哥哥，你的橘子皮晒干了，能送给我当陈皮小标本吗？", 0.35, 0.0, "小小趴"),
            ("S11_02", "钱虎虎", "warm", "还是小小趴最有眼光！好吧小毛斗，大纽扣准许入库！这颗水果糖算提前预支的利息！", 0.32, 0.18, "钱虎虎"),
            ("S11_03", "小毛斗", "happy", "耶！橘子皮归妹妹！我就知道，妹姑还是我最好的好朋友！", 0.3, -0.18, "小毛斗"),
        ],
    },
    {
        "id": "S12",
        "act": 3,
        "title": "暖灯下的陈皮茶香与奶奶的温柔招手",
        "motion": "pan_right",
        "zoom_start": 1.06, "zoom_end": 1.09,
        "atmosphere": "cozy_tea",
        "transition": "dissolve",
        "trans_dur": 0.75,
        "lead_s": 0.65,
        "tail_s": 0.9,
        "min_dur": 12.0,
        "sfx": [("teacup_clink", 0.3, -4.5)],
        "lines": [
            ("S12_01", "王抱抱", "gentle", "嘿嘿，顺气茶喝完，清单也排妥啦——最后一件大事，拍全家福！", 0.4, -0.14, "王抱抱"),
            ("S12_02", "puffin", "gentle", "来，都往沙发这边靠一点。", 0.38, -0.05, "puffin"),
            ("S12_03", "焙焙鸡", "warm", "来来来，别把谁落在边上啦，我让出半个位置，大家都挤近一点！", 0.45, 0.15, "焙焙鸡"),
        ],
    },
    {
        "id": "S13",
        "act": 3,
        "title": "最暖全家福定格：一看就是咱家",
        "motion": "zoom_out",
        "zoom_start": 1.09, "zoom_end": 1.01,
        "atmosphere": "warm_dust",
        "transition": "dissolve",
        "trans_dur": 0.8,
        "lead_s": 0.85,
        "tail_s": 1.6,
        "min_dur": 13.5,
        "sfx": [],  # camera_shutter is dynamically placed right after chorus line!
        "shutter_after_line": "S13_01",
        "lines": [
            ("S13_01", "全家齐声", "cheerful", "一、二、三——暖灯亮啦！", 1.15, 0.0, "全家齐声"),
            ("S13_02", "波波哥", "amused", "嗯，这张最整齐……大家都在动。", 0.55, -0.10, "波波哥"),
            ("S13_03", "焙焙鸡", "warm", "留着吧，一看就是咱家。", 0.6, 0.10, "焙焙鸡"),
        ],
    },

    # ========== 第四幕 · 夜深云端与老外公的温柔余韵 ==========
    {
        "id": "S14",
        "act": 4,
        "title": "夜深暖灯与熟睡的绒绒们",
        "act_badge": ["第四幕", "云端星光下的低语"],
        "motion": "pan_up",
        "zoom_start": 1.08, "zoom_end": 1.12,
        "atmosphere": "warm_dust",
        "transition": "warm_dip",
        "trans_dur": 1.2,
        "lead_s": 0.0,
        "tail_s": 0.0,
        "min_dur": 9.8,
        "sfx": [("soft_breeze", 0.8, -5.0), ("night_chime", 4.6, -5.0)],
        "lines": [],  # Pure emotional breath before Act IV reveal!
    },
    {
        "id": "S15",
        "act": 4,
        "title": "云端星光里的画外低语",
        "motion": "star_drift",
        "zoom_start": 1.02, "zoom_end": 1.11,
        "atmosphere": "starry_night",
        "transition": "dissolve",
        "trans_dur": 1.2,
        "lead_s": 1.3,
        "tail_s": 1.5,
        "min_dur": 20.0,
        "sfx": [("night_chime", 0.5, -5.5), ("soft_breeze", 9.0, -7.0)],
        "lines": [
            ("S15_01", "老外公", "chuckle", "呵呵……这帮小家伙，今天又这么热闹。", 1.45, 0.0, "老外公"),
            ("S15_02", "老外公", "ethereal", "小毛斗呀……你以为是举着小水滴哄大家玩的小把戏，其实老外公每一句，都听得清清楚楚呢。", 1.5, 0.0, "老外公"),
            ("S15_03", "老外公", "ethereal", "虎虎嘴硬心软，小小趴越来越乖，抱抱和 puffin 把家里撑得热乎乎的……焙焙鸡，还有波波哥，把孩子们都照顾得真好。", 0.8, 0.0, "老外公"),
        ],
    },
    {
        "id": "S16",
        "act": 4,
        "title": "星辰轻眨与永恒的暖灯余韵",
        "motion": "star_pullback",
        "zoom_start": 1.11, "zoom_end": 1.01,
        "atmosphere": "starry_night",
        "transition": "dissolve",
        "trans_dur": 1.1,
        "lead_s": 1.1,
        "tail_s": 2.6,
        "min_dur": 14.0,
        "sfx": [("night_chime", 10.5, -6.0)],
        "lines": [
            ("S16_01", "老外公", "ethereal", "不用知道我听得见……", 1.45, 0.0, "老外公"),
            ("S16_02", "老外公", "ethereal", "只要客厅里那盏暖灯一直亮着，你们天天这么挤在一起——老外公在云上，就一直笑着看你们。", 0.6, 0.0, "老外公"),
        ],
    },
]


def wav_duration(path: Path) -> float:
    with wave.open(str(path), "rb") as wf:
        return wf.getnframes() / wf.getframerate()


async def synth_family_chorus(line_id: str, text: str, out_wav: Path) -> float:
    """Layer 4 family voices (王抱抱, 钱虎虎, 小毛斗, 小小趴) into a joyful stereo group shout!"""
    members = [
        ("王抱抱", "excited", -0.24, 0.000, 0.85),
        ("钱虎虎", "proud",    0.22, 0.022, 0.85),
        ("小毛斗", "happy",   -0.12, 0.015, 0.88),
        ("小小趴", "curious",  0.14, 0.032, 0.78),
    ]
    parts = []
    max_len = 0
    for spk, mood, pan, offset_s, gain in members:
        sub_wav = VOICES_DIR / f"{line_id}_{spk}.wav"
        if not sub_wav.exists():
            await synth_line(spk, text, sub_wav, mood=mood, pan=pan)
        data = read_wav_stereo(sub_wav) * gain
        off_n = int(offset_s * SR)
        parts.append((off_n, data))
        max_len = max(max_len, off_n + len(data))

    mix = np.zeros((max_len, 2), dtype=np.float32)
    for off_n, data in parts:
        mix[off_n : off_n + len(data)] += data
    # Normalize lively chorus to sit warmly with single voices
    peak = float(np.max(np.abs(mix))) + 1e-6
    mix = mix * min(0.84 / peak, 0.62)
    write_wav_stereo(out_wav, mix)
    return len(mix) / SR


async def build_all_audio_and_timeline(force_voice: bool = False) -> dict:
    """Generate SFX, synthesize all 32 dialogue lines + chorus, align exact timeline, compose 4-act BGM, mix master."""
    VOICES_DIR.mkdir(parents=True, exist_ok=True)
    BGM_DIR.mkdir(parents=True, exist_ok=True)
    SFX_DIR.mkdir(parents=True, exist_ok=True)

    print("=== [1/5] Generating 14 handcrafted Foley SFX ===")
    sfx_map = generate_all_sfx(SFX_DIR)
    print(f"  Ready: {len(sfx_map)} SFX WAVs")

    print("=== [2/5] Synthesizing full 8-character neural Chinese dialogue ===")
    line_durations: dict[str, float] = {}
    line_paths: dict[str, Path] = {}
    for spec in SHOT_SPECS:
        for line_id, spk, mood, text, pause_after, pan, disp_spk in spec["lines"]:
            out_wav = VOICES_DIR / f"{line_id}_{spk}.wav"
            if spk == "全家齐声":
                if force_voice or not out_wav.exists():
                    dur = await synth_family_chorus(line_id, text, out_wav)
                else:
                    dur = wav_duration(out_wav)
            else:
                if force_voice or not out_wav.exists():
                    info = await synth_line(spk, text, out_wav, mood=mood, pan=pan)
                    dur = info["duration"]
                else:
                    dur = wav_duration(out_wav)
            line_durations[line_id] = dur
            line_paths[line_id] = out_wav
            print(f"  {line_id} | {spk:4s} ({mood:8s}) | {dur:5.2f}s | {text[:24]}...")

    print("=== [3/5] Computing exact millisecond-aligned timeline ===")
    intro_dur = 6.5
    credits_dur = 14.0
    cursor = intro_dur

    shots_plan = []
    subtitles = []
    voice_events = []
    sfx_events = [
        {"wav": sfx_map["lamp_warm_on"], "start_s": 0.15, "gain_db": -2.5},
    ]

    act_start: dict[int, float] = {1: 0.0}
    act_end: dict[int, float] = {}

    for spec in SHOT_SPECS:
        shot_start = cursor
        act_num = spec["act"]
        if act_num not in act_start:
            act_start[act_num] = shot_start

        t_inner = spec["lead_s"]
        shutter_local = None

        for line_id, spk, mood, text, pause_after, pan, disp_spk in spec["lines"]:
            dur = line_durations[line_id]
            l_start = shot_start + t_inner
            l_end = l_start + dur
            voice_events.append({
                "id": line_id,
                "speaker": spk,
                "wav": str(line_paths[line_id]),
                "start_s": round(l_start, 3),
                "end_s": round(l_end, 3),
                "gain_db": 0.5 if spk == "老外公" else 0.0,
            })
            subtitles.append({
                "id": line_id,
                "speaker": disp_spk,
                "text": text,
                "start_s": round(l_start, 3),
                "end_s": round(l_end + 0.12, 3),
            })
            if spec.get("shutter_after_line") == line_id:
                # Place camera shutter & visual flash right 0.25s after "暖灯亮啦！"
                shutter_local = t_inner + dur + 0.25
                sfx_events.append({
                    "wav": sfx_map["camera_shutter"],
                    "start_s": round(shot_start + shutter_local, 3),
                    "gain_db": -1.5,
                })
            # Line-anchored SFX cues (fraction of spoken line duration)
            for sfx_key, frac, gain_db in spec.get("line_sfx", {}).get(line_id, []):
                sfx_events.append({
                    "wav": sfx_map[sfx_key],
                    "start_s": round(l_start + dur * frac, 3),
                    "gain_db": gain_db,
                })
            t_inner += dur + pause_after

        shot_dur = max(spec["min_dur"], t_inner + spec["tail_s"])
        shot_end = shot_start + shot_dur

        # Add shot SFX cues clamped cleanly inside shot
        for sfx_key, offset_s, gain_db in spec["sfx"]:
            sfx_t = shot_start + min(offset_s, max(0.2, shot_dur - 1.2))
            sfx_events.append({
                "wav": sfx_map[sfx_key],
                "start_s": round(sfx_t, 3),
                "gain_db": gain_db,
            })

        shot_img = SHOTS_DIR / f"{spec['id']}.png"
        shots_plan.append({
            "id": spec["id"],
            "act": act_num,
            "title": spec["title"],
            "image": str(shot_img),
            "start_s": round(shot_start, 3),
            "end_s": round(shot_end, 3),
            "duration_s": round(shot_dur, 3),
            "motion": spec["motion"],
            "zoom_start": spec.get("zoom_start"),
            "zoom_end": spec.get("zoom_end"),
            "atmosphere": spec["atmosphere"],
            "transition": spec["transition"],
            "trans_dur": spec["trans_dur"],
            "act_badge": spec.get("act_badge"),
            "flash_at": round(shutter_local, 3) if shutter_local is not None else None,
        })

        act_end[act_num] = shot_end
        cursor = shot_end

    total_dur = cursor + credits_dur
    # Act 4 music covers S14..S16 + entire scrolling credits
    act_durs = [
        round(act_end[1] - act_start[1], 3),
        round(act_end[2] - act_start[2], 3),
        round(act_end[3] - act_start[3], 3),
        round(total_dur - act_start[4], 3),
    ]
    print(f"  Total film duration: {total_dur:.2f}s ({int(total_dur // 60)}m {total_dur % 60:04.1f}s)")
    print(f"  Act durations: Act1={act_durs[0]:.1f}s | Act2={act_durs[1]:.1f}s | Act3={act_durs[2]:.1f}s | Act4+Credits={act_durs[3]:.1f}s")

    print("=== [4/5] Composing exact 4-act stereo original score (bgm_full_score.wav) ===")
    bgm_full = BGM_DIR / "bgm_full_score.wav"
    compose_full_score(act_durs, bgm_full, crossfade_s=2.6)
    print(f"  BGM saved: {bgm_full}")

    print("=== [5/5] Mixing master audio with smooth BGM ducking & exporting SRT ===")
    master_wav = AUDIO_DIR / "master_mix.wav"
    mix_film_audio(
        total_dur_s=total_dur,
        bgm_wav=bgm_full,
        voice_events=voice_events,
        sfx_events=sfx_events,
        out_master_wav=master_wav,
        bgm_gain_db=-1.2,
        duck_db=-8.5,
    )
    srt_path = BASE_DIR / "字幕_暖灯下的秘密来电.srt"
    export_srt(subtitles, srt_path)

    # Compute exact chapter timestamps for hub-curator
    chapters = [
        {"act": "开场片头", "title": "暖灯亮起", "start_s": 0.0, "end_s": round(intro_dur, 2)},
        {"act": "第一幕", "title": "午后暖灯与钱虎银行", "start_s": round(shots_plan[0]["start_s"], 2), "end_s": round(act_end[1], 2)},
        {"act": "第二幕", "title": "传家宝来电与小太阳", "start_s": round(act_start[2], 2), "end_s": round(act_end[2], 2)},
        {"act": "第三幕", "title": "百草顺气与暖灯全家福", "start_s": round(act_start[3], 2), "end_s": round(act_end[3], 2)},
        {"act": "第四幕", "title": "云端星光下的低语", "start_s": round(act_start[4], 2), "end_s": round(act_end[4], 2)},
        {"act": "温情片尾", "title": "星空演职员表", "start_s": round(cursor, 2), "end_s": round(total_dur, 2)},
    ]

    plan = {
        "title": "暖灯下的秘密来电",
        "subtitle": "抱抱一家 · 绒绒暖灯企划 特别微动画",
        "series": "抱抱一家 · 绒绒暖灯企划",
        "intro_dur": intro_dur,
        "credits_dur": credits_dur,
        "total_dur": round(total_dur, 3),
        "chapters": chapters,
        "shots": shots_plan,
        "subtitles": subtitles,
        "voice_events": voice_events,
        "sfx_events": sfx_events,
        "master_wav": str(master_wav),
        "srt_path": str(srt_path),
    }

    plan_path = SCRIPTS_DIR / "timeline_plan.json"
    plan_path.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Timeline plan saved: {plan_path}")
    print(f"SRT exported: {srt_path}")
    for ch in chapters:
        s_m, s_s = divmod(int(ch["start_s"]), 60)
        e_m, e_s = divmod(int(ch["end_s"]), 60)
        print(f"  Chapter {ch['act']:4s} | {ch['title']:12s} | {s_m:02d}:{s_s:02d} - {e_m:02d}:{e_s:02d}")
    return plan


def main() -> None:
    force_voice = "--force-voice" in sys.argv
    do_render = "--render" in sys.argv
    plan = asyncio.run(build_all_audio_and_timeline(force_voice=force_voice))
    if do_render:
        missing = [s["image"] for s in plan["shots"] if not Path(s["image"]).exists()]
        if missing:
            raise FileNotFoundError(f"Missing shot images ({len(missing)}): {missing[:4]}")
        out_mp4 = BASE_DIR / "暖灯下的秘密来电_1080p.mp4"
        render_film(plan, Path(plan["master_wav"]), out_mp4, crf=18, preset="medium")


if __name__ == "__main__":
    main()
