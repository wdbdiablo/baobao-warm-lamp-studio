/**
 * 隐藏/收集亮点一：《暖灯照相馆 · 全家坐近一点》
 * 支持把全部 7 位全新毛绒家人与小道具自由拖拽到暖灯沙发/星夜云端等场景中，
 * 调节大小、翻转、切换多表情、调节层级，并一键渲染下载真正的 1920×1080 高清 PNG 全家福！
 */
(function (global) {
  'use strict';

  const BACKGROUNDS = [
    { id: 'photo', name: '暖灯沙发' },
    { id: 'living', name: '客厅大厅' },
    { id: 'stars', name: '星夜云端' },
    { id: 'bank', name: '钱虎银行' },
    { id: 'herbal', name: '本草书桌' }
  ];

  // Cozy "奶奶招呼：全家坐近一点" default arrangement aligned directly onto the knit sofa (exact canon height ratios!)
  const COZY_PRESET = [
    { kind: 'char', charId: 'boboge', expr: 'hero', x: 24, y: 54, scale: 1.10, flip: false },
    { kind: 'char', charId: 'wangbaobao', expr: 'happy', x: 37, y: 59, scale: 0.92, flip: false },
    { kind: 'char', charId: 'puffin', expr: 'warm', x: 49, y: 63, scale: 0.70, flip: false },
    { kind: 'char', charId: 'qianhuhu', expr: 'stylish', x: 61, y: 61, scale: 0.82, flip: false },
    { kind: 'char', charId: 'beibeiji', expr: 'hero', x: 75, y: 55, scale: 1.02, flip: false },
    { kind: 'char', charId: 'xiaomaodou', expr: 'hero', x: 43, y: 76, scale: 0.75, flip: false },
    { kind: 'char', charId: 'xiaoxiaopa', expr: 'hero', x: 56, y: 80, scale: 0.48, flip: false },
    { kind: 'sticker', stickerId: 'lampglow', x: 50, y: 24, scale: 0.76, flip: false }
  ];

  class PhotoStudio {
    constructor(rootEl, api) {
      this.root = rootEl;
      this.api = api;
      this.bgId = 'photo';
      this.items = [];
      this.nextUid = 1;
      this.selectedUid = null;
      this.dragState = null;
      this.caption = '抱抱一家 · 暖灯假日全家福';
      this.exportBusy = false;
      this.resetToPreset();
    }

    start() {
      this.render();
    }

    resetToPreset() {
      this.items = [];
      this.nextUid = 1;
      COZY_PRESET.forEach(p => {
        this.items.push(Object.assign({ uid: this.nextUid++ }, p));
      });
      this.selectedUid = this.items[1] ? this.items[1].uid : null;
    }

    getItemSrc(item) {
      if (item.kind === 'char') {
        return global.AssetsRegistry.getCharacterSrc(item.charId, item.expr);
      }
      const st = global.AssetsRegistry.STICKERS.find(s => s.id === item.stickerId);
      return st ? st.svg : '';
    }

    getItemLabel(item) {
      if (item.kind === 'char') {
        return global.STORY_DATA.CHARACTERS[item.charId].name;
      }
      const st = global.AssetsRegistry.STICKERS.find(s => s.id === item.stickerId);
      return st ? st.name : '贴纸';
    }

    render() {
      const bgSrc = global.AssetsRegistry.getSceneSrc(this.bgId);
      const bgFallback = global.AssetsRegistry.getSceneFallbackStyle(this.bgId);
      const selItem = this.items.find(i => i.uid === this.selectedUid) || null;
      const chars = Object.values(global.STORY_DATA.CHARACTERS);

      this.root.innerHTML = `
        <div class="photo-shell">
          <!-- Left: Interactive Photo Stage -->
          <div class="photo-canvas-wrap">
            <div id="photo-frame-stage" class="photo-frame-stage">
              <div id="photo-bg-fallback" style="background:${bgFallback};"></div>
              ${bgSrc ? `<img id="photo-bg-preview" src="${bgSrc}" alt="" />` : ''}
              <div id="photo-items-layer" class="photo-items-layer">
                ${this.items.map((it, zIdx) => {
                  const isSel = it.uid === this.selectedUid;
                  let sizeStyle;
                  if (it.kind === 'char') {
                    const hPct = (34 * it.scale).toFixed(2);
                    sizeStyle = `height:${hPct}%; width:auto;`;
                  } else {
                    const baseW = it.stickerId === 'bunting' ? 26 : 11;
                    sizeStyle = `width:${(baseW * it.scale).toFixed(2)}%; height:auto;`;
                  }
                  return `
                    <div class="photo-item ${it.kind === 'char' ? 'photo-item-char' : ''} ${isSel ? 'selected' : ''}"
                         data-uid="${it.uid}"
                         style="left:${it.x}%; top:${it.y}%; ${sizeStyle} z-index:${zIdx + 5}; transform:translate(-50%,-50%) scaleX(${it.flip ? -1 : 1});">
                      <img src="${this.getItemSrc(it)}" alt="${this.getItemLabel(it)}" />
                    </div>
                  `;
                }).join('')}
              </div>
              <div id="photo-flash-fx" class="photo-flash-fx"></div>
            </div>

            <div class="photo-bottom-bar">
              <span style="font-size:0.8em;font-weight:700;color:var(--ink-soft);">
                💡 焙焙鸡奶奶挪出了位置、波波哥爷爷架好了相机——自由拖拽摆拍并导出高清 PNG！
              </span>
              <div style="display:flex;gap:0.55em;">
                <button id="btn-photo-preset" class="plush-btn plush-btn-sm plush-btn-warm">👵 全家坐近一点</button>
                <button id="btn-photo-export" class="plush-btn plush-btn-primary">
                  📸 咔嚓！保存高清 PNG 全家福
                </button>
              </div>
            </div>
          </div>

          <!-- Right: Studio Controls Sidebar -->
          <div class="paper-card photo-sidebar">
            <div>
              <div class="photo-sec-title">🖼️ 切换拍照背景</div>
              <div class="photo-chip-grid">
                ${BACKGROUNDS.map(bg => `
                  <button class="photo-mini-chip ${bg.id === this.bgId ? 'active' : ''}" data-bg="${bg.id}">
                    ${bg.name}
                  </button>
                `).join('')}
              </div>
            </div>

            <div>
              <div class="photo-sec-title">🧸 添加毛绒家人（点击上场）</div>
              <div class="photo-chip-grid">
                ${chars.map(c => `
                  <button class="photo-mini-chip" data-add-char="${c.id}">+ ${c.name}</button>
                `).join('')}
              </div>
            </div>

            <div>
              <div class="photo-sec-title">🎀 添加温馨小道具</div>
              <div class="photo-chip-grid">
                ${global.AssetsRegistry.STICKERS.map(st => `
                  <button class="photo-mini-chip" data-add-sticker="${st.id}">+ ${st.name}</button>
                `).join('')}
              </div>
            </div>

            <div class="photo-selected-controls">
              <div class="photo-sec-title" style="margin-bottom:0;">
                ✨ 当前选中：${selItem ? this.getItemLabel(selItem) : '（点击画面中的角色或道具）'}
              </div>
              ${selItem ? `
                <div class="photo-slider-row">
                  <span>大小</span>
                  <input id="photo-scale-slider" type="range" min="0.45" max="1.8" step="0.05" value="${selItem.scale}" />
                  <span>${Math.round(selItem.scale * 100)}%</span>
                </div>
                ${selItem.kind === 'char' ? `
                  <div>
                    <div style="font-size:0.74em;font-weight:700;margin-bottom:0.25em;color:var(--ink-soft);">切换表情：</div>
                    <div class="photo-chip-grid">
                      ${global.STORY_DATA.CHARACTERS[selItem.charId].expressions.map(ex => `
                        <button class="photo-mini-chip ${selItem.expr === ex.id ? 'active' : ''}" data-expr="${ex.id}">
                          ${ex.label}
                        </button>
                      `).join('')}
                    </div>
                  </div>
                ` : ''}
                <div class="photo-chip-grid" style="margin-top:0.2em;">
                  <button id="btn-item-flip" class="photo-mini-chip">↔ 左右翻转</button>
                  <button id="btn-item-front" class="photo-mini-chip">⬆ 置于最前</button>
                  <button id="btn-item-del" class="photo-mini-chip" style="color:#B03022;">🗑 移出画面</button>
                </div>
              ` : `
                <div style="font-size:0.78em;color:var(--ink-soft);">
                  点选画面里任意一位毛绒家人，就可以调整大小、翻转方向、切换表情和前后层级！
                </div>
              `}
            </div>
          </div>
        </div>
      `;

      this.bindEvents();
    }

    bindEvents() {
      const stage = this.root.querySelector('#photo-frame-stage');

      // Drag & Select items
      this.root.querySelectorAll('.photo-item').forEach(el => {
        el.addEventListener('pointerdown', (e) => {
          e.preventDefault();
          e.stopPropagation();
          const uid = Number(el.getAttribute('data-uid'));
          const item = this.items.find(i => i.uid === uid);
          if (!item) return;

          if (this.selectedUid !== uid) {
            this.selectedUid = uid;
            global.CozyAudio.playSfx('plush');
            this.root.querySelectorAll('.photo-item').forEach(n => n.classList.remove('selected'));
            el.classList.add('selected');
            this.updateSidebarSelection();
          }

          const rect = stage.getBoundingClientRect();
          this.dragState = {
            uid,
            el,
            rect,
            startX: e.clientX,
            startY: e.clientY,
            origX: item.x,
            origY: item.y
          };
          try { el.setPointerCapture(e.pointerId); } catch (_) {}
        });

        el.addEventListener('pointermove', (e) => {
          if (!this.dragState || this.dragState.uid !== Number(el.getAttribute('data-uid'))) return;
          const item = this.items.find(i => i.uid === this.dragState.uid);
          if (!item) return;
          const dxPct = ((e.clientX - this.dragState.startX) / this.dragState.rect.width) * 100;
          const dyPct = ((e.clientY - this.dragState.startY) / this.dragState.rect.height) * 100;
          item.x = Math.max(4, Math.min(96, this.dragState.origX + dxPct));
          item.y = Math.max(6, Math.min(94, this.dragState.origY + dyPct));
          el.style.left = item.x + '%';
          el.style.top = item.y + '%';
        });

        const endDrag = () => { this.dragState = null; };
        el.addEventListener('pointerup', endDrag);
        el.addEventListener('pointercancel', endDrag);
      });

      // Background switcher
      this.root.querySelectorAll('[data-bg]').forEach(btn => {
        btn.addEventListener('click', () => {
          this.bgId = btn.getAttribute('data-bg');
          global.CozyAudio.playSfx('page');
          this.render();
        });
      });

      // Add character
      this.root.querySelectorAll('[data-add-char]').forEach(btn => {
        btn.addEventListener('click', () => {
          const charId = btn.getAttribute('data-add-char');
          const uid = this.nextUid++;
          this.items.push({
            uid,
            kind: 'char',
            charId,
            expr: 'hero',
            x: 42 + (Math.random() * 16 - 8),
            y: 58 + (Math.random() * 10 - 5),
            scale: charId === 'xiaoxiaopa' ? 0.78 : 0.95,
            flip: false
          });
          this.selectedUid = uid;
          global.CozyAudio.playSfx('plush');
          this.render();
        });
      });

      // Add sticker
      this.root.querySelectorAll('[data-add-sticker]').forEach(btn => {
        btn.addEventListener('click', () => {
          const stickerId = btn.getAttribute('data-add-sticker');
          const uid = this.nextUid++;
          this.items.push({
            uid,
            kind: 'sticker',
            stickerId,
            x: 50 + (Math.random() * 20 - 10),
            y: 30 + (Math.random() * 16 - 8),
            scale: 1.0,
            flip: false
          });
          this.selectedUid = uid;
          global.CozyAudio.playSfx('plush');
          this.render();
        });
      });

      // Preset button
      this.root.querySelector('#btn-photo-preset').addEventListener('click', () => {
        global.CozyAudio.playSfx('success');
        this.resetToPreset();
        this.render();
        this.api.showToast('👵 焙焙鸡奶奶招呼大家：“来来来，全家坐近一点！”', 'warm');
      });

      // Export PNG button
      this.root.querySelector('#btn-photo-export').addEventListener('click', () => {
        this.exportHighResPng();
      });

      this.bindSelectionControls();
    }

    updateSidebarSelection() {
      const selItem = this.items.find(i => i.uid === this.selectedUid) || null;
      const box = this.root.querySelector('.photo-selected-controls');
      if (!box) return;
      box.innerHTML = `
        <div class="photo-sec-title" style="margin-bottom:0;">
          ✨ 当前选中：${selItem ? this.getItemLabel(selItem) : '（点击画面中的角色或道具）'}
        </div>
        ${selItem ? `
          <div class="photo-slider-row">
            <span>大小</span>
            <input id="photo-scale-slider" type="range" min="0.45" max="1.8" step="0.05" value="${selItem.scale}" />
            <span>${Math.round(selItem.scale * 100)}%</span>
          </div>
          ${selItem.kind === 'char' ? `
            <div>
              <div style="font-size:0.74em;font-weight:700;margin-bottom:0.25em;color:var(--ink-soft);">切换表情：</div>
              <div class="photo-chip-grid">
                ${global.STORY_DATA.CHARACTERS[selItem.charId].expressions.map(ex => `
                  <button class="photo-mini-chip ${selItem.expr === ex.id ? 'active' : ''}" data-expr="${ex.id}">
                    ${ex.label}
                  </button>
                `).join('')}
              </div>
            </div>
          ` : ''}
          <div class="photo-chip-grid" style="margin-top:0.2em;">
            <button id="btn-item-flip" class="photo-mini-chip">↔ 左右翻转</button>
            <button id="btn-item-front" class="photo-mini-chip">⬆ 置于最前</button>
            <button id="btn-item-del" class="photo-mini-chip" style="color:#B03022;">🗑 移出画面</button>
          </div>
        ` : ''}
      `;
      this.bindSelectionControls();
    }

    bindSelectionControls() {
      const selItem = this.items.find(i => i.uid === this.selectedUid);
      if (!selItem) return;

      const slider = this.root.querySelector('#photo-scale-slider');
      if (slider) {
        slider.addEventListener('input', () => {
          selItem.scale = Number(slider.value);
          const el = this.root.querySelector(`.photo-item[data-uid="${selItem.uid}"]`);
          if (el) {
            if (selItem.kind === 'char') {
              el.style.height = (34 * selItem.scale).toFixed(2) + '%';
            } else {
              const baseW = selItem.stickerId === 'bunting' ? 26 : 11;
              el.style.width = (baseW * selItem.scale).toFixed(2) + '%';
            }
          }
          const span = slider.nextElementSibling;
          if (span) span.textContent = Math.round(selItem.scale * 100) + '%';
        });
      }

      this.root.querySelectorAll('[data-expr]').forEach(btn => {
        btn.addEventListener('click', () => {
          selItem.expr = btn.getAttribute('data-expr');
          global.CozyAudio.playSfx('plush');
          this.render();
        });
      });

      const flipBtn = this.root.querySelector('#btn-item-flip');
      if (flipBtn) {
        flipBtn.addEventListener('click', () => {
          selItem.flip = !selItem.flip;
          global.CozyAudio.playSfx('click');
          this.render();
        });
      }

      const frontBtn = this.root.querySelector('#btn-item-front');
      if (frontBtn) {
        frontBtn.addEventListener('click', () => {
          const idx = this.items.findIndex(i => i.uid === selItem.uid);
          if (idx >= 0) {
            const [moved] = this.items.splice(idx, 1);
            this.items.push(moved);
            global.CozyAudio.playSfx('click');
            this.render();
          }
        });
      }

      const delBtn = this.root.querySelector('#btn-item-del');
      if (delBtn) {
        delBtn.addEventListener('click', () => {
          this.items = this.items.filter(i => i.uid !== selItem.uid);
          this.selectedUid = null;
          global.CozyAudio.playSfx('click');
          this.render();
        });
      }
    }

    loadImageAsync(src) {
      return new Promise((resolve) => {
        const img = new Image();
        img.onload = () => resolve(img);
        img.onerror = () => resolve(null);
        img.src = src;
      });
    }

    async renderCanvas(useSafeBundle) {
      const W = 1920;
      const H = 1080;
      const canvas = document.createElement('canvas');
      canvas.width = W;
      canvas.height = H;
      const ctx = canvas.getContext('2d');

      // 1. Background gradient fallback
      const gradColors = {
        photo: ['#FFF3D4', '#EAB982', '#7E4D2D'],
        living: ['#FFF0C8', '#E9BE85', '#784A2C'],
        stars: ['#2B3E78', '#18244E', '#0A0F26'],
        bank: ['#FFF0C8', '#E8AE74', '#6E3520'],
        herbal: ['#FAF5DE', '#C2D4AD', '#4B5E3F']
      }[this.bgId] || ['#FFF3D4', '#EAB982', '#7E4D2D'];

      const bgGrad = ctx.createRadialGradient(W * 0.5, H * 0.25, 80, W * 0.5, H * 0.55, W * 0.72);
      bgGrad.addColorStop(0, gradColors[0]);
      bgGrad.addColorStop(0.55, gradColors[1]);
      bgGrad.addColorStop(1, gradColors[2]);
      ctx.fillStyle = bgGrad;
      ctx.fillRect(0, 0, W, H);

      // Draw real scene image if registered
      const rawBg = global.AssetsRegistry.getSceneSrc(this.bgId);
      if (rawBg) {
        const bgUrl = useSafeBundle ? global.AssetsRegistry.getExportSafeSrc(rawBg) : rawBg;
        const bgImg = await this.loadImageAsync(bgUrl);
        if (bgImg) {
          // Cover crop
          const scale = Math.max(W / bgImg.naturalWidth, H / bgImg.naturalHeight);
          const dw = bgImg.naturalWidth * scale;
          const dh = bgImg.naturalHeight * scale;
          ctx.drawImage(bgImg, (W - dw) / 2, (H - dh) / 2, dw, dh);
        }
      }

      // Soft warm lamp glow overlay
      const lamp = ctx.createRadialGradient(W * 0.5, H * 0.16, 20, W * 0.5, H * 0.28, W * 0.52);
      lamp.addColorStop(0, 'rgba(255, 244, 204, 0.28)');
      lamp.addColorStop(1, 'rgba(255, 244, 204, 0)');
      ctx.fillStyle = lamp;
      ctx.fillRect(0, 0, W, H);

      // 2. Draw all placed items in z-order
      for (const it of this.items) {
        const rawSrc = this.getItemSrc(it);
        const src = useSafeBundle ? global.AssetsRegistry.getExportSafeSrc(rawSrc) : rawSrc;
        const img = await this.loadImageAsync(src);
        if (!img) continue;

        let drawW, drawH;
        if (it.kind === 'char') {
          drawH = H * 0.34 * it.scale;
          const aspect = (img.naturalWidth && img.naturalHeight) ? (img.naturalWidth / img.naturalHeight) : 1;
          drawW = drawH * aspect;
        } else {
          const baseW = it.stickerId === 'bunting' ? 0.26 : 0.11;
          drawW = W * baseW * it.scale;
          const ratio = (img.naturalHeight && img.naturalWidth) ? (img.naturalHeight / img.naturalWidth) : 1;
          drawH = drawW * ratio;
        }
        const cx = (it.x / 100) * W;
        const cy = (it.y / 100) * H;

        ctx.save();
        ctx.translate(cx, cy);
        if (it.flip) ctx.scale(-1, 1);
        ctx.shadowColor = 'rgba(56, 34, 18, 0.28)';
        ctx.shadowBlur = 22;
        ctx.shadowOffsetY = 12;
        ctx.drawImage(img, -drawW / 2, -drawH / 2, drawW, drawH);
        ctx.restore();
      }

      // 3. Polaroid storybook cream border & commemorative caption
      const framePad = 36;
      const bottomPad = 92;
      ctx.strokeStyle = '#FFFDF6';
      ctx.lineWidth = framePad * 2;
      ctx.strokeRect(0, 0, W, H);
      ctx.fillStyle = '#FFFDF6';
      ctx.fillRect(0, H - bottomPad, W, bottomPad);

      ctx.strokeStyle = '#DEC195';
      ctx.lineWidth = 4;
      ctx.strokeRect(framePad, framePad, W - framePad * 2, H - framePad - bottomPad);

      const captions = global.STORY_DATA.PHOTO_CAPTIONS || ['✨ 抱抱一家：暖灯假日 · 全家福留念'];
      const chosenCap = captions[Math.floor(Math.random() * captions.length)];
      ctx.fillStyle = '#5A3E2B';
      ctx.font = 'bold 30px "KaiTi", "STKaiti", "Microsoft YaHei UI", sans-serif';
      ctx.textAlign = 'left';
      ctx.fillText(`✨ ${chosenCap}`, framePad + 16, H - 32);

      const d = new Date();
      const dateStr = `${d.getFullYear()}.${String(d.getMonth() + 1).padStart(2, '0')}.${String(d.getDate()).padStart(2, '0')}`;
      ctx.fillStyle = '#9C7856';
      ctx.font = 'bold 26px "Microsoft YaHei UI", sans-serif';
      ctx.textAlign = 'right';
      ctx.fillText(dateStr, W - framePad - 16, H - 34);

      return canvas;
    }

    async exportHighResPng() {
      if (this.exportBusy) return;
      this.exportBusy = true;

      // Shutter flash & sound!
      global.CozyAudio.playSfx('shutter');
      const flash = this.root.querySelector('#photo-flash-fx');
      if (flash) {
        flash.classList.add('flash');
        setTimeout(() => flash.classList.remove('flash'), 60);
      }

      try {
        let dataUrl = null;
        const isFileProtocol = (global.location && global.location.protocol === 'file:');
        try {
          const canvas = await this.renderCanvas(isFileProtocol);
          dataUrl = canvas.toDataURL('image/png');
        } catch (secErr) {
          // Retry with inline safe bundle if canvas was tainted on file://
          const safeCanvas = await this.renderCanvas(true);
          dataUrl = safeCanvas.toDataURL('image/png');
        }

        if (dataUrl) {
          const link = document.createElement('a');
          link.download = `抱抱一家_暖灯全家福_${Date.now()}.png`;
          link.href = dataUrl;
          document.body.appendChild(link);
          link.click();
          document.body.removeChild(link);

          this.api.recordPhotoTaken();
          this.api.unlockStar('star_08');
          this.api.showToast('📸 咔嚓！高清 1920×1080 全家福 PNG 已保存到下载目录！', 'warm');
        }
      } catch (err) {
        this.api.recordPhotoTaken();
        this.api.unlockStar('star_08');
        this.api.showToast('📸 咔嚓！合影已定格（若需导出本地文件，请双击「双击开始游戏.bat」以本地服打开）', 'warm');
      } finally {
        this.exportBusy = false;
      }
    }
  }

  global.PhotoStudio = PhotoStudio;
})(window);
