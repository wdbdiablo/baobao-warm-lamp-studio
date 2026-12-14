#!/usr/bin/env python3
"""
《暖灯下的秘密来电》原创多轨情感配乐与温暖拟音引擎 (bgm_sfx_engine.py)
纯 NumPy 高音质立体声物理建模与谐波合成：
- 质感音色：毛毡钢琴 (Felt Piano)、晶体八音盒 (Music Box)、柔和室内弦乐 (Warm Strings)、木质拨弦 (Pizzicato/Marimba)
- 真实立体声 FFT 卷积暖厅混响 + 柔和低通滤波母带处理
- 四幕递进原创配乐（支持按实际剧本各幕精准秒数动态无缝拼接）
- 9 种温暖拟音 SFX（钱币叮当、印章轻盖、毛绒轻拍、扑通落座、翻书沙沙、茶杯轻碰、复古快门、夜风风铃、暖灯点亮）
"""

from __future__ import annotations

import math
import wave
from pathlib import Path

import numpy as np

SR = 48000


def midi_to_hz(midi: float) -> float:
    return 440.0 * (2.0 ** ((midi - 69.0) / 12.0))


def write_wav_stereo(path: Path, stereo: np.ndarray, sr: int = SR) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if stereo.ndim == 1:
        stereo = np.stack([stereo, stereo], axis=1)
    clipped = np.clip(np.nan_to_num(stereo, nan=0.0, posinf=0.98, neginf=-0.98), -0.98, 0.98)
    pcm = (clipped * 32767.0).astype(np.int16)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


def one_pole_lowpass(x: np.ndarray, cutoff_hz: float, sr: int = SR) -> np.ndarray:
    """Smooth musical warm low-pass filter (frequency domain exact RC-like Butterworth 2nd order)."""
    n = len(x)
    if n < 8:
        return x
    freqs = np.fft.rfftfreq(n, d=1.0 / sr)
    # 2nd-order smooth rolloff
    H = 1.0 / (1.0 + (freqs / max(cutoff_hz, 20.0)) ** 4) ** 0.5
    if x.ndim == 2:
        out = np.empty_like(x)
        for c in range(x.shape[1]):
            out[:, c] = np.fft.irfft(np.fft.rfft(x[:, c]) * H, n=n)
        return out
    return np.fft.irfft(np.fft.rfft(x) * H, n=n)


def bandpass_fft(x: np.ndarray, low_hz: float, high_hz: float, sr: int = SR) -> np.ndarray:
    n = len(x)
    freqs = np.fft.rfftfreq(n, d=1.0 / sr)
    hp = 1.0 - 1.0 / (1.0 + (freqs / max(low_hz, 10.0)) ** 4) ** 0.5
    lp = 1.0 / (1.0 + (freqs / max(high_hz, 20.0)) ** 4) ** 0.5
    H = hp * lp
    return np.fft.irfft(np.fft.rfft(x) * H, n=n)


def apply_stereo_reverb(
    stereo: np.ndarray,
    rt60: float = 1.6,
    wet: float = 0.28,
    damping_hz: float = 3400.0,
    seed: int = 42,
) -> np.ndarray:
    """Velvet stereo algorithmic convolution reverb via FFT."""
    rng = np.random.default_rng(seed)
    ir_len = int(min(rt60 * 1.15, 3.2) * SR)
    t = np.arange(ir_len, dtype=np.float32) / SR
    decay = np.exp(-6.9077 * t / max(rt60, 0.2))

    # Build left & right uncorrelated warm room impulse responses
    ir = np.zeros((ir_len, 2), dtype=np.float32)
    for ch in range(2):
        noise = rng.standard_normal(ir_len).astype(np.float32)
        # Smooth attack into dense reverb tail (20ms pre-delay & swell)
        pre = int(0.018 * SR)
        env = np.zeros(ir_len, dtype=np.float32)
        env[pre:] = decay[: ir_len - pre] * (1.0 - np.exp(-t[: ir_len - pre] / 0.025))
        tail = noise * env
        # Add subtle warm early reflections
        for ms, amp in [(12, 0.35), (21, 0.26), (34, 0.20), (49, 0.14)]:
            idx = int((ms + ch * 3.2) * 0.001 * SR)
            if idx < ir_len:
                tail[idx] += amp * (1 if ch == 0 else -1)
        tail = one_pole_lowpass(tail, damping_hz)
        tail /= (np.sqrt(np.sum(tail ** 2)) + 1e-6)
        ir[:, ch] = tail

    n_out = len(stereo) + ir_len - 1
    n_fft = 1 << (n_out - 1).bit_length()
    wet_sig = np.zeros((len(stereo), 2), dtype=np.float32)
    for ch in range(2):
        S = np.fft.rfft(stereo[:, ch], n=n_fft)
        R = np.fft.rfft(ir[:, ch], n=n_fft)
        conv = np.fft.irfft(S * R, n=n_fft)[: len(stereo)]
        wet_sig[:, ch] = conv

    return stereo * (1.0 - wet * 0.35) + wet_sig * wet


# ───────────────────────── Instrument Synthesizers ─────────────────────────

