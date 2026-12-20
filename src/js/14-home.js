/* ===== 14 · 首页：今日两道 ===== */

/* 每天轮一个工具，讲清它在综合题里负责什么；示例都指向串联题 */
const TOOL_CARDS = [
  {
    n: '韦达定理',
    r: '不解方程，直接把两根的和与积交给下一步',
    when: '看到「两根的和、积」「弦长」「面积」，但题目没让你求根。',
    combo: '联立 + 韦达 + 距离公式，是解析几何最常用的一条流水线。',
    ex: 'm-syn-01'
  },
  {
    n: '导数',
    r: '用 f′ 的符号判断升降，把不等式变成最值',
    when: '看到单调、极值、恒成立，或要证一个不等式。',
    combo: '移项构造函数 → 求导 → 单调 → 最值，四步一条线。',
    ex: 'm-syn-02'
  },
  {
    n: '辅助角',
    r: '把 a·sinx + b·cosx 收成一个正弦，顺便给出范围',
    when: '看到 sinx ± cosx、sin² + cos²，或要求三角式的最值。',
    combo: '辅助角给出 t 的范围，再换元成二次函数。',
    ex: 'm-syn-03'
  },
  {
    n: '裂项',
    r: '把一项拆成两项之差，求和时中间抵消',
    when: '看到分式求和、1/[k(k+1)] 这一类结构。',
    combo: '先放缩成可裂项的形式，再用望远镜求和。',
    ex: 'm-syn-04'
  },
  {
    n: '基本不等式',
    r: '和定积最大、积定和最小，把和转成积的界',
    when: '看到两个正数的和与积，要求最值。',
    combo: '用完一定回头验证等号能否取到，否则最值不成立。',
    ex: 'm-syn-05'
  },
  {
    n: '组合数',
    r: 'C(n,k+1)/C(n,k) = (n−k)/(k+1)，用来比较相邻概率',
    when: '看到二项分布的最可能值，或相邻两项的大小。',
    combo: '相邻比值 + 不等式，直接定位概率最大处。',
    ex: 'm-syn-06'
  },
  {
    n: '数量积',
    r: '把垂直翻译成点积为 0，把长度翻译成模',
    when: '看到垂直、夹角、长度，尤其在几何证明里。',
    combo: '向量加减写出目标，数量积一算，几何题变代数题。',
    ex: 'm-syn-07'
  },
  {
    n: '全概率',
    r: '按原因把事件切开，再加权求和',
    when: '看到「结果已知，反推原因」或明显的分类。',
    combo: '全概率做分母，贝叶斯做反推。',
    ex: 'm-prb-06'
  },
  {
    n: '联立',
    r: '把直线与曲线的交点变成一元二次方程的根',
    when: '看到交点、弦长、面积，先别急着解方程。',
    combo: '联立之后交给韦达，和与积直接进目标式。',
    ex: 'm-syn-01'
  },
  {
    n: '取等验证',
    r: '最值必须回头检查等号能不能取到',
    when: '用完基本不等式、判别式或任何「≥ / ≤」之后。',
    combo: '把取等条件和题设联立，能解出参数才算真最值。',
    ex: 'm-syn-05'
  }
];

function todayTool() {
  return TOOL_CARDS[todayIdx() % TOOL_CARDS.length];
}

function openToolCard() {
  const t = todayTool();
  openSheet(
    '<h3>' + esc(t.n) + '</h3>' +
    '<p class="sheet-sub">今天的工具 · 它在综合题里负责什么</p>' +
    '<div class="qbox">' + esc(t.r) + '</div>' +
    '<h4 class="fw-h">什么时候想到它</h4>' +
    '<p class="tool-note">' + esc(t.when) + '</p>' +
    '<h4 class="fw-h">常和谁搭班</h4>' +
    '<p class="tool-note">' + esc(t.combo) + '</p>' +
    '<button class="btn btn-primary btn-block" id="toolGo">推一道用到它的题</button>' +
    '<button class="btn btn-ghost btn-block" id="toolFw">打开知识框架</button>'
  );
  const go = $('#toolGo');
  if (go) {
    go.onclick = function () {
      closeSheet();
      startSession(buildSet('one', t.ex), 'one', t.ex);
    };
  }
  const fw = $('#toolFw');
  if (fw) {
    fw.onclick = function () {
      closeSheet();
      openFramework();
    };
  }
}

