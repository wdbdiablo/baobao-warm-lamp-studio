#!/usr/bin/env python3
"""
《暖灯下的秘密来电》16镜电影原画批量出图清单与相对体量选角拼板生成器 (prepare_shot_manifests.py)
升级特性（严格采纳 #44 实测加速秘技）：
- 自动将每镜出场角色（优先使用审定通过的 `01_形象设计/sprites/*.png` 对应表情精灵图，回退 `characters/*_hero.png`）
  按圣经 6.1 真实相对体量阶梯（波波哥 1.22 / 焙焙鸡 1.12 / 王抱抱 1.00 / 钱虎虎 0.92 / 小毛斗 0.82 / puffin 0.68 / 小小趴 0.44）
  按镜头内从左到右站位顺序合成为 **单张轻量 1280×720 选角参考拼板 (`shots/_cast_boards/Sxx_cast.png`)**（纯暖奶油底、零文字）！
- 每镜仅传 **1 张**轻量参考图（或单人主图/场景图），彻底规避多图超时，既能 100% 锁死多角色五官与体量比例，又能实现高速并行出图！
- 直接复用并同步已审定的三张统一世界观定场/标志空镜与全家福底图（`scene_living_room.png` → `S01.png`、`全家福主视觉_暖灯之下.png` → `S13.png`、`scene_starry_clouds.png` → `S15.png`），确保全企划场景与七人全家福 100% 统一零偏差；
- 输出两批共 13 张专属剧情分镜原画清单：`render_shots_batch1.json` (S02-S08, 7张) 与 `render_shots_batch2.json` (S09-S12, S14, S16, 6张)。
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from PIL import Image, ImageDraw

ROOT = Path(r"d:\我的坚果云\抱枕一家")
RAW = ROOT / "原始素材和设定"
PROJECT = ROOT / "抱抱一家·绒绒暖灯企划"
ART = PROJECT / "01_形象设计"
SHOTS_DIR = PROJECT / "02_动画短片" / "shots"
BOARDS_DIR = SHOTS_DIR / "_cast_boards"
SCRIPTS_DIR = PROJECT / "02_动画短片" / "scripts"

# Canonical relative visual heights from Lore Bible 6.1
REL_SCALE = {
    "boboge": 1.22,
    "beibeiji": 1.12,
    "wangbaobao": 1.00,
    "qianhuhu": 0.92,
    "xiaomaodou": 0.82,
    "puffin": 0.68,
    "xiaoxiaopa": 0.44,
}

STYLE_PREFIX = (
    "Warm Tactile Plush Storybook stop-motion miniature diorama film still, 16:9 widescreen, "
    "handcrafted well-loved textile plush world, warm golden honey floor-lamp light and gentle afternoon rim lighting, "
    "authentic fabric textures (uneven shaggy looped terry-pile, smooth Chinese-red micro-velour, cuddly soft plush, fine-gauge cashmere knit), "
    "shallow cinematic depth of field, zero text, zero garbled characters, zero watermarks."
)


def resolve_char_image(char_key: str, expr: str = "hero") -> Path:
    """Prefer transparent sprite (best for scale-accurate cast board), then character card, then raw canon sheet."""
    candidates = [
        ART / "sprites" / f"{char_key}_{expr}.png",
        ART / "sprites" / f"{char_key}_hero.png",
        ART / "characters" / f"{char_key}_{expr}.png",
        ART / "characters" / f"{char_key}_hero.png",
    ]
    for p in candidates:
        if p.exists():
            return p
    # Fallback to raw canonical sheet
    raw_map = {
        "wangbaobao": RAW / "王抱抱" / "王抱抱·角色设定图V0.1.png",
        "puffin": RAW / "puffin" / "puffin·角色设定图V0.1.png",
        "qianhuhu": RAW / "钱虎虎" / "钱虎虎·角色设定图V0.1.png",
        "xiaomaodou": RAW / "小毛斗" / "小毛斗·角色设定图V0.3.png",
        "xiaoxiaopa": RAW / "小小趴" / "小小趴·角色设定图V0.1.png",
        "boboge": RAW / "波波哥和焙焙鸡" / "波波哥·角色设定图V0.3.png",
        "beibeiji": RAW / "波波哥和焙焙鸡" / "焙焙鸡·角色设定图V0.3.png",
    }
    return raw_map[char_key]


def build_cast_board(shot_id: str, cast_list: list[tuple[str, str]]) -> str:
    """
    Compose a single crisp 1280x720 warm-cream cast reference sheet with characters placed left-to-right
    in shot order at EXACT faithful relative plush heights (proportional slot widths, ZERO width crushing!).
    """
    BOARDS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = BOARDS_DIR / f"{shot_id}_cast.png"
    cw, ch = 1280, 720
    canvas = Image.new("RGB", (cw, ch), (253, 246, 234))
    draw = ImageDraw.Draw(canvas)

    loaded = []
    for char_key, expr in cast_list:
        src = resolve_char_image(char_key, expr)
        with Image.open(src) as im:
            im = im.convert("RGBA")
            bbox = im.getbbox()
            if bbox:
                im = im.crop(bbox)
            loaded.append((char_key, im.copy()))

    # Compute ONE uniform height scale so every character obeys REL_SCALE faithfully without single-slot shrinking
    max_rel = max(REL_SCALE[c] for c, _ in loaded)
    h_by_height = (ch - 88) / max_rel
    gap = 38
    margin_x = 44
    unit_total_w = sum((im.width / max(im.height, 1)) * REL_SCALE[c] for c, im in loaded)
    avail_w = cw - margin_x * 2 - gap * max(0, len(loaded) - 1)
    h_by_width = avail_w / max(unit_total_w, 0.1)
    unit_h = min(h_by_height, h_by_width)

    resized_list = []
    for char_key, im in loaded:
        th = max(1, int(round(unit_h * REL_SCALE[char_key])))
        tw = max(1, int(round(im.width * (th / max(im.height, 1)))))
        resized_list.append(im.resize((tw, th), Image.Resampling.LANCZOS))

    total_w = sum(im.width for im in resized_list) + gap * max(0, len(resized_list) - 1)
    cur_x = (cw - total_w) // 2
    baseline_y = ch - 42

    for idx, r_im in enumerate(resized_list):
        if idx > 0:
            div_x = cur_x - gap // 2
            draw.line([(div_x, 54), (div_x, ch - 54)], fill=(232, 220, 200), width=2)
        py = baseline_y - r_im.height
        canvas.paste(r_im, (cur_x, py), r_im)
        cur_x += r_im.width + gap

    canvas.save(out_path, optimize=True)
    return str(out_path)


def make_downscaled_single_ref(src: Path, tag: str, max_dim: int = 1280) -> str:
    """Save a lightweight <=1280px PNG copy into _cast_boards for fast, timeout-free image-generator uploads."""
    BOARDS_DIR.mkdir(parents=True, exist_ok=True)
    out_path = BOARDS_DIR / f"{tag}_ref.png"
    with Image.open(src) as im:
        im = im.convert("RGB")
        if max(im.size) > max_dim:
            im.thumbnail((max_dim, max_dim), Image.Resampling.LANCZOS)
        im.save(out_path, optimize=True)
    return str(out_path)


def build_manifests() -> tuple[Path, Path]:
    scenes = ART / "scenes"
    kv = ART / "key_visual"

    kv_family = kv / "全家福主视觉_暖灯之下.png"
    sc_living = scenes / "scene_living_room.png"
    sc_bank = scenes / "scene_qianhu_bank.png"
    sc_herbal = scenes / "scene_herbal_desk.png"
    sc_starry = scenes / "scene_starry_clouds.png"

    # Sync the 3 canonical shared world-continuity plates (S01 living room, S13 7-member family photo, S15 wool-felt starry clouds)
    SHOTS_DIR.mkdir(parents=True, exist_ok=True)
    shared_plates = [
        (sc_living, SHOTS_DIR / "S01.png"),
        (kv_family, SHOTS_DIR / "S13.png"),
        (sc_starry, SHOTS_DIR / "S15.png"),
    ]
    copied = []
    for src, dst in shared_plates:
        if src.exists():
            shutil.copy2(src, dst)
            copied.append(dst.name)

    # Build clean lightweight 1-image references for the 13 bespoke story-action shots
    ref_s02 = [build_cast_board("S02", [("qianhuhu", "stylish")])]
    ref_s03 = [build_cast_board("S03", [("xiaomaodou", "mischievous"), ("qianhuhu", "hero")])]
    ref_s04 = [build_cast_board("S04", [("xiaomaodou", "aggrieved"), ("qianhuhu", "fierce_cute")])]
    ref_s05 = [build_cast_board("S05", [("xiaomaodou", "calling")])]
    ref_s06 = [build_cast_board("S06", [("boboge", "listening"), ("beibeiji", "hero"), ("qianhuhu", "fierce_cute")])]
    ref_s07 = [build_cast_board("S07", [("xiaomaodou", "hero"), ("wangbaobao", "happy"), ("qianhuhu", "hero")])]
    ref_s08 = [build_cast_board("S08", [("puffin", "sassy")])]
    ref_s09 = [build_cast_board("S09", [("wangbaobao", "sheepish"), ("puffin", "warm")])]
    ref_s10 = [build_cast_board("S10", [("xiaoxiaopa", "reading")])]
    ref_s11 = [build_cast_board("S11", [("xiaomaodou", "hero"), ("xiaoxiaopa", "warm"), ("qianhuhu", "stylish")])]
    ref_s12 = [build_cast_board("S12", [("wangbaobao", "hero"), ("puffin", "warm"), ("boboge", "hero"), ("beibeiji", "beckoning")])]
    ref_s14 = [build_cast_board("S14", [("wangbaobao", "hero"), ("xiaomaodou", "hero")])]
    ref_s16 = [make_downscaled_single_ref(sc_starry, "S16_starry")] if sc_starry.exists() else []

    batch1_shots = [
        # ---------------- BATCH 3A (S02 - S08, 7 bespoke shots) ----------------
        {
            "id": "S02",
            "title": "钱虎银行·洋气行长开张",
            "target_path": str(SHOTS_DIR / "S02.png"),
            "aspect_ratio": "16:9",
            "reference_images": ref_s02,
            "prompt": (
                f"{STYLE_PREFIX} Medium close-up shot matching the EXACT plush character in the reference image. "
                "Qian Huhu (钱虎虎) — vivid Chinese-RED smooth short micro-velour plush little tiger girl (NEVER orange fur), huge broad round head, centered black embroidered '王' on forehead, "
                "TWO gold-yellow circular embroidered dots on upper forehead above eyes (NOT cheek blush), gold satin inner ears, broad chubby butter-yellow lower cheeks, flat dark oval embroidered eyes with tiny outer lash flick, "
                "happy open embroidered smile showing pink tongue INSIDE mouth and TWO tiny white upper fangs, curving red plush tail with black rounded tip — "
                "proudly wears her yellow tiger-face shoulder bag and thin gold chain pendant, sitting center-right behind a miniature walnut wood counter draped in soft red velvet. "
                "Her soft red-rimmed gold satin round fabric medallion rests beside her paw (pure decorative swirl pattern, zero garbled text), alongside a tiny brass abacus, small wooden treasure box, and round wooden paw stamp. "
                "Warm glowing living room floor lamp in soft bokeh background. ZERO text or signage."
            ),
            "guardrails": "严格对照拼板参考：中国红短绒非橙色；额头黑王字+两颗黄额点；两颗小虎牙舌在口内；红黑尖尾；金色红边软圆牌无乱码字。",
        },
        {
            "id": "S03",
            "title": "调皮小毛斗喊妹姑存古怪宝贝",
            "target_path": str(SHOTS_DIR / "S03.png"),
            "aspect_ratio": "16:9",
            "reference_images": ref_s03,
            "prompt": (
                f"{STYLE_PREFIX} Two-shot medium frame at the miniature red-velvet walnut counter, strictly matching the TWO plush characters and their relative sizes in the cast reference image. "
                "On the LEFT, Xiao Maodou (小毛斗) — light warm tan uneven terry-pile plush puppy with a COMPACT, plump, full head and thick rounded lower jaw (CRITICAL: NEVER an elongated narrow goofy snout!), "
                "large VERTICALLY-oriented oval black matte fabric nose, CLOSED thin black stitched double-arc smile (NO tongue), small widely-spaced dark oval fabric eyes, long flat floppy ears, "
                "thin red cord around his neck carrying EXACTLY ONE clean transparent clear waterdrop pendant resting naturally on his chest (zero glow) — "
                "tilts his head playfully and reaches forward with his black-tipped plush paw to push a shiny big golden button and a small curled piece of dried tangerine peel onto the red velvet desk. "
                "On the RIGHT, Qian Huhu (钱虎虎) — vivid Chinese-red short velour plush tiger girl with huge round head, black '王', two yellow forehead dots, chubby butter-yellow cheeks, embroidered eyes, two tiny white fangs, gold satin medallion nearby — "
                "leans slightly forward looking down curiously and amused (happy, NOT annoyed). Warm golden afternoon lamp light, ZERO text."
            ),
            "guardrails": "左小毛斗紧凑饱满圆脸绝不拉长、偏竖黑鼻、闭嘴无舌、胸前仅一枚透明水滴无发光；右钱虎虎好奇好笑不生气。",
        },
        {
            "id": "S04",
            "title": "稍微有点虎的轻拍与委屈哭唧唧",
            "target_path": str(SHOTS_DIR / "S04.png"),
            "aspect_ratio": "16:9",
            "reference_images": ref_s04,
            "prompt": (
                f"{STYLE_PREFIX} Dynamic comedic medium two-shot on the cozy cream living room rug, strictly matching the TWO plush characters and expressions in the cast reference image. "
                "On the RIGHT, Qian Huhu (钱虎虎) — vivid Chinese-red short velour plush tiger girl with large round head, black '王', two yellow forehead dots, chubby butter-yellow cheeks, flat embroidered eyes (cute spirited expression, ZERO harsh thick angry eyebrows!), two tiny white fangs, wearing her yellow tiger-face shoulder bag — "
                "leans briskly forward with one plump cream-yellow plush paw raised up playfully in a cute lighthearted reprimanding pat gesture. "
                "On the LEFT, Xiao Maodou (小毛斗) — light warm tan uneven terry-pile plush puppy keeping his COMPACT plump rounded head and cheeks (never elongated), large vertical black fabric nose, closed thin stitched mouth (no tongue), thin red cord with ONE clean transparent clear waterdrop pendant resting on his chest — "
                "hunches dramatically with both black-tipped paws tucked shyly together and his long floppy ears drooping low beside his cheeks in an adorable exaggerated pouty sulk. Playful affectionate comedy, warm amber lamp glow, ZERO text."
            ),
            "guardrails": "右钱虎虎可爱有点虎绝无狰狞怒眉；左小毛斗紧凑圆脸委屈拢爪、闭嘴无舌、胸前唯一透明水滴完好。",
        },
        {
            "id": "S05",
            "title": "传家宝搬靠山名场面（核心关键镜）",
            "target_path": str(SHOTS_DIR / "S05.png"),
            "aspect_ratio": "16:9",
            "reference_images": ref_s05,
            "prompt": (
                f"{STYLE_PREFIX} Expressive close-up stop-motion shot strictly matching Xiao Maodou in the reference image. "
                "Center-left, Xiao Maodou (小毛斗) — light warm tan uneven terry-pile plush puppy with a COMPACT, plump, full head and rounded lower jaw (CRITICAL: NEVER elongated narrow snout!), "
                "large VERTICALLY-oriented oval black matte fabric nose, CLOSED thin black stitched double-arc smile (NO tongue), small dark oval fabric eyes glancing slyly sideways toward frame right as if peeking to see his family's reaction, long flat floppy ears — sits earnestly on the soft cream living room rug. "
                "With his right black-tipped plush paw, he seriously lifts his ONE clean transparent clear waterdrop-shaped pendant up next to his right cheek/ear pretending it is a telephone, while gesturing emphatically with his left paw. "
                "ABSOLUTE CRITICAL PROP CHECK: the thin red cord stretches smoothly from around his neck up to that SINGLE transparent clear waterdrop in his paw, leaving his plush chest COMPLETELY EMPTY with ZERO second pendant! "
                "The clear pendant has ONLY quiet ordinary glass-like reflection — ZERO glow, ZERO magic sparkles, ZERO light beams, ZERO phone icons! Soft warm honey floor-lamp bokeh background, ZERO text."
            ),
            "guardrails": "全片最高红线镜：1) 举起水滴时红绳牵向爪中，胸前绝对空白无第二枚水滴！2) 水滴绝不发光无特效！3) 小毛斗脸型紧凑饱满闭嘴不吐舌！",
        },
        {
            "id": "S06",
            "title": "爷爷奶奶与妹姑的温柔默契接戏",
            "target_path": str(SHOTS_DIR / "S06.png"),
            "aspect_ratio": "16:9",
            "reference_images": ref_s06,
            "prompt": (
                f"{STYLE_PREFIX} Warm cozy medium three-shot on the ivory knit living room sofa, strictly matching the THREE plush characters and relative sizes in the cast reference image. "
                "Seated side-by-side in the center: on the left, handmade humanoid plush doll Bobo Ge (波波哥, NEVER realistic human) with side-parted black short plush hair, thick dark embroidered eyebrows, narrow brown embroidered eyes, gentle slightly asymmetrical CLOSED-mouth stitched smile (ZERO teeth), "
                "wearing his seamless fine-gauge cashmere crewneck pullover (medium cornflower-blue torso, powder sky-blue long sleeves and crewneck, DARK NAVY ribbed cuffs; no zipper) and charcoal trousers, tilting his head with amused mock-seriousness as he plays along; "
                "beside him on the right, handmade humanoid plush doll Beibei Ji (焙焙鸡, slightly shorter) with chin-length black bob plush hair, delicate champagne-gold thin round wire glasses with clear open lenses, lifted round cheeks, warm smiling crescent embroidered eyes and friendly stitched tooth-band smile, "
                "wearing her single-color ICY POWDER BLUE fine vertical-rib half-high mock turtleneck cashmere sweater (NOT gray, NOT mint green, no hood) and charcoal trousers, resting her rounded beige plush hand fondly near his arm. "
                "In the soft foreground lower-right, vivid Chinese-red big-headed plush tiger Qian Huhu turns slightly (showing her black '王', yellow forehead dots, chubby butter-yellow cheek and red black-tipped tail) chiming in eagerly. Warm sunlit lamp glow, ZERO text."
            ),
            "guardrails": "波波哥V0.1浓眉闭嘴笑+V0.2中蓝浅蓝藏蓝袖口羊绒衫；焙焙鸡V0.1黑短发细金框眼镜弯眼露齿笑+V0.2冰蓝半高领羊绒衫；全员毛绒布偶质感非真人。",
        },
        {
            "id": "S07",
            "title": "小太阳王抱抱热心出场大包大揽",
            "target_path": str(SHOTS_DIR / "S07.png"),
            "aspect_ratio": "16:9",
            "reference_images": ref_s07,
            "prompt": (
                f"{STYLE_PREFIX} Bright sunny medium three-shot on the cozy cream living room rug, strictly matching the THREE plush characters and exact relative sizes in the cast reference image. "
                "In the CENTER, Wang Baobao (王抱抱) — large chunky light warm tan uneven terry-pile plush dog with a VERY wide thick forward-protruding rounded-rectangular muzzle, HUGE horizontally-oval black matte fabric nose, "
                "small widely-spaced dark oval fabric eyes with low catchlights, long flat rounded floppy ears, open black mouth with a prominent broad long brick-red cloth tongue hanging straight down — "
                "beams like a warm little sun, affectionately resting one big black-tipped plush paw beside Xiao Maodou on the LEFT (smaller compact-faced closed-mouth light-tan terry puppy with vertical black nose and ONE clear waterdrop pendant on red cord resting back on his chest, zero glow) "
                "and his other big soft paw beside Qian Huhu on the RIGHT (vivid Chinese-red short velour big-headed plush tiger girl with black '王', two yellow forehead dots, chubby butter-yellow cheeks, two tiny white fangs, cheering brightly). "
                "Clear unmistakable dad-vs-son dog features (horizontal nose + red tongue vs vertical nose + closed smile + red-cord pendant), golden sunlit warmth, ZERO text."
            ),
            "guardrails": "王抱抱横大黑鼻+宽厚大口鼻+宽长红舌；小毛斗竖大黑鼻+闭嘴紧凑脸+红绳唯一水滴在胸前；钱虎虎红短绒大圆头奶黄胖颊。",
        },
        {
            "id": "S08",
            "title": "puffin 干脆利落一句问住",
            "target_path": str(SHOTS_DIR / "S08.png"),
            "aspect_ratio": "16:9",
            "reference_images": ref_s08,
            "prompt": (
                f"{STYLE_PREFIX} Crisp expressive three-quarter medium close-up strictly matching mother puffin in the reference image, standing on the soft cream living room rug beside the sofa edge. "
                "puffin is an upright vertically-elongated black-and-offwhite cuddly soft plush puffin with rounded black crown and back, broad off-white cheeks, black neck collar, off-white oval belly, "
                "TWO LONG flat black drooping plush wings, bright orange soft fabric feet with three rounded stitched toe lobes, "
                "HUGE deep bulbous rounded closed three-color plush bill (massive bright RED rounded convex front half, vivid YELLOW vertical band, LIGHT GRAY rear side panel with an upward-pointing triangle entering the yellow band, closed horizontal seam), "
                "and lateral glossy black pupil eyes with a distinct TURQUOISE / BLUE-GREEN iris ring. "
                "She leans slightly forward in three-quarter profile, raising one long flat black plush wing briskly in an assertive yet warm questioning gesture. "
                "ABSOLUTE CRITICAL EYE CHECK: her turquoise-ringed eyes MUST look relaxed, clear, bright, and gentle — ZERO angry eyebrows, ZERO fierce glare, ZERO frown, ZERO clothes or apron! Warm golden lamp bokeh, ZERO text."
            ),
            "guardrails": "puffin蓝绿眼圈、红黄浅灰三色巨嘴、长黑翅、橙三瓣脚；侧脸目光绝对柔和放松，严禁加粗怒眉或凶狠眼神！",
        },

    ]

    batch2_shots = [
        # ---------------- BATCH 3B (S09 - S12, S14, S16, 6 bespoke shots) ----------------
        {
            "id": "S09",
            "title": "王抱抱心虚停半拍的憨萌反差",
            "target_path": str(SHOTS_DIR / "S09.png"),
            "aspect_ratio": "16:9",
            "reference_images": ref_s09,
            "prompt": (
                f"{STYLE_PREFIX} Heartwarming humorous medium two-shot on the cozy living room rug, strictly matching the TWO plush characters and exact relative sizes in the cast reference image. "
                "On the LEFT, Wang Baobao (王抱抱) — large chunky light warm tan uneven terry-pile plush dog keeping his FULL VERY wide thick rounded-rectangular muzzle, HUGE horizontally-oval black matte fabric nose, "
                "broad long hanging brick-red cloth tongue, and long flat floppy ears (CRITICAL: do NOT shrink his muzzle or nose!) — lowers and tilts his big furry head slightly, glancing sheepishly sideways with his small dark oval fabric eyes while resting his big black-tipped paws bashfully together. "
                "On the RIGHT, smaller upright black-and-offwhite plush mother puffin (distinct turquoise/blue-green eye ring, gentle fond relaxed smile gaze with ZERO angry brows, massive red-yellow-lightgray closed bill, long black drooping wings, orange three-lobed feet) tilts her head warmly with loving amusement. "
                "Authentic dad-larger-than-mom plush scale, cozy warm afternoon honey glow, ZERO text."
            ),
            "guardrails": "王抱抱保持完整宽厚大口鼻+大横黑鼻+长红舌绝不缩水；puffin蓝绿眼圈温柔含笑无怒眉。",
        },
        {
            "id": "S10",
            "title": "小小趴捧着小笔记乖巧献策",
            "target_path": str(SHOTS_DIR / "S10.png"),
            "aspect_ratio": "16:9",
            "reference_images": ref_s10,
            "prompt": (
                f"{STYLE_PREFIX} Tender warm close-up strictly matching Xiao Xiaopa in the reference image, sitting sweetly beside a low walnut tea table on the soft rug. "
                "Xiao Xiaopa is the tiniest, compact, plump rounded egg-shaped black-and-white soft fluffy plush baby puffin little sister (NOT tall like mother) with fluffy white cheeks, "
                "a DISTINCT NARROW BLACK NECK COLLAR LINE cleanly separating her white face from her fluffy white oval belly, short tucked flat black wings, tiny stubby rounded orange fabric feet, "
                "glossy round black pupil with a distinct BURNT-ORANGE / AMBER iris ring (CRITICAL: NEVER turquoise/blue-green!), and closed rounded wedge bill with WARM ORANGE front marked by TWO FINE YELLOW embroidered nested inverted-U curved pinstripe lines plus broad DARK CHARCOAL GRAY rear base (NEVER red front, NEVER wide yellow band). "
                "With her tiny black wings she earnestly holds a simple plain kraft-paper botanical notebook (minimal hand-drawn dried leaf sketch, ZERO garbled text), wearing NO doctor coat and NO stethoscope. "
                "Beside her on the low wood table sits a warm cream ceramic teapot emitting delicate curling steam wisps and a tiny wooden dish holding dried tangerine peel and golden osmanthus blossoms. Healing golden lamp glow, ZERO text."
            ),
            "guardrails": "小小趴橙褐眼圈（绝非蓝绿！）、橙嘴两条细黄倒U弧线+宽深灰嘴根、白脸下窄黑颈线、小巧圆润小橙脚；不穿医生白大褂、书页无乱码字。",
        },
        {
            "id": "S11",
            "title": "小小趴暖心夸赞，妹姑与小毛斗笑颜和好",
            "target_path": str(SHOTS_DIR / "S11.png"),
            "aspect_ratio": "16:9",
            "reference_images": ref_s11,
            "prompt": (
                f"{STYLE_PREFIX} Heartwarming medium three-shot on the cream living room rug, strictly matching the THREE plush characters and exact faithful relative sizes in the cast reference image. "
                "In the CENTER, tiny compact plump fluffy black-and-white baby puffin Xiao Xiaopa (小小趴 — burnt-orange eye rings, warm orange bill with two fine yellow curved pinstripes and dark charcoal base, distinct narrow black neck collar line, tiny orange feet, clearly much smaller than her aunt and brother) tilts her little head smiling gently. "
                "On the RIGHT, larger big-headed Chinese-red short velour plush tiger girl Qian Huhu (钱虎虎 — black '王', two yellow forehead dots, chubby butter-yellow cheeks, happy embroidered eyes, two tiny white fangs, wearing yellow tiger-face shoulder bag, gold satin round medallion beside her) beams happily while extending a bright colorful paper-wrapped fruit candy toward Xiao Maodou. "
                "On the LEFT, compact-faced light-tan terry-pile plush puppy Xiao Maodou (小毛斗 — plump rounded cheeks, vertical black nose, closed thin stitched smile, thin red cord with ONE clear transparent waterdrop pendant resting neatly on his chest, zero glow) smiles happily while handing his dried tangerine peel gently toward little sister Xiao Xiaopa. Warm afternoon sunlight, joyful harmony, ZERO text."
            ),
            "guardrails": "严格体现小小趴娇小体量+橙褐眼圈橙灰黄线嘴+窄黑颈线；钱虎虎中国红大圆头两颗小虎牙；小毛斗紧凑圆脸闭嘴唯一透明水滴在胸前。",
        },
        {
            "id": "S12",
            "title": "暖灯下的陈皮茶香与奶奶的温柔招手",
            "target_path": str(SHOTS_DIR / "S12.png"),
            "aspect_ratio": "16:9",
            "reference_images": ref_s12,
            "prompt": (
                f"{STYLE_PREFIX} Cozy golden early-evening medium wide shot of the warm-lit living room, strictly matching the FOUR plush characters and exact relative scales in the cast reference image. "
                "On the plush ivory knit sofa under the glowing cream-yellow floor lamp (right side): handmade humanoid plush doll Bobo Ge (波波哥 — black side-parted short hair, thick dark brows, closed stitched smile, cornflower-blue torso/sky-blue sleeves/dark navy cuffs cashmere crewneck, charcoal trousers) sits warmly smiling, "
                "while beside him handmade humanoid plush doll Beibei Ji (焙焙鸡 — chin-length black bob hair, delicate champagne-gold round wire glasses, warm crescent smiling eyes and stitched tooth-band smile, icy powder-blue vertical-rib half-high mock turtleneck cashmere sweater, charcoal trousers, cream cloth shoes) scoots kindly to make extra room and beckons gently forward with one soft beige mitten hand. "
                "In front on the left beside the low wooden tea table with steaming miniature ceramic teacups, chunky light-tan terry plush dog Wang Baobao (wide muzzle, horizontal black nose, long brick-red tongue) and smaller upright black-and-white plush puffin (turquoise eye ring, gentle warm gaze, huge red-yellow-lightgray closed bill, long black wings) turn smiling warmly toward the sofa. Rich honey lamplight, ZERO text."
            ),
            "guardrails": "波波哥/焙焙鸡严格V0.1脸+V0.2羊绒衫毛绒布偶；王抱抱宽口鼻横黑鼻长红舌；puffin蓝绿眼圈柔和带笑。",
        },
        {
            "id": "S14",
            "title": "夜深暖灯与安静依偎的绒绒们",
            "target_path": str(SHOTS_DIR / "S14.png"),
            "aspect_ratio": "16:9",
            "reference_images": ref_s14,
            "prompt": (
                f"{STYLE_PREFIX} Quiet deeply peaceful late-night living room scene lit only by a soft dim amber night-lamp glow, strictly matching the TWO plush dogs and exact dad-vs-son distinction in the cast reference image. "
                "In the cozy foreground nestled naturally against knit blankets and sofa cushions in relaxed stuffed-toy resting poses (keep their authentic original plush faces rather than invented closed-eye faces!): "
                "on the LEFT, large chunky light-tan terry plush dog Wang Baobao leans softly while clearly retaining ALL his signature features — VERY wide thick rounded-rectangular muzzle, HUGE horizontally-oval black matte fabric nose, small widely-spaced dark oval fabric eyes with tiny low catchlights, long flat floppy ears, open black mouth with broad long brick-red cloth tongue hanging naturally, and black paw tips; "
                "snuggled warmly on his RIGHT, slightly smaller Xiao Maodou with his COMPACT plump full cheeks and rounded lower jaw (NOT elongated), large VERTICALLY-oval black fabric nose, closed thin black stitched double-arc smile line (ZERO tongue), small dark fabric eyes, and long flat floppy ears. "
                "CRITICAL: Xiao Maodou's thin red cord with EXACTLY ONE plain transparent clear waterdrop pendant rests completely naturally against his tan terry plush chest — ordinary quiet glass reflection only, ZERO glow, ZERO magic light, ZERO beams! "
                "In the upper background, parted sheer white curtains open onto a large window revealing a tranquil deep midnight-blue starry night sky and soft evening clouds. Hushed comforting serenity, ZERO text."
            ),
            "guardrails": "夜深安睡静谧镜头（关口A审核补强）：王抱抱完整保留宽厚大口鼻+偏横大黑鼻+小深布眼+宽长砖红垂舌；小毛斗紧凑圆颊+偏竖大黑鼻+闭嘴细线+胸前唯一无光透明水滴！",
        },
        {
            "id": "S16",
            "title": "星辰轻眨与永恒的暖灯余韵（纯空镜尾声）",
            "target_path": str(SHOTS_DIR / "S16.png"),
            "aspect_ratio": "16:9",
            "reference_images": ref_s16,
            "prompt": (
                f"{STYLE_PREFIX} Vast serene wide starry heavens epilogue seen from even higher above soft wool-felt twilight clouds. "
                "A tranquil infinite deep midnight-blue sky filled with tiny soft stars, with ONE especially warm, tender starlight-gold star shining gently high in the upper-center sky with a soft comforting halo like a quiet loving smile watching from afar. "
                "Far below the soft misty indigo-and-lavender felt clouds, a tiny steady dot of warm honey-amber lamplight glows quietly in the night like a forever-lit family home. "
                "Poetic timeless tenderness — PURE EMPTY SKY, ZERO human figures, ZERO ghosts or deities, ZERO magic beams, ZERO pendants, ZERO text."
            ),
            "guardrails": "纯星空云海诗意空镜；一颗温柔暖金主星高悬，云下一点微弱暖灯守候；零人物、零法阵、零吊坠、零文字。",
        },
    ]

    b1 = SCRIPTS_DIR / "render_shots_batch1.json"
    b2 = SCRIPTS_DIR / "render_shots_batch2.json"
    b1.write_text(json.dumps({"batch": "film_shots_3A_S02_to_S08", "items": batch1_shots}, ensure_ascii=False, indent=2), encoding="utf-8")
    b2.write_text(json.dumps({"batch": "film_shots_3B_S09_to_S16", "items": batch2_shots}, ensure_ascii=False, indent=2), encoding="utf-8")

    boards = sorted(BOARDS_DIR.glob("*.png"))
    print(f"Synced shared plates: {copied}")
    print(f"Generated {len(boards)} lightweight single-image cast boards / refs in {BOARDS_DIR}")
    print(f"Wrote {b1.name} ({len(batch1_shots)} shots) & {b2.name} ({len(batch2_shots)} shots)")
    return b1, b2


if __name__ == "__main__":
    build_manifests()