def synth_felt_piano_note(
    midi: float,
    dur: float,
    vel: float = 0.7,
    rng: np.random.Generator | None = None,
) -> np.ndarray:
    """Warm Studio-Ghibli style felt piano note with natural harmonic decay."""
    if rng is None:
        rng = np.random.default_rng(int(midi * 100))
    f0 = midi_to_hz(midi)
    total_dur = max(dur + 0.9, 1.3)
    n = int(total_dur * SR)
    t = np.arange(n, dtype=np.float32) / SR

    # Slight inharmonicity + warm damped harmonics
    B = 0.00022
    harmonics = [
        (1, 1.00, 1.15),
        (2, 0.44, 1.65),
        (3, 0.17, 2.40),
        (4, 0.075, 3.30),
        (5, 0.032, 4.50),
        (6, 0.012, 6.00),
    ]
    sig = np.zeros(n, dtype=np.float32)
    # Pitch-dependent decay (higher notes decay faster like real strings)
    pitch_scale = max(0.45, 1.35 - (midi - 48) * 0.018)
    for k, amp, d_mult in harmonics:
        fk = f0 * k * math.sqrt(1.0 + B * k * k)
        if fk > SR * 0.42:
            continue
        phase = float(rng.uniform(0, 2 * math.pi))
        tau = max(0.18, (dur * 0.85 + 0.55) * pitch_scale / d_mult)
        # Double-stage piano envelope: quick bloom + warm sustained singing body
        env = 0.65 * np.exp(-t / tau) + 0.35 * np.exp(-t / (tau * 2.2))
        sig += amp * env * np.sin(2.0 * math.pi * fk * t + phase)

    # Soft felt hammer thump (7ms warm low-mid transient)
    thump_n = min(int(0.015 * SR), n)
    thump_t = np.arange(thump_n, dtype=np.float32) / SR
    thump = rng.standard_normal(thump_n).astype(np.float32) * np.exp(-thump_t / 0.004)
    thump = one_pole_lowpass(thump, 900.0) * 0.08
    sig[:thump_n] += thump

    # Smooth attack (6ms) & damper release after dur
    att = min(int(0.006 * SR), n)
    sig[:att] *= np.linspace(0.0, 1.0, att, dtype=np.float32)
    rel_start = min(int(dur * SR), n - 1)
    if rel_start < n:
        rel_t = np.arange(n - rel_start, dtype=np.float32) / SR
        sig[rel_start:] *= np.exp(-rel_t / 0.24)

    return sig * (vel * 0.28)


