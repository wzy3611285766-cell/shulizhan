/* ===== 10 · 基础工具 / 存储 / 间隔重复 ===== */

const $ = (sel, root) => (root || document).querySelector(sel);
const $$ = (sel, root) => Array.from((root || document).querySelectorAll(sel));

const KEY = 'shulizhan_v2';
const LEGACY_KEY = 'shulizhan_v1'; /* 1.2.0 与早期 2.0 的旧档：只读，迁移后不再写 */
let MIGRATED = 0;
let UPGRADED = 0;
const DAY_MS = 86400000;
const EPOCH = new Date(2020, 0, 1).getTime();
const STAGE = [1, 1, 3, 5, 7, 10, 15];
const MAX_BOX = 6;
const AUTHOR = '王振宇';

function todayIdx() {
  return Math.floor((Date.now() - EPOCH) / DAY_MS);
}
function dayIdxOf(d) {
  return Math.floor((d.getTime() - EPOCH) / DAY_MS);
}
function dateOfIdx(idx) {
  const d = new Date(2020, 0, 1);
  d.setDate(d.getDate() + idx);
  return d;
}
function esc(s) {
  return String(s == null ? '' : s)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}
/* 数据里的 →OP 是「向量 OP」的旧写法；vec(a) 是单个小写向量。
   显示时统一换成头顶带箭头的符号。 */