function renderDailyTool() {
  const t = todayTool();
  const name = $('#toolToday');
  const role = $('#toolRole');
  if (name) name.textContent = t.n;
  if (role) role.textContent = t.r;
}

function refreshHome() {
  const t = todayIdx();
  const ov = overallStats();
  const acc = S.stat.total ? Math.round((S.stat.right / S.stat.total) * 100) : -1;
  const daily = ensureDaily();
  const mathIt = MAP[daily.math] || null;
  const phyIt = MAP[daily.phy] || null;
  const doneN = dailyDone();
  const revDoneN = S.stat.revByDay[t] || 0;
  /* 今天可以回炉的基础点（学过、今天没碰、还没到期） */
  const backIds = refreshIds(backSlots());
  const backN = backIds.length;
  /* 与练习题卡同阈值：让首页汇总也能看出这批复习里有几道最近常错 */
  const hotN = dueIds('').concat(backIds).filter(function (id) {
    return errNow(rec(id)) >= 1;
  }).length;
  const unseenN = ov.total - ov.learned;

  const todayNum = $('#todayNum');
  if (todayNum) todayNum.textContent = doneN;
  const planNum = $('#planNum');
  if (planNum) planNum.textContent = '2';
  /* 头部显示待复习，底部显示今天已经复习了几道 */
  const revNum = $('#revToday');
  if (revNum) revNum.textContent = ov.due;
  const revDone = $('#revDone');
  if (revDone) revDone.textContent = revDoneN;

  const pct = Math.min(100, Math.round((doneN / 2) * 100));
  const bar = $('#todayBar');
  if (bar) bar.style.width = pct + '%';
  const wrap = $('#todayBarWrap');
  if (wrap) {
    wrap.setAttribute('aria-valuemax', '2');
    wrap.setAttribute('aria-valuenow', String(doneN));
  }

  const masterNum = $('#masterNum');
  if (masterNum) masterNum.textContent = ov.master;
  const accNum = $('#accNum');
  if (accNum) accNum.textContent = acc < 0 ? '—' : acc + '%';

  const streak = $('#heroStreak');
  if (streak) streak.textContent = '连续 ' + (S.stat.streak || 0) + ' 天';

  const hello = $('#heroHello');
  if (hello) {
    const h = new Date().getHours();
    const word = h < 6 ? '夜深了' : h < 11 ? '早上好' : h < 14 ? '中午好' : h < 19 ? '下午好' : '晚上好';
    let tail;
    if (doneN >= 2) tail = ov.due ? '两道推完了，还有 ' + ov.due + ' 道复习'
      : backN ? '两道推完了，还有 ' + backN + ' 道回炉' : '今日两道都推完了';
    else if (doneN === 1) tail = '还差 1 道';
    else if (ov.due > 0) tail = '今天两道，另有 ' + ov.due + ' 道复习';
    else tail = '一道数学，一道物理';
    hello.textContent = word + '，' + tail;
  }

  const btn = $('#btnToday');
  if (btn) {
    if (doneN >= 2) {
      if (ov.due) btn.textContent = '继续复习（' + Math.min(ov.due, S.set.review) + '）';
      else if (backN) btn.textContent = '回炉复习（' + backN + '）';
      else btn.textContent = '复盘今日两道';
    } else {
      btn.textContent = '开始今日推导';
    }
  }
  const revLink = $('#btnReviewToday');
  if (revLink) revLink.classList.toggle('hidden', !(doneN >= 2 && ov.due > 0));

  const dueText = $('#qDueNum');
  if (dueText) {
    dueText.textContent = (ov.due
      ? ov.due + ' 道到期' + (backN ? ' · ' + backN + ' 道回炉' : '') + ' · 今日先推 ' + Math.min(ov.due, S.set.review)
      : (backN ? '今天没有到期 · ' + backN + ' 道回炉' : '今天没有到期的推导'))
      + (hotN ? ' · 最近常错 ' + hotN + ' 道' : '');
  }
  const wrongs = wrongIds().length;
  const wrongText = $('#qWrongNum');
  if (wrongText) wrongText.textContent = wrongs ? wrongs + ' 道待重推' : '还没有断过的链';

  const newText = $('#qNewNum');
  if (newText) newText.textContent = unseenN ? '还有 ' + unseenN + ' 个基础点没推' : '基础点都推过了';

  const newBtn = $('#btnNewBase');
  if (newBtn) {
    newBtn.classList.toggle('hidden', !unseenN);
    if (unseenN) newBtn.textContent = '补基础 · 还有 ' + unseenN + ' 个基础点没推';
  }

  /* 弱项先补：有断链记录时露出最弱项与待重推数，一键进同一定向组卷 */
  const weakList = weakTopics();
  const weakBtn = $('#btnWeakTopic');
  if (weakBtn) {
    weakBtn.classList.toggle('hidden', !weakList.length);
    if (weakList.length) {
      weakBtn.textContent = '弱项先补：' + weakList[0].key + ' · 待重推 ' + weakList[0].wrong + ' 道';
    }
  }

  const favs = favIds().length;
  const favText = $('#qFavNum');
  if (favText) favText.textContent = favs ? favs + ' 道' : '还没有收藏';

  renderDailyTool();
  renderDaily(mathIt, phyIt);
  renderBooks();
}