def synth_music_box_note(midi: float, dur: float = 2.0, vel: float = 0.65) -> np.ndarray:
    """Crystalline, tender storybook music box (八音盒) note."""
    f0 = midi_to_hz(midi)
    total_dur = max(dur + 1.4, 2.4)
    n = int(total_dur * SR)
    t = np.arange(n, dtype=np.float32) / SR

    # Music box metal comb partials: pure singing fundamental + sparkling non-harmonic tine ping
    partials = [
        (1.000, 1.00, 1.45),
        (2.000, 0.22, 0.72),
        (2.756, 0.07, 0.22),  # gentle metallic tine shimmer
        (4.005, 0.05, 0.35),
        (6.270, 0.025, 0.09), # tiny crystal pluck attack
    ]
    sig = np.zeros(n, dtype=np.float32)
    for ratio, amp, tau in partials:
        f = f0 * ratio
        if f > SR * 0.45:
            continue
        sig += amp * np.exp(-t / tau) * np.sin(2.0 * math.pi * f * t)

    att = min(int(0.0025 * SR), n)
    sig[:att] *= np.linspace(0.0, 1.0, att, dtype=np.float32)
    # Gentle tail fade out
    fade = min(int(0.25 * SR), n // 3)
    sig[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
    return sig * (vel * 0.24)


def synth_pizzicato_note(midi: float, dur: float = 0.45, vel: float = 0.65) -> np.ndarray:
    """Playful warm acoustic pizzicato / marimba pluck."""
    f0 = midi_to_hz(midi)
    n = int(max(dur + 0.25, 0.55) * SR)
    t = np.arange(n, dtype=np.float32) / SR
    sig = (
        1.00 * np.exp(-t / 0.16) * np.sin(2.0 * math.pi * f0 * t)
        + 0.36 * np.exp(-t / 0.075) * np.sin(2.0 * math.pi * (2.0 * f0) * t)
        + 0.10 * np.exp(-t / 0.035) * np.sin(2.0 * math.pi * (3.0 * f0) * t)
    )
    att = min(int(0.004 * SR), n)
    sig[:att] *= np.linspace(0.0, 1.0, att, dtype=np.float32)
    return sig * (vel * 0.26)


def synth_warm_string_chord(
    midis: list[float],
    dur: float,
    vel: float = 0.45,
    attack_s: float = 0.55,
    release_s: float = 0.85,
    cutoff_hz: float = 2000.0,
) -> np.ndarray:
    """Lush, velvety chamber string pad chord in true stereo."""
    total_dur = dur + release_s
    n = int(total_dur * SR)
    t = np.arange(n, dtype=np.float32) / SR
    stereo = np.zeros((n, 2), dtype=np.float32)

    # Smooth bow envelope
    env = np.ones(n, dtype=np.float32)
    att_n = min(int(attack_s * SR), n // 2)
    if att_n > 0:
        env[:att_n] = 0.5 * (1.0 - np.cos(math.pi * np.linspace(0.0, 1.0, att_n)))
    rel_start = min(int(dur * SR), n - 1)
    rel_n = n - rel_start
    if rel_n > 0:
        env[rel_start:] = 0.5 * (1.0 + np.cos(math.pi * np.linspace(0.0, 1.0, rel_n)))

    # Detuned ensemble voices spread across stereo image
    detunes_cents = [-6.5, -2.0, +2.5, +7.0]
    pans = [0.28, 0.44, 0.56, 0.72]

    for idx_m, m in enumerate(midis):
        f_base = midi_to_hz(m)
        for v_i, (cents, pan) in enumerate(zip(detunes_cents, pans)):
            f = f_base * (2.0 ** (cents / 1200.0))
            vib_rate = 4.6 + 0.35 * v_i + 0.1 * idx_m
            vib = 0.003 * np.sin(2.0 * math.pi * vib_rate * t + v_i)
            ph = 2.0 * math.pi * f * t + np.cumsum(vib) * (2.0 * math.pi * f / SR) * 0.08
            # Warm saw-triangle hybrid (first 5 harmonics gently weighted)
            voice = (
                1.00 * np.sin(ph)
                + 0.42 * np.sin(2.0 * ph + 0.3)
                + 0.22 * np.sin(3.0 * ph + 0.7)
                + 0.10 * np.sin(4.0 * ph + 1.1)
                + 0.05 * np.sin(5.0 * ph + 1.4)
            )
            stereo[:, 0] += voice * (1.0 - pan)
            stereo[:, 1] += voice * pan

    stereo *= env[:, None] * (vel * 0.055 / max(len(midis), 1) ** 0.5)
    stereo = one_pole_lowpass(stereo, cutoff_hz)
    return stereo


def place_mono_in_stereo(buf: np.ndarray, mono: np.ndarray, start_s: float, pan: float = 0.0) -> None:
    """Place mono note into stereo buffer at start_s. pan in [-0.8, 0.8]."""
    idx = int(start_s * SR)
    if idx >= len(buf):
        return
    end = min(len(buf), idx + len(mono))
    seg = mono[: end - idx]
    left = math.cos((pan + 1.0) * math.pi * 0.25)
    right = math.sin((pan + 1.0) * math.pi * 0.25)
    buf[idx:end, 0] += seg * left
    buf[idx:end, 1] += seg * right


def place_stereo(buf: np.ndarray, st: np.ndarray, start_s: float) -> None:
    idx = int(start_s * SR)
    if idx >= len(buf):
        return
    end = min(len(buf), idx + len(st))
    buf[idx:end] += st[: end - idx]


# ───────────────────────── Four-Act Emotional Score ─────────────────────────

def render_act1_playful_bank(duration_s: float) -> np.ndarray:
    """第一幕：俏皮欢快·暖灯午后与钱虎银行 (F大调 108 BPM)"""
    n = int((duration_s + 2.5) * SR)
    buf = np.zeros((n, 2), dtype=np.float32)
    rng = np.random.default_rng(101)
    beat = 60.0 / 108.0  # ~0.555s

    # Cheerful storybook progression: Fmaj7 -> Dm7 -> Bbmaj7 -> C7sus4 -> C7 (8 bars loop)
    chords = [
        ([53, 57, 60, 64], 41),  # Fmaj7
        ([50, 53, 57, 60], 38),  # Dm7
        ([46, 53, 57, 62], 46),  # Bbmaj7
        ([48, 55, 58, 60], 48),  # C7
        ([53, 57, 60, 65], 41),  # F
        ([52, 55, 60, 64], 45),  # Am7/E
        ([50, 53, 58, 62], 46),  # Bbmaj7
        ([48, 52, 55, 62], 48),  # Cadd9
    ]
    # Bouncy Ghibli-esque afternoon melody motifs (16 beats = 4 bars, repeated with variation)
    melody_a = [
        (0.0, 72, 0.8), (1.0, 74, 0.5), (1.5, 77, 0.9), (2.5, 76, 0.5), (3.0, 72, 0.9),
        (4.0, 69, 0.8), (5.0, 72, 0.5), (5.5, 74, 1.0), (7.0, 72, 0.8),
        (8.0, 70, 0.8), (9.0, 72, 0.5), (9.5, 74, 0.8), (10.5, 77, 0.9), (11.5, 76, 0.5),
        (12.0, 79, 1.3), (13.5, 76, 0.5), (14.0, 74, 0.8), (15.0, 72, 0.9),
    ]
    melody_b = [
        (0.0, 77, 0.8), (1.0, 79, 0.5), (1.5, 81, 0.9), (2.5, 79, 0.5), (3.0, 77, 0.9),
        (4.0, 76, 0.8), (5.0, 72, 0.5), (5.5, 74, 1.0), (7.0, 72, 0.7),
        (8.0, 74, 0.8), (9.0, 77, 0.5), (9.5, 76, 0.8), (10.5, 74, 0.7), (11.5, 72, 0.5),
        (12.0, 74, 1.2), (13.5, 72, 0.5), (14.0, 69, 0.8), (15.0, 72, 1.0),
    ]

    bar_idx = 0
    while bar_idx * 4 * beat < duration_s + 0.5:
        bar_t = bar_idx * 4 * beat
        c_notes, bass = chords[bar_idx % len(chords)]

        # Warm bouncy bass pizzicato on beats 1 and 3
        place_mono_in_stereo(buf, synth_pizzicato_note(bass, 0.45, 0.65), bar_t, pan=-0.12)
        place_mono_in_stereo(buf, synth_pizzicato_note(bass + 7, 0.35, 0.48), bar_t + 2 * beat, pan=-0.08)

        # Light felt piano comping (oom-pah-pah sparkle)
        for bi, b_off in enumerate([0.0, 1.0, 2.0, 3.0]):
            t_pos = bar_t + b_off * beat
            if bi % 2 == 0:
                for k, cn in enumerate(c_notes[:3]):
                    place_mono_in_stereo(
                        buf,
                        synth_felt_piano_note(cn, 0.55, 0.38, rng),
                        t_pos + k * 0.014,
                        pan=-0.22 + k * 0.14,
                    )
            else:
                place_mono_in_stereo(
                    buf,
                    synth_felt_piano_note(c_notes[-1], 0.32, 0.32, rng),
                    t_pos,
                    pan=0.18,
                )

        # Subtle warm string cushion every 2 bars
        if bar_idx % 2 == 0:
            place_stereo(
                buf,
                synth_warm_string_chord([n + 12 for n in c_notes[:3]], 7.5 * beat, vel=0.22, cutoff_hz=1700.0),
                bar_t,
            )

        # Melody phrase every 4 bars
        if bar_idx % 4 == 0:
            phrase = melody_a if (bar_idx // 4) % 2 == 0 else melody_b
            for m_off, midi, m_dur in phrase:
                t_m = bar_t + m_off * beat
                if t_m > duration_s:
                    break
                pan_m = 0.08 + ((midi - 72) * 0.015)
                place_mono_in_stereo(buf, synth_felt_piano_note(midi, m_dur * beat, 0.62, rng), t_m, pan=pan_m)
                # Occasional sparkling music-box double an octave higher
                if int(m_off * 2) % 3 == 0:
                    place_mono_in_stereo(buf, synth_music_box_note(midi + 12, 0.8, 0.25), t_m + 0.01, pan=pan_m + 0.15)

        bar_idx += 1

    buf = buf[: int(duration_s * SR)]
    return apply_stereo_reverb(buf, rt60=1.25, wet=0.24, damping_hz=3600.0, seed=11)


def render_act2_comedic_mischief(duration_s: float) -> np.ndarray:
    """第二幕：逗趣紧张·招惹妹姑与紧急来电 (D小调→F大调 俏皮拨弦圆舞/轻快猫步 116 BPM)"""
    n = int((duration_s + 2.5) * SR)
    buf = np.zeros((n, 2), dtype=np.float32)
    rng = np.random.default_rng(202)
    beat = 60.0 / 116.0

    # Playful tiptoe progression (mischievous, cute, NEVER scary)
    chords = [
        ([50, 53, 57], 38),  # Dm
        ([48, 52, 57], 45),  # Am/C
        ([46, 50, 53], 46),  # Bb
        ([45, 49, 55], 45),  # A7 (cheeky turn)
        ([50, 53, 57], 38),  # Dm
        ([55, 58, 62], 43),  # Gm
        ([53, 57, 60], 41),  # F
        ([48, 52, 58], 48),  # C7
    ]
    tiptoe_a = [
        (0.0, 74, 0.4), (0.5, 72, 0.35), (1.0, 69, 0.45), (2.0, 74, 0.4), (2.5, 76, 0.4), (3.0, 77, 0.7),
        (4.0, 76, 0.45), (5.0, 72, 0.45), (6.0, 69, 0.7), (7.0, 72, 0.5),
        (8.0, 70, 0.45), (8.5, 72, 0.35), (9.0, 74, 0.5), (10.0, 77, 0.5), (11.0, 76, 0.7),
        (12.0, 73, 0.5), (13.0, 76, 0.5), (14.0, 79, 0.8), (15.0, 76, 0.5),
    ]
    tiptoe_b = [
        (0.0, 74, 0.45), (1.0, 77, 0.45), (2.0, 81, 0.6), (3.0, 79, 0.5),
        (4.0, 77, 0.45), (4.5, 74, 0.35), (5.0, 70, 0.6), (6.5, 74, 0.5), (7.0, 77, 0.6),
        (8.0, 72, 0.5), (9.0, 76, 0.5), (10.0, 77, 0.6), (11.0, 74, 0.5),
        (12.0, 76, 0.5), (13.0, 72, 0.5), (14.0, 74, 1.2),
    ]

    bar_idx = 0
    while bar_idx * 4 * beat < duration_s + 0.5:
        bar_t = bar_idx * 4 * beat
        c_notes, bass = chords[bar_idx % len(chords)]

        # Cheeky tiptoe pizzicato bassline
        for b_off, note_m, v in [(0.0, bass, 0.72), (1.0, bass + 12, 0.42), (2.0, bass + 7, 0.60), (3.0, bass + 12, 0.40)]:
            place_mono_in_stereo(buf, synth_pizzicato_note(note_m, 0.28, v), bar_t + b_off * beat, pan=-0.16)

        # Crisp off-beat felt piano accents
        for b_off in [0.5, 1.5, 2.5, 3.5]:
            for k, cn in enumerate(c_notes):
                place_mono_in_stereo(
                    buf,
                    synth_felt_piano_note(cn + 12, 0.18, 0.28, rng),
                    bar_t + b_off * beat,
                    pan=0.15 + k * 0.08,
                )

        if bar_idx % 4 == 0:
            phrase = tiptoe_a if (bar_idx // 4) % 2 == 0 else tiptoe_b
            for m_off, midi, m_dur in phrase:
                t_m = bar_t + m_off * beat
                if t_m > duration_s:
                    break
                place_mono_in_stereo(buf, synth_pizzicato_note(midi, m_dur * beat, 0.66), t_m, pan=0.12)
                place_mono_in_stereo(buf, synth_felt_piano_note(midi, m_dur * beat * 0.9, 0.35, rng), t_m, pan=-0.06)

        bar_idx += 1

    buf = buf[: int(duration_s * SR)]
    return apply_stereo_reverb(buf, rt60=1.05, wet=0.20, damping_hz=3200.0, seed=22)


def render_act3_warm_healing(duration_s: float) -> np.ndarray:
    """第三幕：温馨治愈·顺气茶香与暖灯全家福 (C大调/F大调 76 BPM 温暖流淌钢琴与柔和弦乐)"""
    n = int((duration_s + 3.0) * SR)
    buf = np.zeros((n, 2), dtype=np.float32)
    rng = np.random.default_rng(303)
    beat = 60.0 / 76.0  # ~0.789s

    # Tender heartfelt progression: Cmaj7 -> Em7 -> Fmaj7 -> G6 -> Am7 -> Em7 -> Fmaj7 -> G9sus4
    chords = [
        ([48, 55, 60, 64, 67], [60, 64, 67, 71]),  # Cmaj7
        ([52, 55, 59, 62, 67], [59, 64, 67, 71]),  # Em7
        ([41, 48, 53, 57, 60], [57, 60, 64, 69]),  # Fmaj7
        ([43, 50, 55, 59, 64], [59, 62, 67, 71]),  # G6
        ([45, 52, 57, 60, 64], [60, 64, 69, 72]),  # Am7
        ([40, 47, 52, 55, 59], [59, 62, 67, 71]),  # Em7
        ([41, 48, 53, 57, 64], [57, 60, 64, 69]),  # Fmaj7
        ([43, 50, 55, 60, 62], [59, 62, 67, 72]),  # Gsus4->G
    ]
    melody = [
        (0.0, 76, 1.5), (1.5, 74, 0.5), (2.0, 72, 1.2), (3.5, 74, 0.5),
        (4.0, 71, 2.0), (6.0, 72, 1.0), (7.0, 74, 1.0),
        (8.0, 76, 1.5), (9.5, 79, 0.5), (10.0, 77, 1.2), (11.5, 76, 0.5),
        (12.0, 74, 3.0), (15.0, 72, 1.0),
        (16.0, 72, 1.5), (17.5, 74, 0.5), (18.0, 76, 1.5), (19.5, 79, 0.5),
        (20.0, 79, 1.5), (21.5, 76, 0.5), (22.0, 74, 1.8),
        (24.0, 72, 1.5), (25.5, 74, 0.5), (26.0, 76, 1.5), (27.5, 74, 0.5),
        (28.0, 74, 2.5), (30.5, 72, 1.5),
    ]

    bar_idx = 0
    while bar_idx * 4 * beat < duration_s + 0.5:
        bar_t = bar_idx * 4 * beat
        arp, str_notes = chords[bar_idx % len(chords)]

        # Flowing warm felt-piano 8th-note arpeggio
        arp_pattern = [arp[0], arp[1], arp[2], arp[3], arp[4], arp[3], arp[2], arp[1]]
        for step, midi in enumerate(arp_pattern):
            t_p = bar_t + step * 0.5 * beat
            if t_p > duration_s + 0.4:
                break
            vel = 0.48 if step == 0 else (0.36 if step % 2 == 0 else 0.30)
            pan = -0.25 + (step / 7.0) * 0.50
            place_mono_in_stereo(buf, synth_felt_piano_note(midi, 1.15 * beat, vel, rng), t_p, pan=pan)

        # Velvety chamber strings swelling gently under each bar
        place_stereo(
            buf,
            synth_warm_string_chord(str_notes, 3.8 * beat, vel=0.38, attack_s=0.75, release_s=1.0, cutoff_hz=1850.0),
            bar_t,
        )

        # Singing heartfelt melody every 8 bars
        if bar_idx % 8 == 0:
            for m_off, midi, m_dur in melody:
                t_m = bar_t + m_off * beat
                if t_m > duration_s:
                    break
                place_mono_in_stereo(buf, synth_felt_piano_note(midi, m_dur * beat, 0.64, rng), t_m, pan=0.05)
                if m_dur >= 1.5:
                    place_mono_in_stereo(buf, synth_music_box_note(midi + 12, 1.8, 0.24), t_m + 0.02, pan=0.22)

        bar_idx += 1

    buf = buf[: int(duration_s * SR)]
    return apply_stereo_reverb(buf, rt60=1.95, wet=0.32, damping_hz=3100.0, seed=33)


def render_act4_starry_musicbox(duration_s: float) -> np.ndarray:
    """第四幕：星空催泪·云端老外公八音盒尾声 (F大调 62 BPM 晶莹八音盒 + 极简柔毡钢琴 + 星河弦乐)"""
    n = int((duration_s + 4.0) * SR)
    buf = np.zeros((n, 2), dtype=np.float32)
    rng = np.random.default_rng(404)
    beat = 60.0 / 62.0  # ~0.968s

    # Deeply touching nostalgic lullaby progression: Fmaj9 -> Am7 -> Dm9 -> Bbmaj7 -> Gm7 -> C9sus4 -> Fmaj9
    chords = [
        ([53, 60, 64, 67], [65, 69, 72, 76]),  # Fmaj9
        ([45, 52, 60, 64], [64, 67, 72, 76]),  # Am7
        ([50, 57, 60, 64], [65, 69, 72, 76]),  # Dm9
        ([46, 53, 57, 62], [62, 65, 69, 74]),  # Bbmaj7
        ([43, 50, 58, 62], [62, 65, 70, 74]),  # Gm7
        ([48, 55, 58, 62], [60, 65, 69, 74]),  # C9sus4
        ([53, 60, 65, 69], [65, 69, 72, 76]),  # F
        ([53, 60, 64, 67], [65, 69, 72, 79]),  # Fmaj9 luminous resolve
    ]
    lullaby = [
        (0.0, 81, 1.5), (1.5, 79, 0.5), (2.0, 77, 1.5), (3.5, 76, 0.5),
        (4.0, 72, 2.5), (6.5, 74, 0.75), (7.25, 76, 0.75),
        (8.0, 77, 1.5), (9.5, 76, 0.5), (10.0, 74, 1.5), (11.5, 72, 0.5),
        (12.0, 74, 3.0), (15.0, 72, 1.0),
        (16.0, 79, 1.5), (17.5, 77, 0.5), (18.0, 74, 1.5), (19.5, 76, 0.5),
        (20.0, 77, 2.0), (22.0, 76, 1.0), (23.0, 74, 1.0),
        (24.0, 72, 2.0), (26.0, 74, 1.0), (27.0, 76, 1.0),
        (28.0, 77, 3.8),
    ]

    bar_idx = 0
    while bar_idx * 4 * beat < duration_s + 0.5:
        bar_t = bar_idx * 4 * beat
        piano_c, str_c = chords[bar_idx % len(chords)]

        # Sparse, glowing felt-piano rolled chord on beat 1
        for k, pm in enumerate(piano_c):
            place_mono_in_stereo(
                buf,
                synth_felt_piano_note(pm, 3.4 * beat, 0.44, rng),
                bar_t + k * 0.045,
                pan=-0.22 + k * 0.14,
            )

        # Gentle music-box accompaniment arpeggio
        for step, off in enumerate([0.5, 1.5, 2.5, 3.5]):
            note_m = piano_c[step % len(piano_c)] + 24
            place_mono_in_stereo(
                buf,
                synth_music_box_note(note_m, 2.2, 0.28),
                bar_t + off * beat,
                pan=-0.28 + step * 0.18,
            )

        # Ethereal warm starry strings pad
        place_stereo(
            buf,
            synth_warm_string_chord(str_c, 3.9 * beat, vel=0.40, attack_s=1.0, release_s=1.3, cutoff_hz=1550.0),
            bar_t,
        )

        # Intimate music box lullaby theme every 8 bars
        if bar_idx % 8 == 0:
            for m_off, midi, m_dur in lullaby:
                t_m = bar_t + m_off * beat
                if t_m > duration_s - 1.5:
                    break
                pan_m = (midi - 76) * 0.028
                place_mono_in_stereo(buf, synth_music_box_note(midi, m_dur * beat + 0.8, 0.68), t_m, pan=pan_m)
                # Tender piano shadow an octave down on strong notes
                if m_dur >= 1.5:
                    place_mono_in_stereo(buf, synth_felt_piano_note(midi - 12, m_dur * beat, 0.34, rng), t_m + 0.015, pan=-pan_m * 0.5)

        bar_idx += 1

    # Luminous final resolution fade-out over last 3.2 seconds
    buf = buf[: int(duration_s * SR)]
    fade_n = min(int(3.2 * SR), len(buf) // 2)
    if fade_n > 0:
        curve = 0.5 * (1.0 + np.cos(math.pi * np.linspace(0.0, 1.0, fade_n)))
        buf[-fade_n:] *= curve[:, None]
    return apply_stereo_reverb(buf, rt60=2.65, wet=0.42, damping_hz=2800.0, seed=44)


def compose_full_score(
    act_durations: list[float],
    out_wav: Path,
    crossfade_s: float = 2.5,
) -> Path:
    """
    Build a continuous seamless 4-act stereo score aligned to the film's exact act durations.
    act_durations: [act1_s, act2_s, act3_s, act4_s]
    """
    assert len(act_durations) == 4
    renderers = [
        render_act1_playful_bank,
        render_act2_comedic_mischief,
        render_act3_warm_healing,
        render_act4_starry_musicbox,
    ]
    segments = []
    for idx, (dur, fn) in enumerate(zip(act_durations, renderers)):
        extra = crossfade_s if idx < 3 else 0.0
        seg = fn(dur + extra)
        # Normalize each act to warm consistent musical bed RMS (-21 dBFS)
        rms = float(np.sqrt(np.mean(seg ** 2)) + 1e-8)
        target_db = [-21.0, -21.5, -20.5, -20.0][idx]
        target = 10.0 ** (target_db / 20.0)
        seg = seg * (target / rms)
        segments.append(seg)

    # Smooth equal-power crossfade stitching
    total_s = sum(act_durations)
    total_n = int(total_s * SR) + SR
    master = np.zeros((total_n, 2), dtype=np.float32)

    cursor = 0
    cf_n = int(crossfade_s * SR)
    for idx, (dur, seg) in enumerate(zip(act_durations, segments)):
        seg = seg.copy()
        if idx > 0 and cf_n > 0:
            fade_in = np.sin(np.linspace(0.0, math.pi * 0.5, cf_n, dtype=np.float32))
            seg[:cf_n] *= fade_in[:, None]
        if idx < 3 and cf_n > 0:
            fade_out = np.cos(np.linspace(0.0, math.pi * 0.5, cf_n, dtype=np.float32))
            seg[-cf_n:] *= fade_out[:, None]

        end = min(len(master), cursor + len(seg))
        master[cursor:end] += seg[: end - cursor]
        cursor += int(dur * SR)

    master = master[: int(total_s * SR)]
    # Gentle intro fade-in (1.2s) & soft warm tape saturation
    fi = min(int(1.2 * SR), len(master) // 6)
    master[:fi] *= np.linspace(0.0, 1.0, fi, dtype=np.float32)[:, None]
    master = np.tanh(master * 1.1) / np.tanh(1.1) * 0.85

    write_wav_stereo(out_wav, master, SR)
    return out_wav


# ───────────────────────── Warm Foley SFX Generator ─────────────────────────

def generate_all_sfx(sfx_dir: Path) -> dict[str, str]:
    """Generate 9 cozy, handcrafted storybook Foley SFX WAVs."""
    sfx_dir.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(777)
    out_map: dict[str, str] = {}

    # 1. coins_clink.wav — 钱虎银行金币叮当声
    n = int(1.1 * SR)
    buf = np.zeros((n, 2), dtype=np.float32)
    t_full = np.arange(n, dtype=np.float32) / SR
    for hit_t, base_f, pan in [(0.02, 3150, -0.25), (0.11, 3780, 0.15), (0.19, 4320, 0.05), (0.28, 3490, -0.10)]:
        idx = int(hit_t * SR)
        tt = np.arange(n - idx, dtype=np.float32) / SR
        ping = (
            1.0 * np.exp(-tt / 0.14) * np.sin(2 * math.pi * base_f * tt)
            + 0.65 * np.exp(-tt / 0.10) * np.sin(2 * math.pi * (base_f * 1.47) * tt)
            + 0.40 * np.exp(-tt / 0.07) * np.sin(2 * math.pi * (base_f * 2.13) * tt)
            + 0.25 * np.exp(-tt / 0.04) * np.sin(2 * math.pi * (base_f * 2.89) * tt)
        )
        ping[: min(80, len(ping))] *= np.linspace(0, 1, min(80, len(ping)))
        place_mono_in_stereo(buf, ping * 0.22, hit_t, pan)
    buf = apply_stereo_reverb(buf, rt60=0.65, wet=0.22, seed=1)
    p = sfx_dir / "coins_clink.wav"
    write_wav_stereo(p, buf)
    out_map["coins_clink"] = str(p)

    # 2. stamp_thud.wav — 钱虎银行可爱虎爪木印章轻盖
    n = int(0.55 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    thud = np.sin(2 * math.pi * (145 * np.exp(-t / 0.04) + 55) * t) * np.exp(-t / 0.055)
    paper = bandpass_fft(rng.standard_normal(n).astype(np.float32), 800, 3800) * np.exp(-t / 0.035) * 0.35
    sig = (thud * 0.65 + paper) * 0.72
    st = np.stack([sig, sig], axis=1)
    p = sfx_dir / "stamp_thud.wav"
    write_wav_stereo(p, st)
    out_map["stamp_thud"] = str(p)

    # 3. soft_pat.wav — 钱虎虎轻拍小毛斗的毛绒“噗咚”声（可爱不暴力）
    n = int(0.60 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    f_sweep = 260 * np.exp(-t / 0.055) + 95
    phase = 2 * math.pi * np.cumsum(f_sweep) / SR
    boop = np.sin(phase) * np.exp(-t / 0.08) * 0.65
    plush = bandpass_fft(rng.standard_normal(n).astype(np.float32), 250, 1600) * np.exp(-t / 0.045) * 0.28
    sig = one_pole_lowpass(boop + plush, 2200) * 0.75
    st = np.stack([sig, sig], axis=1)
    p = sfx_dir / "soft_pat.wav"
    write_wav_stereo(p, st)
    out_map["soft_pat"] = str(p)

    # 4. plush_plop.wav — 毛绒玩偶蹦跳/软软落座声
    n = int(0.50 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    f_sw = 180 + 160 * np.exp(-t / 0.04)
    plop = np.sin(2 * math.pi * np.cumsum(f_sw) / SR) * np.exp(-t / 0.07) * 0.55
    plop[:120] *= np.linspace(0, 1, 120)
    st = np.stack([plop, plop], axis=1)
    p = sfx_dir / "plush_plop.wav"
    write_wav_stereo(p, st)
    out_map["plush_plop"] = str(p)

    # 5. book_turn.wav — 小小趴轻翻草本小本子沙沙声
    n = int(0.75 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    env = np.maximum(0.0, np.sin(math.pi * np.clip(t / 0.55, 0, 1))) ** 1.6 * np.exp(-t / 0.35)
    noise = rng.standard_normal(n).astype(np.float32)
    rustle = bandpass_fft(noise, 1400, 6200) * env * 0.45
    st = np.stack([rustle * 0.9, np.roll(rustle, 45) * 0.9], axis=1)
    p = sfx_dir / "book_turn.wav"
    write_wav_stereo(p, st)
    out_map["book_turn"] = str(p)

    # 6. teacup_clink.wav — 温热瓷茶杯轻碰与倒茶小韵
    n = int(1.2 * SR)
    buf = np.zeros((n, 2), dtype=np.float32)
    t = np.arange(n, dtype=np.float32) / SR
    # Soft warm water trickle (0.0-0.65s)
    water_env = np.maximum(0.0, np.sin(math.pi * np.clip(t / 0.65, 0, 1))) ** 1.3
    water = bandpass_fft(rng.standard_normal(n).astype(np.float32), 700, 2900) * water_env * 0.14
    buf[:, 0] += water
    buf[:, 1] += np.roll(water, 60)
    # Delicate porcelain clink at 0.62s
    c_start = 0.62
    ct = np.arange(int(0.55 * SR), dtype=np.float32) / SR
    clink = (
        1.0 * np.exp(-ct / 0.14) * np.sin(2 * math.pi * 2420 * ct)
        + 0.45 * np.exp(-ct / 0.08) * np.sin(2 * math.pi * 5180 * ct)
    ) * 0.24
    place_mono_in_stereo(buf, clink, c_start, 0.12)
    buf = apply_stereo_reverb(buf, rt60=0.8, wet=0.22, seed=2)
    p = sfx_dir / "teacup_clink.wav"
    write_wav_stereo(p, buf)
    out_map["teacup_clink"] = str(p)

    # 7. camera_shutter.wav — 暖灯全家福复古快门咔嚓声
    n = int(0.85 * SR)
    buf = np.zeros((n, 2), dtype=np.float32)
    for click_t, f_lo, f_hi, amp in [(0.05, 1800, 7500, 0.55), (0.14, 1200, 5200, 0.42)]:
        cn = int(0.06 * SR)
        ct = np.arange(cn, dtype=np.float32) / SR
        c = bandpass_fft(rng.standard_normal(cn).astype(np.float32), f_lo, f_hi) * np.exp(-ct / 0.012) * amp
        c += np.sin(2 * math.pi * 180 * ct) * np.exp(-ct / 0.015) * 0.25
        place_mono_in_stereo(buf, c, click_t, 0.0)
    # Subtle warm mechanical wind-on whir
    wn = int(0.28 * SR)
    wt = np.arange(wn, dtype=np.float32) / SR
    whir = bandpass_fft(rng.standard_normal(wn).astype(np.float32), 600, 2400) * (0.5 + 0.5 * np.sin(2 * math.pi * 28 * wt)) * np.sin(math.pi * wt / 0.28) * 0.12
    place_mono_in_stereo(buf, whir, 0.24, 0.05)
    p = sfx_dir / "camera_shutter.wav"
    write_wav_stereo(p, buf)
    out_map["camera_shutter"] = str(p)

    # 8. night_chime.wav — 星空云端温柔夜风与风铃
    n = int(3.2 * SR)
    buf = np.zeros((n, 2), dtype=np.float32)
    t = np.arange(n, dtype=np.float32) / SR
    # Soft night breeze
    breeze_env = np.maximum(0.0, np.sin(math.pi * t / 3.2)) ** 1.4
    breeze = bandpass_fft(rng.standard_normal(n).astype(np.float32), 260, 1100) * breeze_env * 0.06
    buf[:, 0] += breeze
    buf[:, 1] += np.roll(breeze, 320)
    # Pentatonic glass wind chimes (F5, G5, A5, C6, D6)
    for t0, m, pan in [(0.25, 81, -0.35), (0.62, 84, 0.20), (1.05, 86, -0.10), (1.42, 89, 0.35), (1.90, 93, 0.05)]:
        place_mono_in_stereo(buf, synth_music_box_note(m, 1.4, 0.35), t0, pan)
    buf = apply_stereo_reverb(buf, rt60=2.4, wet=0.45, damping_hz=3200.0, seed=3)
    p = sfx_dir / "night_chime.wav"
    write_wav_stereo(p, buf)
    out_map["night_chime"] = str(p)

    # 9. lamp_warm_on.wav — 片头暖灯轻启微光声
    n = int(2.0 * SR)
    buf = np.zeros((n, 2), dtype=np.float32)
    # Soft mechanical pull-chain click
    cn = int(0.03 * SR)
    ct = np.arange(cn, dtype=np.float32) / SR
    click = bandpass_fft(rng.standard_normal(cn).astype(np.float32), 1200, 4800) * np.exp(-ct / 0.006) * 0.34
    place_mono_in_stereo(buf, click, 0.08, 0.0)
    # Warm glowing harmonic bloom chord (Fmaj9) + music box sparkle
    bloom = synth_warm_string_chord([65, 69, 72, 76, 79], 1.2, vel=0.35, attack_s=0.35, release_s=0.65, cutoff_hz=2200.0)
    place_stereo(buf, bloom, 0.10)
    place_mono_in_stereo(buf, synth_music_box_note(81, 1.5, 0.34), 0.16, 0.15)
    place_mono_in_stereo(buf, synth_music_box_note(84, 1.5, 0.28), 0.30, -0.15)
    place_mono_in_stereo(buf, synth_music_box_note(88, 1.5, 0.24), 0.44, 0.08)
    buf = apply_stereo_reverb(buf, rt60=1.8, wet=0.38, seed=4)
    p = sfx_dir / "lamp_warm_on.wav"
    write_wav_stereo(p, buf)
    out_map["lamp_warm_on"] = str(p)

    # 10. abacus_clack.wav — 钱虎银行迷你算盘拨珠噼啪哒哒声
    n = int(1.0 * SR)
    buf = np.zeros((n, 2), dtype=np.float32)
    for t0, f0, pan in [(0.04, 1480, -0.18), (0.11, 1720, -0.05), (0.17, 1590, 0.08), (0.25, 1860, 0.16), (0.34, 1340, 0.0)]:
        cn = int(0.055 * SR)
        ct = np.arange(cn, dtype=np.float32) / SR
        wood = (
            np.sin(2 * math.pi * f0 * ct) * np.exp(-ct / 0.011)
            + 0.45 * np.sin(2 * math.pi * (f0 * 2.18) * ct) * np.exp(-ct / 0.006)
        ) * 0.38
        place_mono_in_stereo(buf, wood, t0, pan)
    buf = apply_stereo_reverb(buf, rt60=0.45, wet=0.16, seed=5)
    p = sfx_dir / "abacus_clack.wav"
    write_wav_stereo(p, buf)
    out_map["abacus_clack"] = str(p)

    # 11. pendant_rustle.wav — 小毛斗拿起水滴传家宝的细微毛绒摩挲与清透轻晃（绝无电子拨号音）
    n = int(0.85 * SR)
    buf = np.zeros((n, 2), dtype=np.float32)
    t = np.arange(n, dtype=np.float32) / SR
    env = np.maximum(0.0, np.sin(math.pi * np.clip(t / 0.55, 0, 1))) ** 1.4
    cloth = bandpass_fft(rng.standard_normal(n).astype(np.float32), 450, 2200) * env * 0.14
    buf[:, 0] += cloth
    buf[:, 1] += np.roll(cloth, 35)
    # Very subtle delicate natural glass-drop tap (organic, non-magical)
    gt = np.arange(int(0.25 * SR), dtype=np.float32) / SR
    glass = np.sin(2 * math.pi * 4120 * gt) * np.exp(-gt / 0.045) * 0.08
    place_mono_in_stereo(buf, glass, 0.28, 0.08)
    p = sfx_dir / "pendant_rustle.wav"
    write_wav_stereo(p, buf)
    out_map["pendant_rustle"] = str(p)

    # 12. marimba_ding.wav — puffin 干脆问话时的俏皮木琴提醒高音“叮！”
    n = int(0.95 * SR)
    buf = np.zeros((n, 2), dtype=np.float32)
    place_mono_in_stereo(buf, synth_music_box_note(86, 0.75, 0.52), 0.02, 0.12)
    place_mono_in_stereo(buf, synth_pizzicato_note(74, 0.35, 0.45), 0.02, -0.10)
    buf = apply_stereo_reverb(buf, rt60=0.85, wet=0.22, seed=6)
    p = sfx_dir / "marimba_ding.wav"
    write_wav_stereo(p, buf)
    out_map["marimba_ding"] = str(p)

    # 13. candy_wrapper.wav — 彩纸水果糖轻轻剥动脆响
    n = int(0.70 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    crinkle_env = (
        np.exp(-((t - 0.14) / 0.06) ** 2) * 0.85
        + np.exp(-((t - 0.31) / 0.05) ** 2) * 1.0
        + np.exp(-((t - 0.48) / 0.07) ** 2) * 0.65
    )
    crinkle = bandpass_fft(rng.standard_normal(n).astype(np.float32), 2600, 9200) * crinkle_env * 0.22
    st = np.stack([crinkle, np.roll(crinkle, 28)], axis=1)
    p = sfx_dir / "candy_wrapper.wav"
    write_wav_stereo(p, st)
    out_map["candy_wrapper"] = str(p)

    # 14. soft_breeze.wav — 午后/夜深纱帘轻拂柔和微风
    n = int(3.4 * SR)
    t = np.arange(n, dtype=np.float32) / SR
    b_env = np.maximum(0.0, np.sin(math.pi * t / 3.4)) ** 1.3
    br = bandpass_fft(rng.standard_normal(n).astype(np.float32), 220, 1050) * b_env * 0.085
    st = np.stack([br, np.roll(br, 420)], axis=1)
    p = sfx_dir / "soft_breeze.wav"
    write_wav_stereo(p, st)
    out_map["soft_breeze"] = str(p)

    return out_map


if __name__ == "__main__":
    base = Path(r"d:\我的坚果云\抱枕一家\抱抱一家·绒绒暖灯企划\02_动画短片\audio")
    print("Generating 9 warm Foley SFX...")
    sfx_map = generate_all_sfx(base / "sfx")
    for k, v in sfx_map.items():
        print(f"  SFX {k:16s} -> {Path(v).name}")

    print("Generating 4-act demo score (4 x 12s = 48s preview)...")
    demo_bgm = compose_full_score([12.0, 12.0, 12.0, 12.0], base / "bgm" / "bgm_4act_preview.wav")
    print(f"BGM preview ready: {demo_bgm}")
