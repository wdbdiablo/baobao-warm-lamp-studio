/**
 * 《抱抱一家：暖灯假日》核心状态机、暖灯客厅大厅、存档管理与粒子氛围引擎
 */
(function (global) {
  'use strict';

  const SAVE_KEY = 'baobao_warm_lamp_holiday_v1';

  const DEFAULT_STATE = {
    started: false,
    coins: 0,
    badges: {
      bank: false,
      herbal: false,
      theater: false,
      schedule: false
    },
    flags: {},
    photosTaken: 0,
    unlockedStars: [],
    unreadStars: false,
    bgmOn: true,
    sfxOn: true
  };

  const SCREEN_META = {
    title:    { title: '暖灯假日封面', scene: 'living', bgm: 'living', showHud: false },
    hub:      { title: '暖灯客厅大厅', scene: 'living', bgm: 'living', showHud: true },
    bank:     { title: '钱虎银行 · 今日营业', scene: 'bank', bgm: 'bank', showHud: true },
    herbal:   { title: '小小趴 · 百草寻香', scene: 'herbal', bgm: 'herbal', showHud: true },
    theater:  { title: '客厅剧场 · 妹姑别打我！', scene: 'living', bgm: 'theater', showHud: true },
    schedule: { title: '王抱抱 · 小太阳的急救日程', scene: 'living', bgm: 'living', showHud: true },
    photo:    { title: '暖灯照相馆 · 全家坐近一点', scene: 'photo', bgm: 'living', showHud: true },
    stars:    { title: '云端星光信笺', scene: 'stars', bgm: 'stars', showHud: true }
  };

  class WarmLampGameApp {
    constructor() {
      this.state = this.loadState();
      this.currentScreen = 'title';
      this.hubLineIdx = {};
      this.ambientBubbleTimer = null;
      this.motes = [];
      this.modules = {};
    }

    init() {
      this.cacheDom();
      this.initModules();
      this.bindGlobalControls();
      this.initAmbientParticles();
      this.renderTitleParade();
      this.syncAudioButtons();
      this.syncSaveButtons();
      this.applySceneBackground('living');
      this.updateHud();
    }

    cacheDom() {
      this.stage = document.getElementById('game-stage');
      this.bgImg = document.getElementById('scene-bg-img');
      this.bgFallback = document.getElementById('scene-bg-fallback');
      this.topHud = document.getElementById('top-hud');
      this.btnBackHub = document.getElementById('btn-back-hub');
      this.hudLocationName = document.getElementById('hud-location-name');
      this.hudStarsCount = document.getElementById('hud-stars-count');
      this.hudCoinsCount = document.getElementById('hud-coins-count');
      this.hudBadgesCount = document.getElementById('hud-badges-count');
      this.btnBgm = document.getElementById('btn-toggle-bgm');
      this.btnSfx = document.getElementById('btn-toggle-sfx');
      this.modalJournal = document.getElementById('modal-journal');
      this.journalBody = document.getElementById('journal-body');
      this.toastContainer = document.getElementById('toast-container');
    }

    initModules() {
      const api = {
        getState: () => this.state,
        goScreen: (name) => this.goScreen(name),
        addCoins: (n) => this.addCoins(n),
        spendCoins: (n) => this.spendCoins(n),
        completeBadge: (key) => this.completeBadge(key),
        markFlag: (flag) => this.markFlag(flag),
        unlockStar: (starId) => this.unlockStar(starId),
        markStarsRead: () => this.markStarsRead(),
        recordPhotoTaken: () => this.recordPhotoTaken(),
        showToast: (msg, style) => this.showToast(msg, style)
      };

      this.modules.bank = new global.QianhuBankGame(document.getElementById('bank-root'), api);
      this.modules.herbal = new global.HerbalDeskGame(document.getElementById('herbal-root'), api);
      this.modules.theater = new global.LivingRoomTheater(document.getElementById('theater-root'), api);
      this.modules.schedule = new global.ScheduleGame(document.getElementById('schedule-root'), api);
      this.modules.photo = new global.PhotoStudio(document.getElementById('photo-root'), api);
      this.modules.stars = new global.StarryLettersView(document.getElementById('stars-root'), api);
    }

    loadState() {
      try {
        const raw = global.localStorage.getItem(SAVE_KEY);
        if (raw) {
          const parsed = JSON.parse(raw);
          return Object.assign({}, DEFAULT_STATE, parsed, {
            badges: Object.assign({}, DEFAULT_STATE.badges, parsed.badges || {}),
            flags: Object.assign({}, parsed.flags || {}),
            unlockedStars: Array.isArray(parsed.unlockedStars) ? parsed.unlockedStars : []
          });
        }
      } catch (_) {}
      return JSON.parse(JSON.stringify(DEFAULT_STATE));
    }

    saveState() {
      try {
        global.localStorage.setItem(SAVE_KEY, JSON.stringify(this.state));
      } catch (_) {}
    }

    bindGlobalControls() {
      // Title start / continue / reset
      document.getElementById('btn-start-game').addEventListener('click', () => {
        global.CozyAudio.setBgmEnabled(this.state.bgmOn);
        global.CozyAudio.setSfxEnabled(this.state.sfxOn);
        global.CozyAudio.unlockAndStart('living');
        global.CozyAudio.playSfx('success');
        this.state.started = true;
        this.saveState();
        this.goScreen('hub');
        this.unlockStar('star_01');
      });

      document.getElementById('btn-continue-game').addEventListener('click', () => {
        global.CozyAudio.setBgmEnabled(this.state.bgmOn);
        global.CozyAudio.setSfxEnabled(this.state.sfxOn);
        global.CozyAudio.unlockAndStart('living');
        global.CozyAudio.playSfx('plush');
        this.goScreen('hub');
      });

      document.getElementById('btn-reset-save').addEventListener('click', () => {
        global.CozyAudio.playSfx('click');
        this.state = JSON.parse(JSON.stringify(DEFAULT_STATE));
        this.saveState();
        this.syncSaveButtons();
        this.updateHud();
        this.showToast('✨ 已整理好一本崭新的暖灯假日手账！', 'warm');
      });

      // Back to hub
      this.btnBackHub.addEventListener('click', () => {
        global.CozyAudio.playSfx('click');
        this.goScreen('hub');
      });

      // Star portal buttons
      document.getElementById('hud-stars-btn').addEventListener('click', () => {
        global.CozyAudio.playSfx('star');
        this.goScreen('stars');
      });
      document.getElementById('hub-star-window').addEventListener('click', () => {
        global.CozyAudio.playSfx('star');
        this.goScreen('stars');
      });

      // 5 Hub corners
      document.querySelectorAll('#hub-corners-dock .corner-card').forEach(btn => {
        btn.addEventListener('click', () => {
          const target = btn.getAttribute('data-target');
          global.CozyAudio.playSfx('plush');
          this.goScreen(target);
        });
      });

      // Audio toggles
      this.btnBgm.addEventListener('click', () => {
        this.state.bgmOn = !this.state.bgmOn;
        global.CozyAudio.unlockAndStart(SCREEN_META[this.currentScreen].bgm);
        global.CozyAudio.setBgmEnabled(this.state.bgmOn);
        this.syncAudioButtons();
        this.saveState();
      });

      this.btnSfx.addEventListener('click', () => {
        this.state.sfxOn = !this.state.sfxOn;
        global.CozyAudio.setSfxEnabled(this.state.sfxOn);
        if (this.state.sfxOn) global.CozyAudio.playSfx('plush');
        this.syncAudioButtons();
        this.saveState();
      });

      // Fullscreen toggle
      document.getElementById('btn-fullscreen').addEventListener('click', () => {
        global.CozyAudio.playSfx('click');
        if (!document.fullscreenElement) {
          document.documentElement.requestFullscreen().catch(() => {});
        } else {
          document.exitFullscreen().catch(() => {});
        }
      });

      // Family Journal modal
      document.getElementById('btn-open-album').addEventListener('click', () => {
        global.CozyAudio.playSfx('page');
        this.openJournalModal();
      });
      document.getElementById('btn-close-journal').addEventListener('click', () => {
        global.CozyAudio.playSfx('click');
        this.modalJournal.classList.add('hidden');
      });
      this.modalJournal.addEventListener('click', (e) => {
        if (e.target === this.modalJournal) {
          this.modalJournal.classList.add('hidden');
        }
      });
    }

    syncSaveButtons() {
      const btnStart = document.getElementById('btn-start-game');
      const btnCont = document.getElementById('btn-continue-game');
      const btnReset = document.getElementById('btn-reset-save');
      if (this.state.started) {
        btnStart.classList.add('hidden');
        btnCont.classList.remove('hidden');
        btnReset.classList.remove('hidden');
      } else {
        btnStart.classList.remove('hidden');
        btnCont.classList.add('hidden');
        btnReset.classList.add('hidden');
      }
    }

    syncAudioButtons() {
      this.btnBgm.classList.toggle('muted', !this.state.bgmOn);
      this.btnBgm.textContent = this.state.bgmOn ? '🎵' : '🔇';
      this.btnSfx.classList.toggle('muted', !this.state.sfxOn);
      this.btnSfx.textContent = this.state.sfxOn ? '🔊' : '🔈';
    }

    renderTitleParade() {
      const wrap = document.getElementById('title-plush-parade');
      const order = ['boboge', 'wangbaobao', 'puffin', 'xiaoxiaopa', 'qianhuhu', 'xiaomaodou', 'beibeiji'];
      const heights = { boboge: '98%', wangbaobao: '88%', puffin: '72%', xiaoxiaopa: '50%', qianhuhu: '82%', xiaomaodou: '76%', beibeiji: '92%' };
      wrap.innerHTML = order.map((id, i) => {
        const c = global.STORY_DATA.CHARACTERS[id];
        const src = global.AssetsRegistry.getCharacterSrc(id, 'default');
        return `
          <div class="title-parade-item" style="height:${heights[id]}; animation-delay:${(i * 0.28).toFixed(2)}s;">
            <img src="${src}" alt="${c.name}" title="${c.name}" />
          </div>
        `;
      }).join('');
    }

    applySceneBackground(sceneId) {
      this.stage.className = `stage-${sceneId}`;
      this.bgFallback.style.background = global.AssetsRegistry.getSceneFallbackStyle(sceneId);
      const realSrc = global.AssetsRegistry.getSceneSrc(sceneId);
      if (realSrc) {
        this.bgImg.classList.remove('loaded');
        this.bgImg.onload = () => this.bgImg.classList.add('loaded');
        this.bgImg.src = realSrc;
      } else {
        this.bgImg.classList.remove('loaded');
        this.bgImg.removeAttribute('src');
      }
    }

    goScreen(name) {
      const meta = SCREEN_META[name];
      if (!meta) return;

      this.currentScreen = name;
      document.querySelectorAll('.game-screen').forEach(s => s.classList.remove('active'));
      const targetEl = document.getElementById(`screen-${name}`);
      if (targetEl) targetEl.classList.add('active');

      this.topHud.classList.toggle('hidden', !meta.showHud);
      this.btnBackHub.classList.toggle('hidden', name === 'hub' || name === 'title');
      this.hudLocationName.textContent = meta.title;

      this.applySceneBackground(meta.scene);
      global.CozyAudio.setTheme(meta.bgm);

      if (name === 'hub') {
        this.renderHubCharacters();
        this.startHubAmbientBubbles();
      } else {
        this.stopHubAmbientBubbles();
        if (this.modules[name] && typeof this.modules[name].start === 'function') {
          this.modules[name].start();
        }
      }

      this.updateHud();
    }

    renderHubCharacters() {
      const layer = document.getElementById('hub-characters-layer');
      const chars = Object.values(global.STORY_DATA.CHARACTERS);
      layer.innerHTML = chars.map((c, idx) => {
        const src = global.AssetsRegistry.getCharacterSrc(c.id, 'default');
        const line = c.hubLines[this.hubLineIdx[c.id] || 0];
        return `
          <div class="hub-char-slot"
               data-char="${c.id}"
               style="left:${c.hubPos.x}%; top:${c.hubPos.y}%; height:${c.hubPos.h}%; z-index:${c.hubPos.z}; transform:translate(-50%,-100%);">
            <div class="hub-bubble" id="bubble-${c.id}">${line}</div>
            <img class="hub-char-img" src="${src}" alt="${c.name}" style="animation-delay:${(idx * 0.35).toFixed(2)}s;" />
            <span class="hub-char-name">${c.name}</span>
          </div>
        `;
      }).join('');

      layer.querySelectorAll('.hub-char-slot').forEach(slot => {
        slot.addEventListener('click', () => {
          const charId = slot.getAttribute('data-char');
          const c = global.STORY_DATA.CHARACTERS[charId];
          global.CozyAudio.playSfx('plush');
          const nextI = ((this.hubLineIdx[charId] || 0) + 1) % c.hubLines.length;
          this.hubLineIdx[charId] = nextI;
          const line = c.hubLines[nextI];

          slot.classList.remove('talking');
          void slot.offsetWidth;
          slot.classList.add('talking');

          const bubble = slot.querySelector('.hub-bubble');
          if (bubble) {
            bubble.textContent = line;
            this.showSingleHubBubble(charId);
          }

          document.getElementById('hub-narr-speaker').textContent = c.name;
          document.getElementById('hub-narr-text').textContent = line;
        });
      });

      this.showSingleHubBubble('wangbaobao');
    }

    showSingleHubBubble(charId) {
      document.querySelectorAll('.hub-bubble').forEach(b => b.classList.remove('visible'));
      const b = document.getElementById(`bubble-${charId}`);
      if (b) b.classList.add('visible');
    }

    startHubAmbientBubbles() {
      this.stopHubAmbientBubbles();
      const ids = Object.keys(global.STORY_DATA.CHARACTERS);
      let cursor = 0;
      this.ambientBubbleTimer = setInterval(() => {
        if (this.currentScreen !== 'hub') return;
        cursor = (cursor + 1) % ids.length;
        this.showSingleHubBubble(ids[cursor]);
      }, 4200);
    }

    stopHubAmbientBubbles() {
      if (this.ambientBubbleTimer) {
        clearInterval(this.ambientBubbleTimer);
        this.ambientBubbleTimer = null;
      }
    }

    // ============ Progression & Rewards API ============
    addCoins(amount) {
      this.state.coins += amount;
      this.saveState();
      this.updateHud();
    }

    spendCoins(amount) {
      this.state.coins = Math.max(0, this.state.coins - amount);
      this.saveState();
      this.updateHud();
    }

    markFlag(flag) {
      this.state.flags = this.state.flags || {};
      this.state.flags[flag] = true;
      if (this.state.flags.puffinBank || this.state.flags.puffinSchedule) {
        this.unlockStar('star_06');
      }
      this.saveState();
    }

    completeBadge(key) {
      if (!this.state.badges[key]) {
        this.state.badges[key] = true;
        this.saveState();
        this.updateHud();
        const allDone = Object.values(this.state.badges).every(Boolean);
        if (allDone) {
          this.unlockStar('star_08');
        }
      }
    }

    recordPhotoTaken() {
      this.state.photosTaken = (this.state.photosTaken || 0) + 1;
      this.saveState();
      this.updateHud();
    }

    unlockStar(starId) {
      if (!this.state.unlockedStars.includes(starId)) {
        this.state.unlockedStars.push(starId);
        this.state.unreadStars = true;
        this.saveState();
        this.updateHud();
        const star = global.STORY_DATA.STARRY_LETTERS.find(s => s.id === starId);
        if (star) {
          global.CozyAudio.playSfx('star');
          this.showToast(`✨ 夜空点亮了【${star.title}】！点击右上角月亮查看云端信笺`);
        }
      }
    }

    markStarsRead() {
      this.state.unreadStars = false;
      this.saveState();
      this.updateHud();
    }

    updateHud() {
      const badgeCount = Object.values(this.state.badges).filter(Boolean).length;
      const starCount = this.state.unlockedStars.length;
      const totalStars = global.STORY_DATA.STARRY_LETTERS.length;

      this.hudStarsCount.textContent = `${starCount} / ${totalStars}`;
      this.hudCoinsCount.textContent = `${this.state.coins}`;
      this.hudBadgesCount.textContent = `${badgeCount} / 4`;

      const hubStarBadge = document.getElementById('hub-star-badge');
      if (hubStarBadge) hubStarBadge.textContent = `已点亮 ${starCount}/${totalStars} 颗星`;

      const unreadDot = document.getElementById('hub-star-unread');
      if (unreadDot) unreadDot.classList.toggle('hidden', !this.state.unreadStars);

      ['bank', 'herbal', 'theater', 'schedule'].forEach(k => {
        const el = document.getElementById(`badge-${k}`);
        if (!el) return;
        const done = !!this.state.badges[k];
        el.textContent = done ? '✓ 已打卡' : '未打卡';
        el.classList.toggle('done', done);
      });
    }

    openJournalModal() {
      const chars = Object.values(global.STORY_DATA.CHARACTERS);
      const b = this.state.badges;
      this.journalBody.innerHTML = `
        <div style="display:flex;gap:0.6em;flex-wrap:wrap;align-items:center;">
          <span class="mg-pill-tag">🐾 假日印章：${Object.values(b).filter(Boolean).length} / 4</span>
          <span class="mg-pill-tag"><span class="gold-coin-ico">币</span> 钱虎暖心币：${this.state.coins}</span>
          <span class="mg-pill-tag">📷 全家福留念：${this.state.photosTaken} 张</span>
          <span class="mg-pill-tag">✨ 云端星光：${this.state.unlockedStars.length} / 8</span>
        </div>

        <div style="display:flex;gap:0.5em;flex-wrap:wrap;">
          <button class="plush-btn plush-btn-sm" data-jump="bank">🏦 钱虎银行 ${b.bank ? '✓' : ''}</button>
          <button class="plush-btn plush-btn-sm" data-jump="herbal">🍵 百草寻香 ${b.herbal ? '✓' : ''}</button>
          <button class="plush-btn plush-btn-sm" data-jump="theater">🎭 客厅剧场 ${b.theater ? '✓' : ''}</button>
          <button class="plush-btn plush-btn-sm" data-jump="schedule">☀️ 小太阳日程 ${b.schedule ? '✓' : ''}</button>
          <button class="plush-btn plush-btn-sm plush-btn-warm" data-jump="photo">📷 暖灯照相馆</button>
          <button class="plush-btn plush-btn-sm" data-jump="stars">🌙 云端星光信笺</button>
        </div>

        <h3 style="font-size:0.98em;margin-top:0.2em;">🧸 抱抱一家 · 七位家人档案</h3>
        <div class="journal-family-grid">
          ${chars.map(c => `
            <div class="journal-bio-card">
              <img src="${global.AssetsRegistry.getCharacterSrc(c.id, 'default')}" alt="${c.name}" />
              <div>
                <h4>${c.name} <span style="font-size:0.78em;font-weight:600;color:#9C7856;">${c.role}</span></h4>
                <p>${c.tagline}</p>
              </div>
            </div>
          `).join('')}
        </div>
      `;

      this.journalBody.querySelectorAll('[data-jump]').forEach(btn => {
        btn.addEventListener('click', () => {
          const target = btn.getAttribute('data-jump');
          global.CozyAudio.playSfx('click');
          this.modalJournal.classList.add('hidden');
          this.goScreen(target);
        });
      });

      this.modalJournal.classList.remove('hidden');
    }

    showToast(text, type) {
      // Keep at most one crisp toast visible at a time so notifications never cover content
      this.toastContainer.innerHTML = '';
      const el = document.createElement('div');
      el.className = `toast-pill ${type === 'warm' ? 'warm' : ''}`;
      el.textContent = text;
      this.toastContainer.appendChild(el);
      setTimeout(() => {
        el.style.transition = 'opacity 0.4s ease, transform 0.4s ease';
        el.style.opacity = '0';
        el.style.transform = 'translateY(10px)';
        setTimeout(() => el.remove(), 420);
      }, 3200);
    }

    // ============ Ambient Floating Warm Lamp Motes / Stardust ============
    initAmbientParticles() {
      const canvas = document.getElementById('ambient-canvas');
      if (!canvas) return;
      const ctx = canvas.getContext('2d');

      const resize = () => {
        canvas.width = canvas.clientWidth || 1280;
        canvas.height = canvas.clientHeight || 720;
      };
      resize();
      global.addEventListener('resize', resize);

      this.motes = Array.from({ length: 34 }, () => ({
        x: Math.random(),
        y: Math.random(),
        r: 1.5 + Math.random() * 3.2,
        vx: (Math.random() - 0.5) * 0.00025,
        vy: -(0.00018 + Math.random() * 0.00035),
        phase: Math.random() * Math.PI * 2
      }));

      const tick = (t) => {
        const w = canvas.width;
        const h = canvas.height;
        ctx.clearRect(0, 0, w, h);

        const isStars = this.currentScreen === 'stars';
        for (const m of this.motes) {
          m.x = (m.x + m.vx + 1) % 1;
          m.y = (m.y + m.vy + 1) % 1;
          const alpha = 0.22 + 0.35 * (0.5 + 0.5 * Math.sin(t * 0.0018 + m.phase));
          ctx.beginPath();
          ctx.arc(m.x * w, m.y * h, m.r, 0, Math.PI * 2);
          ctx.fillStyle = isStars
            ? `rgba(255, 236, 170, ${alpha.toFixed(2)})`
            : `rgba(255, 238, 185, ${(alpha * 0.85).toFixed(2)})`;
          ctx.fill();
        }
        global.requestAnimationFrame(tick);
      };
      global.requestAnimationFrame(tick);
    }
  }

  document.addEventListener('DOMContentLoaded', () => {
    const app = new WarmLampGameApp();
    global.WarmLampApp = app;
    app.init();
  });
})(window);