function renderDaily(mathIt, phyIt) {
  const box = $('#dailyList');
  if (!box) return;
  const list = [mathIt, phyIt].filter(Boolean);
  if (!list.length) {
    box.innerHTML = '<div class="daily-empty">推导库还没内容</div>';
    return;
  }
  box.innerHTML = list.map(function (it) {
    const done = doneToday(it.id);
    const st = done ? '已推 ✓' : rec(it.id).b > 0 ? '再推' : '待推';
    return '<button type="button" class="dcard' + (it.phy ? ' phy' : '') + (done ? ' done' : '') + '" data-daily="' + it.id + '">' +
      '<span class="dcard-sub">' + (it.phy ? '物理' : '数学') + '</span>' +
      '<span class="dcard-main">' +
        '<span class="dcard-t">' + esc(it.t) + '</span>' +
        '<span class="dcard-d">' + esc(it.book) + ' · ' + it.a.length + ' 步' + (it.tools ? ' · ' + it.tools.length + ' 个工具' : '') + '</span>' +
      '</span>' +
      '<span class="dcard-st">' + st + '</span>' +
    '</button>';
  }).join('');
}

function renderBooks() {
  const grid = $('#bookGrid');
  if (!grid) return;
  grid.innerHTML = BOOKS.map((b) => {
    const st = bookStats(b.id);
    return '<button type="button" class="book' + (b.subj === '物理' ? ' phy' : '') + '" data-book="' + b.id + '">' +
      '<span class="book-top">' +
        '<span class="book-ico">' + esc(b.icon) + '</span>' +
        '<span class="book-name">' + esc(b.name) + '</span>' +
      '</span>' +
      '<span class="book-sub">' + esc(b.desc) + '</span>' +
      '<span class="book-bar"><i style="width:' + st.pct + '%"></i></span>' +
      '<span class="book-meta"><span>已斩' + st.master + ' · 学中' + (st.learned - st.master) + ' · 未' + (st.total - st.learned) + '</span><span>' + st.pct + '%</span></span>' +
    '</button>';
  }).join('');
}

function openBookSheet(bid) {
  const b = bookOf(bid);
  const st = bookStats(bid);
  openSheet(
    '<h3>' + esc(b.name) + '</h3>' +
    (bid === 'syn'
      ? '<p class="sheet-sub">不考新公式，考的是「目标 → 缺什么 → 用哪个工具」。作答前先看工具清单，做完看工具分工。</p>'
      : '<p class="sheet-sub">' + esc(b.subj) + ' · ' + esc(b.desc) + ' · 每道都是一条完整推导链</p>') +
    '<div class="meta-line">' +
      '<span class="mini-tag">共 ' + st.total + ' 道</span>' +
      '<span class="mini-tag">已斩 ' + st.master + '</span>' +
      '<span class="mini-tag">待复习 ' + st.due + '</span>' +
      '<span class="mini-tag">正确率 ' + (st.acc < 0 ? '—' : st.acc + '%') + '</span>' +
    '</div>' +
    (bid === 'syn' ? '<button class="btn btn-ghost btn-block" id="sheetFramework">先看知识框架</button>' : '') +
    '<button class="btn btn-primary btn-block" id="sheetStart">开始这一模块</button>' +
    '<button class="btn btn-ghost btn-block" id="sheetDue">只复习到期</button>'
  );
  const fw = $('#sheetFramework');
  if (fw) {
    fw.onclick = function () {
      closeSheet();
      openFramework();
    };
  }
  const start = $('#sheetStart');
  if (start) {
    start.onclick = function () {
      closeSheet();
      startSession(buildSet('book', bid), 'book', bid);
    };
  }
  const due = $('#sheetDue');
  if (due) {
    due.onclick = function () {
      closeSheet();
      startSession(buildSet('bookDue', bid), 'bookDue', bid);
    };
  }
}

