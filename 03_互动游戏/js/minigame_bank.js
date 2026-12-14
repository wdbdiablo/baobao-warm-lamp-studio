/**
 * 玩法一：《钱虎银行 · 今日营业》（7关全量正典版）
 * 核对家庭古怪存取款凭证 -> 盖下定制红木虎爪印章 -> 记录暖心账本 ->
 * 第7关压轴触发钱虎虎“洋气新丝带 vs 守护小金库”甜蜜纠结！
 */
(function (global) {
  'use strict';

  class QianhuBankGame {
    constructor(rootEl, api) {
      this.root = rootEl;
      this.api = api;
      this.caseIdx = 0;
      this.vaultScore = 100;
      this.warmthScore = 0;
      this.phase = 'play'; // 'play' | 'feedback' | 'done'
      this.picked = null;
      this.finalChoice = null;
    }

    start() {
      const data = global.STORY_DATA.BANK_DATA;
      this.caseIdx = 0;
      this.vaultScore = data.initialVault || 100;
      this.warmthScore = 0;
      this.phase = 'play';
      this.picked = null;
      this.finalChoice = null;
      this.render();
    }

    render() {
      const cases = global.STORY_DATA.BANK_DATA.cases;
      if (this.phase === 'done') {
        this.renderSummary();
        return;
      }

      const c = cases[this.caseIdx];
      const isSolo = (c.visitor === 'qianhuhu');
      const huhuExpr = (this.phase === 'feedback' && this.picked) ? this.picked.huhuAfterSprite : c.huhuSprite;
      const visitorExpr = (this.phase === 'feedback' && this.picked) ? this.picked.visitorAfterSprite : c.visitorSprite;

      const huhuSrc = global.AssetsRegistry.getCharacterSrc('qianhuhu', huhuExpr);
      const visitorSrc = global.AssetsRegistry.getCharacterSrc(c.visitor, visitorExpr);

      this.root.innerHTML = `
        <div class="mg-shell">
          <div class="mg-header-bar">
            <div class="mg-title-group">
              <span>🏦</span>
              <h2>钱虎银行 · 今日营业</h2>
              <span class="mg-pill-tag">第 ${this.caseIdx + 1} / ${cases.length} 笔委托 · ${c.title}</span>
            </div>
            <div class="mg-title-group">
              <span class="mg-pill-tag">小金库：<span class="gold-coin-ico">币</span> ${this.vaultScore}</span>
              <span class="mg-pill-tag">暖心度：❤️ ${Math.min(100, this.warmthScore)}</span>
            </div>
          </div>

          <div class="mg-main-grid bank-grid">
            <!-- Left: Mini Counter Stage -->
            <div class="paper-card bank-counter-stage">
              <div class="bank-characters-row">
                <div class="bank-actor ${this.phase === 'feedback' ? 'bounce' : ''}" style="${isSolo ? 'max-width:70%;' : ''}">
                  <img src="${huhuSrc}" alt="钱虎虎" />
                  <span class="actor-tag">钱虎虎 · 银行行长</span>
                </div>
                ${isSolo ? '' : `
                  <div class="bank-actor ${this.phase === 'play' ? 'bounce' : ''}">
                    <img src="${visitorSrc}" alt="${c.visitorName}" />
                    <span class="actor-tag">${c.visitorName}</span>
                  </div>
                `}
              </div>

              ${this.phase === 'play' ? `
                <div class="bank-speech-box" style="gap:0.35em;">
                  <div>
                    <span class="speech-who">${c.visitorName}：</span>
                    <span class="speech-line">${c.dialogue}</span>
                  </div>
                  <div style="border-top:1px dashed #E5CFA8;padding-top:0.3em;">
                    <span class="speech-who" style="color:#B56E14;">钱虎虎心里嘀咕：</span>
                    <span class="speech-line" style="font-size:0.86em;">${c.huhuReact}</span>
                  </div>
                </div>
              ` : `
                <div class="bank-speech-box" style="gap:0.35em;">
                  <div>
                    <span class="speech-who">钱虎虎：</span>
                    <span class="speech-line">${this.picked.huhuReply}</span>
                  </div>
                  <div style="border-top:1px dashed #E5CFA8;padding-top:0.3em;">
                    <span class="speech-who" style="color:#4D6C46;">${isSolo ? '打烊评价' : c.visitorName}：</span>
                    <span class="speech-line" style="font-size:0.86em;">${this.picked.visitorReply}</span>
                  </div>
                </div>
              `}
            </div>

            <!-- Right: Voucher Slip & Paw Stamp Desk -->
            <div class="paper-card bank-desk-panel">
              <div>
                <div class="slip-card">
                  <div class="slip-header">
                    <span class="slip-title">🐾 钱虎银行 · 业务凭证单</span>
                    <span style="font-size:0.78em;color:#8D6C4F;">编号 ${c.slipNo}</span>
                  </div>
                  <div class="slip-row"><span>来访家人</span><strong>${c.visitorName}</strong></div>
                  <div class="slip-row"><span>委托事项</span><strong>${c.title}</strong></div>
                  <div class="slip-row"><span>凭证详情</span><strong>${c.voucherItem}</strong></div>
                  <div id="bank-paw-stamp" class="paw-stamp-mark ${this.phase === 'feedback' ? 'stamped' : ''}">
                    🐾 ${this.picked ? this.picked.stampText : '虎爪核准'}
                  </div>
                  ${this.phase === 'feedback' && this.picked ? `
                    <div class="coin-float-pop">
                      ${this.picked.vaultDelta >= 0 ? '+' : ''}${this.picked.vaultDelta} 金库 | +${this.picked.warmthDelta} 暖心
                    </div>
                  ` : ''}
                </div>

                <div class="bank-choices">
                  ${this.phase === 'play' ? c.choices.map((ch, idx) => `
                    <button class="choice-card-btn" data-choice="${idx}">
                      <div>
                        <div class="choice-main">${ch.label}</div>
                        <div class="choice-sub">印章：「${ch.stampText}」</div>
                      </div>
                      <span class="choice-tag">${ch.vaultDelta >= 0 ? `+${ch.vaultDelta}币` : `${ch.vaultDelta}币`}</span>
                    </button>
                  `).join('') : `
                    <div class="herbal-note-box" style="margin-top:0.3em;">
                      <strong>📒 暖心账本记录：</strong>${this.picked.ledgerNote}
                    </div>
                    <div style="text-align:right;margin-top:0.45em;">
                      <button id="btn-bank-next" class="plush-btn plush-btn-primary">
                        ${this.caseIdx < cases.length - 1 ? '接待下一位家人 →' : '查看钱虎银行打烊战报 →'}
                      </button>
                    </div>
                  `}
                </div>
              </div>

              <div class="bank-vault-bar">
                <span>💡 点击决策，帮钱虎虎“咚”地盖下红木虎爪印章！</span>
                <span>总暖心币：<span class="gold-coin-ico">币</span> ${this.api.getState().coins}</span>
              </div>
            </div>
          </div>
        </div>
      `;

      if (this.phase === 'play') {
        this.root.querySelectorAll('[data-choice]').forEach(btn => {
          btn.addEventListener('click', () => {
            const idx = Number(btn.getAttribute('data-choice'));
            this.handleChoice(c, c.choices[idx]);
          });
        });
      } else {
        const nextBtn = this.root.querySelector('#btn-bank-next');
        if (nextBtn) {
          nextBtn.addEventListener('click', () => {
            global.CozyAudio.playSfx('page');
            if (this.caseIdx < cases.length - 1) {
              this.caseIdx++;
              this.phase = 'play';
              this.picked = null;
              this.render();
            } else {
              this.api.completeBadge('bank');
              global.CozyAudio.playSfx('success');
              this.phase = 'done';
              this.render();
            }
          });
        }
      }
    }

    handleChoice(caseItem, choice) {
      global.CozyAudio.playSfx('stamp');
      setTimeout(() => global.CozyAudio.playSfx('coin'), 130);

      this.vaultScore = Math.max(0, this.vaultScore + choice.vaultDelta);
      this.warmthScore += choice.warmthDelta;
      if (choice.vaultDelta > 0) {
        this.api.addCoins(choice.vaultDelta);
      } else {
        // Every completed family business still rewards warm coins to global pouch
        this.api.addCoins(8);
      }

      // Milestone triggers aligned with lore-director Starry Letters
      if (this.caseIdx >= 2) {
        this.api.unlockStar('star_02');
      }
      if (caseItem.visitor === 'puffin') {
        this.api.markFlag('puffinBank');
      }
      if (caseItem.visitor === 'beibeiji' || caseItem.visitor === 'boboge') {
        this.api.unlockStar('star_07');
      }
      if (caseItem.isDilemma) {
        this.finalChoice = choice;
      }

      this.picked = choice;
      this.phase = 'feedback';
      this.render();
    }

    renderSummary() {
      const huhuSrc = global.AssetsRegistry.getCharacterSrc('qianhuhu', this.finalChoice ? this.finalChoice.huhuAfterSprite : 'stylish');
      this.root.innerHTML = `
        <div class="mg-shell">
          <div class="paper-card result-summary-card">
            <img src="${huhuSrc}" alt="钱虎虎" style="height:10em;object-fit:contain;" />
            <h3>🐾 钱虎银行 · 今日营业圆满打烊！</h3>
            <p>${this.finalChoice ? this.finalChoice.huhuReply : '今天的每一笔小账都记得明明白白！'}<br /><strong>${this.finalChoice ? this.finalChoice.visitorReply : ''}</strong></p>
            <div style="display:flex;gap:0.6em;flex-wrap:wrap;justify-content:center;">
              <span class="mg-pill-tag">小金库结余 <span class="gold-coin-ico">币</span> ${this.vaultScore}</span>
              <span class="mg-pill-tag">全家暖心度 ❤️ ${Math.min(100, this.warmthScore)}</span>
              <span class="mg-pill-tag">获得「钱虎银行」假日印章</span>
            </div>
            <div class="result-actions-row">
              <button id="btn-bank-replay" class="plush-btn plush-btn-warm">重新营业一轮</button>
              <button id="btn-bank-hub" class="plush-btn plush-btn-primary">回到暖灯客厅</button>
            </div>
          </div>
        </div>
      `;
      this.root.querySelector('#btn-bank-replay').addEventListener('click', () => {
        global.CozyAudio.playSfx('click');
        this.start();
      });
      this.root.querySelector('#btn-bank-hub').addEventListener('click', () => {
        global.CozyAudio.playSfx('click');
        this.api.goScreen('hub');
      });
    }
  }

  global.QianhuBankGame = QianhuBankGame;
})(window);
