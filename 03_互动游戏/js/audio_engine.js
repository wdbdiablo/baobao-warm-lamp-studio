/**
 * 《抱抱一家：暖灯假日》原声级 Web Audio API 音乐与音效引擎
 * 零外部音频依赖，内建治愈系八音盒 + 温暖电钢琴自适应循环 BGM 与丰富拟真音效。
 */
(function (global) {
  'use strict';

  const NOTE_FREQ = {
    C3: 130.81, D3: 146.83, E3: 164.81, F3: 174.61, G3: 196.00, A3: 220.00, B3: 246.94,
    C4: 261.63, D4: 293.66, E4: 329.63, F4: 349.23, G4: 392.00, A4: 440.00, B4: 493.88,
    C5: 523.25, D5: 587.33, E5: 659.25, F5: 698.46, G5: 783.99, A5: 880.00, B5: 987.77,
    C6: 1046.50, D6: 1174.66, E6: 1318.51, G6: 1567.98
  };

  // Adaptive BGM themes for different cozy scenes
  const BGM_THEMES = {
    living: {
      tempo: 98,
      scale: 'warm',
      padVol: 0.055,
      melVol: 0.075,
      chords: [
        ['C3', 'G3', 'E4'], ['A3', 'E4', 'C5'],
        ['F3', 'C4', 'A4'], ['G3', 'D4', 'B4']
      ],
      melody: [
        'E5', null, 'G5', 'A5', 'G5', null, 'E5', 'D5',
        'C5', null, 'E5', 'G5', 'E5', null, null, null,
        'A5', null, 'G5', 'E5', 'D5', null, 'C5', 'D5',
        'E5', 'D5', 'C5', null, 'G4', null, null, null
      ]
    },
    bank: {
      tempo: 114,
      scale: 'bouncy',
      padVol: 0.045,
      melVol: 0.075,
      chords: [
        ['C3', 'E3', 'G3'], ['G3', 'B3', 'D4'],
        ['A3', 'C4', 'E4'], ['F3', 'A3', 'G4']
      ],
      melody: [
        'G5', 'E5', 'C5', 'E5', 'G5', null, 'A5', 'G5',
        'F5', 'D5', 'B4', 'D5', 'G5', null, null, null,
        'E5', 'C5', 'A4', 'C5', 'E5', 'G5', 'A5', null,
        'G5', 'F5', 'E5', 'D5', 'C5', null, null, null
      ]
    },
    herbal: {
      tempo: 84,
      scale: 'pentatonic',
      padVol: 0.055,
      melVol: 0.07,
      chords: [
        ['D3', 'A3', 'D4'], ['G3', 'D4', 'A4'],
        ['E3', 'B3', 'G4'], ['A3', 'E4', 'A4']
      ],
      melody: [
        'A5', null, 'G5', 'E5', 'D5', null, 'E5', null,
        'G5', null, 'A5', 'D6', 'A5', null, null, null,
        'E5', null, 'G5', 'A5', 'G5', 'E5', 'D5', null,
        'E5', null, 'D5', null, 'A4', null, null, null
      ]
    },
    theater: {
      tempo: 106,
      scale: 'playful',
      padVol: 0.05,
      melVol: 0.07,
      chords: [
        ['F3', 'C4', 'A4'], ['G3', 'D4', 'B4'],
        ['E3', 'B3', 'G4'], ['A3', 'E4', 'C5']
      ],
      melody: [
        'C5', 'D5', 'E5', null, 'G5', 'E5', 'D5', null,
        'D5', 'E5', 'G5', null, 'A5', 'G5', 'E5', null,
        'G5', null, 'E5', 'D5', 'C5', 'D5', 'E5', null,
        'A5', 'G5', 'E5', 'D5', 'C5', null, null, null
      ]
    },
    stars: {
      tempo: 66,
      scale: 'lullaby',
      padVol: 0.065,
      melVol: 0.065,
      chords: [
        ['F3', 'C4', 'A4'], ['C3', 'G3', 'E4'],
        ['D3', 'A3', 'F4'], ['G3', 'D4', 'B4']
      ],
      melody: [
        'E5', null, null, 'G5', 'C6', null, 'B5', null,
        'G5', null, null, 'E5', 'D5', null, null, null,
        'F5', null, 'A5', null, 'G5', null, 'E5', null,
        'D5', null, 'C5', null, null, null, null, null
      ]
    }
  };

  class CozyAudioEngine {
    constructor() {
      this.ctx = null;
      this.masterGain = null;
      this.bgmGain = null;
      this.sfxGain = null;
      this.bgmEnabled = true;
      this.sfxEnabled = true;
      this.currentTheme = 'living';
      this.stepIndex = 0;
      this.timerId = null;
      this.unlocked = false;
    }

    ensureContext() {
      if (!this.ctx) {
        const AudioCtx = global.AudioContext || global.webkitAudioContext;
        if (!AudioCtx) return false;
        this.ctx = new AudioCtx();
        this.masterGain = this.ctx.createGain();
        this.masterGain.gain.value = 0.85;
        this.masterGain.connect(this.ctx.destination);

        this.bgmGain = this.ctx.createGain();
        this.bgmGain.gain.value = this.bgmEnabled ? 0.72 : 0;
        this.bgmGain.connect(this.masterGain);

        this.sfxGain = this.ctx.createGain();
        this.sfxGain.gain.value = this.sfxEnabled ? 0.9 : 0;
        this.sfxGain.connect(this.masterGain);
      }
      if (this.ctx.state === 'suspended') {
        this.ctx.resume().catch(() => {});
      }
      this.unlocked = true;
      return true;
    }

    unlockAndStart(theme) {
      if (!this.ensureContext()) return;
      if (theme) this.currentTheme = theme;
      if (!this.timerId && this.bgmEnabled) {
        this.startLoop();
      }
    }

    setTheme(themeName) {
      const target = BGM_THEMES[themeName] ? themeName : 'living';
      if (this.currentTheme === target && this.timerId) return;
      this.currentTheme = target;
      this.stepIndex = 0;
      if (this.timerId) {
        clearInterval(this.timerId);
        this.timerId = null;
      }
      if (this.unlocked && this.bgmEnabled) {
        this.startLoop();
      }
    }

    setBgmEnabled(val) {
      this.bgmEnabled = !!val;
      if (this.bgmGain && this.ctx) {
        this.bgmGain.gain.setTargetAtTime(this.bgmEnabled ? 0.72 : 0, this.ctx.currentTime, 0.08);
      }
      if (this.bgmEnabled && this.unlocked && !this.timerId) {
        this.startLoop();
      } else if (!this.bgmEnabled && this.timerId) {
        clearInterval(this.timerId);
        this.timerId = null;
      }
    }

    setSfxEnabled(val) {
      this.sfxEnabled = !!val;
      if (this.sfxGain && this.ctx) {
        this.sfxGain.gain.setTargetAtTime(this.sfxEnabled ? 0.9 : 0, this.ctx.currentTime, 0.04);
      }
    }

    startLoop() {
      if (this.timerId) clearInterval(this.timerId);
      const theme = BGM_THEMES[this.currentTheme] || BGM_THEMES.living;
      const eighthMs = Math.round((60 / theme.tempo) * 500);
      this.playStep();
      this.timerId = setInterval(() => this.playStep(), eighthMs);
    }

    playStep() {
      if (!this.bgmEnabled || !this.ctx || this.ctx.state !== 'running') return;
      const theme = BGM_THEMES[this.currentTheme] || BGM_THEMES.living;
      const step = this.stepIndex % theme.melody.length;
      const now = this.ctx.currentTime;

      // Play warm Rhodes-like chord every 8 steps
      if (step % 8 === 0) {
        const chordIdx = Math.floor(step / 8) % theme.chords.length;
        const chord = theme.chords[chordIdx];
        chord.forEach((noteName, i) => {
          const freq = NOTE_FREQ[noteName];
          if (!freq) return;
          this._playWarmPad(freq, now + i * 0.025, 2.2, theme.padVol);
        });
      }

      // Play music-box / celesta melody note
      const note = theme.melody[step];
      if (note && NOTE_FREQ[note]) {
        const isStarry = this.currentTheme === 'stars';
        this._playMusicBox(NOTE_FREQ[note], now, isStarry ? 1.8 : 0.95, theme.melVol);
      }

      this.stepIndex = (this.stepIndex + 1) % theme.melody.length;
    }

    _playWarmPad(freq, startTime, duration, peakGain) {
      const osc = this.ctx.createOscillator();
      const osc2 = this.ctx.createOscillator();
      const filter = this.ctx.createBiquadFilter();
      const gain = this.ctx.createGain();

      osc.type = 'triangle';
      osc.frequency.setValueAtTime(freq, startTime);
      osc2.type = 'sine';
      osc2.frequency.setValueAtTime(freq * 2, startTime);

      filter.type = 'lowpass';
      filter.frequency.setValueAtTime(880, startTime);
      filter.frequency.exponentialRampToValueAtTime(420, startTime + duration);

      gain.gain.setValueAtTime(0.0001, startTime);
      gain.gain.linearRampToValueAtTime(peakGain, startTime + 0.06);
      gain.gain.exponentialRampToValueAtTime(0.0001, startTime + duration);

      const g2 = this.ctx.createGain();
      g2.gain.value = 0.25;

      osc.connect(filter);
      osc2.connect(g2);
      g2.connect(filter);
      filter.connect(gain);
      gain.connect(this.bgmGain);

      osc.start(startTime);
      osc2.start(startTime);
      osc.stop(startTime + duration + 0.05);
      osc2.stop(startTime + duration + 0.05);
    }

    _playMusicBox(freq, startTime, duration, peakGain) {
      const osc = this.ctx.createOscillator();
      const overtone = this.ctx.createOscillator();
      const gain = this.ctx.createGain();
      const overGain = this.ctx.createGain();

      osc.type = 'sine';
      osc.frequency.setValueAtTime(freq, startTime);

      overtone.type = 'triangle';
      overtone.frequency.setValueAtTime(freq * 2, startTime);

      gain.gain.setValueAtTime(0.0001, startTime);
      gain.gain.linearRampToValueAtTime(peakGain, startTime + 0.012);
      gain.gain.exponentialRampToValueAtTime(0.0001, startTime + duration);

      overGain.gain.setValueAtTime(0.0001, startTime);
      overGain.gain.linearRampToValueAtTime(peakGain * 0.22, startTime + 0.008);
      overGain.gain.exponentialRampToValueAtTime(0.0001, startTime + duration * 0.35);

      osc.connect(gain);
      overtone.connect(overGain);
      overGain.connect(gain);
      gain.connect(this.bgmGain);

      osc.start(startTime);
      overtone.start(startTime);
      osc.stop(startTime + duration + 0.05);
      overtone.stop(startTime + duration + 0.05);
    }

    // ============ FOLEY & UI SOUND EFFECTS ============
    playSfx(name) {
      if (!this.sfxEnabled) return;
      if (!this.ensureContext()) return;
      const now = this.ctx.currentTime;

      switch (name) {
        case 'click':
        case 'plush': {
          // Soft elastic plush boing
          const osc = this.ctx.createOscillator();
          const gain = this.ctx.createGain();
          osc.type = 'sine';
          osc.frequency.setValueAtTime(360, now);
          osc.frequency.exponentialRampToValueAtTime(540, now + 0.06);
          osc.frequency.exponentialRampToValueAtTime(420, now + 0.12);
          gain.gain.setValueAtTime(0.001, now);
          gain.gain.linearRampToValueAtTime(0.14, now + 0.015);
          gain.gain.exponentialRampToValueAtTime(0.001, now + 0.13);
          osc.connect(gain);
          gain.connect(this.sfxGain);
          osc.start(now);
          osc.stop(now + 0.14);
          break;
        }
        case 'coin': {
          // Crisp golden coin clink (two metallic chime notes)
          [1318.5, 1760].forEach((f, idx) => {
            const osc = this.ctx.createOscillator();
            const gain = this.ctx.createGain();
            const t = now + idx * 0.065;
            osc.type = 'sine';
            osc.frequency.setValueAtTime(f, t);
            gain.gain.setValueAtTime(0.001, t);
            gain.gain.linearRampToValueAtTime(0.16, t + 0.01);
            gain.gain.exponentialRampToValueAtTime(0.001, t + 0.32);
            osc.connect(gain);
            gain.connect(this.sfxGain);
            osc.start(t);
            osc.stop(t + 0.35);
          });
          break;
        }
        case 'stamp': {
          // Cozy paw stamp thud + cute squeak
          const osc = this.ctx.createOscillator();
          const gain = this.ctx.createGain();
          osc.type = 'triangle';
          osc.frequency.setValueAtTime(190, now);
          osc.frequency.exponentialRampToValueAtTime(75, now + 0.09);
          gain.gain.setValueAtTime(0.28, now);
          gain.gain.exponentialRampToValueAtTime(0.001, now + 0.12);
          osc.connect(gain);
          gain.connect(this.sfxGain);
          osc.start(now);
          osc.stop(now + 0.13);

          const pop = this.ctx.createOscillator();
          const pGain = this.ctx.createGain();
          pop.type = 'sine';
          pop.frequency.setValueAtTime(520, now + 0.05);
          pop.frequency.exponentialRampToValueAtTime(680, now + 0.12);
          pGain.gain.setValueAtTime(0.08, now + 0.05);
          pGain.gain.exponentialRampToValueAtTime(0.001, now + 0.15);
          pop.connect(pGain);
          pGain.connect(this.sfxGain);
          pop.start(now + 0.05);
          pop.stop(now + 0.16);
          break;
        }
        case 'tea': {
          // Gentle water pouring shimmer (filtered noise + soft warm bubbles)
          const bufLen = Math.floor(this.ctx.sampleRate * 0.55);
          const buffer = this.ctx.createBuffer(1, bufLen, this.ctx.sampleRate);
          const data = buffer.getChannelData(0);
          for (let i = 0; i < bufLen; i++) {
            data[i] = (Math.random() * 2 - 1) * 0.35;
          }
          const src = this.ctx.createBufferSource();
          src.buffer = buffer;
          const filter = this.ctx.createBiquadFilter();
          filter.type = 'bandpass';
          filter.frequency.setValueAtTime(750, now);
          filter.frequency.linearRampToValueAtTime(1450, now + 0.5);
          filter.Q.value = 2.6;
          const gain = this.ctx.createGain();
          gain.gain.setValueAtTime(0.001, now);
          gain.gain.linearRampToValueAtTime(0.16, now + 0.08);
          gain.gain.exponentialRampToValueAtTime(0.001, now + 0.55);
          src.connect(filter);
          filter.connect(gain);
          gain.connect(this.sfxGain);
          src.start(now);

          // Tiny bubble blips
          [540, 680, 820].forEach((f, i) => {
            const b = this.ctx.createOscillator();
            const bg = this.ctx.createGain();
            const t = now + 0.12 + i * 0.12;
            b.type = 'sine';
            b.frequency.setValueAtTime(f, t);
            b.frequency.exponentialRampToValueAtTime(f * 1.4, t + 0.06);
            bg.gain.setValueAtTime(0.07, t);
            bg.gain.exponentialRampToValueAtTime(0.001, t + 0.08);
            b.connect(bg);
            bg.connect(this.sfxGain);
            b.start(t);
            b.stop(t + 0.09);
          });
          break;
        }
        case 'page': {
          // Soft paper page turn rustle
          const bufLen = Math.floor(this.ctx.sampleRate * 0.16);
          const buffer = this.ctx.createBuffer(1, bufLen, this.ctx.sampleRate);
          const data = buffer.getChannelData(0);
          for (let i = 0; i < bufLen; i++) {
            data[i] = (Math.random() * 2 - 1) * (1 - i / bufLen);
          }
          const src = this.ctx.createBufferSource();
          src.buffer = buffer;
          const filter = this.ctx.createBiquadFilter();
          filter.type = 'highpass';
          filter.frequency.value = 1800;
          const gain = this.ctx.createGain();
          gain.gain.setValueAtTime(0.12, now);
          gain.gain.exponentialRampToValueAtTime(0.001, now + 0.15);
          src.connect(filter);
          filter.connect(gain);
          gain.connect(this.sfxGain);
          src.start(now);
          break;
        }
        case 'shutter': {
          // Tactile film camera shutter click
          const bufLen = Math.floor(this.ctx.sampleRate * 0.08);
          const buffer = this.ctx.createBuffer(1, bufLen, this.ctx.sampleRate);
          const data = buffer.getChannelData(0);
          for (let i = 0; i < bufLen; i++) {
            data[i] = (Math.random() * 2 - 1) * Math.exp(-i / (bufLen * 0.25));
          }
          const src = this.ctx.createBufferSource();
          src.buffer = buffer;
          const filter = this.ctx.createBiquadFilter();
          filter.type = 'bandpass';
          filter.frequency.value = 2400;
          const gain = this.ctx.createGain();
          gain.gain.setValueAtTime(0.32, now);
          gain.gain.exponentialRampToValueAtTime(0.001, now + 0.08);
          src.connect(filter);
          filter.connect(gain);
          gain.connect(this.sfxGain);
          src.start(now);

          // Tiny happy shutter chime
          const c = this.ctx.createOscillator();
          const cg = this.ctx.createGain();
          c.type = 'sine';
          c.frequency.setValueAtTime(987.77, now + 0.05);
          cg.gain.setValueAtTime(0.08, now + 0.05);
          cg.gain.exponentialRampToValueAtTime(0.001, now + 0.25);
          c.connect(cg);
          cg.connect(this.sfxGain);
          c.start(now + 0.05);
          c.stop(now + 0.26);
          break;
        }
        case 'star': {
          // Dreamy wind-chime arpeggio for Starry Cloud Letters
          [783.99, 987.77, 1174.66, 1567.98].forEach((f, i) => {
            const osc = this.ctx.createOscillator();
            const gain = this.ctx.createGain();
            const t = now + i * 0.08;
            osc.type = 'sine';
            osc.frequency.setValueAtTime(f, t);
            gain.gain.setValueAtTime(0.001, t);
            gain.gain.linearRampToValueAtTime(0.11, t + 0.015);
            gain.gain.exponentialRampToValueAtTime(0.001, t + 0.75);
            osc.connect(gain);
            gain.connect(this.sfxGain);
            osc.start(t);
            osc.stop(t + 0.8);
          });
          break;
        }
        case 'bonk': {
          // Playful cartoon plush bap (cute & soft, never harsh!)
          const osc = this.ctx.createOscillator();
          const gain = this.ctx.createGain();
          osc.type = 'sine';
          osc.frequency.setValueAtTime(320, now);
          osc.frequency.exponentialRampToValueAtTime(140, now + 0.08);
          osc.frequency.exponentialRampToValueAtTime(240, now + 0.14);
          gain.gain.setValueAtTime(0.22, now);
          gain.gain.exponentialRampToValueAtTime(0.001, now + 0.16);
          osc.connect(gain);
          gain.connect(this.sfxGain);
          osc.start(now);
          osc.stop(now + 0.17);
          break;
        }
        case 'success': {
          // Cheerful major chord sparkle
          [523.25, 659.25, 783.99, 1046.5].forEach((f, i) => {
            const osc = this.ctx.createOscillator();
            const gain = this.ctx.createGain();
            const t = now + i * 0.065;
            osc.type = 'triangle';
            osc.frequency.setValueAtTime(f, t);
            gain.gain.setValueAtTime(0.001, t);
            gain.gain.linearRampToValueAtTime(0.14, t + 0.015);
            gain.gain.exponentialRampToValueAtTime(0.001, t + 0.4);
            osc.connect(gain);
            gain.connect(this.sfxGain);
            osc.start(t);
            osc.stop(t + 0.42);
          });
          break;
        }
        case 'gentle_no': {
          // Gentle sympathetic wobble (not harsh buzzer)
          [349.23, 311.13].forEach((f, i) => {
            const osc = this.ctx.createOscillator();
            const gain = this.ctx.createGain();
            const t = now + i * 0.11;
            osc.type = 'sine';
            osc.frequency.setValueAtTime(f, t);
            gain.gain.setValueAtTime(0.11, t);
            gain.gain.exponentialRampToValueAtTime(0.001, t + 0.16);
            osc.connect(gain);
            gain.connect(this.sfxGain);
            osc.start(t);
            osc.stop(t + 0.18);
          });
          break;
        }
      }
    }
  }

  global.CozyAudio = new CozyAudioEngine();
})(window);