/* 知识框架：把「看到什么 → 想到什么」和常用工具组合放在一张卡里 */
function openFramework() {
  const triggers = [
    ['二次式 + 参数', '判别式、开口方向、对称轴'],
    ['两根的和与积', '韦达定理，别急着解方程'],
    ['和与积求最值', '基本不等式，回头验取等'],
    ['单调、最值、恒成立', '求导，找驻点与符号'],
    ['长度、角度、垂直', '坐标或向量，把几何翻译成代数'],
    ['结果反推原因、分类发生', '全概率、贝叶斯'],
    ['求和', '裂项、倒序、错位相减'],
    ['sin±cos、平方和', '辅助角、换元'],
    ['直线与曲线交点', '联立 + 韦达，不要硬解'],
    ['证明不等式', '移项构造函数，求最值']
  ];
  const combos = [
    ['解几 + 韦达', '设线 → 联立 → 和积 → 代入目标'],
    ['导数 + 不等式', '移项 → 构造函数 → 求导 → 单调 → 最值'],
    ['三角 + 二次', '换元 → 写范围 → 化成二次函数'],
    ['数列 + 不等式', '先放缩或裂项，再求和'],
    ['概率 + 组合', '先分类，再用组合数算每一类'],
    ['向量 + 平面几何', '长度、垂直、平行翻译成模与数量积']
  ];
  openSheet(
    '<h3>知识框架 · 工具分工</h3>' +
    '<p class="sheet-sub">综合题不是先想「我学过什么」，而是先问「目标缺什么、哪个工具能补上」。</p>' +
    '<div class="fw-method">' +
      '<div><b>1</b><span>看目标</span><p>要证什么、要求什么，先写成式子。</p></div>' +
      '<div><b>2</b><span>找缺口</span><p>从目标倒推：还差一个关系、一个范围，还是一个最值？</p></div>' +
      '<div><b>3</b><span>选工具</span><p>哪个知识点正好能补这个缺口，就把它接上。</p></div>' +
    '</div>' +
    '<h4 class="fw-h">看到什么 → 想到什么</h4>' +
    '<div class="fw-list">' +
      triggers.map(function (o) {
        return '<div><b>' + esc(o[0]) + '</b><span>' + esc(o[1]) + '</span></div>';
      }).join('') +
    '</div>' +
    '<h4 class="fw-h">常用组合</h4>' +
    '<div class="fw-list">' +
      combos.map(function (o) {
        return '<div><b>' + esc(o[0]) + '</b><span>' + esc(o[1]) + '</span></div>';
      }).join('') +
    '</div>' +
    '<h4 class="fw-h">做完问三句</h4>' +
    '<ol class="fw-ask">' +
      '<li>这一步用了哪个工具？</li>' +
      '<li>它把什么变成了什么？</li>' +
      '<li>如果不用它，会卡在哪？</li>' +
    '</ol>' +
    '<button class="btn btn-primary btn-block" id="fwGo">去推一道综合题</button>'
  );
  const go = $('#fwGo');
  if (go) {
    go.onclick = function () {
      closeSheet();
      startSession(buildSet('book', 'syn'), 'book', 'syn');
    };
  }
}

