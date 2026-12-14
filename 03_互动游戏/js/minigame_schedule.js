/**
 * 玩法四：《王抱抱 · 小太阳的急救日程》（4关支持4步/5步拖拽+点击排程全量正典版）
 * 热心小太阳王抱抱一口答应了全家的心愿，在 puffin 干脆温和的提醒下理清顺序，
 * 支持点击与拖拽排序、卡槽拖拽互换，排错触发爆笑暖心提示，零惩罚即时调整！
 */
(function (global) {
  'use strict';

  class ScheduleGame {
    constructor(rootEl, api) {
      this.root = rootEl;
      this.api = api;
      this.stageIdx = 0;
      this.slots = [];
      this.shuffledTasks = [];
      this.phase = 'arrange'; // 'arrange' | 'cleared' | 'done'
      this.feedbackMsg = '';
      this.puffinMsg = '';
      this.baobaoExpr = 'sheepish';
      this.puffinExpr = 'sassy';
    }

    start() {
      this.stageIdx = 0;
      this.loadStage(0);
    }

    loadStage(idx) {
      const stage = global.STORY_DATA.SCHEDULE_DATA.stages[idx];
      this.stageIdx = idx;
      const n = stage.tasks.length;
      this.slots = new Array(n).fill(null);
      // Deterministic non-trivial scramble for 4 or 5 tasks
      const perm = n === 5 ? [2, 0, 4, 1, 3] : [2, 0, 3, 1];
      this.shuffledTasks = perm.map(i => stage.tasks[i]);
      this.phase = 'arrange';
      this.feedbackMsg = stage.baobaoIntro;
      this.puffinMsg = stage.puffinHint;
      this.baobaoExpr = 'sheepish';
      this.puffinExpr = 'sassy';
      this.render();
    }

    render() {
      const data = global.STORY_DATA.SCHEDULE_DATA;
      if (this.phase === 'done') {
        this.renderSummary();
        return;
      }

      const stage = data.stages[this.stageIdx];
      const n = stage.tasks.length;
      const baobaoSrc = global.AssetsRegistry.getCharacterSrc('wangbaobao', this.baobaoExpr);
      const puffinSrc = global.AssetsRegistry.getCharacterSrc('puffin', this.puffinExpr);
      const placedIds = new Set(this.slots.filter(Boolean).map(t => t.id));
      const allFilled = this.slots.every(Boolean);

      this.root.innerHTML = `
        <div class="mg-shell">
          <div class="mg-header-bar">
            <div class="mg-title-group">
              <span>☀️</span>
              <h2>王抱抱 · 小太阳的急救日程</h2>
              <span class="mg-pill-tag">${stage.title}（${this.stageIdx + 1}/${data.stages.length}）</span>
            </div>
            <div class="mg-title-group">
              <button id="btn-sched-clear" class="plush-btn plush-btn-sm">清空重排</button>
            </div>
          </div>

          <div class="mg-main-grid schedule-grid">
            <!-- Left: Wangbaobao & puffin dialogue -->
            <div class="paper-card schedule-left">
              <div class="schedule-couple">
                <img src="${baobaoSrc}" alt="王抱抱" />
                <img src="${puffinSrc}" alt="puffin" />
              </div>

              <div class="bank-speech-box" style="min-height:4.3em;">
                <div class="speech-who" style="color:#2D7872;">puffin</div>
                <div class="speech-line">${this.puffinMsg}</div>
              </div>

              <div class="bank-speech-box" style="min-height:4.3em;background:#FFF8E7;">
                <div class="speech-who" style="color:#BC6B20;">王抱抱</div>
                <div class="speech-line">${this.feedbackMsg}</div>
              </div>
            </div>

            <!-- Right: Dynamic 4 or 5 Time Slots + Task Pool -->
            <div class="paper-card schedule-right">
              <div>
                <div style="margin-bottom:0.4em;font-size:0.83em;font-weight:800;color:var(--ink-soft);">
                  🕒 点击或拖拽下方 ${n} 张心愿卡排入顺序时间轴（点已填格子可取出，也可拖拽格与格互换）：
                </div>

                <div class="schedule-slots-row ${n === 5 ? 'cols-5' : ''}">
                  ${stage.slots.map((label, sIdx) => {
                    const placed = this.slots[sIdx];
                    return `
                      <div class="time-slot-box ${placed ? 'filled' : ''}" data-slot="${sIdx}" draggable="${placed ? 'true' : 'false'}">
                        <span class="slot-time-badge">${label}</span>
                        ${placed ? `
                          <div class="slot-content-title">${placed.icon} ${placed.title}</div>
                        ` : `
                          <div class="slot-content-who" style="text-align:center;margin:auto 0;">拖放或点击…</div>
                        `}
                      </div>
                    `;
                  }).join('')}
                </div>
              </div>

              <div>
                <div class="task-pool-row ${n === 5 ? 'cols-5' : ''}">
                  ${this.shuffledTasks.map(task => {
                    const isPlaced = placedIds.has(task.id);
                    const canUse = !isPlaced && this.phase !== 'cleared';
                    return `
                      <div class="task-card-item ${isPlaced || this.phase === 'cleared' ? 'placed' : ''}" role="button" tabindex="${canUse ? '0' : '-1'}" aria-disabled="${canUse ? 'false' : 'true'}" data-task="${task.id}" draggable="${canUse ? 'true' : 'false'}">
                        <span class="task-card-ico">${task.icon}</span>
                        <div class="task-card-body">
                          <strong>${task.title}</strong>
                          <span>${task.who}</span>
                        </div>
                      </div>
                    `;
                  }).join('')}
                </div>

                <div style="display:flex;justify-content:flex-end;gap:0.65em;margin-top:0.55em;">
                  ${this.phase === 'arrange' ? `
                    <button id="btn-sched-check" class="plush-btn plush-btn-primary" ${allFilled ? '' : 'disabled'}>
                      ✅ 交给 puffin 检查日程
                    </button>
                  ` : `
                    <button id="btn-sched-next" class="plush-btn plush-btn-primary">
                      ${this.stageIdx < data.stages.length - 1 ? '进入下一关日程 →' : '查看小太阳圆满成绩 →'}
                    </button>
                  `}
                </div>
              </div>
            </div>
          </div>
        </div>
      `;

      // Bind task clicks, keyboard accessibility, & native HTML5 dragstart (works 100% in Chrome!)
      this.root.querySelectorAll('[data-task]').forEach(card => {
        const placeCard = () => {
          if (this.phase === 'cleared' || card.classList.contains('placed')) return;
          const taskId = card.getAttribute('data-task');
          const task = stage.tasks.find(t => t.id === taskId);
          const emptyIdx = this.slots.findIndex(s => s === null);
          if (task && emptyIdx >= 0) {
            this.slots[emptyIdx] = task;
            global.CozyAudio.playSfx('plush');
            this.render();
          }
        };
        card.addEventListener('click', placeCard);
        card.addEventListener('keydown', (e) => {
          if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault();
            placeCard();
          }
        });
        card.addEventListener('dragstart', (e) => {
          if (this.phase === 'cleared' || card.classList.contains('placed')) {
            e.preventDefault();
            return;
          }
          e.dataTransfer.effectAllowed = 'move';
          e.dataTransfer.setData('text/plain', 'task:' + card.getAttribute('data-task'));
        });
      });

      if (this.phase === 'arrange') {
        this.root.querySelectorAll('[data-slot]').forEach(box => {
          const sIdx = Number(box.getAttribute('data-slot'));
          box.addEventListener('click', () => {
            if (this.slots[sIdx]) {
              this.slots[sIdx] = null;
              global.CozyAudio.playSfx('click');
              this.render();
            }
          });
          box.addEventListener('dragstart', (e) => {
            if (!this.slots[sIdx]) { e.preventDefault(); return; }
            e.dataTransfer.setData('text/plain', 'slot:' + sIdx);
          });
          box.addEventListener('dragover', (e) => {
            e.preventDefault();
            box.classList.add('drag-over');
          });
          box.addEventListener('dragleave', () => box.classList.remove('drag-over'));
          box.addEventListener('drop', (e) => {
            e.preventDefault();
            box.classList.remove('drag-over');
            const payload = e.dataTransfer.getData('text/plain');
            if (!payload) return;
            if (payload.startsWith('task:')) {
              const taskId = payload.slice(5);
              const task = stage.tasks.find(t => t.id === taskId);
              if (task) {
                this.slots[sIdx] = task;
                global.CozyAudio.playSfx('plush');
                this.render();
              }
            } else if (payload.startsWith('slot:')) {
              const fromIdx = Number(payload.slice(5));
              if (!Number.isNaN(fromIdx) && fromIdx !== sIdx) {
                const tmp = this.slots[sIdx];
                this.slots[sIdx] = this.slots[fromIdx];
                this.slots[fromIdx] = tmp;
                global.CozyAudio.playSfx('plush');
                this.render();
              }
            }
          });
        });
      }

      const clearBtn = this.root.querySelector('#btn-sched-clear');
      if (clearBtn) {
        clearBtn.addEventListener('click', () => {
          if (this.phase === 'cleared') return;
          this.slots = new Array(n).fill(null);
          global.CozyAudio.playSfx('click');
          this.render();
        });
      }

      const checkBtn = this.root.querySelector('#btn-sched-check');
      if (checkBtn) {
        checkBtn.addEventListener('click', () => this.checkOrder(stage));
      }

      const nextBtn = this.root.querySelector('#btn-sched-next');
      if (nextBtn) {
        nextBtn.addEventListener('click', () => {
          global.CozyAudio.playSfx('page');
          if (this.stageIdx < data.stages.length - 1) {
            this.loadStage(this.stageIdx + 1);
          } else {
            this.api.completeBadge('schedule');
            this.api.unlockStar('star_05');
            this.api.markFlag('puffinSchedule');
            global.CozyAudio.playSfx('success');
            this.phase = 'done';
            this.render();
          }
        });
      }
    }

    checkOrder(stage) {
      const correct = this.slots.every((task, idx) => task && task.order === idx);
      if (correct) {
        global.CozyAudio.playSfx('success');
        this.api.addCoins(10);
        this.baobaoExpr = 'happy';
        this.puffinExpr = 'warm';
        this.feedbackMsg = stage.winBaobao;
        this.puffinMsg = stage.winPuffin;
        this.phase = 'cleared';
        this.render();
      } else {
        global.CozyAudio.playSfx('gentle_no');
        this.baobaoExpr = 'sheepish';
        this.puffinExpr = 'sassy';
        this.feedbackMsg = stage.wrongJoke;
        this.render();
      }
    }

    renderSummary() {
      const baobaoSrc = global.AssetsRegistry.getCharacterSrc('wangbaobao', 'happy');
      const puffinSrc = global.AssetsRegistry.getCharacterSrc('puffin', 'warm');
      this.root.innerHTML = `
        <div class="mg-shell">
          <div class="paper-card result-summary-card">
            <div style="display:flex;gap:1em;align-items:flex-end;height:10em;">
              <img src="${baobaoSrc}" alt="王抱抱" style="height:100%;object-fit:contain;" />
              <img src="${puffinSrc}" alt="puffin" style="height:94%;object-fit:contain;" />
            </div>
            <h3>☀️ 小太阳急救日程 · 四关圆满达成！</h3>
            <p>王抱抱摇着垂耳开心大笑：“呼——四关全部圆满达成！原来先列顺序再热心答应，真的能让全家都舒舒服服的！”<br />puffin 温柔歪头展翅：“你本来就是家里最暖的小太阳呀，抱抱。今天辛苦啦。”</p>
            <div style="display:flex;gap:0.6em;flex-wrap:wrap;justify-content:center;">
              <span class="mg-pill-tag">获得「小太阳日程」假日印章</span>
              <span class="mg-pill-tag">✨ 第五颗星光已在夜空点亮</span>
            </div>
            <div class="result-actions-row">
              <button id="btn-sched-replay" class="plush-btn plush-btn-warm">再玩一次日程挑战</button>
              <button id="btn-sched-hub" class="plush-btn plush-btn-primary">回到暖灯客厅</button>
            </div>
          </div>
        </div>
      `;
      this.root.querySelector('#btn-sched-replay').addEventListener('click', () => {
        global.CozyAudio.playSfx('click');
        this.start();
      });
      this.root.querySelector('#btn-sched-hub').addEventListener('click', () => {
        global.CozyAudio.playSfx('click');
        this.api.goScreen('hub');
      });
    }
  }

  global.ScheduleGame = ScheduleGame;
})(window);
