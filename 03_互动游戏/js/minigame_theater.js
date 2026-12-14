/**
 * 玩法三：《暖灯地毯 · 妹姑别打我！（小毛斗传家宝剧场）》（5幕多分支正典版）
 * 严守老外公三层铁律：第3幕切换单水滴 xiaomaodou_calling 差分（胸前空白无重复吊坠），
 * 绝不添加发光、电波、法阵或老外公回话！第三层真相仅通过星光信笺让玩家独自知晓。
 */
(function (global) {
  'use strict';

  class LivingRoomTheater {
    constructor(rootEl, api) {
      this.root = rootEl;
      this.api = api;
      this.actIdx = 0;
      this.subPhase = 'setup'; // 'setup' | 'reaction' | 'ending'
      this.activeLines = [];
      this.lineIdx = 0;
      this.chosenEnding = null;
      this.exploredChoiceIds = new Set();
    }

    start() {
      this.actIdx = 0;
      this.loadAct(0);
    }

    loadAct(idx) {
      const act = global.STORY_DATA.THEATER_DATA.acts[idx];
      this.actIdx = idx;
      this.subPhase = 'setup';
      this.activeLines = act.speakers || [];
      this.lineIdx = 0;
      if (act.sfx) {
        global.CozyAudio.playSfx(act.sfx);
      }
      this.render();
    }

    render() {
      const data = global.STORY_DATA.THEATER_DATA;
      const act = data.acts[this.actIdx];

      if (this.subPhase === 'ending' && this.chosenEnding) {
        this.renderEnding();
        return;
      }

      const curLine = this.activeLines[this.lineIdx] || this.activeLines[0];
      const speakerInfo = global.STORY_DATA.CHARACTERS[curLine.char];
      const isLastLine = this.lineIdx >= this.activeLines.length - 1;

      // Gather unique actors present in current sequence
      const actorMap = new Map();
      this.activeLines.forEach(s => {
        actorMap.set(s.char, { id: s.char, expr: s.sprite, anim: s.anim || '' });
      });
      // Always update active speaker's expression to exact current line's sprite
      actorMap.set(curLine.char, { id: curLine.char, expr: curLine.sprite, anim: curLine.anim || '' });
      // Add supporting visual partner on Act 3/4 single-speaker intro so stage feels lively
      if (actorMap.size === 1) {
        if (act.act === 3 && !actorMap.has('qianhuhu')) {
          actorMap.set('qianhuhu', { id: 'qianhuhu', expr: 'hero', anim: '' });
        } else if (act.act === 4 && !actorMap.has('boboge')) {
          actorMap.set('boboge', { id: 'boboge', expr: 'listening', anim: '' });
          actorMap.set('xiaomaodou', { id: 'xiaomaodou', expr: 'calling', anim: '' });
        }
      }

      const actorsHtml = Array.from(actorMap.values()).map(a => {
        const src = global.AssetsRegistry.getCharacterSrc(a.id, a.expr);
        const charName = global.STORY_DATA.CHARACTERS[a.id].name;
        const isSpeaker = a.id === curLine.char;
        const cls = [
          'theater-actor',
          isSpeaker ? 'active-speaker' : 'dimmed',
          a.anim === 'wobble' ? 'wobble' : ''
        ].join(' ');
        return `
          <div class="${cls}">
            <img src="${src}" alt="${charName}" />
            <span class="actor-tag">${charName}</span>
          </div>
        `;
      }).join('');

      let controlsHtml = '';
      if (!isLastLine) {
        controlsHtml = `
          <div class="theater-choices-row">
            <button id="btn-theater-next-line" class="plush-btn plush-btn-primary">继续下一句 →</button>
          </div>
        `;
      } else if (this.subPhase === 'setup') {
        controlsHtml = `
          <div style="font-size:0.82em;font-weight:800;color:var(--amber-deep);">${act.prompt}</div>
          <div class="theater-choices-row">
            ${act.choices.map((ch, idx) => `
              <button class="plush-btn ${idx === 0 ? 'plush-btn-primary' : 'plush-btn-warm'}" data-choice="${idx}">
                ${ch.text}
              </button>
            `).join('')}
          </div>
        `;
      } else {
        controlsHtml = `
          <div class="theater-choices-row">
            <button id="btn-theater-next-act" class="plush-btn plush-btn-primary">
              进入下一幕：${data.acts[this.actIdx + 1] ? data.acts[this.actIdx + 1].title : '谢幕'} →
            </button>
          </div>
        `;
      }

      this.root.innerHTML = `
        <div class="theater-shell">
          <div class="mg-header-bar">
            <div class="mg-title-group">
              <span>🎭</span>
              <h2>${data.title}</h2>
              <span class="mg-pill-tag">${act.title}</span>
            </div>
            <div class="mg-title-group">
              <span class="branch-dots">已体验分支选择：${this.exploredChoiceIds.size}</span>
              <button id="btn-theater-restart-sm" class="plush-btn plush-btn-sm">从第一幕重演</button>
            </div>
          </div>

          <div class="theater-stage-area">
            ${actorsHtml}
          </div>

          <div class="paper-card theater-dialog-box">
            <div class="theater-meta-row">
              <span class="theater-speaker-pill">${speakerInfo.name}</span>
              <span class="theater-act-label">${this.subPhase === 'setup' && this.lineIdx === 0 ? act.narration : `第 ${act.act} / ${data.acts.length} 幕`}</span>
            </div>
            <div class="theater-text">${curLine.line}</div>
            ${controlsHtml}
          </div>
        </div>
      `;

      this.root.querySelector('#btn-theater-restart-sm').addEventListener('click', () => {
        global.CozyAudio.playSfx('page');
        this.start();
      });

      const nextLineBtn = this.root.querySelector('#btn-theater-next-line');
      if (nextLineBtn) {
        nextLineBtn.addEventListener('click', () => {
          global.CozyAudio.playSfx('plush');
          this.lineIdx++;
          this.render();
        });
      }

      const nextActBtn = this.root.querySelector('#btn-theater-next-act');
      if (nextActBtn) {
        nextActBtn.addEventListener('click', () => {
          global.CozyAudio.playSfx('page');
          this.loadAct(this.actIdx + 1);
        });
      }

      this.root.querySelectorAll('[data-choice]').forEach(btn => {
        btn.addEventListener('click', () => {
          const ch = act.choices[Number(btn.getAttribute('data-choice'))];
          this.exploredChoiceIds.add(ch.id);
          if (ch.sfx) global.CozyAudio.playSfx(ch.sfx);

          if (ch.endingTitle) {
            this.chosenEnding = ch;
            this.subPhase = 'ending';
            this.api.completeBadge('theater');
            this.api.unlockStar('star_04');
            this.render();
          } else {
            this.subPhase = 'reaction';
            this.activeLines = ch.reaction || [];
            this.lineIdx = 0;
            this.render();
          }
        });
      });
    }

    renderEnding() {
      const douSrc = global.AssetsRegistry.getCharacterSrc('xiaomaodou', 'hero');
      const huhuSrc = global.AssetsRegistry.getCharacterSrc('qianhuhu', 'stylish');
      const paSrc = global.AssetsRegistry.getCharacterSrc('xiaoxiaopa', 'hero');
      this.root.innerHTML = `
        <div class="mg-shell">
          <div class="paper-card result-summary-card">
            <div style="display:flex;gap:0.9em;align-items:flex-end;height:9.5em;">
              <img src="${huhuSrc}" alt="钱虎虎" style="height:96%;object-fit:contain;" />
              <img src="${douSrc}" alt="小毛斗" style="height:90%;object-fit:contain;" />
              <img src="${paSrc}" alt="小小趴" style="height:74%;object-fit:contain;" />
            </div>
            <h3>🎭 剧场谢幕 · 「${this.chosenEnding.endingTitle}」</h3>
            <p>${this.chosenEnding.endingNote}</p>
            <div style="display:flex;gap:0.6em;flex-wrap:wrap;justify-content:center;">
              <span class="mg-pill-tag">获得「客厅剧场」假日印章</span>
              <span class="mg-pill-tag">✨ 第四颗云端星光已悄悄点亮</span>
            </div>
            <div class="result-actions-row">
              <button id="btn-theater-replay" class="plush-btn plush-btn-warm">🔄 重演体验其他分支</button>
              <button id="btn-theater-stars" class="plush-btn plush-btn-sage">🌙 去看看亮起的星光信笺</button>
              <button id="btn-theater-hub" class="plush-btn plush-btn-primary">🏠 回到暖灯客厅</button>
            </div>
          </div>
        </div>
      `;
      this.root.querySelector('#btn-theater-replay').addEventListener('click', () => {
        global.CozyAudio.playSfx('page');
        this.start();
      });
      this.root.querySelector('#btn-theater-stars').addEventListener('click', () => {
        global.CozyAudio.playSfx('star');
        this.api.goScreen('stars');
      });
      this.root.querySelector('#btn-theater-hub').addEventListener('click', () => {
        global.CozyAudio.playSfx('click');
        this.api.goScreen('hub');
      });
    }
  }

  global.LivingRoomTheater = LivingRoomTheater;
})(window);