function fmtMath(s) {
  return esc(s)
    .replace(/→([A-Z]{1,2})/g, '<span class="vec">$1</span>')
    .replace(/vec\(([A-Za-z])\)/g, '<span class="vec">$1</span>')
    /* v̄ / B̄ 的组合符会飘，改用 span 自己画的横线，位置按大小写分 */
    .replace(/([A-Za-z])\u0304/g, function (m, ch) {
      return '<span class="ovl' + (/[A-Z]/.test(ch) ? ' up' : '') + '">' + ch + '</span>';
    });
}
/* 纯文本场景（搜索摘要 / 画布）不能塞 HTML，直接去掉向量标记，避免缺字 */
function plainVec(s) {
  return String(s == null ? '' : s)
    .replace(/→([A-Z]{1,2})/g, '$1')
    .replace(/vec\(([A-Za-z])\)/g, '$1')
    .replace(/vec\(/g, ''); /* 搜索摘要可能把标记截断，兜底去掉半截 */
}
function shuffle(arr) {
  const a = arr.slice();
  for (let i = a.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    const t = a[i];
    a[i] = a[j];
    a[j] = t;
  }
  return a;
}
function clamp(n, a, b) {
  return Math.max(a, Math.min(b, n));
}
function hash(str) {
  let h = 2166136261;
  for (let i = 0; i < str.length; i++) {
    h ^= str.charCodeAt(i);
    h = Math.imul(h, 16777619);
  }
  return h >>> 0;
}
function stageDaysOf(id, box) {
  /* 新学后的第一次复习固定第二天，保证「今天学的，明天一定见到」 */
  if (box <= 1) return 1;
  const base = STAGE[clamp(box, 0, MAX_BOX)] || 1;
  const j = (hash(id) % 3) - 1; /* 后面几档才做 ±1 天抖动 */
  return Math.max(1, base + j);
}

/* 错误的「记忆强度」：错一次 +1，按 14 天半衰期衰减。
   旧错会自己变小，只有最近反复错才会继续把题往前顶。 */
const ERR_HALF = 14;
function errNow(p) {
  if (!p || !(p.e > 0) || !(p.ed >= 0)) return 0;
  const d = Math.max(0, todayIdx() - p.ed);
  return p.e * Math.pow(0.5, d / ERR_HALF);
}

/* ---------- 存档 ---------- */
const DEF = {
  per: {},
  fav: {},
  stat: {
    total: 0,
    right: 0,
    days: [],
    streak: 0,
    last: -1,
    hist: {},
    newByDay: {},
    revByDay: {},
    breakBy: {},
    tdHit: '',
    lastId: ''
  },
  set: {
    plan: 2,
    review: 30,
    audio: 1,
    theme: 'light'
  },
  daily: null,
  app: 'derive',
  seen: 0,
  v: 4
};

let PENDING_NOTE = '';
let S = loadState();

/* 只留最近 N 天的按日计数，白天累计不会无限长大 */
function trimByDay(obj, keep) {
  const t = todayIdx();
  Object.keys(obj).forEach(function (k) {
    const d = parseInt(k, 10);
    if (!(d >= t - (keep || 14) + 1)) delete obj[k];
  });
}

function readStore(key) {
  try {
    const v = JSON.parse(localStorage.getItem(key) || 'null');
    return v && typeof v === 'object' ? v : null;
  } catch (e) {
    return null;
  }
}

function loadState() {
  const s = JSON.parse(JSON.stringify(DEF));
  /* 新档优先；只有在旧 key 里才有的进度才迁移过来（旧 key 保留不删） */
  let raw = readStore(KEY);
  if (!raw) {
    const legacy = readStore(LEGACY_KEY);
    if (legacy) {
      raw = legacy;
      MIGRATED = 1;
    }
  }
  if (!raw) return s;

  const fromV = parseInt(raw.v, 10) || 1;

  if (raw.per && typeof raw.per === 'object') {
    Object.keys(raw.per).forEach((id) => {
      const p = raw.per[id];
      if (!p || typeof p !== 'object') return;
      const bb = clamp(parseInt(p.b, 10) || 0, 0, MAX_BOX);
      const nn = parseInt(p.n, 10) || 0;
      const ww = parseInt(p.w, 10) || 0;
      /* 旧档没有错误记忆：按累计错误数补一个，起点定在上次练习日，之后正常衰减 */
      let e0 = p.e == null ? Math.min(ww, 5) : Math.max(0, +p.e || 0);
      let ed0 = p.ed == null
        ? (bb > 0 ? Math.min(todayIdx(), nn - stageDaysOf(id, bb)) : todayIdx())
        : (parseInt(p.ed, 10) || 0);
      s.per[id] = {
        b: bb,
        n: nn,
        r: parseInt(p.r, 10) || 0,
        w: ww,
        f: parseInt(p.f, 10) || 0,
        e: e0,
        ed: ed0
      };
    });
  }
  if (raw.fav && typeof raw.fav === 'object') {
    Object.keys(raw.fav).forEach((id) => {
      if (raw.fav[id]) s.fav[id] = 1;
    });
  }
  if (raw.stat && typeof raw.stat === 'object') {
    const t = raw.stat;
    s.stat.total = parseInt(t.total, 10) || 0;
    s.stat.right = parseInt(t.right, 10) || 0;
    s.stat.streak = parseInt(t.streak, 10) || 0;
    s.stat.last = parseInt(t.last, 10) || -1;
    s.stat.tdHit = t.tdHit === '' || t.tdHit == null ? '' : (parseInt(t.tdHit, 10) || '');
    s.stat.lastId = typeof t.lastId === 'string' ? t.lastId : '';
    if (Array.isArray(t.days)) {
      const uniq = {};
      t.days.forEach(function (x) {
        const d = parseInt(x, 10);
        if (d > 0) uniq[d] = 1;
      });
      s.stat.days = Object.keys(uniq)
        .map(function (x) { return parseInt(x, 10); })
        .sort(function (a, b) { return a - b; })
        .slice(-400);
    }
    if (t.hist && typeof t.hist === 'object') s.stat.hist = t.hist;
    if (t.newByDay && typeof t.newByDay === 'object') s.stat.newByDay = t.newByDay;
    if (t.revByDay && typeof t.revByDay === 'object') s.stat.revByDay = t.revByDay;
    if (t.breakBy && typeof t.breakBy === 'object') {
      Object.keys(t.breakBy).forEach(function (k) {
        const n = parseInt(t.breakBy[k], 10);
        if (n > 0) s.stat.breakBy[k] = n;
      });
    }
    trimByDay(s.stat.hist, 14);
    trimByDay(s.stat.newByDay, 14);
    trimByDay(s.stat.revByDay, 14);
  }
  if (raw.set && typeof raw.set === 'object') {
    /* 每日固定一道数学 + 一道物理，不再让用户改新题量 */
    s.set.plan = 2;
    s.set.review = [20, 30, 50].indexOf(+raw.set.review) >= 0 ? +raw.set.review : 30;
    s.set.audio = raw.set.audio ? 1 : 0;
    s.set.theme = ['light', 'dark', 'auto'].indexOf(raw.set.theme) >= 0 ? raw.set.theme : 'light';
  }

  s.seen = raw.seen ? 1 : 0;

  /* 每天两道：当天选定后存住，刷新不换题 */
  if (raw.daily && typeof raw.daily === 'object' && parseInt(raw.daily.d, 10) === todayIdx()) {
    const dm = typeof raw.daily.math === 'string' ? raw.daily.math : '';
    const dp = typeof raw.daily.phy === 'string' ? raw.daily.phy : '';
    if (dm || dp) s.daily = { d: todayIdx(), math: dm, phy: dp };
  }

  /* 题库整版换成「公式推导」：逐题档位清零，打卡天数与连续天数保留 */
  if (raw.app !== 'derive') {
    s.per = {};
    s.fav = {};
    PENDING_NOTE = '推导库已整版更换 · 打卡记录保留';
    s.app = 'derive';
  }

  /* v1 → v3：只补字段、清脏数据 */
  if (fromV < 2) {
    if (!PENDING_NOTE) PENDING_NOTE = '存档已升级 · 进度保留';
    s.v = 3;
  }
  /* v3 → v4：最高档间隔 30 天收紧到 15 天，把旧到期日压回新上限（只压不放） */
  if (fromV < 4) {
    const cap = todayIdx();
    let pulled = 0;
    Object.keys(s.per).forEach(function (id) {
      const p = s.per[id];
      if (p.b > 0) {
        const maxN = cap + stageDaysOf(id, p.b);
        if (p.n > maxN) {
          p.n = maxN;
          pulled++;
        }
      }
    });
    if (pulled && !PENDING_NOTE) PENDING_NOTE = '复习间隔已收紧 · 旧题会更快回来';
    s.v = 4;
    UPGRADED = 1;
  }
  return s;
}

let saveWarned = 0;
function saveState() {
  try {
    localStorage.setItem(KEY, JSON.stringify(S));
    saveWarned = 0;
    return true;
  } catch (e) {
    /* 配额满 / 隐私模式：只说一次，别让进度静默丢掉 */
    if (!saveWarned) {
      saveWarned = 1;
      try { console.warn('[slz] 存档写入失败', e); } catch (e2) { /* ignore */ }
      /* 放到当前这轮提示之后再弹，免得被「欢迎 / 已恢复」之类盖住 */
      setTimeout(function () { toast('本机存储不可用，这次的进度没保存'); }, 0);
    }
    return false;
  }
}

/* ---------- 单题记录 ---------- */
function P(id) {
  let p = S.per[id];
  if (!p) {
    p = S.per[id] = { b: 0, n: 0, r: 0, w: 0, f: todayIdx(), e: 0, ed: -1 };
  }
  return p;
}
function rec(id) {
  return S.per[id] || { b: 0, n: 0, r: 0, w: 0, f: 0, e: 0, ed: -1 };
}
function isDue(id) {
  const p = S.per[id];
  return !!p && p.b > 0 && p.n <= todayIdx();
}
function isMaster(id) {
  return rec(id).b >= MAX_BOX;
}
/* 断链统计：优先记这一步的工具标签，没有就记所属章节 */
function countBreak(it, k) {
  if (!it) return '';
  const key = (it.u && it.u[k]) || it.book || '未分类';
  S.stat.breakBy[key] = (S.stat.breakBy[key] || 0) + 1;
  saveState();
  return key;
}

function bump(id, up) {
  const p = P(id);
  const e = errNow(p);
  if (up) {
    p.r++;
    p.b = Math.min(MAX_BOX, p.b + 1);
    p.e = e;
  } else {
    p.w++;
    p.b = Math.max(1, p.b - 1);
    p.e = e + 1;
  }
  p.ed = todayIdx();
  p.n = todayIdx() + stageDaysOf(id, p.b);
  saveState();
}
function markChop(id) {
  const p = P(id);
  p.b = MAX_BOX;
  p.n = todayIdx() + stageDaysOf(id, MAX_BOX);
  /* 已斩的题不再带错误权重，避免旧错让它继续回炉 */
  p.e = 0;
  p.ed = todayIdx();
  saveState();
}

/* ---------- 收藏 ---------- */
function isFav(id) {
  return !!S.fav[id];
}
function toggleFav(id) {
  if (S.fav[id]) delete S.fav[id];
  else S.fav[id] = 1;
  saveState();
  return !!S.fav[id];
}
function favIds() {
  return Object.keys(S.fav).filter((id) => !!MAP[id]);
}

/* ---------- 打卡 / 统计 ---------- */
function markDay() {
  const t = todayIdx();
  if (S.stat.last === t) return false;
  S.stat.last = t;
  if (S.stat.days.indexOf(t) < 0) S.stat.days.push(t);
  if (S.stat.days.length > 400) S.stat.days = S.stat.days.slice(-400);
  let streak = 0;
  const set = {};
  S.stat.days.forEach((d) => { set[d] = 1; });
  let d = t;
  while (set[d]) {
    streak++;
    d--;
  }
  S.stat.streak = streak;
  return true;
}
function countAnswer(id, ok) {
  markDay(); /* 真正答了/斩了才算打卡，打开又关掉不算 */
  const t = todayIdx();
  S.stat.total++;
  S.stat.lastId = id;
  if (ok) S.stat.right++;
  const wasNew = rec(id).b === 0;
  if (wasNew) {
    S.stat.newByDay[t] = (S.stat.newByDay[t] || 0) + 1;
  } else {
    S.stat.revByDay[t] = (S.stat.revByDay[t] || 0) + 1;
  }
  S.stat.hist[t] = (S.stat.hist[t] || 0) + 1;
  markDay();
  saveState();
  return { t: t, wasNew: wasNew };
}

/* 斩覆盖本轮作答：回滚这道题本轮失败尝试的统计，
   避免「先答错再斩」在首页/我的里留下一条断的记录 */
function uncountAnswer(info) {
  if (!info) return;
  const t = info.t;
  S.stat.total = Math.max(0, S.stat.total - 1);
  if (info.ok) S.stat.right = Math.max(0, S.stat.right - 1);
  const p = S.per[info.id];
  if (p) {
    if (info.ok) p.r = Math.max(0, p.r - 1);
    else p.w = Math.max(0, p.w - 1);
  }
  if (S.stat.hist[t]) S.stat.hist[t] = Math.max(0, S.stat.hist[t] - 1);
  const bucket = info.wasNew ? S.stat.newByDay : S.stat.revByDay;
  if (bucket[t]) bucket[t] = Math.max(0, bucket[t] - 1);
  if (info.breakKey && S.stat.breakBy[info.breakKey]) {
    S.stat.breakBy[info.breakKey]--;
    if (!S.stat.breakBy[info.breakKey]) delete S.stat.breakBy[info.breakKey];
  }
  saveState();
}

/* ---------- 提示 / 读屏 ---------- */
let toastTimer = null;
function toast(msg) {
  const el = $('#toast');
  if (!el) return;
  el.textContent = msg;
  el.classList.add('on');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => el.classList.remove('on'), 1800);
}
function say(msg) {
  const el = $('#sr');
  if (el) el.textContent = msg || '';
}
function haptic(ms) {
  if (navigator.vibrate) {
    try { navigator.vibrate(ms || 8); } catch (e) { /* ignore */ }
  }
}

/* ---------- 底部弹层 ---------- */
let lastFocus = null;

function openSheet(html) {
  lastFocus = document.activeElement;
  $('#sheetBody').innerHTML = '<button class="sheet-x" id="sheetX" aria-label="关闭">×</button>' + html;
  $('#mask').classList.add('on');
  const x = $('#sheetX');
  if (x) x.onclick = closeSheet;
  /* 焦点送到弹层容器：既让读屏进入对话框，又不给第一个按钮画焦点环 */
  setTimeout(function () {
    const sheet = $('#sheet');
    if (sheet) sheet.focus();
  }, 40);
}
function closeSheet() {
  const mask = $('#mask');
  if (!mask || !mask.classList.contains('on')) return;
  mask.classList.remove('on');
  if (lastFocus && lastFocus.focus && document.contains(lastFocus)) {
    lastFocus.focus();
  }
  lastFocus = null;
}
