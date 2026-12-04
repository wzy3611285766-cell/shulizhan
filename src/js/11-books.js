/* ===== 11 · 章节、题库索引与每日两道 ===== */

const BOOKS = [
  { id: 'alg', subj: '数学', name: '代数与方程', short: '代数', icon: 'x', desc: '求根、数列、不等式' },
  { id: 'fn', subj: '数学', name: '函数与导数', short: '函数', icon: 'ƒ', desc: '定义求导、乘积、链式' },
  { id: 'trig', subj: '数学', name: '三角函数', short: '三角', icon: '△', desc: '恒等变换、正余弦定理' },
  { id: 'geo', subj: '数学', name: '解析几何', short: '解几', icon: '⊙', desc: '距离公式、圆锥曲线' },
  { id: 'solid', subj: '数学', name: '立体与向量', short: '立几', icon: '□', desc: '线面角、点到面、体积' },
  { id: 'prob', subj: '数学', name: '概率统计', short: '概率', icon: 'P', desc: '组合、期望方差、贝叶斯' },
  { id: 'syn', subj: '数学', name: '综合串联', short: '串联', icon: '链', desc: '跨专题 · 工具接力' },
  { id: 'mech', subj: '物理', name: '力学', short: '力学', icon: 'F', desc: '运动、能量、碰撞、天体' },
  { id: 'em', subj: '物理', name: '电磁学', short: '电磁', icon: 'I', desc: '电路、安培力、感应' },
  { id: 'warm', subj: '物理', name: '热光原', short: '热光', icon: 'λ', desc: '气体、光电、能级、干涉' },
  { id: 'exp', subj: '物理', name: '实验推导', short: '实验', icon: '实', desc: '单摆、逐差、伏安、油膜' }
];

const BOOK_MAP = {};
BOOKS.forEach((b) => { BOOK_MAP[b.id] = b; });

const ALL = [];
(window.DATA_MATH || []).forEach((it) => { ALL.push(it); });
(window.DATA_PHYSICS || []).forEach((it) => { ALL.push(it); });

const MAP = {};
ALL.forEach((it) => {
  const b = BOOK_MAP[it.b];
  it.book = b ? b.name : '未分类';
  it.subj = b ? b.subj : '数学';
  it.phy = it.subj === '物理';
  it.lab = it.b === 'exp';
  /* 第三层详解单独存，按 id 挂回去 */
  if (window.DEEP && window.DEEP[it.id]) it.d = window.DEEP[it.id];
  MAP[it.id] = it;
});

/* 清掉题库里已不存在的收藏 id，备份里不带脏键 */
function pruneFavState() {
  let dirty = false;
  Object.keys(S.fav).forEach(function (id) {
    if (!MAP[id]) {
      delete S.fav[id];
      dirty = true;
    }
  });
  if (dirty) saveState();
  return dirty;
}
pruneFavState();

function bookOf(id) {
  return BOOK_MAP[id] || { id: '', name: '全部', subj: '', icon: '·', desc: '' };
}
function itemsOf(bid) {
  return ALL.filter((it) => !bid || it.b === bid);
}
function bookName(it) {
  return it.book || '';
}

/* ---------- 每日一道数学 + 一道物理 ---------- */
/* 选题：按章节轮转找还没推过的；都推过了就轮到期的，再不然挑档位最低的。
   当天选定后存进 S.daily，刷新、退出重进都不换题。 */
function pickDaily(subj) {
  const chapters = BOOKS.filter((b) => b.subj === subj).map((b) => b.id);
  const start = todayIdx() % chapters.length;
  for (let k = 0; k < chapters.length; k++) {
    const bid = chapters[(start + k) % chapters.length];
    const it = itemsOf(bid).filter((x) => rec(x.id).b === 0)[0];
    if (it) return it.id;
  }
  const pool = ALL.filter((it) => it.subj === subj);
  const due = pool.filter((it) => isDue(it.id));
  if (due.length) return due[0].id;
  pool.sort((a, b) => rec(a.id).b - rec(b.id).b);
  return pool.length ? pool[0].id : '';
}

function ensureDaily() {
  const t = todayIdx();
  const d = S.daily;
  if (d && d.d === t && MAP[d.math] && MAP[d.phy]) return d;
  S.daily = { d: t, math: pickDaily('数学'), phy: pickDaily('物理') };
  saveState();
  return S.daily;
}