/* 两道都推完：把今天的推导链、依据和工具分工摊开复盘 */
function openDailyReview() {
  const d = ensureDaily();
  const items = [MAP[d.math], MAP[d.phy]].filter(Boolean);
  if (!items.length) {
    toast('今天还没有可复盘的推导');
    return;
  }
  const block = function (it) {
    return '<section class="drv">' +
      '<div class="drv-head">' +
        '<span class="qtag' + (it.phy ? ' phy' : '') + '">' + esc(it.book) + '</span>' +
        '<b>' + esc(it.t) + '</b>' +
      '</div>' +
      '<p class="drv-q">' + fmtMath(it.q) + '</p>' +
      derivHTML(it) +
      toolsHTML(it) +
    '</section>';
  };
  openSheet(
    '<h3>今日复盘</h3>' +
    '<p class="sheet-sub">两道推导 · 每步依据 · 工具分工。先看今天各用了什么，再决定要不要重推。</p>' +
    items.map(block).join('') +
    '<button class="btn btn-primary btn-block" id="reviewAgain">再推一遍今日两道</button>'
  );
  const again = $('#reviewAgain');
  if (again) {
    again.onclick = function () {
      closeSheet();
      startSession({ ids: items.map(function (it) { return it.id; }), title: '今日两道 · 再推一遍' }, 'today');
    };
  }
}

function bindHome() {
  const today = $('#btnToday');
  if (today) today.onclick = function () {
    if (dailyDone() >= 2) {
      if (overallStats().due || refreshIds(2).length) {
        startSession(buildSet('due'), 'due');
        return;
      }
      openDailyReview();
      return;
    }
    startSession(buildSet('today'), 'today');
  };

  const reviewToday = $('#btnReviewToday');
  if (reviewToday) reviewToday.onclick = function () {
    SFX.tap();
    openDailyReview();
  };

  const framework = $('#btnFramework');
  if (framework) framework.onclick = function () {
    SFX.tap();
    openFramework();
  };

  const dailyTool = $('#dailyTool');
  if (dailyTool) dailyTool.onclick = function () {
    SFX.tap();
    openToolCard();
  };

  const due = $('#qDue');
  if (due) due.onclick = function () {
    startSession(buildSet('due'), 'due');
  };

  const wrong = $('#qWrong');
  if (wrong) wrong.onclick = function () {
    const set = buildSet('wrong');
    if (!set.ids.length) {
      toast('还没有断过的链，先推两道吧');
      return;
    }
    startSession(set, 'wrong');
  };

  const fav = $('#qFav');
  if (fav) {
    fav.onclick = function () {
      const set = buildSet('fav');
      if (!set.ids.length) {
        toast('还没有收藏，推的时候点右上角 ☆');
        return;
      }
      startSession(set, 'fav');
    };
  }

  /* 补基础：一次推 6 个没见过的点，加快首轮覆盖 */
  function startNewBase() {
    SFX.tap();
    const set = buildSet('newBase', { n: 6 });
    if (!set.ids.length) {
      toast('基础点都推过了 · 去回炉复习吧');
      return;
    }
    startSession(set, 'newBase', { n: 6 });
  }
  const qNew = $('#qNew');
  if (qNew) qNew.onclick = startNewBase;
  const newBase = $('#btnNewBase');
  if (newBase) newBase.onclick = startNewBase;

  const weakBtn = $('#btnWeakTopic');
  if (weakBtn) weakBtn.onclick = function () {
    const list = weakTopics();
    if (!list.length) return;
    const key = list[0].key;
    const set = buildSet('weak', { key: key });
    if (!set.ids.length) {
      toast('这一项暂时没有可重推的题');
      return;
    }
    SFX.tap();
    startSession(set, 'weak', { key: key });
  };

  const daily = $('#dailyList');
  if (daily) {
    daily.onclick = function (e) {
      const card = e.target.closest ? e.target.closest('[data-daily]') : null;
      if (!card) return;
      SFX.tap();
      startSession(buildSet('one', card.getAttribute('data-daily')), 'one', card.getAttribute('data-daily'));
    };
  }

  const grid = $('#bookGrid');
  if (grid) {
    grid.onclick = function (e) {
      const card = e.target.closest ? e.target.closest('[data-book]') : null;
      if (!card) return;
      SFX.tap();
      openBookSheet(card.getAttribute('data-book'));
    };
  }

  const themeBtn = $('#btnTheme');
  if (themeBtn) {
    themeBtn.onclick = function () {
      const cur = document.documentElement.getAttribute('data-theme');
      setTheme(cur === 'dark' ? 'light' : 'dark');
    };
  }
}
