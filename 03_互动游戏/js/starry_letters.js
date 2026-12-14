/**
 * 隐藏/收集亮点二：《云端星光信笺》
 * 仅属于玩家视角的深蓝云端画外独白：老外公在星光云端看着一家七口热热闹闹时的慈爱微笑。
 * 严守三层铁律：屋里的所有家人永远不知道老外公真的能看见、听见他们，绝不写成吊坠显灵或真实通话。
 */
(function (global) {
  'use strict';

  class StarryLettersView {
    constructor(rootEl, api) {
      this.root = rootEl;
      this.api = api;
      this.selectedId = 'star_01';
    }

    start() {
      const unlocked = this.api.getState().unlockedStars;
      if (unlocked.length > 0 && !unlocked.includes(this.selectedId)) {
        this.selectedId = unlocked[unlocked.length - 1];
      }
      this.api.markStarsRead();
      this.render();
    }

    render() {
      const letters = global.STORY_DATA.STARRY_LETTERS;
      const unlocked = new Set(this.api.getState().unlockedStars);
      const current = letters.find(l => l.id === this.selectedId) || letters[0];
      const isCurrentUnlocked = unlocked.has(current.id);

      // Build constellation polyline connecting stars in order
      const lineCoords = letters.map((l, idx) => {
        if (idx === 0) return '';
        const prev = letters[idx - 1];
        const bothLit = unlocked.has(prev.id) && unlocked.has(l.id);
        return `<line x1="${prev.pos.x}%" y1="${prev.pos.y}%" x2="${l.pos.x}%" y2="${l.pos.y}%"
                      stroke="${bothLit ? 'rgba(255,229,153,0.65)' : 'rgba(155,180,235,0.22)'}"
                      stroke-width="${bothLit ? '2.5' : '1.5'}"
                      stroke-dasharray="${bothLit ? '' : '6 6'}" />`;
      }).join('');

      this.root.innerHTML = `
        <div class="stars-shell">
          <!-- Left: Interactive Night Sky Constellation -->
          <div class="constellation-sky">
            <div class="sky-secret-badge">
              ✨ 云端星光信笺 · 已点亮 ${unlocked.size} / ${letters.length} 颗温柔星光（仅玩家视角可见）
            </div>
            <svg class="constellation-svg" preserveAspectRatio="none">
              ${lineCoords}
            </svg>
            ${letters.map((l, idx) => {
              const lit = unlocked.has(l.id);
              const sel = l.id === this.selectedId;
              return `
                <button class="star-node ${lit ? 'unlocked' : ''} ${sel ? 'selected' : ''}"
                        data-star="${l.id}"
                        style="left:${l.pos.x}%; top:${l.pos.y}%;">
                  <span class="star-orb"></span>
                  <span class="star-label">${lit ? l.title.split(' · ')[1] : `第 ${idx + 1} 颗星`}</span>
                </button>
              `;
            }).join('')}
          </div>

          <!-- Right: Grandpa's Cloud Narration Letter -->
          <div class="letter-parchment">
            ${isCurrentUnlocked ? `
              <div>
                <div class="letter-heading">${current.title}</div>
                <div class="letter-subtitle">${current.date}</div>
                <div class="letter-body">${current.content}</div>
              </div>
              <div>
                <div class="letter-sign">${current.sign}</div>
                <div class="letter-secret-footnote">
                  🌙 温柔的秘密：小毛斗和其他家人都不知道老外公真的能看见、听见他们。这封来自云端的微笑独白，只留在屏幕前的你心里。
                </div>
              </div>
            ` : `
              <div style="margin:auto;text-align:center;padding:1.5em;">
                <div style="font-size:2.8em;margin-bottom:0.35em;opacity:0.7;">🌠</div>
                <div class="letter-heading" style="color:#C2D4FA;">${current.title}</div>
                <p style="margin-top:0.8em;color:#AFC3F0;line-height:1.7;">
                  这颗星星还在云层里轻轻眨眼，等待着客厅里的下一段温暖故事……
                </p>
                <div style="margin-top:1.1em;display:inline-block;padding:0.45em 1.1em;border-radius:999px;background:rgba(255,229,153,0.14);border:1px solid rgba(255,229,153,0.45);color:#FFE599;font-size:0.88em;font-weight:700;">
                  点亮方式：${current.unlockHint}
                </div>
              </div>
              <div class="letter-secret-footnote">
                🌙 回到暖灯客厅陪家人们玩耍、喝茶、拍全家福，就能把夜空里的 8 颗温柔星星全部点亮。
              </div>
            `}
          </div>
        </div>
      `;

      this.root.querySelectorAll('[data-star]').forEach(btn => {
        btn.addEventListener('click', () => {
          const id = btn.getAttribute('data-star');
          this.selectedId = id;
          if (unlocked.has(id)) {
            global.CozyAudio.playSfx('star');
          } else {
            global.CozyAudio.playSfx('click');
          }
          this.render();
        });
      });
    }
  }

  global.StarryLettersView = StarryLettersView;
})(window);
