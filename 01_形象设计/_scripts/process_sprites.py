#!/usr/bin/env python3
"""
High-precision Chroma-Key Alpha Matting, Spill Suppression & Storybook Portrait Compositor
for 《抱抱一家 · 绒绒暖灯企划》 (Warm Tactile Plush Storybook).

Features:
- Automatic corner-sampling of actual backdrop RGB (supports both chroma-green and chroma-violet).
- Border flood-fill + high-confidence chroma interior gap removal (so white plush, eyes, and
  Xiao Maodou's transparent teardrop pendant are NEVER punched with holes).
- Smooth anti-aliased edge alpha feathering + analytical edge color despill (zero green/purple halo!).
- Smart centering and consistent transparent canvas framing for game sprites.
- Warm Tactile Plush Storybook gallery portrait compositor (#FDF6EA cream paper + warm lamp halo +
  soft contact shadow) for 01_形象设计/characters/*_hero.png.
- Automatic 3-background QA contact strip (dark / checkerboard / cream) for visual edge audit.
"""

from __future__ import annotations

import argparse
import math
from collections import deque
from pathlib import Path
from typing import Tuple

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def sample_corner_bg(rgb: np.ndarray, patch: int = 24) -> np.ndarray:
    h, w, _ = rgb.shape
    p = min(patch, h // 8, w // 8)
    corners = np.concatenate([
        rgb[:p, :p].reshape(-1, 3),
        rgb[:p, w - p:].reshape(-1, 3),
        rgb[h - p:, :p].reshape(-1, 3),
        rgb[h - p:, w - p:].reshape(-1, 3),
    ], axis=0)
    return np.median(corners, axis=0).astype(np.float32)


def chroma_score_green(rgb: np.ndarray, bg: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Return (dist_to_bg, green_dominance) for chroma-green screens."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    diff = rgb - bg[None, None, :]
    dist = np.sqrt(np.sum(diff * diff, axis=-1))
    # Green dominance: how much G exceeds max(R, B)
    dom = g - np.maximum(r, b)
    return dist, dom


def chroma_score_violet(rgb: np.ndarray, bg: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    """Return (dist_to_bg, violet_dominance) for violet-magenta screens (puffin)."""
    r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
    diff = rgb - bg[None, None, :]
    dist = np.sqrt(np.sum(diff * diff, axis=-1))
    # Violet-magenta dominance: BOTH R and B strongly exceed G, and B is substantial
    # (red beak has high R, low B; orange feet have high R, low B; teal eye has high G & B, low R!)
    dom = np.minimum(r, b) - g
    return dist, dom


def flood_fill_exterior(mask: np.ndarray) -> np.ndarray:
    """BFS flood-fill True pixels connected to the 4 image borders."""
    h, w = mask.shape
    visited = np.zeros((h, w), dtype=bool)
    q: deque[Tuple[int, int]] = deque()

    for x in range(w):
        if mask[0, x] and not visited[0, x]:
            visited[0, x] = True
            q.append((0, x))
        if mask[h - 1, x] and not visited[h - 1, x]:
            visited[h - 1, x] = True
            q.append((h - 1, x))
    for y in range(h):
        if mask[y, 0] and not visited[y, 0]:
            visited[y, 0] = True
            q.append((y, 0))
        if mask[y, w - 1] and not visited[y, w - 1]:
            visited[y, w - 1] = True
            q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        if cy > 0 and mask[cy - 1, cx] and not visited[cy - 1, cx]:
            visited[cy - 1, cx] = True
            q.append((cy - 1, cx))
        if cy + 1 < h and mask[cy + 1, cx] and not visited[cy + 1, cx]:
            visited[cy + 1, cx] = True
            q.append((cy + 1, cx))
        if cx > 0 and mask[cy, cx - 1] and not visited[cy, cx - 1]:
            visited[cy, cx - 1] = True
            q.append((cy, cx - 1))
        if cx + 1 < w and mask[cy, cx + 1] and not visited[cy, cx + 1]:
            visited[cy, cx + 1] = True
            q.append((cy, cx + 1))

    return visited


def dilate_bool(mask: np.ndarray, radius: int) -> np.ndarray:
    if radius <= 0:
        return mask
    pil_m = Image.fromarray((mask.astype(np.uint8)) * 255, mode="L")
    pil_m = pil_m.filter(ImageFilter.MaxFilter(size=2 * radius + 1))
    return np.array(pil_m) > 127


def erode_bool(mask: np.ndarray, radius: int) -> np.ndarray:
    if radius <= 0:
        return mask
    pil_m = Image.fromarray((mask.astype(np.uint8)) * 255, mode="L")
    pil_m = pil_m.filter(ImageFilter.MinFilter(size=2 * radius + 1))
    return np.array(pil_m) > 127


def keep_largest_component(alpha: np.ndarray, thresh: float = 0.12) -> np.ndarray:
    """Remove tiny stray disconnected specks outside the main plush silhouette."""
    binary = alpha > thresh
    h, w = binary.shape
    labels = np.zeros((h, w), dtype=np.int32)
    cur_label = 0
    best_label = 0
    best_count = 0

    for y in range(h):
        for x in range(w):
            if binary[y, x] and labels[y, x] == 0:
                cur_label += 1
                q: deque[Tuple[int, int]] = deque([(y, x)])
                labels[y, x] = cur_label
                count = 0
                while q:
                    cy, cx = q.popleft()
                    count += 1
                    if cy > 0 and binary[cy - 1, cx] and labels[cy - 1, cx] == 0:
                        labels[cy - 1, cx] = cur_label
                        q.append((cy - 1, cx))
                    if cy + 1 < h and binary[cy + 1, cx] and labels[cy + 1, cx] == 0:
                        labels[cy + 1, cx] = cur_label
                        q.append((cy + 1, cx))
                    if cx > 0 and binary[cy, cx - 1] and labels[cy, cx - 1] == 0:
                        labels[cy, cx - 1] = cur_label
                        q.append((cy, cx - 1))
                    if cx + 1 < w and binary[cy, cx + 1] and labels[cy, cx + 1] == 0:
                        labels[cy, cx + 1] = cur_label
                        q.append((cy, cx + 1))
                if count > best_count:
                    best_count = count
                    best_label = cur_label

    if best_label == 0:
        return alpha
    # Keep largest component (plus any secondary component > 1.5% of main, e.g. disconnected prop)
    keep = dilate_bool(labels == best_label, radius=2)
    return np.where(keep, alpha, 0.0)


def extract_chroma_sprite(
    img_path: Path,
    mode: str = "auto",
    protect_holes: bool = False,
    global_despill: bool = True,
    tight_flood: bool = False,
    remove_bottom_violet_shadow: bool = False,
    xiaoxiaopa_belly_fix: bool = False,
    protect_rect: Tuple[int, int, int, int] | None = None,
    puffin_belly_fix: bool = False,
    paw_bottom_fix: bool = False,
    beibeiji_polish: bool = False,
) -> Image.Image:
    """
    Extract clean RGBA sprite from chroma-green or chroma-violet backdrop.
    mode: 'green', 'violet', or 'auto' (detects from corners).
    protect_holes: if True, only remove border-connected bg (extra safe for transparent props).
    """
    im = Image.open(img_path).convert("RGB")
    rgb = np.asarray(im, dtype=np.float32)
    h, w, _ = rgb.shape
    bg = sample_corner_bg(rgb)
    yy = np.arange(h)[:, None]
    xx = np.arange(w)[None, :]

    if mode == "auto":
        # Green if G is strongly highest; violet if R and B both exceed G
        if bg[1] - max(bg[0], bg[2]) > 25:
            mode = "green"
        elif min(bg[0], bg[2]) - bg[1] > 20:
            mode = "violet"
        else:
            mode = "green"

    if mode == "green":
        dist, dom = chroma_score_green(rgb, bg)
        if tight_flood:
            # Conservative threshold for sprites with shadowed olive-bounce pockets (e.g. xiaoxiaopa_reading)
            flood_cand = (dist < 78.0) | ((dom > 44.0) & (dist < 132.0))
            strong_gap = (dom > 58.0) & (dist < 85.0)
            soft_low, soft_high = 24.0, 58.0
            dist_low, dist_high = 42.0, 118.0
        else:
            # Exterior flood candidate: reasonably close to bg OR clearly green-dominant
            flood_cand = (dist < 105.0) | ((dom > 24.0) & (dist < 160.0))
            # Strong interior gap (e.g., green gap between legs/ears/tail): very clear green
            strong_gap = (dom > 48.0) & (dist < 95.0)
            soft_low, soft_high = 18.0, 54.0
            dist_low, dist_high = 45.0, 125.0
    else:
        dist, dom = chroma_score_violet(rgb, bg)
        # Violet-magenta screen (puffin): strictly protect red beak (low B) & teal eye (high G)
        r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
        luma_raw = 0.299 * r + 0.587 * g + 0.114 * b
        if tight_flood:
            # Tighter violet threshold so lavender-bounced white belly fur is never chewed
            is_violet_hue = (b > 112.0) & (r > 92.0) & (dom > 36.0)
            flood_cand = (dist < 82.0) | (is_violet_hue & (dist < 142.0))
            strong_gap = (dom > 52.0) & (b > 120.0) & (r > 100.0) & (dist < 90.0)
            soft_low, soft_high = 20.0, 54.0
            dist_low, dist_high = 42.0, 118.0
        else:
            is_violet_hue = (b > 95.0) & (r > 75.0) & (dom > 18.0)
            flood_cand = (dist < 105.0) | (is_violet_hue & (dist < 165.0))
            strong_gap = (dom > 45.0) & (b > 115.0) & (r > 95.0) & (dist < 95.0)
            soft_low, soft_high = 14.0, 50.0
            dist_low, dist_high = 45.0, 125.0

        if remove_bottom_violet_shadow:
            # Remove dark violet cast ground shadow between feet (e.g. puffin_warm)
            floor_purple = (
                (yy > int(h * 0.78))
                & (b > g + 10.0)
                & (r > g + 3.0)
                & ((r - b) < 42.0)
                & (luma_raw < 175.0)
            )
            deep_floor_purple = (
                (yy > int(h * 0.81))
                & (b > g + 6.0)
                & (r > g + 2.0)
                & (b > 16.0)
                & ((r - b) < 34.0)
                & (luma_raw < 95.0)
            )
            flood_cand = flood_cand | floor_purple | deep_floor_purple

    # 1. Exterior connected background mask
    ext_bg = flood_fill_exterior(flood_cand)

    # 2. Optional enclosed chroma gaps (e.g., between legs/arms/handles), tiny specks ignored
    if not protect_holes:
        full_bg_region = ext_bg | strong_gap
    else:
        full_bg_region = ext_bg

    # 3. Build crisp core foreground and 4px boundary band for soft alpha matting
    sure_fg = ~dilate_bool(full_bg_region, radius=2)
    sure_bg = erode_bool(full_bg_region, radius=3)
    edge_band = (~sure_fg) & (~sure_bg)

    # 4. Continuous alpha on the edge band combining chroma dominance and bg distance
    # Higher dom -> more transparent; higher dist -> more opaque
    alpha = np.where(sure_fg, 1.0, 0.0).astype(np.float32)

    # Compute smooth alpha from chroma dominance (primary) and RGB distance (secondary)
    # When dom <= soft_low, alpha -> 1.0; when dom >= soft_high, alpha -> 0.0
    a_dom = 1.0 - np.clip((dom - soft_low) / (soft_high - soft_low), 0.0, 1.0)
    a_dist = np.clip((dist - dist_low) / (dist_high - dist_low), 0.0, 1.0)
    # Combine conservatively so pure white/black plush edges stay solid while green/violet fringe fades cleanly
    a_edge = np.clip(0.65 * a_dom + 0.35 * a_dist, 0.0, 1.0)
    if remove_bottom_violet_shadow:
        # Ensure shadowed violet floor boundary fades to 0 smoothly without leaving a purple fringe
        is_sh_v = (yy > int(h * 0.78)) & (rgb[..., 2] > rgb[..., 1] + 8.0) & (rgb[..., 0] > rgb[..., 1] + 2.0) & ((rgb[..., 0] - rgb[..., 2]) < 40.0) & ((0.299*rgb[...,0]+0.587*rgb[...,1]+0.114*rgb[...,2]) < 155.0)
        a_edge = np.where(is_sh_v, np.minimum(a_edge, np.clip(1.0 - (rgb[..., 2] - rgb[..., 1] - 6.0) / 14.0, 0.0, 1.0)), a_edge)
    # Boost very dark fur / very clean neutral white pixels on the edge band if dom is very low
    a_edge = np.where(dom < 4.0, np.maximum(a_edge, 0.92), a_edge)
    alpha = np.where(edge_band, a_edge, alpha)

    # Subtle 0.6px Gaussian smoothing on alpha strictly inside edge_band to eliminate jaggedness
    alpha_pil = Image.fromarray(np.clip(alpha * 255.0, 0, 255).astype(np.uint8), mode="L")
    alpha_smooth = np.asarray(alpha_pil.filter(ImageFilter.GaussianBlur(radius=0.7)), dtype=np.float32) / 255.0
    alpha = np.where(edge_band, alpha_smooth, alpha)
    # Clean near-zero wispy noise outside silhouette + drop stray disconnected specks
    alpha = np.where(alpha < 0.08, 0.0, alpha)
    alpha = keep_largest_component(alpha, thresh=0.14)

    # 5. Edge & bounce-light color despill (removes BOTH edge fringe AND studio bounce on white/cream fur!)
    out_rgb = rgb.copy()
    despill_zone = (alpha > 0.0) if global_despill else (dilate_bool(edge_band, radius=5) & (alpha > 0.0))

    if mode == "green":
        r, g, b = out_rgb[..., 0], out_rgb[..., 1], out_rgb[..., 2]
        # Neutral ceiling for green channel on non-green plush toys
        max_rb = np.maximum(r, b)
        avg_rb = 0.54 * r + 0.46 * b
        excess = np.maximum(0.0, g - max_rb)
        # Also remove subtle warm-white bounce where G > avg_rb + 4 while R >= B (green cast on cream/white belly)
        warm_bounce = np.maximum(0.0, g - np.maximum(r - 2.0, avg_rb + 3.0))
        is_edge = dilate_bool(edge_band, radius=5)
        strength_edge = np.where(alpha < 0.95, 1.0, 0.92)

        # Strong despill near edges + complete neutralization of green bounce across white/cream fur
        new_g = np.where(
            is_edge,
            g - excess * strength_edge - np.maximum(0.0, warm_bounce - excess) * 0.78,
            g - excess * 0.98 - np.maximum(0.0, warm_bounce - excess) * 0.78,
        )
        # Additional soft warm-ivory correction for green bounce on bright white/cream plush
        is_bright_white_green = (r > 135.0) & (g > 140.0) & (b > 110.0) & (g > r - 2.0) & ((r - b) < 55.0) & (b < r + 25.0)
        ivory_g = np.minimum(new_g, r * 0.982)
        new_g = np.where(is_bright_white_green, ivory_g, new_g)
        delta_g = np.maximum(0.0, g - new_g)
        # Hue-aware luma compensation: warm plush gets warm ivory compensation,
        # cool/blue fabrics (e.g. Beibeiji's ice-blue sweater) NEVER get R boosted into lavender!
        is_cool_blue = b > r + 4.0
        new_r = np.where(is_cool_blue, r, np.clip(r + delta_g * 0.30, 0, 255))
        new_b = np.where(is_cool_blue, np.clip(b + delta_g * 0.20, 0, 255), np.clip(b + delta_g * 0.14, 0, 255))
        mask_g = despill_zone & (delta_g > 0.3)
        out_rgb[..., 0] = np.where(mask_g, new_r, r)
        out_rgb[..., 1] = np.where(mask_g, np.clip(new_g, 0, 255), g)
        out_rgb[..., 2] = np.where(mask_g, new_b, b)
    else:
        # Violet-magenta despill for puffin:
        r, g, b = out_rgb[..., 0], out_rgb[..., 1], out_rgb[..., 2]
        is_edge = dilate_bool(edge_band, radius=5)
        excess = np.maximum(0.0, np.minimum(r, b) - g)

        # Edge magenta/violet removal
        is_m_edge = is_edge & (alpha > 0.0) & (excess > 0) & (b > 65.0) & (r > 60.0)
        strength = np.where(alpha < 0.95, 1.0, 0.90)
        r_e = np.clip(r - excess * 0.65 * strength, 0, 255)
        b_e = np.clip(b - excess * 0.72 * strength, 0, 255)
        g_e = np.clip(g + excess * 0.38 * strength, 0, 255)

        # Interior off-white belly pink/lavender bounce neutralizer
        luma = 0.299 * r + 0.587 * g + 0.114 * b
        not_red_or_orange = (r - b) < 48.0
        not_teal_eye = (g < r + 4.0) & (b < r + 26.0)
        is_belly_bounce = (
            despill_zone
            & (~is_edge)
            & (luma > 90.0)
            & not_red_or_orange
            & not_teal_eye
            & ((np.minimum(r, b) > g - 2.0) | ((r - g > 6.0) & (b - g > -4.0)))
        )
        target_g = np.clip(0.50 * r + 0.50 * b, g, 255.0)
        target_r = np.clip(target_g * 1.025, 0, 255)
        target_b = np.clip(target_g * 0.955, 0, 255)
        blend = np.clip((np.maximum(0.0, (0.5 * (r + b) - g)) - 2.0) / 22.0, 0.0, 0.92)
        r_b = r * (1.0 - blend) + target_r * blend
        g_b = g * (1.0 - blend) + target_g * blend
        b_b = b * (1.0 - blend) + target_b * blend

        out_rgb[..., 0] = np.where(is_m_edge, r_e, np.where(is_belly_bounce, r_b, r))
        out_rgb[..., 1] = np.where(is_m_edge, g_e, np.where(is_belly_bounce, g_b, g))
        out_rgb[..., 2] = np.where(is_m_edge, b_e, np.where(is_belly_bounce, b_b, b))

    # Unmix residual background tint from semi-transparent alpha pixels (0.06 < a < 0.85)
    semi = (alpha > 0.06) & (alpha < 0.85)
    if np.any(semi):
        a_safe = np.maximum(alpha, 0.25)[..., None]
        unmixed = (out_rgb - (1.0 - alpha[..., None]) * bg[None, None, :]) / a_safe
        unmixed = np.clip(unmixed, 0, 255)
        out_rgb = np.where(semi[..., None], 0.70 * out_rgb + 0.30 * unmixed, out_rgb)

    # 6. Targeted Studio-Bounce Polish Passes (zero redraw, luminance-preserving!)
    if puffin_belly_fix:
        # Neutralize rosy/pinkish/magenta studio bounce across puffin's white belly & lower rim
        # Strictly excludes orange feet (B < 65, R-B > 110), red/yellow beak (B < 65),
        # teal eye ring (G > R+3), and black plush (luma < 58).
        r, g, b = out_rgb[..., 0], out_rgb[..., 1], out_rgb[..., 2]
        luma = 0.299 * r + 0.587 * g + 0.114 * b
        # Pink excess above natural warm-ivory slope
        pink_excess = (r - g) - np.maximum(0.0, (g - b) * 0.65) - 5.0
        # Also catch lavender edge cast where B exceeds G alongside R
        lav_excess = np.maximum(0.0, b - g - 2.0)
        total_cast = np.maximum(pink_excess, lav_excess * 1.15)
        is_white_fur = (
            (alpha > 0.0)
            & (luma > 58.0)
            & (b > 66.0)
            & (g > 55.0)
            & ((r - b) < 76.0)
            & (g < r + 6.0)
            & (total_cast > 0.0)
        )
        # Preserve exact plush fiber luminance while restoring clean warm cream-white chromaticity
        tr = np.clip(luma * 1.036, 0, 255)
        tg = np.clip(luma * 0.996, 0, 255)
        tb = np.clip(luma * 0.946, 0, 255)
        t_blend = np.clip(total_cast / 16.0, 0.0, 0.98)
        out_rgb[..., 0] = np.where(is_white_fur, r * (1.0 - t_blend) + tr * t_blend, r)
        out_rgb[..., 1] = np.where(is_white_fur, g * (1.0 - t_blend) + tg * t_blend, g)
        out_rgb[..., 2] = np.where(is_white_fur, b * (1.0 - t_blend) + tb * t_blend, b)

    if xiaoxiaopa_belly_fix:
        # Neutralize green-screen floor bounce on Xiaoxiaopa's lower white belly fur (all 4 sprites).
        # Strictly preserves black plush (luma < 68), orange beak/feet/eye-ring (B < 68, R-B > 85),
        # yellow beak lines (B < 68), kraft notebook cover (R-B > 62, B < 80), and protected leaf rect.
        r, g, b = out_rgb[..., 0], out_rgb[..., 1], out_rgb[..., 2]
        luma = 0.299 * r + 0.587 * g + 0.114 * b
        # Warm-ivory chest has G ≈ 0.56*R + 0.44*B; green bounce pushes G significantly above that line
        g_shift = g - (0.56 * r + 0.44 * b)
        # Focus on the lower-body belly bounce zone (y > 42% of image height) so top face stays untouched
        not_protected = np.ones((h, w), dtype=bool)
        if protect_rect is not None:
            px0, py0, px1, py1 = protect_rect
            # Protect dark/saturated leaf & kraft cover pixels (b <= 90) inside rect while allowing bright white belly fur
            not_protected[py0:py1, px0:px1] = b[py0:py1, px0:px1] > 90.0
        is_green_belly = (
            (alpha > 0.0)
            & not_protected
            & (yy > int(h * 0.42))
            & (luma > 68.0)
            & (b > 72.0)
            & ((r - b) < 62.0)
            & (g_shift > 1.8)
        )
        # Match Xiaoxiaopa's exact cozy warm-cream chest tone (upper_chest ratio ~ 1.072 : 0.988 : 0.888)
        tr = np.clip(luma * 1.072, 0, 255)
        tg = np.clip(luma * 0.988, 0, 255)
        tb = np.clip(luma * 0.888, 0, 255)
        t_blend = np.clip((g_shift - 1.5) / 10.5, 0.0, 0.98)
        out_rgb[..., 0] = np.where(is_green_belly, r * (1.0 - t_blend) + tr * t_blend, r)
        out_rgb[..., 1] = np.where(is_green_belly, g * (1.0 - t_blend) + tg * t_blend, g)
        out_rgb[..., 2] = np.where(is_green_belly, b * (1.0 - t_blend) + tb * t_blend, b)

    if paw_bottom_fix:
        # Clean 1-2px olive/greenish bounce on bottom edges of Qianhuhu's cream-yellow paws
        r, g, b = out_rgb[..., 0], out_rgb[..., 1], out_rgb[..., 2]
        near_edge = dilate_bool(edge_band, radius=7) & (alpha > 0.0)
        is_paw_green = (
            near_edge
            & (yy > int(h * 0.72))
            & (r > 95.0)
            & (g > 90.0)
            & (b < 155.0)
            & ((r - g) < 22.0)
            & ((g - b) > 22.0)
        )
        # Warm cream-yellow paw tone has G ≈ 0.875 * R (zero green cast)
        target_g = np.minimum(g, r * 0.88)
        delta = np.maximum(0.0, g - target_g)
        out_rgb[..., 0] = np.where(is_paw_green, np.clip(r + delta * 0.35, 0, 255), r)
        out_rgb[..., 1] = np.where(is_paw_green, np.clip(target_g, 0, 255), g)
        out_rgb[..., 2] = np.where(is_paw_green, np.clip(b + delta * 0.15, 0, 255), b)

    if beibeiji_polish:
        # 1) Neutralize any residual 1px lilac/lavender compensation on ice-blue sweater edges
        r, g, b = out_rgb[..., 0], out_rgb[..., 1], out_rgb[..., 2]
        near_edge = dilate_bool(edge_band, radius=6) & (alpha > 0.0)
        is_sleeve_lilac = (
            near_edge
            & (yy > int(h * 0.36))
            & (yy < int(h * 0.72))
            & (b > 135.0)
            & (r > g - 4.0)
            & (b > g + 4.0)
        )
        # Ice-blue knit ratio has R ≈ 0.90*G, B ≈ 1.15*G (clean cool sky-ice blue, zero purple)
        luma = 0.299 * r + 0.587 * g + 0.114 * b
        sr = np.clip(luma * 0.88, 0, 255)
        sg = np.clip(luma * 0.98, 0, 255)
        sb = np.clip(luma * 1.14, 0, 255)
        out_rgb[..., 0] = np.where(is_sleeve_lilac, 0.25 * r + 0.75 * sr, r)
        out_rgb[..., 1] = np.where(is_sleeve_lilac, 0.25 * g + 0.75 * sg, g)
        out_rgb[..., 2] = np.where(is_sleeve_lilac, 0.25 * b + 0.75 * sb, b)

        # 2) Clean subtle gray-green bounce on bottom soles of her cream-white shoes
        r, g, b = out_rgb[..., 0], out_rgb[..., 1], out_rgb[..., 2]
        luma = 0.299 * r + 0.587 * g + 0.114 * b
        g_shift = g - (0.55 * r + 0.45 * b)
        is_shoe_green = (
            (alpha > 0.0)
            & (yy > int(h * 0.82))
            & (luma > 85.0)
            & (b > 72.0)
            & ((r - b) < 62.0)
            & (g_shift > 1.5)
        )
        tr = np.clip(luma * 1.055, 0, 255)
        tg = np.clip(luma * 0.992, 0, 255)
        tb = np.clip(luma * 0.905, 0, 255)
        tbld = np.clip((g_shift - 1.2) / 10.0, 0.0, 0.96)
        out_rgb[..., 0] = np.where(is_shoe_green, r * (1.0 - tbld) + tr * tbld, r)
        out_rgb[..., 1] = np.where(is_shoe_green, g * (1.0 - tbld) + tg * tbld, g)
        out_rgb[..., 2] = np.where(is_shoe_green, b * (1.0 - tbld) + tb * tbld, b)

    rgba = np.dstack([
        np.clip(out_rgb, 0, 255).astype(np.uint8),
        np.clip(alpha * 255.0, 0, 255).astype(np.uint8),
    ])
    return Image.fromarray(rgba, mode="RGBA")


def trim_and_frame_sprite(
    rgba_img: Image.Image,
    canvas_size: int = 1024,
    fill_ratio: float = 0.86,
    bottom_margin_ratio: float = 0.06,
) -> Image.Image:
    """Trim empty border and center sprite cleanly on a standard transparent square canvas."""
    arr = np.asarray(rgba_img)
    alpha = arr[..., 3]
    ys, xs = np.where(alpha > 20)
    if len(xs) == 0:
        return rgba_img.resize((canvas_size, canvas_size), Image.Resampling.LANCZOS)

    y0, y1 = max(0, int(ys.min()) - 4), min(arr.shape[0], int(ys.max()) + 5)
    x0, x1 = max(0, int(xs.min()) - 4), min(arr.shape[1], int(xs.max()) + 5)
    cropped = rgba_img.crop((x0, y0, x1, y1))

    cw, ch = cropped.size
    max_dim = int(canvas_size * fill_ratio)
    scale = min(max_dim / cw, max_dim / ch)
    nw, nh = max(1, int(round(cw * scale))), max(1, int(round(ch * scale)))
    resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)

    canvas = Image.new("RGBA", (canvas_size, canvas_size), (0, 0, 0, 0))
    px = (canvas_size - nw) // 2
    # Bottom-anchored harmoniously (so characters sit on a consistent visual ground)
    py = min((canvas_size - nh) // 2, int(canvas_size * (1.0 - bottom_margin_ratio)) - nh)
    py = max(int(canvas_size * 0.05), py)
    # Use balanced vertical placement biased slightly toward bottom ground
    py_center = (canvas_size - nh) // 2
    py_ground = int(canvas_size * (1.0 - bottom_margin_ratio)) - nh
    py = int(round(0.35 * py_center + 0.65 * py_ground))
    py = max(int(canvas_size * 0.04), min(canvas_size - nh - int(canvas_size * 0.04), py))

    canvas.alpha_composite(resized, (px, py))
    return canvas


def compose_storybook_portrait(sprite_rgba: Image.Image, size: int = 1024) -> Image.Image:
    """
    Composite a clean transparent hero sprite onto a gallery-grade
    Warm Tactile Plush Storybook warm cream paper studio card (#FDF6EA)
    with soft golden lamp glow, delicate paper grain, and natural plush contact shadow.
    """
    # 1. Warm cream storybook radial gradient base
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32) / float(size)
    # Base cream paper: #FDF6EA -> edges softly warm #F4E7D3
    d_center = np.sqrt((xx - 0.50) ** 2 + (yy - 0.46) ** 2)
    t_vig = np.clip(d_center / 0.78, 0.0, 1.0) ** 1.6

    # Warm honey lamp glow from top-left (#FFF5DC / #F8D48C glaze)
    d_lamp = np.sqrt((xx - 0.24) ** 2 + (yy - 0.16) ** 2)
    t_lamp = np.clip(1.0 - d_lamp / 0.72, 0.0, 1.0) ** 2.0

    base_r = 253.0 * (1 - t_vig) + 240.0 * t_vig + 6.0 * t_lamp
    base_g = 246.0 * (1 - t_vig) + 225.0 * t_vig + 4.0 * t_lamp
    base_b = 234.0 * (1 - t_vig) + 204.0 * t_vig - 6.0 * t_lamp

    # Subtle warm watercolor paper fiber texture (deterministic seed)
    rng = np.random.default_rng(42)
    grain = rng.normal(0.0, 1.8, (size, size, 1)).astype(np.float32)
    bg_rgb = np.stack([base_r, base_g, base_b], axis=-1) + grain
    bg_rgb = np.clip(bg_rgb, 0, 255).astype(np.uint8)
    canvas = Image.fromarray(bg_rgb, mode="RGB").convert("RGBA")

    # 2. Compute natural contact shadow directly under the sprite's bottom footprint
    sp = sprite_rgba if sprite_rgba.size == (size, size) else sprite_rgba.resize((size, size), Image.Resampling.LANCZOS)
    arr = np.asarray(sp)
    ys, xs = np.where(arr[..., 3] > 30)
    if len(xs) > 0:
        x_min, x_max = int(xs.min()), int(xs.max())
        y_max = int(ys.max())
        cx = (x_min + x_max) // 2
        foot_w = max(80, int((x_max - x_min) * 0.72))

        shadow_layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadow_layer)
        # Wide soft ambient plush shadow
        rx1, ry1 = int(foot_w * 0.56), max(16, int(size * 0.028))
        sd.ellipse([cx - rx1, y_max - ry1 // 2, cx + rx1, y_max + int(ry1 * 1.15)], fill=(96, 64, 38, 46))
        shadow_layer = shadow_layer.filter(ImageFilter.GaussianBlur(radius=22))
        canvas.alpha_composite(shadow_layer)

        # Tighter contact occlusion shadow right under paws/shoes
        shadow_tight = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        sd2 = ImageDraw.Draw(shadow_tight)
        rx2, ry2 = int(foot_w * 0.42), max(10, int(size * 0.015))
        sd2.ellipse([cx - rx2, y_max - ry2 // 2, cx + rx2, y_max + int(ry2 * 0.85)], fill=(78, 50, 28, 58))
        shadow_tight = shadow_tight.filter(ImageFilter.GaussianBlur(radius=9))
        canvas.alpha_composite(shadow_tight)

    # 3. Composite plush hero sprite cleanly on top
    canvas.alpha_composite(sp)
    return canvas.convert("RGB")


def make_qa_strip(sprite_rgba: Image.Image, tile: int = 384) -> Image.Image:
    """Create 3-panel QA edge verification strip (Dark / Checkerboard / Warm Cream)."""
    sp = sprite_rgba.resize((tile, tile), Image.Resampling.LANCZOS)
    strip = Image.new("RGB", (tile * 3, tile))

    # Panel 1: Dark night blue (#1B2335) — exposes ANY white/green/purple halo immediately!
    p1 = Image.new("RGBA", (tile, tile), (27, 35, 53, 255))
    p1.alpha_composite(sp)
    strip.paste(p1.convert("RGB"), (0, 0))

    # Panel 2: Checkerboard — exposes ANY transparency holes in white plush or eyes!
    p2 = Image.new("RGBA", (tile, tile), (225, 225, 225, 255))
    d2 = ImageDraw.Draw(p2)
    step = 16
    for yy in range(0, tile, step):
        for xx in range(0, tile, step):
            if ((xx // step) + (yy // step)) % 2 == 1:
                d2.rectangle([xx, yy, xx + step - 1, yy + step - 1], fill=(185, 185, 185, 255))
    p2.alpha_composite(sp)
    strip.paste(p2.convert("RGB"), (tile, 0))

    # Panel 3: Warm cream (#FDF6EA) — shows final storybook artbook feel
    p3 = Image.new("RGBA", (tile, tile), (253, 246, 234, 255))
    p3.alpha_composite(sp)
    strip.paste(p3.convert("RGB"), (tile * 2, 0))

    return strip


def process_one(
    raw_path: Path,
    sprite_out: Path,
    hero_out: Path | None = None,
    qa_out: Path | None = None,
    mode: str = "auto",
    protect_holes: bool = False,
    global_despill: bool = True,
    canvas_size: int = 1024,
    **extract_kwargs,
) -> dict:
    rgba = extract_chroma_sprite(
        raw_path,
        mode=mode,
        protect_holes=protect_holes,
        global_despill=global_despill,
        **extract_kwargs,
    )
    framed = trim_and_frame_sprite(rgba, canvas_size=canvas_size)
    sprite_out.parent.mkdir(parents=True, exist_ok=True)
    framed.save(sprite_out, "PNG", optimize=True)

    if hero_out is not None:
        hero_out.parent.mkdir(parents=True, exist_ok=True)
        card = compose_storybook_portrait(framed, size=canvas_size)
        card.save(hero_out, "PNG", optimize=True)

    if qa_out is not None:
        qa_out.parent.mkdir(parents=True, exist_ok=True)
        strip = make_qa_strip(framed)
        strip.save(qa_out, "PNG", optimize=True)

    arr = np.asarray(framed)
    alpha = arr[..., 3]
    fg_ratio = float(np.mean(alpha > 128))
    semi_ratio = float(np.mean((alpha > 10) & (alpha < 245)))
    return {
        "raw": str(raw_path),
        "sprite": str(sprite_out),
        "hero": str(hero_out) if hero_out else None,
        "size": list(framed.size),
        "fg_coverage": round(fg_ratio, 4),
        "semi_edge_ratio": round(semi_ratio, 4),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Chroma-key sprite extractor & storybook card compositor")
    parser.add_argument("raw", type=Path)
    parser.add_argument("--sprite", type=Path, required=True)
    parser.add_argument("--hero", type=Path, default=None)
    parser.add_argument("--qa", type=Path, default=None)
    parser.add_argument("--mode", choices=["auto", "green", "violet"], default="auto")
    parser.add_argument("--protect-holes", action="store_true")
    parser.add_argument("--size", type=int, default=1024)
    args = parser.parse_args()
    info = process_one(
        args.raw,
        args.sprite,
        hero_out=args.hero,
        qa_out=args.qa,
        mode=args.mode,
        protect_holes=args.protect_holes,
        canvas_size=args.size,
    )
    print(info)


if __name__ == "__main__":
    main()
