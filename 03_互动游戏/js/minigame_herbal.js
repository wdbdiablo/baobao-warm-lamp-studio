/**
 * 玩法二：《小小趴 · 百草寻香》（6种日常草本 + 6位家人花茶配对全量正典版）
 * 严格体现小小趴“乖巧、喜欢中医、想做中医，日常温和食养而非神医开方”。
 */
(function (global) {
  'use strict';

  class HerbalDeskGame {
    constructor(rootEl, api) {
      this.root = rootEl;
      this.api = api;
      this.orderIdx = 0;
      this.selectedHerbs = [];
      this.inspectHerbId = null;
      this.phase = 'pick'; // 'pick' | 'served' | 'done'
      this.brewResult = null;
      this.perfectCount = 0;
    }

    start() {
      this.orderIdx = 0;
      this.selectedHerbs = [];
      this.inspectHerbId = null;
      this.phase = 'pick';
      this.brewResult = null;
      this.perfectCount = 0;
      this.render();
    }

    render() {
      const data = global.STORY_DATA.HERBAL_DATA;
      if (this.phase === 'done') {
        this.renderSummary();
        return;
      }

      const order = data.orders[this.orderIdx];
      const paSrc = global.AssetsRegistry.getCharacterSrc('xiaoxiaopa', this.phase === 'served' ? 'hero' : 'reading');
      const guestSrc = global.AssetsRegistry.getCharacterSrc(order.guest, this.phase === 'served' ? 'hero' : order.guestSprite);

      const herbMap = {};
      data.herbs.forEach(h => { herbMap[h.id] = h; });

      const slot0 = this.selectedHerbs[0] ? `${herbMap[this.selectedHerbs[0]].icon} ${herbMap[this.selectedHerbs[0]].name}` : '草本位 1';
      const slot1 = this.selectedHerbs[1] ? `${herbMap[this.selectedHerbs[1]].icon} ${herbMap[this.selectedHerbs[1]].name}` : '草本位 2';
      const inspected = this.inspectHerbId ? herbMap[this.inspectHerbId] : null;

      this.root.innerHTML = `
        <div class="mg-shell">
          <div class="mg-header-bar">
            <div class="mg-title-group">
              <span>🍵</span>
              <h2>小小趴 · 百草寻香</h2>
              <span class="mg-pill-tag">第 ${this.orderIdx + 1} / ${data.orders.length} 壶暖心花茶</span>
            </div>
            <div class="mg-title-group">
              <span class="mg-pill-tag" style="background:#E4EFE0;color:#3F5B37;">温和日常食养 · 非医疗开方</span>
            </div>
          </div>

          <div class="mg-main-grid herbal-grid">
            <!-- Left: Xiaoxiaopa + Guest + Clay Teapot -->
            <div class="paper-card herbal-left">
              <div class="herbal-guest-row">
                <img src="${paSrc}" alt="小小趴" />
                <img src="${guestSrc}" alt="${order.guestName}" />
              </div>

              <div class="bank-speech-box" style="min-height:5.1em;">
                <div class="speech-who" style="color:#4C6D44;">
                  ${this.phase === 'served' ? `${order.guestName} · 品尝「${this.brewResult.teaLabel}」` : `${order.guestName} · 今日小需求`}
                </div>
                <div class="speech-line">
                  ${this.phase === 'served' ? this.brewResult.reply : order.request}
                </div>
              </div>

              <div class="teapot-box">
                <div class="teapot-visual ${this.phase === 'served' ? 'brewing' : ''}">
                  <span class="teapot-steam">☁️ ✨</span>
                  <svg viewBox="0 0 64 64" width="42" height="42" aria-label="暖茶壶">
                    <path d="M14 26 Q6 24 8 34 Q10 42 18 40" stroke="#7A5A3E" stroke-width="4" fill="none" stroke-linecap="round"/>
                    <path d="M48 30 Q58 26 58 20" stroke="#7A5A3E" stroke-width="4.5" fill="none" stroke-linecap="round"/>
                    <ellipse cx="33" cy="37" rx="18" ry="15" fill="#D49A6A" stroke="#7A5A3E" stroke-width="3"/>
                    <ellipse cx="33" cy="24" rx="11" ry="4" fill="#E8B88A" stroke="#7A5A3E" stroke-width="2.5"/>
                    <circle cx="33" cy="18" r="4" fill="#7A5A3E"/>
                    <path d="M24 38 Q33 44 42 38" stroke="#FFF4DF" stroke-width="2" fill="none" stroke-linecap="round" opacity="0.7"/>
                  </svg>
                </div>
                <div class="selected-herbs-slots">
                  <div class="herb-slot ${this.selectedHerbs[0] ? 'filled' : ''}">${slot0}</div>
                  <div class="herb-slot ${this.selectedHerbs[1] ? 'filled' : ''}">${slot1}</div>
                </div>
                ${this.phase === 'pick' ? `
                  <button id="btn-brew-tea" class="plush-btn plush-btn-sage" ${this.selectedHerbs.length < 2 ? 'disabled' : ''}>
                    冲泡暖茶
                  </button>
                ` : `
                  <button id="btn-herbal-next" class="plush-btn plush-btn-primary">
                    ${this.orderIdx < data.orders.length - 1 ? '接待下一位家人 →' : '收好草本小手账 →'}
                  </button>
                `}
              </div>
            </div>

            <!-- Right: 6 Herbal Cards + Xiaoxiaopa's Study Notebook -->
            <div class="paper-card herbal-right">
              <div>
                <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.45em;">
                  <strong style="font-size:0.94em;color:#3C5535;">🌿 挑选 2 种温和草本入壶（点击查看小小趴的草本手账）</strong>
                  <span style="font-size:0.78em;color:#6D7D66;">已选 ${this.selectedHerbs.length} / 2</span>
                </div>

                <div class="herbs-shelf">
                  ${data.herbs.map(h => {
                    const isSel = this.selectedHerbs.includes(h.id);
                    return `
                      <button class="herb-card ${isSel ? 'selected' : ''}" data-herb="${h.id}" ${this.phase === 'served' ? 'disabled' : ''}>
                        <div class="herb-card-top">
                          <span class="herb-name">${h.icon} ${h.name}</span>
                          <span class="herb-tag">${h.tag}</span>
                        </div>
                        <div class="herb-note">${h.visualDesc}</div>
                      </button>
                    `;
                  }).join('')}
                </div>
              </div>

              <div class="herbal-note-box">
                ${this.phase === 'served' ? `
                  <strong style="color:#4D6B45;">📓 小小趴轻声收尾（${this.brewResult.isPerfect ? `✨ 绝妙配对：${order.teaName}！` : '🌿 温暖可口！'}）：</strong>
                  ${order.xiaopaClosing}
                ` : inspected ? `
                  <strong style="color:#4D6B45;">📓 小小趴念《${inspected.name}》笔记：</strong>
                  ${inspected.xiaopaNote}<br />
                  <span style="font-size:0.86em;color:#6D7D66;">${inspected.humbleTip}</span>
                ` : `
                  <strong style="color:#4D6B45;">📓 小小趴的手账提示：</strong>${order.hint}
                `}
              </div>
            </div>
          </div>
        </div>
      `;

      if (this.phase === 'pick') {
        this.root.querySelectorAll('[data-herb]').forEach(btn => {
          btn.addEventListener('click', () => {
            const id = btn.getAttribute('data-herb');
            this.inspectHerbId = id;
            const idx = this.selectedHerbs.indexOf(id);
            if (idx >= 0) {
              this.selectedHerbs.splice(idx, 1);
              global.CozyAudio.playSfx('click');
            } else if (this.selectedHerbs.length < 2) {
              this.selectedHerbs.push(id);
              global.CozyAudio.playSfx('plush');
            } else {
              this.selectedHerbs.shift();
              this.selectedHerbs.push(id);
              global.CozyAudio.playSfx('plush');
            }
            this.render();
          });
        });

        const brewBtn = this.root.querySelector('#btn-brew-tea');
        if (brewBtn) {
          brewBtn.addEventListener('click', () => this.brewTea(order, herbMap));
        }
      } else {
        const nextBtn = this.root.querySelector('#btn-herbal-next');
        if (nextBtn) {
          nextBtn.addEventListener('click', () => {
            global.CozyAudio.playSfx('page');
            if (this.orderIdx < data.orders.length - 1) {
              this.orderIdx++;
              this.selectedHerbs = [];
              this.inspectHerbId = null;
              this.phase = 'pick';
              this.brewResult = null;
              this.render();
            } else {
              this.api.completeBadge('herbal');
              global.CozyAudio.playSfx('success');
              this.phase = 'done';
              this.render();
            }
          });
        }
      }
    }

    brewTea(order, herbMap) {
      global.CozyAudio.playSfx('tea');
      const setA = new Set(this.selectedHerbs);
      const isPerfect = order.bestPair.every(h => setA.has(h));
      if (isPerfect) {
        this.perfectCount++;
        this.api.addCoins(8);
      } else {
        this.api.addCoins(4);
      }

      if (this.orderIdx >= 2) {
        this.api.unlockStar('star_03');
      }
      if (order.guest === 'boboge' || order.guest === 'beibeiji') {
        this.api.unlockStar('star_07');
      }

      const customName = `${herbMap[this.selectedHerbs[0]].name}${herbMap[this.selectedHerbs[1]].name}暖心茶`;
      this.brewResult = {
        isPerfect,
        teaLabel: isPerfect ? order.teaName : customName,
        reply: isPerfect ? order.perfectReply : order.okReply
      };
      this.phase = 'served';
      this.render();
    }

    renderSummary() {
      const paSrc = global.AssetsRegistry.getCharacterSrc('xiaoxiaopa', 'reading');
      this.root.innerHTML = `
        <div class="mg-shell">
          <div class="paper-card result-summary-card">
            <img src="${paSrc}" alt="小小趴" style="height:10em;object-fit:contain;" />
            <h3>🍵 百草寻香 · 全家六壶暖茶圆满沏好！</h3>
            <p>小小趴认真合上草本小手账，橙褐色的眼圈弯弯亮亮的：“今天为家里六位家人都泡了暖心花草茶（其中 ${this.perfectCount} 壶是手账满分绝配呢！）。我以后还要再多学一点，做懂草木、暖家人的小小中医！”</p>
            <div style="display:flex;gap:0.6em;flex-wrap:wrap;justify-content:center;">
              <span class="mg-pill-tag">获得「百草寻香」假日印章</span>
              <span class="mg-pill-tag">✨ 夜空里飘起一缕陈皮桂花星光</span>
            </div>
            <div class="result-actions-row">
              <button id="btn-herbal-replay" class="plush-btn plush-btn-warm">再泡一轮花草茶</button>
              <button id="btn-herbal-hub" class="plush-btn plush-btn-primary">回到暖灯客厅</button>
            </div>
          </div>
        </div>
      `;
      this.root.querySelector('#btn-herbal-replay').addEventListener('click', () => {
        global.CozyAudio.playSfx('click');
        this.start();
      });
      this.root.querySelector('#btn-herbal-hub').addEventListener('click', () => {
        global.CozyAudio.playSfx('click');
        this.api.goScreen('hub');
      });
    }
  }

  global.HerbalDeskGame = HerbalDeskGame;
})(window);
