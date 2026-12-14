/**
 * 《抱抱一家：暖灯假日》智能视觉资产注册表
 * 支持无缝接入 01_形象设计 的透明精灵图与 16:9 场景图，同时内置完全忠于原设的手绘风占位矢量立绘。
 * 零 404 报错设计：只有当 REAL_ASSET_MAP 登记了对应真实文件时才会发起图片请求。
 */
(function (global) {
  'use strict';

  // Phase 2: populated automatically when verified PNG assets are copied into assets/
  const REAL_SPRITE_MAP = {
  "beibeiji:beckoning": "assets/sprites/beibeiji_beckoning.png",
  "beibeiji:hero": "assets/sprites/beibeiji_hero.png",
  "beibeiji:default": "assets/sprites/beibeiji_hero.png",
  "boboge:hero": "assets/sprites/boboge_hero.png",
  "boboge:default": "assets/sprites/boboge_hero.png",
  "boboge:listening": "assets/sprites/boboge_listening.png",
  "puffin:hero": "assets/sprites/puffin_hero.png",
  "puffin:default": "assets/sprites/puffin_hero.png",
  "puffin:sassy": "assets/sprites/puffin_sassy.png",
  "puffin:warm": "assets/sprites/puffin_warm.png",
  "qianhuhu:banker": "assets/sprites/qianhuhu_banker.png",
  "qianhuhu:fierce_cute": "assets/sprites/qianhuhu_fierce_cute.png",
  "qianhuhu:hero": "assets/sprites/qianhuhu_hero.png",
  "qianhuhu:default": "assets/sprites/qianhuhu_hero.png",
  "qianhuhu:stylish": "assets/sprites/qianhuhu_stylish.png",
  "wangbaobao:happy": "assets/sprites/wangbaobao_happy.png",
  "wangbaobao:hero": "assets/sprites/wangbaobao_hero.png",
  "wangbaobao:default": "assets/sprites/wangbaobao_hero.png",
  "wangbaobao:sheepish": "assets/sprites/wangbaobao_sheepish.png",
  "xiaomaodou:aggrieved": "assets/sprites/xiaomaodou_aggrieved.png",
  "xiaomaodou:calling": "assets/sprites/xiaomaodou_calling.png",
  "xiaomaodou:hero": "assets/sprites/xiaomaodou_hero.png",
  "xiaomaodou:default": "assets/sprites/xiaomaodou_hero.png",
  "xiaomaodou:mischievous": "assets/sprites/xiaomaodou_mischievous.png",
  "xiaoxiaopa:hero": "assets/sprites/xiaoxiaopa_hero.png",
  "xiaoxiaopa:default": "assets/sprites/xiaoxiaopa_hero.png",
  "xiaoxiaopa:listening": "assets/sprites/xiaoxiaopa_listening.png",
  "xiaoxiaopa:reading": "assets/sprites/xiaoxiaopa_reading.png",
  "xiaoxiaopa:warm": "assets/sprites/xiaoxiaopa_warm.png"
};

  const REAL_SCENE_MAP = {
  "herbal": "assets/scenes/scene_herbal_desk.png",
  "living": "assets/scenes/scene_living_room.png",
  "photo": "assets/scenes/scene_photo_studio.png",
  "bank": "assets/scenes/scene_qianhu_bank.png",
  "stars": "assets/scenes/scene_starry_clouds.png"
};

  // Canonical expression alias resolver (aligns lore-director & art-designer sprite keys)
  const EXPR_FALLBACK_ALIAS = {
    hero: 'default',
    sheepish: 'shy',
    sassy: 'crisp',
    warm: 'gentle',
    stylish: 'proud',
    banker: 'default',
    fierce_cute: 'tiger',
    mischievous: 'mischief',
    aggrieved: 'cry',
    calling: 'heirloom',
    listening: 'curious',
    reading: 'study',
    beckoning: 'default'
  };

  function svgToDataUri(svgStr) {
    return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svgStr.trim());
  }

  // Canon-faithful storybook SVG fallback sprites (zero canon errors!)
  function buildCharacterSvg(charId, expr) {
    expr = EXPR_FALLBACK_ALIAS[expr] || expr || 'default';
    const blush = (expr === 'happy' || expr === 'shy' || expr === 'proud' || expr === 'gentle') ? 0.55 : 0.22;

    if (charId === 'wangbaobao') {
      // 浅棕毛巾绒大狗，垂耳，偏横宽大黑鼻，宽厚口鼻，向下垂的宽长红舌
      const eyeY = expr === 'shy' ? 105 : 102;
      const browTilt = expr === 'shy' ? '<path d="M96 95 Q106 90 116 90" stroke="#7A563C" stroke-width="2.8" fill="none" stroke-linecap="round"/><path d="M164 95 Q154 90 144 90" stroke="#7A563C" stroke-width="2.8" fill="none" stroke-linecap="round"/>' : '';
      const sweat = expr === 'shy' ? '<path d="M192 84 Q199 95 192 103 Q185 95 192 84Z" fill="#9BD4F5" stroke="#5B9DC9" stroke-width="1.5"/>' : '';
      const sparkle = expr === 'happy' ? '<text x="200" y="75" font-size="22" fill="#F2B138">☀</text>' : '';
      return svgToDataUri(`
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 280" width="260" height="280">
          <defs>
            <radialGradient id="wb-fur" cx="45%" cy="35%" r="65%">
              <stop offset="0%" stop-color="#E3C39D"/><stop offset="100%" stop-color="#C69C72"/>
            </radialGradient>
          </defs>
          <!-- Soft shadow -->
          <ellipse cx="130" cy="264" rx="74" ry="11" fill="rgba(90,62,43,0.16)"/>
          <!-- Body -->
          <ellipse cx="130" cy="212" rx="68" ry="54" fill="url(#wb-fur)" stroke="#9C7551" stroke-width="3"/>
          <!-- Paws with dark cloth tips -->
          <ellipse cx="82" cy="242" rx="22" ry="16" fill="#CFA67D" stroke="#9C7551" stroke-width="2.5"/>
          <ellipse cx="76" cy="245" rx="10" ry="7" fill="#3B2E28"/>
          <ellipse cx="178" cy="242" rx="22" ry="16" fill="#CFA67D" stroke="#9C7551" stroke-width="2.5"/>
          <ellipse cx="184" cy="245" rx="10" ry="7" fill="#3B2E28"/>
          <!-- Floppy long ears -->
          <ellipse cx="52" cy="132" rx="24" ry="52" transform="rotate(14 52 132)" fill="#BC9168" stroke="#8F6946" stroke-width="3"/>
          <ellipse cx="208" cy="132" rx="24" ry="52" transform="rotate(-14 208 132)" fill="#BC9168" stroke="#8F6946" stroke-width="3"/>
          <!-- Big warm head -->
          <ellipse cx="130" cy="112" rx="72" ry="62" fill="url(#wb-fur)" stroke="#9C7551" stroke-width="3"/>
          <!-- Wide thick snout -->
          <ellipse cx="130" cy="136" rx="50" ry="34" fill="#ECD2B2" stroke="#B68D64" stroke-width="2.5"/>
          <!-- Cheeks -->
          <circle cx="88" cy="130" r="11" fill="#F29B8E" opacity="${blush}"/>
          <circle cx="172" cy="130" r="11" fill="#F29B8E" opacity="${blush}"/>
          <!-- Small dark oval eyes with lower highlight -->
          <ellipse cx="102" cy="${eyeY}" rx="7.5" ry="9" fill="#2A1F1B"/>
          <circle cx="100" cy="${eyeY + 3}" r="2.2" fill="#FFFDF8"/>
          <ellipse cx="158" cy="${eyeY}" rx="7.5" ry="9" fill="#2A1F1B"/>
          <circle cx="156" cy="${eyeY + 3}" r="2.2" fill="#FFFDF8"/>
          ${browTilt}
          <!-- Open black mouth & wide long brick-red tongue -->
          <path d="M108 148 Q130 162 152 148 Q148 166 130 168 Q112 166 108 148Z" fill="#261D1A"/>
          <path d="M117 154 L143 154 L141 184 Q130 194 119 184 Z" fill="#D95B52" stroke="#A63D36" stroke-width="2"/>
          <line x1="130" y1="156" x2="130" y2="176" stroke="#B8443C" stroke-width="1.8" stroke-linecap="round"/>
          <!-- Wide horizontal big black cloth nose -->
          <ellipse cx="130" cy="126" rx="22" ry="14" fill="#231D1B"/>
          <ellipse cx="124" cy="122" rx="6" ry="3" fill="#4E433F" opacity="0.7"/>
          ${sweat}${sparkle}
        </svg>
      `);
    }

    if (charId === 'puffin') {
      // 黑白毛绒大海鹦：蓝绿眼圈、红前端/黄带/浅灰侧片大嘴、长黑翅、橙色三瓣脚、目光柔和无怒眉
      const wingLift = expr === 'crisp' ? 'rotate(-24 190 168)' : 'rotate(-6 190 175)';
      const heart = expr === 'gentle' ? '<text x="195" y="74" font-size="20" fill="#E87A7A">♥</text>' : '';
      return svgToDataUri(`
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 280" width="260" height="280">
          <ellipse cx="130" cy="264" rx="64" ry="10" fill="rgba(90,62,43,0.16)"/>
          <!-- Orange 3-lobed feet -->
          <path d="M90 250 Q84 265 98 265 Q106 268 114 263 Q122 264 118 250 Z" fill="#EF7D2D" stroke="#B85614" stroke-width="2"/>
          <path d="M142 250 Q138 264 146 263 Q154 268 162 265 Q176 265 170 250 Z" fill="#EF7D2D" stroke="#B85614" stroke-width="2"/>
          <!-- Black vertical oval body -->
          <ellipse cx="130" cy="178" rx="64" ry="76" fill="#2A2B2E" stroke="#18191B" stroke-width="3"/>
          <!-- White chest & belly -->
          <ellipse cx="130" cy="188" rx="44" ry="58" fill="#FAF7F0"/>
          <line x1="130" y1="135" x2="130" y2="243" stroke="#E5DFD3" stroke-width="1.5" stroke-dasharray="4 4"/>
          <!-- Long flat black wings -->
          <ellipse cx="68" cy="184" rx="18" ry="52" transform="rotate(10 68 184)" fill="#242528" stroke="#141517" stroke-width="2.5"/>
          <ellipse cx="192" cy="178" rx="18" ry="52" transform="${wingLift}" fill="#242528" stroke="#141517" stroke-width="2.5"/>
          <!-- Black cap head + black neck divider -->
          <ellipse cx="130" cy="92" rx="56" ry="52" fill="#26272A"/>
          <!-- White wide face cheeks -->
          <path d="M84 82 Q130 66 176 82 Q184 116 154 128 Q130 134 106 128 Q76 116 84 82 Z" fill="#FBF8F2"/>
          <!-- Soft teal/blue-green eye rings (NO angry brows!) -->
          <circle cx="96" cy="94" r="10" fill="#46A8A0" stroke="#2D7872" stroke-width="1.5"/>
          <circle cx="96" cy="94" r="5.5" fill="#181A1C"/>
          <circle cx="94" cy="92" r="2" fill="#FFFFFF"/>
          <circle cx="164" cy="94" r="10" fill="#46A8A0" stroke="#2D7872" stroke-width="1.5"/>
          <circle cx="164" cy="94" r="5.5" fill="#181A1C"/>
          <circle cx="162" cy="92" r="2" fill="#FFFFFF"/>
          <!-- Iconic large 3-color beak: light grey base sides, yellow band, big rounded red front -->
          <path d="M104 98 Q130 88 156 98 L152 126 Q130 136 108 126 Z" fill="#C4C9CE" stroke="#8C939A" stroke-width="2"/>
          <path d="M110 95 Q130 86 150 95 L148 128 Q130 138 112 128 Z" fill="#F3C53C" stroke="#C5981F" stroke-width="2"/>
          <ellipse cx="130" cy="114" rx="18" ry="22" fill="#DC493A" stroke="#A62D21" stroke-width="2.2"/>
          <path d="M113 116 Q130 122 147 116" stroke="#8E2218" stroke-width="2" fill="none"/>
          ${heart}
        </svg>
      `);
    }

    if (charId === 'qianhuhu') {
      // 红色短绒小老虎：宽圆大头、黑王字+两颗黄额点、奶黄胖脸颊、两颗小虎牙、红黑尖尾、金色圆牌
      const pawUp = expr === 'tiger' ? 'translate(0,-16) rotate(-18 182 218)' : '';
      const glam = expr === 'proud' ? '<text x="196" y="72" font-size="22" fill="#E8A938">✦</text>' : '';
      const puff = expr === 'tiger' ? '<text x="194" y="76" font-size="20" fill="#C94A38">💢</text>' : '';
      return svgToDataUri(`
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 280" width="260" height="280">
          <ellipse cx="130" cy="264" rx="64" ry="10" fill="rgba(90,62,43,0.16)"/>
          <!-- Red tail with black rounded tip on right -->
          <path d="M174 228 Q218 222 222 182 Q223 166 210 168" stroke="#CF3F34" stroke-width="16" stroke-linecap="round" fill="none"/>
          <circle cx="212" cy="168" r="9" fill="#231D1C"/>
          <!-- Round short red plush body -->
          <ellipse cx="130" cy="214" rx="52" ry="44" fill="#D54337" stroke="#A42C23" stroke-width="3"/>
          <!-- Tiger stripes on sides -->
          <path d="M84 206 Q96 208 100 214" stroke="#261E1D" stroke-width="4" stroke-linecap="round" fill="none"/>
          <path d="M176 206 Q164 208 160 214" stroke="#261E1D" stroke-width="4" stroke-linecap="round" fill="none"/>
          <!-- Cream paws -->
          <ellipse cx="90" cy="244" rx="18" ry="13" fill="#FBE8B8" stroke="#C79F5E" stroke-width="2"/>
          <ellipse cx="170" cy="244" rx="18" ry="13" fill="#FBE8B8" stroke="#C79F5E" stroke-width="2"/>
          <g transform="${pawUp}">
            <ellipse cx="178" cy="204" rx="16" ry="13" fill="#FBE8B8" stroke="#C79F5E" stroke-width="2"/>
          </g>
          <!-- Gold satin medallion with red trim on left side -->
          <circle cx="94" cy="214" r="19" fill="#F4C752" stroke="#C93B2F" stroke-width="3.5"/>
          <text x="94" y="220" text-anchor="middle" font-size="14" font-weight="bold" fill="#B52B21">吉</text>
          <!-- Round red ears with gold satin inner -->
          <circle cx="72" cy="64" r="24" fill="#D54337" stroke="#A42C23" stroke-width="3"/>
          <circle cx="72" cy="64" r="14" fill="#F2C95A" stroke="#BA8D2C" stroke-width="2"/>
          <circle cx="188" cy="64" r="24" fill="#D54337" stroke="#A42C23" stroke-width="3"/>
          <circle cx="188" cy="64" r="14" fill="#F2C95A" stroke="#BA8D2C" stroke-width="2"/>
          <!-- Big wide round red head -->
          <ellipse cx="130" cy="116" rx="76" ry="64" fill="#D94538" stroke="#A42C23" stroke-width="3"/>
          <!-- Side head stripes -->
          <path d="M58 106 L74 110 M56 122 L73 123" stroke="#241C1B" stroke-width="4.5" stroke-linecap="round"/>
          <path d="M202 106 L186 110 M204 122 L187 123" stroke="#241C1B" stroke-width="4.5" stroke-linecap="round"/>
          <!-- Black 王 character on forehead -->
          <path d="M116 66 L144 66 M119 75 L141 75 M114 84 L146 84 M130 66 L130 84" stroke="#211A19" stroke-width="4" stroke-linecap="round"/>
          <!-- TWO golden-yellow forehead dots above eyes -->
          <circle cx="98" cy="86" r="7.5" fill="#F8D258"/>
          <circle cx="162" cy="86" r="7.5" fill="#F8D258"/>
          <!-- Wide plump cream-yellow lower cheeks -->
          <path d="M62 126 Q130 112 198 126 Q200 174 130 176 Q60 174 62 126 Z" fill="#FBE9BA" stroke="#D7B26B" stroke-width="2"/>
          <!-- Embroidered dark oval eyes with white arc & tiny lash -->
          <ellipse cx="96" cy="112" rx="9" ry="11" fill="#241C1A"/>
          <circle cx="93" cy="108" r="3" fill="#FFF"/>
          <path d="M84 108 L88 110" stroke="#241C1A" stroke-width="2.2" stroke-linecap="round"/>
          <ellipse cx="164" cy="112" rx="9" ry="11" fill="#241C1A"/>
          <circle cx="161" cy="108" r="3" fill="#FFF"/>
          <path d="M176 108 L172 110" stroke="#241C1A" stroke-width="2.2" stroke-linecap="round"/>
          <!-- Deep brown triangle nose -->
          <path d="M121 124 L139 124 L130 135 Z" fill="#5A3327" stroke="#3D2017" stroke-width="1.5" stroke-linejoin="round"/>
          <line x1="130" y1="135" x2="130" y2="143" stroke="#C5473C" stroke-width="2"/>
          <!-- Smiling red mouth + pink tongue + TWO tiny white tiger teeth -->
          <path d="M114 143 Q130 162 146 143 Z" fill="#E36D6E" stroke="#B63A32" stroke-width="2"/>
          <polygon points="119,144 124,144 121.5,151" fill="#FFFDF8"/>
          <polygon points="136,144 141,144 138.5,151" fill="#FFFDF8"/>
          ${glam}${puff}
        </svg>
      `);
    }

    if (charId === 'xiaomaodou') {
      // 浅棕毛巾绒小狗：紧凑饱满脸颊下颌、偏竖椭圆大黑鼻、细黑线闭嘴、红绳+透明水滴传家宝（举起时胸前绝不重复！）
      const holdingHeirloom = (expr === 'heirloom');
      const crying = (expr === 'cry');
      const cheekTeardrops = crying
        ? '<path d="M88 122 Q83 135 88 140 Q93 135 88 122Z" fill="#9BD7F7"/><path d="M172 122 Q167 135 172 140 Q177 135 172 122Z" fill="#9BD7F7"/>'
        : '';
      const chestPendant = holdingHeirloom ? '' : `
        <path d="M98 176 Q130 198 162 176" stroke="#CC392E" stroke-width="3.2" fill="none"/>
        <path d="M130 192 Q139 208 130 218 Q121 208 130 192 Z" fill="rgba(235,248,255,0.62)" stroke="#8BAAC0" stroke-width="2"/>
        <path d="M128 201 Q126 208 129 212" stroke="#FFFFFF" stroke-width="2" fill="none" stroke-linecap="round"/>
      `;
      const heldPendant = holdingHeirloom ? `
        <path d="M104 174 Q138 186 168 152" stroke="#CC392E" stroke-width="3" fill="none"/>
        <ellipse cx="172" cy="158" rx="16" ry="13" fill="#D6B089" stroke="#9B7550" stroke-width="2.2"/>
        <path d="M170 130 Q180 147 170 158 Q160 147 170 130 Z" fill="rgba(235,248,255,0.68)" stroke="#7E9EB5" stroke-width="2"/>
        <path d="M167 140 Q165 147 168 151" stroke="#FFFFFF" stroke-width="2" fill="none" stroke-linecap="round"/>
      ` : '';
      const smirk = expr === 'mischief' ? '<text x="192" y="82" font-size="20" fill="#E89B48">♪</text>' : '';
      return svgToDataUri(`
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 280" width="260" height="280">
          <ellipse cx="130" cy="264" rx="60" ry="10" fill="rgba(90,62,43,0.16)"/>
          <!-- Soft slender tail -->
          <path d="M172 232 Q208 228 214 202" stroke="#C89F76" stroke-width="11" stroke-linecap="round" fill="none"/>
          <!-- Body -->
          <ellipse cx="130" cy="214" rx="52" ry="46" fill="#D5AE86" stroke="#9C7551" stroke-width="2.8"/>
          <!-- Paws -->
          <ellipse cx="92" cy="246" rx="17" ry="13" fill="#D5AE86" stroke="#9C7551" stroke-width="2.2"/>
          <ellipse cx="88" cy="249" rx="7" ry="5" fill="#322823"/>
          <ellipse cx="168" cy="246" rx="17" ry="13" fill="#D5AE86" stroke="#9C7551" stroke-width="2.2"/>
          <ellipse cx="172" cy="249" rx="7" ry="5" fill="#322823"/>
          <!-- Floppy ears -->
          <ellipse cx="62" cy="134" rx="20" ry="46" transform="rotate(14 62 134)" fill="#BF956B" stroke="#8E6945" stroke-width="2.8"/>
          <ellipse cx="198" cy="134" rx="20" ry="46" transform="rotate(-14 198 134)" fill="#BF956B" stroke="#8E6945" stroke-width="2.8"/>
          <!-- Compact plump cheeks & jaw (NOT elongated!) -->
          <ellipse cx="130" cy="120" rx="62" ry="54" fill="#D9B48D" stroke="#9C7551" stroke-width="2.8"/>
          <ellipse cx="130" cy="140" rx="44" ry="30" fill="#E9CBA8" stroke="#B68E67" stroke-width="2"/>
          <!-- Small dark eyes -->
          <circle cx="102" cy="108" r="6.5" fill="#231B18"/>
          <circle cx="100" cy="105.5" r="2" fill="#FFF"/>
          <circle cx="158" cy="108" r="6.5" fill="#231B18"/>
          <circle cx="156" cy="105.5" r="2" fill="#FFF"/>
          <!-- Vertical oval big black cloth nose -->
          <ellipse cx="130" cy="127" rx="14" ry="18" fill="#231C1A"/>
          <ellipse cx="126" cy="121" rx="4" ry="5" fill="#4A3F3B" opacity="0.65"/>
          <!-- Closed double-arc fine black mouth (no tongue!) -->
          <path d="M114 150 Q122 157 130 150 Q138 157 146 150" stroke="#2B211E" stroke-width="2.5" fill="none" stroke-linecap="round"/>
          ${cheekTeardrops}
          ${chestPendant}
          ${heldPendant}
          ${smirk}
        </svg>
      `);
    }

    if (charId === 'xiaoxiaopa') {
      // 很乖小海鹦妹妹：橙褐眼圈（绝非蓝绿！）、橙色嘴面带细黄弧线+深灰嘴根、白脸下窄黑颈线接白肚子、小巧圆润小橙脚
      const book = (expr === 'study' || expr === 'default') ? `
        <g transform="translate(152,196) rotate(-8)">
          <rect x="0" y="0" width="44" height="34" rx="5" fill="#7D9B76" stroke="#4D6847" stroke-width="2"/>
          <rect x="6" y="4" width="32" height="26" rx="3" fill="#FDF7E8"/>
          <text x="22" y="21" text-anchor="middle" font-size="11" font-weight="bold" fill="#4D6847">草本</text>
        </g>
      ` : '';
      const tilt = expr === 'curious' ? 'rotate(-7 130 130)' : '';
      return svgToDataUri(`
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 280" width="260" height="280">
          <ellipse cx="130" cy="264" rx="52" ry="9" fill="rgba(90,62,43,0.16)"/>
          <g transform="${tilt}">
            <!-- Tiny rounded orange feet -->
            <ellipse cx="106" cy="256" rx="14" ry="8" fill="#F08A34" stroke="#B55D16" stroke-width="2"/>
            <ellipse cx="154" cy="256" rx="14" ry="8" fill="#F08A34" stroke="#B55D16" stroke-width="2"/>
            <!-- Compact pear/egg shaped plush body -->
            <ellipse cx="130" cy="196" rx="54" ry="58" fill="#292A2D" stroke="#18191B" stroke-width="2.8"/>
            <!-- White belly -->
            <ellipse cx="130" cy="204" rx="38" ry="44" fill="#FBF8F1"/>
            <!-- Soft flat black wings tucked close -->
            <ellipse cx="78" cy="196" rx="14" ry="36" transform="rotate(10 78 196)" fill="#232427" stroke="#151618" stroke-width="2.2"/>
            <ellipse cx="182" cy="196" rx="14" ry="36" transform="rotate(-10 182 196)" fill="#232427" stroke="#151618" stroke-width="2.2"/>
            <!-- Black head top -->
            <ellipse cx="130" cy="116" rx="50" ry="46" fill="#26272A"/>
            <!-- White face cheeks -->
            <path d="M88 106 Q130 92 172 106 Q178 140 150 148 Q130 152 110 148 Q82 140 88 106 Z" fill="#FBF8F1"/>
            <!-- Narrow black neck divider line separating white face and white belly -->
            <path d="M96 152 Q130 162 164 152" stroke="#222326" stroke-width="9" fill="none" stroke-linecap="round"/>
            <!-- AMBER / ORANGE-BROWN eye rings (distinct from puffin's teal!) -->
            <circle cx="99" cy="120" r="9.5" fill="#D97E34" stroke="#9A5117" stroke-width="1.5"/>
            <circle cx="99" cy="120" r="5.2" fill="#181A1C"/>
            <circle cx="97" cy="118" r="2" fill="#FFF"/>
            <circle cx="161" cy="120" r="9.5" fill="#D97E34" stroke="#9A5117" stroke-width="1.5"/>
            <circle cx="161" cy="120" r="5.2" fill="#181A1C"/>
            <circle cx="159" cy="118" r="2" fill="#FFF"/>
            <!-- Dark charcoal-grey beak base + warm orange front + fine yellow nested U arcs -->
            <path d="M107 122 Q130 112 153 122 L150 144 Q130 152 110 144 Z" fill="#4B4F54" stroke="#2F3236" stroke-width="2"/>
            <ellipse cx="130" cy="134" rx="15" ry="18" fill="#EB7B2A" stroke="#AE5111" stroke-width="2"/>
            <path d="M120 144 Q120 124 130 124 Q140 124 140 144" stroke="#F8D654" stroke-width="2" fill="none"/>
            <path d="M124 146 Q124 130 130 130 Q136 130 136 146" stroke="#F8D654" stroke-width="1.8" fill="none"/>
            ${book}
          </g>
        </svg>
      `);
    }

    if (charId === 'boboge') {
      // 波波哥 V0.3：偏分黑短发、浓眉、窄刺绣眼、抿嘴笑、中蓝衣身+浅蓝圆领和袖子+藏蓝袖口羊绒衫
      return svgToDataUri(`
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 280" width="260" height="280">
          <ellipse cx="130" cy="264" rx="58" ry="9" fill="rgba(90,62,43,0.16)"/>
          <!-- Charcoal trousers & cloth shoes -->
          <rect x="102" y="216" width="22" height="40" rx="8" fill="#464A52"/>
          <rect x="136" y="216" width="22" height="40" rx="8" fill="#464A52"/>
          <ellipse cx="112" cy="256" rx="15" ry="8" fill="#32353B"/>
          <ellipse cx="148" cy="256" rx="15" ry="8" fill="#32353B"/>
          <!-- Powder sky-blue sleeves + navy ribbed cuffs -->
          <path d="M84 146 Q62 172 68 206 L86 204 Q88 180 96 164 Z" fill="#9BC4E6" stroke="#6E99BD" stroke-width="2"/>
          <rect x="66" y="198" width="21" height="10" rx="3" fill="#2A4469"/>
          <path d="M176 146 Q198 172 192 206 L174 204 Q172 180 164 164 Z" fill="#9BC4E6" stroke="#6E99BD" stroke-width="2"/>
          <rect x="173" y="198" width="21" height="10" rx="3" fill="#2A4469"/>
          <!-- Hands -->
          <circle cx="76" cy="214" r="9" fill="#F2D7BC"/>
          <circle cx="184" cy="214" r="9" fill="#F2D7BC"/>
          <!-- Medium cornflower-blue cashmere torso -->
          <rect x="86" y="140" width="88" height="82" rx="22" fill="#4E84BD" stroke="#366292" stroke-width="2.5"/>
          <!-- Shallow sky-blue ribbed crewneck -->
          <path d="M108 140 Q130 156 152 140" stroke="#9BC4E6" stroke-width="7" fill="none" stroke-linecap="round"/>
          <!-- Warm beige plush head + ears -->
          <circle cx="78" cy="96" r="10" fill="#EFCFA9"/>
          <circle cx="182" cy="96" r="10" fill="#EFCFA9"/>
          <ellipse cx="130" cy="94" rx="50" ry="50" fill="#F3D8BA" stroke="#C9A885" stroke-width="2.5"/>
          <!-- Side-parted black short plush hair -->
          <path d="M79 88 Q76 42 130 40 Q184 42 181 88 Q170 64 148 64 Q120 74 96 66 Q84 74 79 88 Z" fill="#2A292C"/>
          <!-- Thick brows + narrow stitched eyes + subtle closed smile -->
          <path d="M96 84 Q108 80 118 84" stroke="#262324" stroke-width="4.5" stroke-linecap="round" fill="none"/>
          <path d="M142 84 Q152 80 164 84" stroke="#262324" stroke-width="4.5" stroke-linecap="round" fill="none"/>
          <ellipse cx="107" cy="96" rx="6" ry="3.2" fill="#3B2B23"/>
          <ellipse cx="153" cy="96" rx="6" ry="3.2" fill="#3B2B23"/>
          <ellipse cx="130" cy="107" rx="5.5" ry="4" fill="#E0B693"/>
          <path d="M117 120 Q131 126 144 118" stroke="#5A3F32" stroke-width="2.6" fill="none" stroke-linecap="round"/>
        </svg>
      `);
    }

    if (charId === 'beibeiji') {
      // 焙焙鸡 V0.3：贴脸黑短发、细金框眼镜、弯眼露齿笑、冰蓝细竖罗纹半高领羊绒衫
      return svgToDataUri(`
        <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 260 280" width="260" height="280">
          <ellipse cx="130" cy="264" rx="56" ry="9" fill="rgba(90,62,43,0.16)"/>
          <!-- Charcoal trousers & cream cloth shoes -->
          <rect x="104" y="218" width="20" height="38" rx="8" fill="#4B4F57"/>
          <rect x="136" y="218" width="20" height="38" rx="8" fill="#4B4F57"/>
          <ellipse cx="114" cy="256" rx="14" ry="8" fill="#F2EAD9" stroke="#C5B9A3" stroke-width="1.8"/>
          <ellipse cx="146" cy="256" rx="14" ry="8" fill="#F2EAD9" stroke="#C5B9A3" stroke-width="1.8"/>
          <!-- Ice-blue ribbed cashmere sleeves & torso -->
          <path d="M88 148 Q66 174 72 206 L89 204 Q92 180 98 164 Z" fill="#C9E2F2" stroke="#97BBD1" stroke-width="2"/>
          <path d="M172 148 Q194 174 188 206 L171 204 Q168 180 162 164 Z" fill="#C9E2F2" stroke="#97BBD1" stroke-width="2"/>
          <circle cx="80" cy="212" r="8.5" fill="#F4DAC0"/>
          <circle cx="180" cy="212" r="8.5" fill="#F4DAC0"/>
          <rect x="90" y="142" width="80" height="80" rx="22" fill="#CEE5F5" stroke="#97BBD1" stroke-width="2.5"/>
          <!-- Vertical fine rib hints + half-high mock neck -->
          <line x1="110" y1="150" x2="110" y2="216" stroke="#B5D4E8" stroke-width="1.5"/>
          <line x1="130" y1="150" x2="130" y2="216" stroke="#B5D4E8" stroke-width="1.5"/>
          <line x1="150" y1="150" x2="150" y2="216" stroke="#B5D4E8" stroke-width="1.5"/>
          <rect x="112" y="130" width="36" height="16" rx="6" fill="#C2DDF0" stroke="#97BBD1" stroke-width="2"/>
          <!-- Chin-length dark bob hair behind cheeks -->
          <path d="M74 96 Q74 40 130 38 Q186 40 186 96 Q188 134 172 138 L88 138 Q72 134 74 96 Z" fill="#2A282B"/>
          <!-- Round warm plush face -->
          <ellipse cx="130" cy="96" rx="46" ry="44" fill="#F5DBC1" stroke="#CCA989" stroke-width="2"/>
          <!-- Hair sweeping over forehead -->
          <path d="M84 82 Q98 54 132 54 Q166 56 176 84 Q158 68 136 68 Q106 76 84 82 Z" fill="#2A282B"/>
          <!-- Raised rosy cheeks -->
          <circle cx="98" cy="108" r="9" fill="#F29E94" opacity="0.45"/>
          <circle cx="162" cy="108" r="9" fill="#F29E94" opacity="0.45"/>
          <!-- Crescent smiling eyes -->
          <path d="M98 96 Q107 88 116 96" stroke="#3B2B23" stroke-width="2.8" fill="none" stroke-linecap="round"/>
          <path d="M144 96 Q153 88 162 96" stroke="#3B2B23" stroke-width="2.8" fill="none" stroke-linecap="round"/>
          <!-- Delicate champagne-gold round glasses -->
          <circle cx="107" cy="96" r="14" fill="none" stroke="#C9A25B" stroke-width="2.2"/>
          <circle cx="153" cy="96" r="14" fill="none" stroke="#C9A25B" stroke-width="2.2"/>
          <line x1="121" y1="96" x2="139" y2="96" stroke="#C9A25B" stroke-width="2"/>
          <!-- Broad tooth-band smile -->
          <path d="M114 114 Q130 128 146 114 Z" fill="#FFFDF8" stroke="#8C5446" stroke-width="2"/>
        </svg>
      `);
    }

    return '';
  }

  // Warm Storybook Fallback Scene Backgrounds (rich CSS/SVG illustrations until real 16:9 PNGs land)
  const SCENE_GRADIENTS = {
    living: 'radial-gradient(circle at 50% 24%, #FFF1CE 0%, #F4D5A1 42%, #C9915C 78%, #6D462B 100%)',
    bank: 'radial-gradient(circle at 52% 28%, #FFF0C8 0%, #F1C98D 45%, #B96C42 82%, #5C2F1E 100%)',
    herbal: 'radial-gradient(circle at 48% 26%, #FAF5DE 0%, #DCE6C8 46%, #8FA47B 82%, #47583D 100%)',
    photo: 'radial-gradient(circle at 50% 22%, #FFF3D4 0%, #F0CFA3 46%, #C28A5B 82%, #68422A 100%)',
    stars: 'radial-gradient(circle at 50% 20%, #2C3F78 0%, #1B2752 48%, #101733 82%, #080C1C 100%)'
  };

  // Sticker SVG generators for Photo Studio
  const STICKERS = [
    { id: 'medallion', name: '金色圆牌', svg: svgToDataUri(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><circle cx="50" cy="50" r="38" fill="#F4C752" stroke="#C93B2F" stroke-width="7"/><text x="50" y="61" text-anchor="middle" font-size="34" font-weight="bold" fill="#B52B21">吉</text></svg>`) },
    { id: 'teacup', name: '暖心茶杯', svg: svgToDataUri(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><path d="M36 22 Q40 12 36 6 M52 20 Q56 10 52 4 M66 22 Q70 12 66 6" stroke="#FFF4DC" stroke-width="3.5" fill="none" stroke-linecap="round"/><path d="M22 36 L76 36 L70 76 Q49 88 28 76 Z" fill="#FBF5E6" stroke="#8C6747" stroke-width="4"/><path d="M74 44 Q90 44 88 58 Q86 70 72 68" stroke="#8C6747" stroke-width="4" fill="none"/><ellipse cx="49" cy="38" rx="25" ry="6" fill="#D49A48"/></svg>`) },
    { id: 'notebook', name: '草本手账', svg: svgToDataUri(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect x="16" y="14" width="68" height="74" rx="10" fill="#7D9B76" stroke="#4D6847" stroke-width="4"/><rect x="26" y="22" width="48" height="58" rx="5" fill="#FDF6E5"/><path d="M50 34 Q62 44 50 62 Q38 44 50 34Z" fill="#7D9B76"/><line x1="50" y1="38" x2="50" y2="66" stroke="#4D6847" stroke-width="2.5"/></svg>`) },
    { id: 'lampglow', name: '暖灯光晕', svg: svgToDataUri(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120"><defs><radialGradient id="lg" cx="50%" cy="50%" r="50%"><stop offset="0%" stop-color="#FFF5B8" stop-opacity="0.95"/><stop offset="50%" stop-color="#F6B94D" stop-opacity="0.45"/><stop offset="100%" stop-color="#F6B94D" stop-opacity="0"/></radialGradient></defs><circle cx="60" cy="60" r="56" fill="url(#lg)"/><path d="M60 18 L66 54 L102 60 L66 66 L60 102 L54 66 L18 60 L54 54 Z" fill="#FFF8D6" opacity="0.9"/></svg>`) },
    { id: 'bunting', name: '手作毛毡彩旗', svg: svgToDataUri(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 64"><path d="M6 12 Q80 34 154 12" stroke="#8C623E" stroke-width="3" fill="none"/><polygon points="20,16 42,22 28,44" fill="#E66C5A"/><polygon points="48,22 72,26 58,48" fill="#F3C355"/><polygon points="78,26 102,26 90,50" fill="#82AE7B"/><polygon points="108,24 132,19 122,44" fill="#7BAED6"/></svg>`) },
    { id: 'goldstar', name: '暖金小星星', svg: svgToDataUri(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><polygon points="50,10 61,36 90,39 68,58 75,86 50,71 25,86 32,58 10,39 39,36" fill="#F9D76B" stroke="#D19628" stroke-width="4" stroke-linejoin="round"/></svg>`) },
    { id: 'button', name: '红绳小纽扣', svg: svgToDataUri(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><path d="M22 24 Q50 54 78 24" stroke="#CC392E" stroke-width="5" fill="none" stroke-linecap="round"/><circle cx="50" cy="58" r="28" fill="#F4C752" stroke="#B87E1E" stroke-width="5"/><circle cx="42" cy="52" r="4" fill="#8C5912"/><circle cx="58" cy="52" r="4" fill="#8C5912"/><circle cx="42" cy="65" r="4" fill="#8C5912"/><circle cx="58" cy="65" r="4" fill="#8C5912"/></svg>`) }
  ];

  const svgCache = {};

  const AssetsRegistry = {
    REAL_SPRITE_MAP,
    REAL_SCENE_MAP,
    STICKERS,

    getCharacterSrc(charId, expr) {
      expr = expr || 'hero';
      const alias = EXPR_FALLBACK_ALIAS[expr] || expr;
      const candidates = [
        `${charId}:${expr}`,
        `${charId}:${alias}`,
        `${charId}:hero`,
        `${charId}:default`
      ];
      for (const k of candidates) {
        if (REAL_SPRITE_MAP[k]) return REAL_SPRITE_MAP[k];
      }
      const cacheKey = `${charId}:${alias}`;
      if (!svgCache[cacheKey]) {
        svgCache[cacheKey] = buildCharacterSvg(charId, expr);
      }
      return svgCache[cacheKey];
    },

    getSceneSrc(sceneId) {
      return REAL_SCENE_MAP[sceneId] || null;
    },

    getSceneFallbackStyle(sceneId) {
      return SCENE_GRADIENTS[sceneId] || SCENE_GRADIENTS.living;
    },

    getExportSafeSrc(src) {
      if (!src) return src;
      if (src.startsWith('data:')) return src;
      const bundle = global.PHOTO_EXPORT_DATA_URIS || {};
      if (bundle[src]) return bundle[src];
      return src;
    },

    // Helper for Phase 2 hot-registration
    registerRealAssets(spritesObj, scenesObj) {
      if (spritesObj) Object.assign(REAL_SPRITE_MAP, spritesObj);
      if (scenesObj) Object.assign(REAL_SCENE_MAP, scenesObj);
    }
  };

  global.AssetsRegistry = AssetsRegistry;
})(window);