/* 今天推过：下次到期日已经推到明天或更远 */
function doneToday(id) {
  const p = S.per[id];
  return !!p && p.n > todayIdx();
}

/* 上次练它的那天：由「到期日 - 当前档位间隔」反推，旧存档也适用 */
function lastSeenOf(id) {
  const p = S.per[id];
  if (!p || !(p.b > 0)) return -1;
  return p.n - stageDaysOf(id, clamp(p.b, 0, MAX_BOX));
}

function dailyDone() {
  const d = ensureDaily();
  let n = 0;
  if (d.math && doneToday(d.math)) n++;
  if (d.phy && doneToday(d.phy)) n++;
  return n;
}

/* 掌握度加权：未学 0，1~5 档按档位，6 档视为 100% */
function masteryOf(it) {
  const b = rec(it.id).b;
  if (!b) return 0;
  return clamp(b / MAX_BOX, 0, 1);
}
function bookStats(bid) {
  const list = itemsOf(bid);
  let learned = 0;
  let master = 0;
  let due = 0;
  let sum = 0;
  let right = 0;
  let wrong = 0;
  list.forEach((it) => {
    const p = rec(it.id);
    if (p.b > 0) learned++;
    if (p.b >= MAX_BOX) master++;
    if (isDue(it.id)) due++;
    sum += masteryOf(it);
    right += p.r;
    wrong += p.w;
  });
  const total = list.length || 1;
  return {
    total: list.length,
    learned: learned,
    master: master,
    due: due,
    pct: Math.round((sum / total) * 100),
    acc: right + wrong ? Math.round((right / (right + wrong)) * 100) : -1
  };
}
function overallStats() {
  let learned = 0;
  let master = 0;
  let due = 0;
  let sum = 0;
  ALL.forEach((it) => {
    const p = rec(it.id);
    if (p.b > 0) learned++;
    if (p.b >= MAX_BOX) master++;
    if (isDue(it.id)) due++;
    sum += masteryOf(it);
  });
  return {
    total: ALL.length,
    learned: learned,
    master: master,
    due: due,
    pct: Math.round((sum / (ALL.length || 1)) * 100)
  };
}

/* 数据自检：只在控制台提示，不影响运行 */
function validateData() {
  const ids = {};
  const warns = [];
  ALL.forEach((it) => {
    if (ids[it.id]) warns.push('重复 id: ' + it.id);
    ids[it.id] = 1;
    if (!it.q || !it.a || it.a.length < 2) warns.push('推导步骤过少: ' + it.id);
    if (new Set(it.a).size !== it.a.length) warns.push('推导链内有重复步骤: ' + it.id);
    if (!it.y || it.y.length !== it.a.length) warns.push('依据与步骤数量不一致: ' + it.id);
    if (it.u && it.u.length !== it.a.length) warns.push('工具标签与步骤数量不一致: ' + it.id);
    if (it.tools) {
      if (!Array.isArray(it.tools)) {
        warns.push('工具说明格式不对: ' + it.id);
      } else {
        it.tools.forEach(function (t) {
          if (!t || !t.n || !t.r) warns.push('工具说明缺字段: ' + it.id);
        });
      }
    }
    if (it.p) {
      if (!Array.isArray(it.p) || it.p.length !== it.a.length) {
        warns.push('前提表与步骤数量不一致: ' + it.id);
      } else {
        it.p.forEach(function (need, k) {
          if (!Array.isArray(need)) {
            warns.push('前提表格式不对: ' + it.id + ' 第 ' + (k + 1) + ' 步');
            return;
          }
          need.forEach(function (x) {
            if (!(x >= 0 && x < k)) warns.push('前提必须指向更早的步骤: ' + it.id + ' 第 ' + (k + 1) + ' 步');
          });
        });
      }
    }
    if (it.d) {
      if (!Array.isArray(it.d) || it.d.length !== it.a.length) {
        warns.push('详解与步骤数量不一致: ' + it.id);
      } else {
        it.d.forEach(function (seg, k) {
          if (!seg || !seg.why || !seg.how || !seg.pit) {
            warns.push('详解三段不全: ' + it.id + ' 第 ' + (k + 1) + ' 步');
          }
        });
      }
    }
  });
  if (warns.length && window.console) console.warn('[数理斩·数据自检]\n' + warns.join('\n'));
}
