/**
 * 《抱抱一家：暖灯假日》全量正典剧情与玩法数据库
 * 完整对齐 `00_设定与剧本/互动游戏策划案_暖灯假日.md` (00-GAME-DESIGN-V1.0)
 * 严守全部家庭称谓铁律与老外公三层视角规则。
 */
(function (global) {
  'use strict';

  const CHARACTERS = {
    wangbaobao: {
      id: 'wangbaobao',
      name: '王抱抱',
      role: '爸爸 / 丈夫 / 钱虎虎的哥哥',
      tagline: '像小太阳一样温暖热心，容易先一口答应，听见 puffin 问话会心虚停半拍。',
      expressions: [
        { id: 'hero', label: '小太阳笑' },
        { id: 'happy', label: '热情迎接' },
        { id: 'sheepish', label: '停半拍心虚' }
      ],
      hubPos: { x: 31, y: 84, h: 42, z: 12 },
      hubLines: [
        '回来啦！快坐到地毯这边，暖灯刚烤得热乎乎的！',
        '嘿嘿，我刚刚好像又顺口答应了三件事……快帮我看看日程板！',
        '有 puffin 在旁边提醒，再忙的一天也能一件一件办妥当！',
        '一家人挤在一块儿喝热茶，比晒一整天太阳还要暖和呢。'
      ]
    },
    puffin: {
      id: 'puffin',
      name: 'puffin',
      role: '妈妈 / 王抱抱的妻子',
      tagline: '有点泼辣、讲话干脆有主意，眼里总是柔和地照料着家里每一个人。',
      expressions: [
        { id: 'hero', label: '神气端正' },
        { id: 'sassy', label: '干脆主意' },
        { id: 'warm', label: '温柔招呼' }
      ],
      hubPos: { x: 43, y: 84, h: 33, z: 13 },
      hubLines: [
        '别客气，先挑个喜欢的角落转转吧。',
        '抱抱那张日程表要是不理顺，今天茶还没喝完就得手忙脚乱。',
        '小毛斗一会儿肯定又要拿传家宝演戏了，咱们忍住别笑出声哦。',
        '来，往沙发中间靠一点，大家坐近了才像一家人。'
      ]
    },
    qianhuhu: {
      id: 'qianhuhu',
      name: '钱虎虎',
      role: '姑姑 / 王抱抱的妹妹 / 钱虎银行行长',
      tagline: '爱漂亮、喜欢洋气、有点小财迷，稍微有点虎的红色小老虎姑娘，不介意小毛斗叫她“妹姑”。',
      expressions: [
        { id: 'hero', label: '红虎标准笑' },
        { id: 'stylish', label: '洋气小包' },
        { id: 'banker', label: '认真算小账' },
        { id: 'fierce_cute', label: '稍微有点虎' }
      ],
      hubPos: { x: 63, y: 86, h: 39, z: 14 },
      hubLines: [
        '钱虎银行今日营业！你看我这身黄色虎脸小包搭得洋不洋气？',
        '漂亮是要漂亮，小金库的账也得一笔一笔算清楚才行！',
        '小毛斗喊我妹姑我才不介意呢，可他总拿橘子皮糊弄行长就不行！',
        '今天小金库红火火的，哥哥还说晚上请大家吃水果茶点！'
      ]
    },
    xiaomaodou: {
      id: 'xiaomaodou',
      name: '小毛斗',
      role: '哥哥 / 钱虎虎的同龄好朋友',
      tagline: '很调皮的小狗哥哥，爱招惹妹姑，挨了轻轻一拍委屈哭唧唧，会举起透明水滴“传家宝”装作给老外公打电话撑腰。',
      expressions: [
        { id: 'hero', label: '机灵闭嘴' },
        { id: 'mischievous', label: '调皮试探' },
        { id: 'aggrieved', label: '委屈哭唧唧' },
        { id: 'calling', label: '举传家宝告状' }
      ],
      hubPos: { x: 75, y: 87, h: 35, z: 15 },
      hubLines: [
        '嘘——快来看，我藏了一颗超级亮的纽扣，准备去妹姑的银行存大钱！',
        '哼哼，奶奶送我的透明水滴传家宝带在身上，底气足足的！',
        '妹姑刚才轻轻拍我那一下……算了，看在水果糖的份上原谅她啦！',
        '小小趴泡的陈皮桂花茶真香，连爷爷都夸好喝呢！'
      ]
    },
    xiaoxiaopa: {
      id: 'xiaoxiaopa',
      name: '小小趴',
      role: '妹妹 / 爱学中医的小海鹦',
      tagline: '很乖的小海鹦妹妹，喜欢中医、想做中医，爱捧着小笔记学习温和日常花草茶。',
      expressions: [
        { id: 'hero', label: '乖巧团子' },
        { id: 'listening', label: '歪头认真听' },
        { id: 'reading', label: '捧草本手账' },
        { id: 'warm', label: '暖心陪伴' }
      ],
      hubPos: { x: 52, y: 88, h: 24, z: 16 },
      hubLines: [
        '嗯，我在听着呢。桌上摆了六只小闻香罐，要不要一起闻一闻？',
        '中医的书有好多字我还不太懂，不过每天多记一点点就很开心啦。',
        '姑姑今天的小包真漂亮，哥哥的橘子皮正好能做陈皮标本呢。',
        '大家喝完顺气茶，笑得都好暖和呀。'
      ]
    },
    boboge: {
      id: 'boboge',
      name: '波波哥',
      role: '爷爷 / 王抱抱和钱虎虎的爸爸',
      tagline: '穿深浅蓝拼色羊绒衫，浓眉抿嘴笑，最擅长慢半拍一本正经接住孩子的话。',
      expressions: [
        { id: 'hero', label: '稳重抿嘴笑' },
        { id: 'listening', label: '一本正经倾听' }
      ],
      hubPos: { x: 18, y: 82, h: 49, z: 10 },
      hubLines: [
        '慢一点不着急，假日嘛，就是用来慢慢晃悠的。',
        '小毛斗刚才又一本正经找我讲大事，我差点没忍住笑。',
        '照相馆三脚架我架好啦，随时欢迎全家七口来挤镜头。',
        '刚才那张全家福最整齐——因为大家都在动嘛。'
      ]
    },
    beibeiji: {
      id: 'beibeiji',
      name: '焙焙鸡',
      role: '奶奶 / 王抱抱和钱虎虎的妈妈',
      tagline: '戴细金框眼镜、穿冰蓝细竖罗纹半高领羊绒衫，拍照总先往旁边让出半个位置招呼大家。',
      expressions: [
        { id: 'hero', label: '弯眼温柔笑' },
        { id: 'beckoning', label: '招呼坐近一点' }
      ],
      hubPos: { x: 87, y: 82, h: 46, z: 10 },
      hubLines: [
        '快过来快过来，我往旁边挪出半个位子，暖灯下最舒服啦。',
        '小毛斗宝贝着我送他的那枚小水滴呢，由着他演，别戳穿这机灵鬼。',
        '抱抱和虎虎都长大了，可凑一块儿还是热热闹闹像小孩子。',
        '能把家里每个小家伙都装进一张照片里，这就是最好的假日呀。'
      ]
    }
  };

  // ==================== 玩法一：钱虎银行 · 今日营业（7 关全量正典数据） ====================
  const BANK_DATA = {
    initialVault: 100,
    cases: [
      {
        id: 'bank_01',
        visitor: 'xiaomaodou',
        visitorName: '小毛斗',
        visitorSprite: 'mischievous',
        huhuSprite: 'banker',
        slipNo: 'QH-001',
        title: '大客户存“神奇纽扣与橘子皮”',
        voucherItem: '亮晶晶金纽扣 ×1 ＋ 半片风干橘子皮（附注：明早想生两颗糖）',
        dialogue: '妹姑！大客户来啦！我要存一颗阳光下会反光的超级纽扣，还有一片特别香的橘子皮！存到明天早上，利息得给我生两颗水果糖吧？',
        huhuReact: '喊妹姑没问题呀，可拿橘子皮存银行还想要两颗糖……小毛斗你这小算盘打得比我还要响！',
        choices: [
          {
            label: '盖章准存纽扣，橘子皮退回但送一颗见面小糖',
            stampText: '纽扣入库',
            huhuReply: '纽扣亮晶晶的算合格宝贝，给你盖个虎爪章！橘子皮可不能放金库招小蚂蚁，不过看在咱俩是好朋友，先预支一颗水果糖！',
            visitorReply: '耶！妹姑最讲义气啦！橘子皮我拿去送给小小趴当标本！',
            visitorAfterSprite: 'hero',
            huhuAfterSprite: 'hero',
            vaultDelta: -5,
            warmthDelta: 15,
            ledgerNote: '首笔奇葩存款成交，小毛斗心满意足，金库安全无蚂蚁。'
          },
          {
            label: '小爪轻敲桌子：连纽扣带橘子皮按“特级笑话账户”记账',
            stampText: '特级趣账',
            huhuReply: '行，给你单开一个“淘气鬼特别账户”，利息按每天帮妹姑夸三次新小包来结算，签不签？',
            visitorReply: '成交成交！妹姑今天洋气、明天洋气、后天天下第一洋气！',
            visitorAfterSprite: 'hero',
            huhuAfterSprite: 'stylish',
            vaultDelta: 10,
            warmthDelta: 12,
            ledgerNote: '收获三次真诚彩虹屁，行长心情大好，小金库稳步增长。'
          }
        ]
      },
      {
        id: 'bank_02',
        visitor: 'wangbaobao',
        visitorName: '王抱抱',
        visitorSprite: 'happy',
        huhuSprite: 'banker',
        slipNo: 'QH-002',
        title: '哥哥的“下午茶快乐基金”申请',
        voucherItem: '手写快乐借条：申请预支 20 枚纽扣币买全员小点心',
        dialogue: '虎虎行长！哥哥今天想给大家买一盘松软小蛋糕配热茶，先从你这儿预支一点点“快乐基金”行不行？回头哥哥连本带利还你双倍！',
        huhuReact: '哥哥，你上回说还我双倍的小零钱还记在上一页呢！不过……买给大家吃的松软小蛋糕，好像也有我的份呀？',
        choices: [
          {
            label: '认认真真记上还款日，大方批准“哥哥特惠无息券”',
            stampText: '哥哥特批',
            huhuReply: '好啦哥哥，蛋糕有我最大的一块，这笔就按“兄妹特惠零利息”放款！不过账本上我得工工整整画颗大星星记着哦。',
            visitorReply: '哈哈哈就知道虎虎最疼哥哥！最大那块奶油蛋糕一定留给你！',
            visitorAfterSprite: 'happy',
            huhuAfterSprite: 'hero',
            vaultDelta: -15,
            warmthDelta: 18,
            ledgerNote: '放款给小太阳哥哥，换来全场最香的下午茶蛋糕约定。'
          },
          {
            label: '拉来 puffin 当联合担保人再放款',
            stampText: '联合担保',
            huhuReply: '哥哥，按钱虎银行规矩，大额快乐基金得请嫂子 puffin 点头担保才稳妥，免得你转头又忘啦！',
            visitorReply: '呃……虎虎你这风控做得也太专业了吧！好好好，我这就去跟 puffin 报备！',
            visitorAfterSprite: 'sheepish',
            huhuAfterSprite: 'banker',
            vaultDelta: 5,
            warmthDelta: 15,
            ledgerNote: '钱虎银行风控水平再创新高，哥哥挠头乖乖去报备了。'
          }
        ]
      },
      {
        id: 'bank_03',
        visitor: 'xiaoxiaopa',
        visitorName: '小小趴',
        visitorSprite: 'listening',
        huhuSprite: 'stylish',
        slipNo: 'QH-003',
        title: '小小趴的银杏叶纪念存款',
        voucherItem: '两片压平的金黄银杏叶 ＋ 一张工整草本小书签',
        dialogue: '姑姑，我捡到两片像小扇子一样平整的银杏叶，怕压坏了……能不能存在你最漂亮的木盒子里保管呀？',
        huhuReact: '哎呀小小趴好乖！这么精致的金黄小叶子，颜色跟我这枚金圆牌都配成一套啦！',
        choices: [
          {
            label: '免费升级“姑姑专属丝绒贵宾格”，还夸夸她的小书签',
            stampText: '贵宾免租',
            huhuReply: '给小小趴开最顶层的丝绒贵宾格，永远免费保管！等你想做草本手账的时候，随时来姑姑这里取哦。',
            visitorReply: '谢谢姑姑！姑姑今天的小金圆牌和红毛绒都亮晶晶的，真好看！',
            visitorAfterSprite: 'hero',
            huhuAfterSprite: 'stylish',
            vaultDelta: 0,
            warmthDelta: 20,
            ledgerNote: '小小趴暖心夸赞直击行长心巴，钱虎银行免费贵宾格开张！'
          },
          {
            label: '收一枚“乖巧微笑币”当保管费，再送她一张贴纸',
            stampText: '微笑抵费',
            huhuReply: '按规矩要收一点手续费——那就收小小趴一个甜甜的歪头笑，再盖上姑姑的小红虎印章当收据！',
            visitorReply: '嗯！这张小红虎收据我要夹在中医小本子的第一页！',
            visitorAfterSprite: 'reading',
            huhuAfterSprite: 'hero',
            vaultDelta: 8,
            warmthDelta: 18,
            ledgerNote: '收到珍贵“乖巧微笑币”，行长觉得这比真金子还值钱。'
          }
        ]
      },
      {
        id: 'bank_04',
        visitor: 'puffin',
        visitorName: 'puffin',
        visitorSprite: 'sassy',
        huhuSprite: 'banker',
        slipNo: 'QH-004',
        title: '干脆利落的月度糖果对账',
        voucherItem: '客厅糖罐盘点单：原存 12 颗水果糖，现余 9 颗（差额 3 颗待查）',
        dialogue: '虎虎，来对一笔实在账。客厅糖罐里少了三颗水果糖，我刚才瞅见小毛斗嘴边亮晶晶的，你这儿记了出库没有？',
        huhuReact: '呀！我小账本记得清清楚楚——两颗是上周合规借的，多出来那颗肯定是他趁我照镜子顺走的！',
        choices: [
          {
            label: '立刻翻出工整小账本逐笔核对，立下“糖罐双签制度”',
            stampText: '账目清明',
            huhuReply: '账对上啦！多吃的那一颗，我记在小毛斗下周的“帮忙摆拖鞋工分”里抵账，一分不差！',
            visitorReply: '干脆利落！虎虎你这小行长当得真像模像样，这笔账我就放心交给你盯了。',
            visitorAfterSprite: 'warm',
            huhuAfterSprite: 'banker',
            vaultDelta: 20,
            warmthDelta: 15,
            ledgerNote: '与嫂子高效对账满分通过，获得“靠谱行长”高度认证！'
          },
          {
            label: '顺便悄悄问 puffin：自己新挑的小包配这身行不行',
            stampText: '洋气加分',
            huhuReply: '对完账啦！对了嫂子，你看我这个黄色虎脸小包今天背着，是不是特别精神洋气？',
            visitorReply: '特别精神！红配黄亮堂又衬气色——对了，记得把你哥哥那笔蛋糕账也顺手盯紧点。',
            visitorAfterSprite: 'warm',
            huhuAfterSprite: 'stylish',
            vaultDelta: 15,
            warmthDelta: 16,
            ledgerNote: '账目清爽，洋气穿搭也收获干脆好评！'
          }
        ]
      },
      {
        id: 'bank_05',
        visitor: 'beibeiji',
        visitorName: '焙焙鸡（妈妈）',
        visitorSprite: 'hero',
        huhuSprite: 'stylish',
        slipNo: 'QH-005',
        title: '妈妈送来的手工红绒开业礼',
        voucherItem: '手工缝制小丝绒零钱包 ×1（附妈妈的温柔便签）',
        dialogue: '虎虎小行长辛苦啦，妈妈给你缝了个软乎乎的小绒布袋，装你的小纽扣和金圆牌正好。对了，喜欢哪条新丝带也不用太省着呀。',
        huhuReact: '哇！妈妈手真巧！可是……我又想买画报上那条鹅黄波点丝带，又怕小金库瘪下去一小块嘛……',
        choices: [
          {
            label: '开心收下小绒袋，把妈妈的心意记为“镇行之宝”',
            stampText: '镇行之宝',
            huhuReply: '谢谢妈妈！这个小绒袋我放在钱虎银行最显眼的位置当镇行之宝，谁来存钱都得夸一句洋气！',
            visitorReply: '哈哈，只要咱们虎虎开心漂亮，妈妈再多给你缝两个配色换着用。',
            visitorAfterSprite: 'beckoning',
            huhuAfterSprite: 'stylish',
            vaultDelta: 25,
            warmthDelta: 20,
            ledgerNote: '妈妈的手作开业礼入驻，小金库与暖心度双双爆棚！'
          },
          {
            label: '认真给妈妈办一张“钱虎银行终身最高礼遇卡”',
            stampText: '终身尊享',
            huhuReply: '妈妈，我给你盖三个最亮的虎爪章！以后你来钱虎银行，想喝茶、想抱抱、想看账，全部随时优先！',
            visitorReply: '哎哟，妈妈今天可享大福咯，我一定好好收着虎虎发给我的尊享卡。',
            visitorAfterSprite: 'hero',
            huhuAfterSprite: 'hero',
            vaultDelta: 20,
            warmthDelta: 22,
            ledgerNote: '颁发全行第一张终身尊享卡，温暖满溢。'
          }
        ]
      },
      {
        id: 'bank_06',
        visitor: 'boboge',
        visitorName: '波波哥（爸爸）',
        visitorSprite: 'listening',
        huhuSprite: 'banker',
        slipNo: 'QH-006',
        title: '爸爸一本正经的“C位兑换券”',
        voucherItem: '手写卡纸：《全家福优先坐中间体验券》×1',
        dialogue: '钱行长你好。请问我这张手写的“全家福坐中间体验券”，在贵行能不能兑换一壶小小趴泡的陈皮桂花茶，外加一张虎虎的开心笑脸？',
        huhuReact: '噗哈哈！爸爸你怎么跟小毛斗一样一本正经出怪题呀！不过……这张券的汇率可高得很呢！',
        choices: [
          {
            label: '一本正经按最高汇率成交：笑脸免费，热茶立刻安排！',
            stampText: '特级兑换',
            huhuReply: '经钱虎银行郑重核算，爸爸这张券属于稀世珍品！虎虎笑脸当场奉上，陈皮桂花茶我也替你跟小小趴加急下单！',
            visitorReply: '嗯，汇率公道、服务周到。看来钱虎银行明年能开成暖灯客厅第一大行。',
            visitorAfterSprite: 'hero',
            huhuAfterSprite: 'hero',
            vaultDelta: 30,
            warmthDelta: 20,
            ledgerNote: '爸爸冷幽默满分好评，钱虎银行口碑登顶客厅榜首！'
          },
          {
            label: '机灵反将一军：兑换可以，但拍照时爸爸要把妈妈拉最中间！',
            stampText: '暖心附约',
            huhuReply: '成交没问题！不过我加一条行长附加条款：等会儿拍全家福，爸爸和妈妈必须紧紧挨在最暖的中间位置！',
            visitorReply: '好条款，爸爸完全同意，一点意见没有。',
            visitorAfterSprite: 'hero',
            huhuAfterSprite: 'stylish',
            vaultDelta: 25,
            warmthDelta: 22,
            ledgerNote: '附加暖心条款全票通过，爸爸嘴角扬得藏不住啦。'
          }
        ]
      },
      {
        id: 'bank_07',
        visitor: 'qianhuhu',
        visitorName: '钱虎虎的内心小剧场',
        visitorSprite: 'stylish',
        huhuSprite: 'stylish',
        slipNo: 'QH-VIP',
        isDilemma: true,
        title: '终极纠结：洋气新丝带 vs 守护小金库',
        voucherItem: '心愿单：鹅黄波点洋气蝴蝶结丝带（标价 45 纽扣币）',
        dialogue: '呼——今天营业大丰收，小金库沉甸甸的！可我盯着画报上那条鹅黄波点丝带好久了……戴上肯定超洋气！但一想到金库要少掉 45 枚纽扣币，心里又有点舍不得，怎么办呀？',
        huhuReact: '帮我拿个主意吧，既要漂漂亮亮，又不想对不起辛苦攒下来的小金库！',
        choices: [
          {
            label: '果断拿下！今天营业这么辛苦，洋气和好心情最值钱！',
            stampText: '快乐消费',
            huhuReply: '对呀！小金库攒着本来就是为了买开心的嘛！戴上鹅黄小丝带配我的黄色虎脸包，等会儿拍全家福我肯定是全场最靓的小红虎！',
            visitorReply: '【结业评价 · 洋气闪亮行长】懂得认真记账，也懂得宠爱自己，亮堂堂真漂亮！',
            visitorAfterSprite: 'stylish',
            huhuAfterSprite: 'stylish',
            vaultDelta: -45,
            warmthDelta: 25,
            ledgerNote: '全款入手心仪丝带，自信满满迎接全家福！'
          },
          {
            label: '单设“漂亮梦想专项袋”，先存一半、下周营业攒满再买！',
            stampText: '梦想基金',
            huhuReply: '好主意！把小金库分成“稳稳主金库”和“洋气梦想袋”，既有盼头又不肉疼——我钱虎虎果然是最会精打细算的时髦姑娘！',
            visitorReply: '【结业评价 · 精明时髦行长】爱漂亮与小财迷完美平衡，梦想正在慢慢发芽！',
            visitorAfterSprite: 'banker',
            huhuAfterSprite: 'banker',
            vaultDelta: 10,
            warmthDelta: 25,
            ledgerNote: '创立“洋气梦想袋”，钱虎银行进入精细化理财新时代！'
          },
          {
            label: '请妈妈帮着用旧丝带巧手翻新，省下的纽扣请全家加一份果盘！',
            stampText: '暖心双赢',
            huhuReply: '哇！让妈妈用丝绒边角帮我改一条独一无二的限量版发带，省下的纽扣给大伙加盘甜甜小橘子——又洋气又大方，一举两得！',
            visitorReply: '【结业评价 · 暖心大格局行长】不仅自己漂漂亮亮，还把暖意分给了屋里每一个人！',
            visitorAfterSprite: 'hero',
            huhuAfterSprite: 'hero',
            vaultDelta: -10,
            warmthDelta: 30,
            ledgerNote: '限量版手作丝带诞生，全家橘子果盘欢呼声不断！'
          }
        ]
      }
    ]
  };

  // ==================== 玩法二：小小趴 · 百草寻香（6 草本 + 6 位家人全量数据） ====================
  const HERBAL_DATA = {
    herbs: [
      {
        id: 'chenpi',
        name: '陈皮',
        icon: '🍊',
        tag: '清香顺气',
        color: '#D97B38',
        visualDesc: '晒干卷曲的深橘褐色橘子皮',
        xiaopaNote: '这是哥哥送我的橘子皮慢慢晾干后的样子！书上说陈皮闻着清香微甘，午后吃多了小点心或者心里闷闷的，泡一点点热水特别顺气解腻呢。',
        humbleTip: '（小小趴小声补充：我还在学怎么挑晒得最香的陈皮，每天都在记笔记哦。）'
      },
      {
        id: 'guihua',
        name: '桂花',
        icon: '🌼',
        tag: '蜜甜舒心',
        color: '#E5B43B',
        visualDesc: '细碎金黄、散发甜香的干金桂',
        xiaopaNote: '打开小罐子满屋子都是秋天的甜味！热茶里撒一小撮干桂花，香甜柔和不呛人，闻着就像暖灯照在绒毛上一样让人心情亮起来。',
        humbleTip: '（小本子记着：桂花配陈皮或者红枣，味道都超级温柔！）'
      },
      {
        id: 'hongzao',
        name: '红枣',
        icon: '🍒',
        tag: '温润清甜',
        color: '#B83B32',
        visualDesc: '红润饱满、轻轻切开的晒红枣片',
        xiaopaNote: '奶奶说天凉或者跑累了的时候，泡几片切开的红枣喝一口热汤，甜丝丝、暖呼呼的，最适合给像小太阳一样辛苦的家人补一点温柔暖意啦。',
        humbleTip: '（记住要先把枣轻轻掰开，甜味才会乖乖跑进热茶里哟。）'
      },
      {
        id: 'bohe',
        name: '薄荷',
        icon: '🌿',
        tag: '清凉醒神',
        color: '#4E9F72',
        visualDesc: '翠绿舒展、带着凉爽香气的小薄荷叶',
        xiaopaNote: '轻轻搓一下叶子就有凉凉的青草香！算账算晕了或者午后犯困打哈欠时，泡一两片薄荷叶，整个人一下子就清爽精神起来啦。',
        humbleTip: '（薄荷放一两片就够啦，放太多会凉飕飕的，我上次试过一不小心放多啦。）'
      },
      {
        id: 'juhua',
        name: '菊花',
        icon: '🌸',
        tag: '清雅明眸',
        color: '#E9D99B',
        visualDesc: '洁白小巧、遇热水缓缓绽放的干白菊',
        xiaopaNote: '白菊花泡在透明杯子里会慢慢重新开花，像一朵小白云！看久了账本或者读书眼睛有点干涩发累时，喝杯清雅的菊花茶最舒服啦。',
        humbleTip: '（我以后想做中医，所以现在看书也要听妈妈的话，看一会儿就远眺歇一歇。）'
      },
      {
        id: 'gouqi',
        name: '枸杞',
        icon: '🔴',
        tag: '温和滋润',
        color: '#D44A3A',
        visualDesc: '圆润红亮、在茶汤里轻轻浮沉的干枸杞',
        xiaopaNote: '红彤彤像一颗颗迷你小红灯笼！味道淡淡甜甜的，跟菊花或者其他花茶都很好相处，是爷爷和奶奶日常杯子里最常见的温和好搭档。',
        humbleTip: '（小小趴贴心提示：这些都是日常食养花草茶，不是治病开药方哦，要慢慢学真本事才行！）'
      }
    ],
    orders: [
      {
        id: 'herb_01',
        guest: 'xiaomaodou',
        guestName: '小毛斗（哥哥）',
        guestSprite: 'aggrieved',
        request: '呜……刚被妹姑轻拍完脑门，心里还有点闷闷的，我想喝一杯又顺气、闻着又香甜的热茶！',
        hint: '小小趴翻笔记：“想要顺气解闷，又喜欢甜甜的香味……哪两种搭配最温柔呢？”',
        bestPair: ['chenpi', 'guihua'],
        teaName: '陈皮金桂顺气暖茶',
        perfectReply: '哇！又顺气又香甜！一口喝下去闷气全跑光啦，小小趴妹妹真是家里的小福星！',
        okReply: '咕嘟咕嘟——热乎乎的也很好喝！不过下次我想试试带桂花香和陈皮味的那款！',
        xiaopaClosing: '哥哥开心就好啦！陈皮和桂花搭在一起，闻着就像暖灯的味道呢。'
      },
      {
        id: 'herb_02',
        guest: 'qianhuhu',
        guestName: '钱虎虎（姑姑）',
        guestSprite: 'banker',
        request: '哎呀小小趴，姑姑今天在钱虎银行对了一下午密密麻麻的小账，眼睛有点酸，脑瓜也有点晕乎乎的！',
        hint: '小小趴眨眼：“看账眼睛累需要清雅的干花，脑瓜发晕需要一点清凉醒神的叶子哦。”',
        bestPair: ['juhua', 'bohe'],
        teaName: '白菊薄荷清神茶',
        perfectReply: '唔——一喝下去眼睛亮晶晶、脑瓜瞬间清醒！小小趴泡的茶比洋气下午茶店还讲究！',
        okReply: '甜甜暖暖的也不错呀，姑姑歇两分钟眼睛就不酸啦，谢谢乖侄女！',
        xiaopaClosing: '姑姑算账辛苦啦！喝完这杯清神茶，记得歇歇眼睛再看漂亮画报哦。'
      },
      {
        id: 'herb_03',
        guest: 'wangbaobao',
        guestName: '王抱抱（爸爸）',
        guestSprite: 'happy',
        request: '呼哈——爸爸刚才满屋子帮大家搬靠垫、找画报，跑得稍微有点累啦，想喝一杯甜丝丝、暖进心窝里的热茶！',
        hint: '小小趴轻声说：“甜丝丝暖身子的切开小果子，配上满屋子蜜甜的花香，爸爸一定超喜欢！”',
        bestPair: ['hongzao', 'guihua'],
        teaName: '红枣桂花小太阳暖饮',
        perfectReply: '哈哈哈！这杯甜得正正好、暖得像盖了条毛绒小被子！不愧是爸爸最乖的小小趴！',
        okReply: '只要是宝贝女儿亲手沏的暖茶，爸爸喝哪一杯都觉得浑身充满电！',
        xiaopaClosing: '爸爸像小太阳一样照顾大家，也要多喝温温甜甜的水歇一歇呀。'
      },
      {
        id: 'herb_04',
        guest: 'boboge',
        guestName: '波波哥（爷爷）',
        guestSprite: 'hero',
        request: '小小趴呀，爷爷陪着看了一下午热闹，眼睛看久了想歇歇，给我泡一杯清润温和、带点小红果的经典老味道吧。',
        hint: '小小趴点点头：“爷爷杯子里的经典组合——遇水会开花的白花，配红彤彤的小红果！”',
        bestPair: ['juhua', 'gouqi'],
        teaName: '白菊枸杞温润清茶',
        perfectReply: '嗯，清香不腻、红白相映，茶温也拿捏得刚刚好。咱们小小趴学起本草来，有模有样啊。',
        okReply: '哈哈，这杯新配方也很顺口，爷爷先替小小趴记在好评榜上。',
        xiaopaClosing: '谢谢爷爷夸奖！好多草本学问我还不懂，以后还要慢慢再学一点呢。'
      },
      {
        id: 'herb_05',
        guest: 'beibeiji',
        guestName: '焙焙鸡（奶奶）',
        guestSprite: 'hero',
        request: '刚刚多尝了两块松软蛋糕有点甜腻，奶奶想喝一杯既有橘香解腻、又带一点温和枣甜的热茶呢。',
        hint: '小小趴翻开手账：“橘子皮晒干的清香最解腻，配几片温润甜滋滋的红枣片，绝配！”',
        bestPair: ['chenpi', 'hongzao'],
        teaName: '陈皮红枣解腻暖茶',
        perfectReply: '哎哟真好喝，一点也不腻了，胃里暖融融的！小小趴真是奶奶贴心的小棉袄。',
        okReply: '暖乎乎的真舒服，谢谢小小趴这么细心记着奶奶的口味。',
        xiaopaClosing: '奶奶平时总是先照顾大家，这杯茶专门留给奶奶慢慢喝呀。'
      },
      {
        id: 'herb_06',
        guest: 'puffin',
        guestName: 'puffin（妈妈）',
        guestSprite: 'warm',
        request: '刚刚替你爸爸理完一长串日程，正想喝杯干脆清爽、又带着柔和微甜小红果的提神花茶，交给你啦小小趴！',
        hint: '小小趴认真想了想：“干脆清爽选青翠小叶片，柔和微甜小红果选红彤彤那一罐！”',
        bestPair: ['bohe', 'gouqi'],
        teaName: '薄荷枸杞清爽甘茶',
        perfectReply: '嗯！入口干脆清爽，回味又柔和甘甜，一下就把疲惫吹散了。小小趴真棒！',
        okReply: '香气挺温柔的，妈妈很喜欢，谢谢我们乖乖的小中医苗子！',
        xiaopaClosing: '妈妈平时辛苦啦！以后等我学到更多草本知识，再泡更多好喝的茶给全家！'
      }
    ]
  };

  // ==================== 玩法三：暖灯地毯 · 妹姑别打我！（5 幕多分支全量剧场） ====================
  const THEATER_DATA = {
    title: '客厅剧场 · 妹姑别打我！',
    acts: [
      {
        act: 1,
        title: '第一幕 · 招惹妹姑的正确（错误）姿势',
        narration: '午后暖灯地毯上，钱虎虎正兴致勃勃整理她的黄色虎脸小包。小毛斗蹲在旁边，圆润的小狗脑袋滴溜溜一转，调皮劲又上来啦……',
        speakers: [
          { char: 'qianhuhu', sprite: 'stylish', line: '哼哼，把小包带子理整齐，今天又是暖灯客厅最洋气的小红虎！' },
          { char: 'xiaomaodou', sprite: 'mischievous', line: '（压低声音嘿嘿笑）妹姑这么得意，我得逗逗她才好玩——帮我选一招吧！' }
        ],
        prompt: '替调皮的小毛斗选一个招惹妹姑的小花招：',
        choices: [
          {
            id: 'a1_c1',
            text: '悄悄伸爪把一片干橘子皮塞进她的黄色虎脸包里',
            sfx: 'plush',
            reaction: [
              { char: 'qianhuhu', sprite: 'fierce_cute', line: '哎呀！小毛斗！你怎么往我的洋气小包里藏橘子皮呀！' },
              { char: 'xiaomaodou', sprite: 'mischievous', line: '嘿嘿，那是限量版“橘子味天然香囊”，免费送妹姑的嘛！' }
            ]
          },
          {
            id: 'a1_c2',
            text: '假装检查金圆牌，顺爪轻轻挠一下妹姑的奶黄胖脸颊',
            sfx: 'plush',
            reaction: [
              { char: 'qianhuhu', sprite: 'fierce_cute', line: '小毛斗！喊我妹姑我不介意，可你别乱戳我刚打理好的胖脸颊呀！' },
              { char: 'xiaomaodou', sprite: 'mischievous', line: '谁叫妹姑的脸颊摸起来跟软乎乎小馒头一样嘛，嘿嘿！' }
            ]
          }
        ]
      },
      {
        act: 2,
        title: '第二幕 · 虎虎轻拍与秒怂哭唧唧',
        sfx: 'bonk',
        narration: '稍微有点虎的钱虎虎身子往前一倾，奶黄小爪高高扬起，“噗咚”轻轻拍了一下小毛斗的脑门儿！',
        speakers: [
          { char: 'qianhuhu', sprite: 'fierce_cute', line: '轻轻拍你一下记记教训！看你下回还敢不敢趁我整理小包捣乱！' },
          { char: 'xiaomaodou', sprite: 'aggrieved', anim: 'wobble', line: '（瞬间抱住脑门、长垂耳耷拉下来）呜呜呜……我就逗你玩一下嘛……' }
        ],
        prompt: '小毛斗现在正委屈巴巴，下一秒他决定：',
        choices: [
          {
            id: 'a2_c1',
            text: '先偷偷瞄一眼客厅里的大人们在不在看，再放大招！',
            sfx: 'plush',
            reaction: [
              { char: 'xiaomaodou', sprite: 'aggrieved', line: '（眯起小眼往沙发偷看：嗯！爷爷奶奶、爸爸妈妈都在！观众到齐了！）' },
              { char: 'xiaoxiaopa', sprite: 'listening', line: '（歪头小声）哥哥的耳朵动了一下，他好像要开始演戏啦……' }
            ]
          },
          {
            id: 'a2_c2',
            text: '直接摸向胸前奶奶送的红绳透明水滴，神气地清清嗓子！',
            sfx: 'plush',
            reaction: [
              { char: 'xiaomaodou', sprite: 'calling', line: '哼！妹姑别以为我没靠山！我可是有奶奶送的“传家宝”的！' },
              { char: 'qianhuhu', sprite: 'hero', line: '（忍不住捂嘴忍笑）哎哟哟，小毛斗大戏又要开演咯？' }
            ]
          }
        ]
      },
      {
        act: 3,
        title: '第三幕 · 举起透明水滴！“喂——老外公！”',
        narration: '小毛斗极其郑重地用右前爪托起红绳上那唯一一枚透明水滴贴在耳边（水滴只是清澈反着暖灯光，安安静静没有一点魔法声响），一本正经大声喊了起来：',
        speakers: [
          { char: 'xiaomaodou', sprite: 'calling', line: '喂——老外公！听得见吗？小毛斗向你紧急汇报情况！' }
        ],
        prompt: '替正在“倾情演出”的小毛斗选一句最理直气壮的告状词：',
        choices: [
          {
            id: 'a3_c1',
            text: '“老外公，妹姑刚才轻拍我一下，我脑门儿的毛都拍塌了！”',
            sfx: 'plush',
            reaction: [
              { char: 'xiaomaodou', sprite: 'calling', line: '老外公你评评理呀，妹姑一抬小爪，把我这么可爱的小毛斗都吓得毛茸茸一抖！（说完偷偷斜眼瞄全家）' },
              { char: 'qianhuhu', sprite: 'fierce_cute', line: '喂！外公才不信你瞎编呢，我明明轻轻碰了一下好不好！' }
            ]
          },
          {
            id: 'a3_c2',
            text: '“老外公，妹姑不夸我机灵，求老外公批准给我发两颗安慰糖！”',
            sfx: 'plush',
            reaction: [
              { char: 'xiaomaodou', sprite: 'calling', line: '嗯嗯！老外公您说得太对了，需要两颗水果糖才能立刻恢复元气！（一边说一边憋笑瞄奶奶）' },
              { char: 'qianhuhu', sprite: 'hero', line: '哈哈哈哈！外公要是听见你假传糖果圣旨，准笑得眼睛都眯起来！' }
            ]
          }
        ]
      },
      {
        act: 4,
        title: '第四幕 · 全家默契接戏，谁也不戳穿',
        narration: '客厅里人人都看穿了小毛斗在自己演戏，但没有一个人拆台。大伙交换了一个温柔又憋笑的眼神——该请谁来顺着小毛斗的戏接话呢？',
        speakers: [
          { char: 'beibeiji', sprite: 'hero', line: '（笑着轻推波波哥手臂，眼神亮晶晶）咱们可不能戳穿小机灵鬼呀，谁先陪他演一段？' }
        ],
        prompt: '选一位家人顺着小毛斗的“来电”默契接戏：',
        choices: [
          {
            id: 'a4_c1',
            text: '请波波哥爷爷一本正经慢半拍接梗',
            sfx: 'plush',
            reaction: [
              { char: 'boboge', sprite: 'listening', line: '（沉稳停一拍，微抬浓眉）哦，老外公接通啦？那你顺便替爷爷问问，刚才谁先去逗妹姑小包的？' },
              { char: 'beibeiji', sprite: 'hero', line: '对呀，讲道理得把前因后果都说全，老外公最公道啦。' },
              { char: 'xiaomaodou', sprite: 'aggrieved', line: '呃……老外公说……说这事儿咱俩一人一半责任，和好就行！' }
            ]
          },
          {
            id: 'a4_c2',
            text: '请小太阳爸爸王抱抱与干脆妈妈 puffin 联手递台阶',
            sfx: 'plush',
            reaction: [
              { char: 'wangbaobao', sprite: 'happy', line: '哈哈哈，那爸爸替外公补充一句——好朋友拉拉爪、喝口顺气茶，气就全消啦！' },
              { char: 'puffin', sprite: 'warm', line: '行了小戏精，台阶爸爸都替你摆到脚边了，还不快把水滴放好，去跟妹姑道个歉？' },
              { char: 'xiaomaodou', sprite: 'hero', line: '咳咳！老外公说妈妈讲得有道理，挂线啦！' }
            ]
          }
        ]
      },
      {
        act: 5,
        title: '第五幕 · 最好的朋友与暖灯下的小和好',
        narration: '小毛斗顺着台阶小心把透明水滴放回浅棕毛巾绒胸前，搓搓爪子蹭到钱虎虎身边。钱虎虎嘴角早就翘起来了。',
        speakers: [
          { char: 'xiaomaodou', sprite: 'hero', line: '妹姑，我刚才就是想逗你笑嘛……别生气啦，你今天的小包真的超级洋气！' },
          { char: 'qianhuhu', sprite: 'stylish', line: '哼，算你识相！本来我也没真生气嘛——来，这颗水果糖分你一半，明天还要一起玩哦！' },
          { char: 'xiaoxiaopa', sprite: 'hero', line: '真好呀，姑姑和哥哥又笑着挤在一块儿啦。' }
        ],
        prompt: '为这场爆笑又暖心的地毯小剧场收个尾吧：',
        choices: [
          {
            id: 'a5_c1',
            text: '大家齐声鼓掌，给小毛斗颁个「暖灯小戏精奖」',
            sfx: 'success',
            endingTitle: '演技派小狗与最温柔的观众',
            endingNote: '小毛斗知道自己在演，全家知道他在演却温柔地陪到底——而夜空里一颗没人注意到的星星，悄悄亮了起来。'
          },
          {
            id: 'a5_c2',
            text: '一起碰一杯小小趴的陈皮桂花茶，约定晚点拍全家福',
            sfx: 'success',
            endingTitle: '暖灯下的默契满分一家',
            endingNote: '没有什么小别扭是一杯热茶和一家人的默契化解不了的——夜窗外，一颗星光信笺悄然解锁。'
          }
        ]
      }
    ]
  };

  // ==================== 玩法四：王抱抱 · 小太阳的急救日程（4 关全量排程解谜） ====================
  const SCHEDULE_DATA = {
    stages: [
      {
        id: 'sch_01',
        title: '第 1 关 · 午后茶点急行军',
        baobaoIntro: '糟啦！我刚答应给大家泡陈皮桂花茶，怎么感觉水还没烧我就把空杯子端出去了……快帮我排排先后顺序！',
        puffinHint: '抱抱，深呼吸。先把水烧暖、拿齐草本再沏茶，最后才能端给爸爸妈妈喝呀。',
        slots: ['第 1 步', '第 2 步', '第 3 步', '第 4 步'],
        tasks: [
          { id: 's1_1', icon: '🍵', title: '把小陶壶接满清水烧得暖呼呼', who: '第一步准备热水', order: 0 },
          { id: 's1_2', icon: '🍊', title: '向小小趴领一小撮陈皮和干桂花', who: '备齐香甜草本', order: 1 },
          { id: 's1_3', icon: '✨', title: '倒进热水平静焖出香甜花茶', who: '慢慢泡出茶香', order: 2 },
          { id: 's1_4', icon: '😊', title: '端上茶几请波波哥爸爸和焙焙鸡妈妈喝', who: '趁热递到手里', order: 3 }
        ],
        wrongJoke: '哎呀！王抱抱兴冲冲端着空杯子跑过去，波波哥爸爸一本正经问：“抱抱，今天咱们品的是空气茶吗？”再调一调顺序吧！',
        winBaobao: '哈哈哈搞定！热气腾腾一滴没洒，闻着真香呀！',
        winPuffin: '瞧，顺序一理清楚，咱们小太阳办事效率高着呢。'
      },
      {
        id: 'sch_02',
        title: '第 2 关 · 钱虎银行开张应援',
        baobaoIntro: '虎虎妹妹说银行要开业，我满口答应帮妹妹一起布置场地！这四步先干哪件最顺手？',
        puffinHint: '场地铺稳、道具摆好，再迎第一位调皮大客户，最后盖章庆祝最利落！',
        slots: ['第 1 步', '第 2 步', '第 3 步', '第 4 步'],
        tasks: [
          { id: 's2_1', icon: '🎀', title: '把柔软红丝绒布平平整整铺在矮几上', who: '先搭好柜台底布', order: 0 },
          { id: 's2_2', icon: '💰', title: '帮钱虎虎摆正金圆牌、小算盘和小木盒', who: '摆齐银行招牌物件', order: 1 },
          { id: 's2_3', icon: '🐶', title: '笑眯眯迎进攥着亮纽扣的小毛斗', who: '迎接第一位大客户', order: 2 },
          { id: 's2_4', icon: '🐾', title: '齐心协力盖下“开张大吉”虎爪红印章', who: '热热闹闹正式营业', order: 3 }
        ],
        wrongJoke: '噗嗤！红丝绒桌布还没铺呢，小毛斗的大纽扣先骨碌碌滚进沙发缝啦！换个顺序试试～',
        winBaobao: '耶！虎虎开心得两颗小虎牙都闪闪发亮，哥哥任务圆满完成！',
        winPuffin: '场地利落、人也开心，这次我给抱抱打满分！'
      },
      {
        id: 'sch_03',
        title: '第 3 关 · 暖灯照相馆大集结',
        baobaoIntro: '五件拍照准备工作堆一块儿了！要是没点暖灯先按快门，大家岂不是拍成一团毛绒黑影子？快帮我理顺！',
        puffinHint: '记住拍照黄金律：先打光铺景，再安顿最娇小的小小趴和家人站位，最后才按快门哦。',
        slots: ['第 1 步', '第 2 步', '第 3 步', '第 4 步', '第 5 步'],
        tasks: [
          { id: 's3_1', icon: '💡', title: '拉开鹅黄落地暖灯铺满蜂蜜柔光', who: '打亮暖和光线', order: 0 },
          { id: 's3_2', icon: '🛋️', title: '帮焙焙鸡妈妈铺平沙发毯摆好抱枕', who: '布置松软背景', order: 1 },
          { id: 's3_3', icon: '🐧', title: '把最娇小的小小趴抱到前排靠垫间', who: '安顿好最乖的妹妹', order: 2 },
          { id: 's3_4', icon: '🎀', title: '呼唤 puffin、钱虎虎和小毛斗坐近一点', who: '全家靠紧入镜', order: 3 },
          { id: 's3_5', icon: '📸', title: '波波哥爸爸倒数“一二三”按下快门', who: '定格暖灯全家福', order: 4 }
        ],
        wrongJoke: '咔嚓！快门按早啦——只拍到了王抱抱一只大黑鼻子贴在镜头前！快重新排一排吧！',
        winBaobao: '太暖啦！七个人一个都没落，连小小趴的橙色小脚丫都拍得清清楚楚！',
        winPuffin: '这下不用心虚停半拍了吧？咱俩配合得越来越默契啦。'
      },
      {
        id: 'sch_04',
        title: '第 4 关 · 小太阳的完美假日闭环',
        baobaoIntro: '最后一大关！我想在夜幕降临前把答应全家的每件暖心事都稳稳收好尾，绝对不让 puffin 失望！',
        puffinHint: '好样的抱抱！先听听提醒定好清单，再依次陪妹妹、陪俩孩子收好小物，最后暖灯晚安收官。',
        slots: ['第 1 步', '第 2 步', '第 3 步', '第 4 步', '第 5 步'],
        tasks: [
          { id: 's4_1', icon: '📝', title: '先听 puffin 一句提醒写成小清单', who: '心里有数不慌张', order: 0 },
          { id: 's4_2', icon: '💛', title: '夸赞钱虎虎新穿搭并锁好小金库盒', who: '照顾爱漂亮的妹妹', order: 1 },
          { id: 's4_3', icon: '📖', title: '陪小小趴收好六只闻香罐和笔记', who: '整理本草小书桌', order: 2 },
          { id: 's4_4', icon: '💧', title: '蹲下来认真听小毛斗讲完大冒险', who: '陪伴淘气的哥哥', order: 3 },
          { id: 's4_5', icon: '🌙', title: '调柔客厅落地暖灯互道一声晚安', who: '温暖的假日句点', order: 4 }
        ],
        wrongJoke: '哈哈，大家刚互道晚安盖上被子，小毛斗突然坐起来喊：“爸爸你还没听我讲大冒险呢！”再微调一下顺序吧！',
        winBaobao: '呼——四关全部圆满达成！原来先列顺序再热心答应，真的能让全家都舒舒服服的！',
        winPuffin: '（温柔歪头展翅）你本来就是家里最暖的小太阳呀，抱抱。今天辛苦啦。'
      }
    ]
  };

  // ==================== 照相馆随机纪念配文 ====================
  const PHOTO_CAPTIONS = [
    '波波哥：“这张最整齐，大家都在动。” / 焙焙鸡：“留着吧，一看就是咱家。”',
    '王抱抱：“挤得越近，暖灯照得就越亮堂！”',
    '钱虎虎：“哼哼，本行长和小包今天都在最上镜的位置！”',
    '小毛斗：“妹姑别挡我，让我和透明水滴也露个帅气正脸！”',
    '小小趴：“大家都靠在一起，真暖和呀。”'
  ];

  // ==================== 8封《云端星光信笺》（仅玩家可见！） ====================
  const STARRY_LETTERS = [
    {
      id: 'star_01',
      title: '第一颗星 · 暖灯又亮了',
      unlockHint: '进入《暖灯客厅大厅》自动点亮',
      pos: { x: 14, y: 66 },
      date: '云端手记 · 晴夜微风',
      content: '午后刚过，那盏鹅黄色的小落地灯又亮起来了。\n\n在云上看得真清楚呀——地毯还是那么软，屋里还是那么热闹。人上了年纪做了神仙以后，其实也没什么别的喜好，最爱做的事，就是搬一把云朵做的小竹椅，静静听着楼下那间屋子里传来的笑声。\n\n真好，今天一家七口，一个都没少。',
      sign: '—— 在星星后面笑眯眯看着你们的老外公'
    },
    {
      id: 'star_02',
      title: '第二颗星 · 红彤彤的小行长',
      unlockHint: '在《钱虎银行》完成至少 3 笔委托',
      pos: { x: 26, y: 38 },
      date: '云端手记 · 橘子糖香',
      content: '虎虎这丫头，红彤彤圆脑袋一晃一晃的，算起小账来比谁都认真。\n\n我看见她盯着那条漂亮小丝带纠结了好半天，想买又舍不得小金库变少。嘴上喊着“账要算清楚”，转头又偷偷给小毛斗塞水果糖、给小小趴留免费的丝绒小格子。\n\n外公在云上笑得眼睛都眯成缝了——爱漂亮、会持家，心里还装着一屋子人，我们虎虎真是顶好的姑娘。',
      sign: '—— 隔着云彩替虎虎点赞的外公'
    },
    {
      id: 'star_03',
      title: '第三颗星 · 满屋子陈皮香',
      unlockHint: '在《小小趴·百草寻香》泡出至少 3 杯暖茶',
      pos: { x: 39, y: 58 },
      date: '云端手记 · 金桂微风',
      content: '风吹上来的时候，好像隐隐带着一点陈皮和桂花的香。\n\n小小趴那么小小一团，两片黑翅膀小心翼翼托着草本小本子，遇到不懂的地方还会诚实地说“再学一点”。那么乖，又那么认真。\n\n老外公不懂现在的新茶方，但老外公懂得一件事：端到家人手里的那杯热茶，最暖身子的那味草本，叫作贴心。',
      sign: '—— 闻到茶香很欣慰的老外公'
    },
    {
      id: 'star_04',
      title: '第四颗星 · 那通“没信号的电话”',
      unlockHint: '通关《暖灯地毯 · 传家宝剧场》',
      pos: { x: 52, y: 28 },
      date: '云端手记 · 星光轻笑',
      content: '小毛斗呀，你这小机灵鬼。\n\n每次逗完妹姑被轻轻拍一下，你就一本正经把奶奶送你的那枚小透明水滴举到耳朵边，大声喊着“喂——老外公！”讲完还不忘偷偷斜眼看大人有没有心软。\n\n你以为那只是逗全家笑的小把戏，大家也默契地顺着你演、谁都不戳穿。小水滴安安静静的，本来也就不是什么神仙电话。\n\n可你不知道呀，小毛斗——老外公真的每一句，都听得清清楚楚呢。你在楼下笑闹一次，老外公在云上，就跟着开心一整晚。',
      sign: '—— 永远替你撑腰、却不打扰人间欢喜的老外公'
    },
    {
      id: 'star_05',
      title: '第五颗星 · 热心的小太阳',
      unlockHint: '完成《王抱抱·小太阳的急救日程》',
      pos: { x: 64, y: 54 },
      date: '云端手记 · 暖阳余温',
      content: '抱抱这孩子，从小到大都是这么一副热心肠。\n\n妹妹一开口他答应，孩子一撒娇他答应，转过头被 puffin 一句问住，又停半拍歪着脑袋有点心虚，那憨乎乎的模样真让人忍俊不禁。\n\n可就是因为家里有这么一颗愿意先张开双爪拥抱大家的小太阳，屋子里的风才永远吹不冷。外公看着他把日程理顺、把小小趴环在怀里，心里踏实得很。',
      sign: '—— 放宽了心的外公'
    },
    {
      id: 'star_06',
      title: '第六颗星 · 干脆又柔软的翅膀',
      unlockHint: '与 puffin 完成银行对账或日程协作互动',
      pos: { x: 75, y: 32 },
      date: '云端手记 · 清风明月',
      content: 'puffin 说话干脆利落，往那儿一站就有主心骨。\n\n有时候抱抱答应得太快、小毛斗太调皮，全靠她一句实在话稳住场面。可我在高处看得清清楚楚——她嘴上干脆，眼睛里却总是柔和的，每次一家人凑在一起，她的黑翅膀总是不自觉地往孩子们身旁多护过去半分。\n\n能有这样爽朗又细心的伴侣陪着抱抱、带着两个孩子，真是家里大大的福气。',
      sign: '—— 默默欣慰着的长辈'
    },
    {
      id: 'star_07',
      title: '第七颗星 · 两件温柔的蓝毛衣',
      unlockHint: '在钱虎银行或百草寻香中接待波波哥与焙焙鸡',
      pos: { x: 85, y: 60 },
      date: '云端手记 · 细语平安',
      content: '焙焙鸡今天穿着那件冰蓝色的细针织毛衣，戴着细金框眼镜，笑起来眼角弯弯的，还是那么好看。拍照前总是先往旁边挪出半个位置，怕漏下任何一个小家伙。\n\n波波哥穿中蓝拼色毛衣坐在她旁边，听小毛斗胡说八道时先停一拍再一本正经接话，把一屋子人都逗乐了。\n\n焙焙鸡呀，爸爸在云上看着你们呢。你送给小毛斗的那枚水滴吊坠，被他当成最宝贝的念想；你也把波波哥、抱抱、虎虎和俩孙辈，全都照看得这么好。爸爸很放心，特别放心。',
      sign: '—— 在云端轻声唤你的爸爸'
    },
    {
      id: 'star_08',
      title: '第八颗星 · 只要暖灯一直亮着',
      unlockHint: '在《暖灯照相馆》定格全家福（或完成全玩法收集）',
      pos: { x: 50, y: 78 },
      date: '云端手记 · 致最爱的抱抱一家',
      content: '咔嚓一声，七个毛绒绒的脑袋终于挤进同一张相片里了。\n\n其实呀，你们不用知道我听得见，也不用知道我一直看得见。要是让你们知道了，小毛斗说不定都不好意思再演他那套一本正经的小剧场了呢。\n\n就这样挺好的。你们在暖灯下继续闹、继续笑、继续算小账、泡热茶、互相挪出半个位置挤在一起——而我在有微风和星光的云端，就一直这样，笑着看你们一年又一年。',
      sign: '—— 永远爱着抱抱一家的老外公'
    }
  ];

  global.STORY_DATA = {
    CHARACTERS,
    BANK_DATA,
    HERBAL_DATA,
    THEATER_DATA,
    SCHEDULE_DATA,
    PHOTO_CAPTIONS,
    STARRY_LETTERS
  };
})(window);
