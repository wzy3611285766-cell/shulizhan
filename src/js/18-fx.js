/* ===== 18 · 音效与轻动效 ===== */

let AC = null;
let COMBO = 0;

function audioCtx() {
  if (!S.set.audio) return null;
  try {
    const Ctx = window.AudioContext || window.webkitAudioContext;
    if (!Ctx) return null;
    if (!AC) AC = new Ctx();
    if (AC.state === 'suspended') AC.resume();
    return AC;
  } catch (e) {
    return null;
  }
}

function note(freq, dur, delay, gain, type) {
  const ctx = audioCtx();
  if (!ctx) return;
  const t0 = ctx.currentTime + (delay || 0);
  const o = ctx.createOscillator();
  const g = ctx.createGain();
  o.type = type || 'sine';
  o.frequency.setValueAtTime(freq, t0);
  g.gain.setValueAtTime(0.0001, t0);
  g.gain.exponentialRampToValueAtTime(gain || 0.09, t0 + 0.012);
  g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
  o.connect(g);
  g.connect(ctx.destination);
  o.start(t0);
  o.stop(t0 + dur + 0.03);
}

function sweep(f1, f2, dur, delay, gain, type) {
  const ctx = audioCtx();
  if (!ctx) return;
  const t0 = ctx.currentTime + (delay || 0);
  const o = ctx.createOscillator();
  const g = ctx.createGain();
  o.type = type || 'sine';
  o.frequency.setValueAtTime(f1, t0);
  o.frequency.exponentialRampToValueAtTime(Math.max(30, f2), t0 + dur);
  g.gain.setValueAtTime(0.0001, t0);
  g.gain.exponentialRampToValueAtTime(gain || 0.09, t0 + 0.01);
  g.gain.exponentialRampToValueAtTime(0.0001, t0 + dur);
  o.connect(g);
  g.connect(ctx.destination);
  o.start(t0);
  o.stop(t0 + dur + 0.03);
}

const SFX = {
  tap: function () {
    note(560, 0.05, 0, 0.04, 'triangle');
  },
  hint: function () {
    note(784, 0.09, 0, 0.06);
    note(1046, 0.12, 0.07, 0.05);
  },
  correct: function () {
    COMBO = Math.min(COMBO + 1, 8);
    const base = 523.25 * Math.pow(2, Math.min(COMBO - 1, 6) / 12);
    note(base, 0.11, 0, 0.10);
    note(base * 1.25, 0.13, 0.06, 0.085);
    note(base * 1.5, 0.2, 0.12, 0.075);
    if (COMBO >= 3) note(base * 2, 0.22, 0.19, 0.05);
  },
  wrong: function () {
    COMBO = 0;
    note(233, 0.16, 0, 0.09, 'triangle');
    note(174, 0.24, 0.1, 0.08, 'triangle');
  },
  chop: function () {
    COMBO = 0;
    sweep(1400, 160, 0.22, 0, 0.11, 'sawtooth');
    note(1046, 0.06, 0.02, 0.045, 'triangle');
  },
  todayDone: function () {
    [523.25, 659.25, 783.99].forEach(function (f, i) {
      note(f, 0.18, i * 0.08, 0.08);
    });
    note(1046.5, 0.36, 0.26, 0.06);
  },
  finish: function () {
    [523.25, 659.25, 783.99, 1046.5].forEach(function (f, i) {
      note(f, 0.32, i * 0.1, 0.07);
    });
  },
  undo: function () {
    note(392, 0.1, 0, 0.07, 'triangle');
    note(294, 0.16, 0.07, 0.06, 'triangle');
  },
  rest: function () {}
};

function noMotion() {
  return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
}

function floatText(txt, color) {
  const app = $('#app');
  const r = app ? app.getBoundingClientRect() : { left: 0, width: window.innerWidth, top: 0, height: window.innerHeight };
  const el = document.createElement('div');
  el.className = 'float';
  el.textContent = txt;
  el.style.color = color || 'var(--green)';
  el.style.left = (r.left + r.width / 2) + 'px';
  el.style.top = (r.top + r.height * 0.4) + 'px';
  document.body.appendChild(el);
  setTimeout(function () {
    if (el.parentNode) el.parentNode.removeChild(el);
  }, 960);
}

/* 判定印章：对 / 错 + 几滴墨 */
function fxStamp(ok) {
  const host = $('#verdict');
  if (!host || noMotion()) return;
  const stamp = document.createElement('div');
  stamp.className = 'seal-stamp' + (ok ? ' ok' : '');
  stamp.textContent = ok ? '对' : '错';
  stamp.setAttribute('aria-hidden', 'true');
  host.appendChild(stamp);

  const rect = host.getBoundingClientRect();
  for (let i = 0; i < 5; i++) {
    const d = document.createElement('i');
    d.className = 'ink-dot';
    d.style.background = ok ? 'var(--green)' : 'var(--red)';
    d.style.left = Math.max(4, rect.width - 46 + (Math.random() * 52 - 26)) + 'px';
    d.style.top = (8 + Math.random() * 30) + 'px';
    d.style.animationDelay = (i * 18) + 'ms';
    host.appendChild(d);
    setTimeout(function () {
      if (d.parentNode) d.parentNode.removeChild(d);
    }, 760 + i * 18);
  }
  setTimeout(function () {
    if (stamp.parentNode) stamp.parentNode.removeChild(stamp);
  }, 900);
}

/* 斩：斜劈 + 斩印 */
function fxChop(card) {
  if (!card || noMotion()) return;
  card.classList.add('chopped');
  const slash = document.createElement('i');
  slash.className = 'chop-slash';
  const seal = document.createElement('b');
  seal.className = 'chop-seal';
  seal.textContent = '斩';
  seal.setAttribute('aria-hidden', 'true');
  card.appendChild(slash);
  card.appendChild(seal);
  setTimeout(function () {
    card.classList.remove('chopped');
    if (slash.parentNode) slash.parentNode.removeChild(slash);
    if (seal.parentNode) seal.parentNode.removeChild(seal);
  }, 780);
}

/* 今日达标：纸屑 + 一行字 */
let celebTimer = null;
function celebrate(plan, done) {
  const layer = $('#celebrate');
  const cv = $('#cfCv');
  const app = $('#app');
  if (!layer || !cv || !app) return;

  const label = $('#celebrateT');
  if (label) label.textContent = '今日两道推导达成';

  const w = app.clientWidth;
  const h = app.clientHeight;
  const dpr = Math.min(2, window.devicePixelRatio || 1);
  cv.width = Math.round(w * dpr);
  cv.height = Math.round(h * dpr);
  const ctx = cv.getContext('2d');

  const colors = ['#FFC53D', '#FF9F1C', '#22A05B', '#3A7BD5', '#D8412F'];
  const parts = [];
  const count = noMotion() ? 0 : 90;
  for (let i = 0; i < count; i++) {
    parts.push({
      x: w / 2 + (Math.random() - 0.5) * 90,
      y: h * 0.36,
      vx: (Math.random() - 0.5) * 8,
      vy: -Math.random() * 10 - 2,
      g: 0.24 + Math.random() * 0.08,
      s: 3 + Math.random() * 5,
      rot: Math.random() * Math.PI,
      vr: (Math.random() - 0.5) * 0.24,
      c: colors[i % colors.length]
    });
  }

  layer.classList.add('on');
  clearTimeout(celebTimer);
  celebTimer = setTimeout(function () {
    layer.classList.remove('on');
  }, 3000);

  if (!ctx || !parts.length) return;

  let frame = 0;
  function draw() {
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.clearRect(0, 0, w, h);
    for (let i = 0; i < parts.length; i++) {
      const p = parts[i];
      p.vy += p.g;
      p.x += p.vx;
      p.y += p.vy;
      p.rot += p.vr;
      ctx.save();
      ctx.translate(p.x, p.y);
      ctx.rotate(p.rot);
      ctx.globalAlpha = Math.max(0, 1 - frame / 110);
      ctx.fillStyle = p.c;
      ctx.fillRect(-p.s / 2, -p.s / 2, p.s, p.s * 0.62);
      ctx.restore();
    }
    frame++;
    if (frame < 110) {
      requestAnimationFrame(draw);
    } else {
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.clearRect(0, 0, cv.width, cv.height);
    }
  }
  requestAnimationFrame(draw);
}

/* ===== 今日打卡图（纯 canvas，750×1230） ===== */
const PUNCH_UI = '"PingFang SC","Microsoft YaHei","Noto Sans CJK SC",sans-serif';
const PUNCH_KAI = '"Kaiti SC","STKaiti","KaiTi","Noto Serif CJK SC",serif';

function pad2(n) {
  return (n < 10 ? '0' : '') + n;
}

function punchDate() {
  const d = new Date();
  return d.getFullYear() + '.' + pad2(d.getMonth() + 1) + '.' + pad2(d.getDate());
}

function punchName() {
  const d = new Date();
  return '数理斩打卡-' + d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()) + '.png';
}

function wrapCanvas(ctx, text, x, y, maxW, lineH, maxLines) {
  const chars = String(text).split('');
  const lines = [];
  let line = '';
  for (let i = 0; i < chars.length; i++) {
    const test = line + chars[i];
    if (ctx.measureText(test).width > maxW && line) {
      lines.push(line);
      line = chars[i];
      if (lines.length >= maxLines) break;
    } else {
      line = test;
    }
  }
  if (line && lines.length < maxLines) lines.push(line);
  lines.forEach(function (s, i) {
    const ly = y + i * lineH;
    const clean = s.replace(/\u0304/g, '');
    ctx.fillText(clean, x, ly);
    drawCanvasBars(ctx, s, clean, x, ly);
  });
  return y + lines.length * lineH;
}

/* 画布没法用 CSS，v̄ / B̄ 的横线按字宽自己补，位置分大小写 */
function drawCanvasBars(ctx, raw, clean, x, y) {
  const m = String(ctx.font).match(/(\d+(?:\.\d+)?)px/);
  const size = m ? parseFloat(m[1]) : 16;
  let ci = 0;
  const bars = [];
  for (let i = 0; i < raw.length; i++) {
    if (raw.charCodeAt(i) === 0x0304) {
      if (ci > 0) bars.push(ci - 1);
    } else {
      ci++;
    }
  }
  bars.forEach(function (b) {
    const ch = clean.charAt(b) || '';
    const left = ctx.measureText(clean.slice(0, b)).width;
    const w = ctx.measureText(ch).width;
    const up = /[A-Z]/.test(ch);
    const barY = y - size * (up ? 0.82 : 0.63);
    ctx.fillRect(x + left + w * 0.05, barY, w * 0.9, Math.max(1.5, size * 0.08));
  });
}

function drawPunch() {
  const W = 750;
  const H = 1230;
  const cv = document.createElement('canvas');
  cv.width = W;
  cv.height = H;
  const ctx = cv.getContext('2d');
  if (!ctx) return '';

  const t = todayIdx();
  const newN = S.stat.newByDay[t] || 0;
  const revN = S.stat.revByDay[t] || 0;
  const totalN = (newN + revN) || (parseInt(S.stat.hist[t], 10) || 0);
  const ov = overallStats();
  const last = MAP[S.stat.lastId];
  const it = last || ALL.filter(function (x) { return rec(x.id).b > 0; })[0] || ALL[0];

  /* 纸底 + 右上暖光 */
  ctx.fillStyle = '#FFF8E9';
  ctx.fillRect(0, 0, W, H);
  const glow = ctx.createRadialGradient(W - 80, 40, 0, W - 80, 40, 480);
  glow.addColorStop(0, 'rgba(255,197,61,.24)');
  glow.addColorStop(1, 'rgba(255,197,61,0)');
  ctx.fillStyle = glow;
  ctx.fillRect(0, 0, W, H);

  /* 数学本网格 */
  ctx.strokeStyle = 'rgba(190,160,110,.13)';
  ctx.lineWidth = 1;
  for (let y = 150; y < H - 150; y += 46) {
    ctx.beginPath();
    ctx.moveTo(60, y);
    ctx.lineTo(W - 60, y);
    ctx.stroke();
  }
  for (let x = 60; x <= W - 60; x += 46) {
    ctx.beginPath();
    ctx.moveTo(x, 150);
    ctx.lineTo(x, H - 150);
    ctx.stroke();
  }

  /* 页眉 */
  ctx.textAlign = 'left';
  ctx.textBaseline = 'alphabetic';
  ctx.fillStyle = '#2B2118';
  ctx.font = '800 40px ' + PUNCH_UI;
  ctx.fillText('数理斩', 64, 100);
  ctx.textAlign = 'right';
  ctx.fillStyle = '#8F7B67';
  ctx.font = '500 24px ' + PUNCH_UI;
  const wd = ['周日', '周一', '周二', '周三', '周四', '周五', '周六'];
  ctx.fillText(punchDate() + ' ' + wd[new Date().getDay()], W - 64, 98);
  ctx.strokeStyle = 'rgba(43,33,24,.14)';
  ctx.beginPath();
  ctx.moveTo(64, 132);
  ctx.lineTo(W - 64, 132);
  ctx.stroke();

  /* 斩印 */
  ctx.save();
  ctx.translate(W - 104, 206);
  ctx.rotate(-8 * Math.PI / 180);
  ctx.strokeStyle = '#D8412F';
  ctx.lineWidth = 6;
  ctx.strokeRect(-52, -52, 104, 104);
  ctx.fillStyle = '#D8412F';
  ctx.font = '700 62px ' + PUNCH_KAI;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText('斩', 0, 5);
  ctx.restore();

  /* 今日推导 */
  ctx.textAlign = 'left';
  ctx.textBaseline = 'alphabetic';
  ctx.fillStyle = '#8F7B67';
  ctx.font = '600 26px ' + PUNCH_UI;
  ctx.fillText('今日推导', 64, 230);

  ctx.fillStyle = '#2B2118';
  ctx.font = '800 140px "SF Pro Display",Arial,sans-serif';
  const numStr = String(totalN);
  ctx.fillText(numStr, 60, 372);
  const nw = ctx.measureText(numStr).width;
  ctx.font = '600 34px ' + PUNCH_UI;
  ctx.fillStyle = '#8F7B67';
  ctx.fillText('道', 60 + nw + 16, 366);

  ctx.font = '600 30px ' + PUNCH_UI;
  ctx.fillStyle = '#7A6857';
  ctx.fillText('新推 ' + newN + ' · 复习 ' + revN, 64, 430);

  /* 三格统计 */
  ctx.strokeStyle = 'rgba(43,33,24,.12)';
  ctx.beginPath();
  ctx.moveTo(64, 480);
  ctx.lineTo(W - 64, 480);
  ctx.stroke();
  const stats = [
    [ov.master, '累计已斩'],
    [ov.learned, '推过'],
    [S.stat.streak || 0, '连续天数']
  ];
  stats.forEach(function (o, i) {
    const x = 64 + i * ((W - 128) / 3);
    ctx.fillStyle = '#2B2118';
    ctx.font = '800 48px "SF Pro Display",Arial,sans-serif';
    ctx.fillText(String(o[0]), x, 556);
    ctx.fillStyle = '#8F7B67';
    ctx.font = '500 22px ' + PUNCH_UI;
    ctx.fillText(o[1], x, 590);
  });

  /* 今天最后一道 */
  ctx.strokeStyle = 'rgba(43,33,24,.12)';
  ctx.beginPath();
  ctx.moveTo(64, 640);
  ctx.lineTo(W - 64, 640);
  ctx.stroke();
  ctx.fillStyle = '#E8870E';
  ctx.font = '600 24px ' + PUNCH_UI;
  ctx.fillText('今天最后一道', 64, 692);
  if (it) {
    ctx.fillStyle = '#2B2118';
    ctx.font = '800 36px ' + PUNCH_UI;
    ctx.fillText(it.t, 64, 748);
    ctx.fillStyle = '#7A6857';
    ctx.font = '500 27px ' + PUNCH_UI;
    wrapCanvas(ctx, plainVec(it.q), 64, 800, W - 128, 44, 4);
  }

  /* 页脚 */
  ctx.strokeStyle = 'rgba(43,33,24,.12)';
  ctx.beginPath();
  ctx.moveTo(64, H - 140);
  ctx.lineTo(W - 64, H - 140);
  ctx.stroke();
  ctx.fillStyle = '#8F7B67';
  ctx.font = '500 22px ' + PUNCH_UI;
  ctx.fillText('把推导拆成一步一块 · 每天一道数学一道物理', 64, H - 92);

  /* 作者水印：图被存下来、转出去也带着名字 */
  ctx.fillStyle = 'rgba(143,123,103,.55)';
  ctx.font = '500 19px ' + PUNCH_UI;
  ctx.fillText(AUTHOR + ' · 数理斩', 64, H - 58);

  ctx.save();
  ctx.translate(W - 104, H - 100);
  ctx.rotate(-6 * Math.PI / 180);
  ctx.strokeStyle = '#D8412F';
  ctx.lineWidth = 3;
  ctx.strokeRect(-26, -26, 52, 52);
  ctx.fillStyle = '#D8412F';
  ctx.font = '600 26px ' + PUNCH_KAI;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText('数', 0, 2);
  ctx.restore();

  return cv.toDataURL('image/png');
}

function dataUrlBlob(url) {
  const parts = url.split(',');
  const bin = atob(parts[1] || '');
  const arr = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
  return new Blob([arr], { type: 'image/png' });
}

function openPunch() {
  let url = '';
  try {
    url = drawPunch();
  } catch (e) {
    url = '';
  }
  if (!url) {
    toast('打卡图生成失败');
    return;
  }

  const save = function () {
    try {
      const a = document.createElement('a');
      a.href = url;
      a.download = punchName();
      document.body.appendChild(a);
      a.click();
      setTimeout(function () {
        if (a.parentNode) a.parentNode.removeChild(a);
      }, 800);
      toast('打卡图已保存');
    } catch (e) {
      toast('保存失败，请长按图片');
    }
  };

  openSheet(
    '<h3>今日打卡</h3>' +
    '<p class="sheet-sub">长按图片也能保存 · 750×1230</p>' +
    '<img class="punch-preview" alt="数理斩今日打卡" src="' + url + '">' +
    '<button class="btn btn-primary btn-block" id="punchSave">保存图片</button>' +
    (navigator.share ? '<button class="btn btn-ghost btn-block" id="punchShare">分享图片</button>' : '')
  );

  const btnSave = $('#punchSave');
  if (btnSave) btnSave.onclick = save;

  const btnShare = $('#punchShare');
  if (btnShare) {
    btnShare.onclick = function () {
      try {
        const file = new File([dataUrlBlob(url)], punchName(), { type: 'image/png' });
        if (navigator.canShare && navigator.canShare({ files: [file] })) {
          navigator.share({ files: [file], title: '数理斩打卡' }).catch(function () {});
          return;
        }
      } catch (e) { /* 落到保存 */ }
      save();
    };
  }
}


/* ===== 近 7 天周报图（纯 canvas，750×1150） ===== */
function weekReportName() {
  const d = new Date();
  return '数理斩周报-' + d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()) + '.png';
}

function canvasTopBar(ctx, x, y, w, h, r) {
  const rr = Math.min(r, w / 2, h);
  ctx.beginPath();
  ctx.moveTo(x, y + h);
  ctx.lineTo(x, y + rr);
  ctx.quadraticCurveTo(x, y, x + rr, y);
  ctx.lineTo(x + w - rr, y);
  ctx.quadraticCurveTo(x + w, y, x + w, y + rr);
  ctx.lineTo(x + w, y + h);
  ctx.closePath();
  ctx.fill();
}

function drawWeekReport() {
  const W = 750;
  const H = 1150;
  const cv = document.createElement('canvas');
  cv.width = W;
  cv.height = H;
  const ctx = cv.getContext('2d');
  if (!ctx) return '';

  const t = todayIdx();
  const wd = weekDigest();
  const ov = overallStats();
  const d0 = dateOfIdx(t - 6);
  const d1 = dateOfIdx(t);
  const range = d0.getFullYear() + '.' + pad2(d0.getMonth() + 1) + '.' + pad2(d0.getDate()) +
    ' - ' + pad2(d1.getMonth() + 1) + '.' + pad2(d1.getDate());

  /* 纸底 + 右上暖光 + 数学本网格（沿用打卡图） */
  ctx.fillStyle = '#FFF8E9';
  ctx.fillRect(0, 0, W, H);
  const glow = ctx.createRadialGradient(W - 80, 40, 0, W - 80, 40, 480);
  glow.addColorStop(0, 'rgba(255,197,61,.24)');
  glow.addColorStop(1, 'rgba(255,197,61,0)');
  ctx.fillStyle = glow;
  ctx.fillRect(0, 0, W, H);
  ctx.strokeStyle = 'rgba(190,160,110,.13)';
  ctx.lineWidth = 1;
  for (let y = 150; y < H - 140; y += 46) {
    ctx.beginPath(); ctx.moveTo(60, y); ctx.lineTo(W - 60, y); ctx.stroke();
  }
  for (let x = 60; x <= W - 60; x += 46) {
    ctx.beginPath(); ctx.moveTo(x, 150); ctx.lineTo(x, H - 140); ctx.stroke();
  }

  /* 页眉 */
  ctx.textAlign = 'left';
  ctx.textBaseline = 'alphabetic';
  ctx.fillStyle = '#2B2118';
  ctx.font = '800 40px ' + PUNCH_UI;
  ctx.fillText('数理斩', 64, 100);
  ctx.textAlign = 'right';
  ctx.fillStyle = '#705C49';
  ctx.font = '500 24px ' + PUNCH_UI;
  ctx.fillText(range, W - 64, 98);
  ctx.strokeStyle = 'rgba(43,33,24,.14)';
  ctx.beginPath(); ctx.moveTo(64, 132); ctx.lineTo(W - 64, 132); ctx.stroke();

  /* 周推量 */
  ctx.textAlign = 'left';
  ctx.fillStyle = '#705C49';
  ctx.font = '600 26px ' + PUNCH_UI;
  ctx.fillText('近 7 天推导小结', 64, 214);
  ctx.fillStyle = '#2B2118';
  ctx.font = '800 132px "SF Pro Display",Arial,sans-serif';
  const numStr = String(wd.cur);
  ctx.fillText(numStr, 60, 358);
  const nw = ctx.measureText(numStr).width;
  ctx.font = '600 32px ' + PUNCH_UI;
  ctx.fillStyle = '#665443';
  ctx.fillText('道推导', 60 + nw + 14, 354);
  ctx.font = '600 30px ' + PUNCH_UI;
  ctx.fillStyle = '#665443';
  ctx.fillText('新推 ' + wd.curNew + ' · 复习 ' + wd.curRev + ' · 活跃 ' + wd.days + ' 天', 64, 420);

  /* 与前 7 天对比 */
  ctx.strokeStyle = 'rgba(43,33,24,.12)';
  ctx.beginPath(); ctx.moveTo(64, 462); ctx.lineTo(W - 64, 462); ctx.stroke();
  ctx.fillStyle = '#2B2118';
  ctx.font = '600 30px ' + PUNCH_UI;
  ctx.fillText(weekTrendText(wd), 64, 516);

  /* 近 7 天柱状图 */
  const baseY = 760;
  ctx.strokeStyle = 'rgba(43,33,24,.14)';
  ctx.beginPath(); ctx.moveTo(64, baseY + 0.5); ctx.lineTo(W - 64, baseY + 0.5); ctx.stroke();
  const days = [];
  for (let i = 0; i < 7; i++) days.push(parseInt(S.stat.hist[t - 6 + i], 10) || 0);
  const maxN = Math.max(1, Math.max.apply(null, days));
  const slot = (W - 128) / 7;
  const bw = 44;
  for (let i = 0; i < 7; i++) {
    const n = days[i];
    const bh = n ? Math.max(6, Math.round((n / maxN) * 160)) : 3;
    const bx = 64 + i * slot + (slot - bw) / 2;
    ctx.fillStyle = n ? '#FFC53D' : '#E4D6B8';
    if (n) canvasTopBar(ctx, bx, baseY - bh, bw, bh, 8);
    else ctx.fillRect(bx, baseY - 3, bw, 3);
    ctx.textAlign = 'center';
    if (n) {
      ctx.fillStyle = '#2B2118';
      ctx.font = '700 22px "SF Pro Display",Arial,sans-serif';
      ctx.fillText(String(n), bx + bw / 2, baseY - bh - 12);
    }
    const d = dateOfIdx(t - 6 + i);
    ctx.fillStyle = '#705C49';
    ctx.font = '600 20px ' + PUNCH_UI;
    ctx.fillText((d.getMonth() + 1) + '/' + d.getDate(), bx + bw / 2, baseY + 34);
  }
  ctx.textAlign = 'left';

  /* 下一步建议 */
  ctx.strokeStyle = 'rgba(43,33,24,.12)';
  ctx.beginPath(); ctx.moveTo(64, 846); ctx.lineTo(W - 64, 846); ctx.stroke();
  ctx.fillStyle = '#9F5809';
  ctx.font = '700 24px ' + PUNCH_UI;
  ctx.fillText('下一步', 64, 896);
  ctx.fillStyle = '#2B2118';
  ctx.font = '600 28px ' + PUNCH_UI;
  wrapCanvas(ctx, weekNextAction().text.replace(/^下一步：/, ''), 64, 940, W - 128, 40, 2);

  /* 页脚 + 署名 + 数印 */
  ctx.strokeStyle = 'rgba(43,33,24,.12)';
  ctx.beginPath(); ctx.moveTo(64, H - 116); ctx.lineTo(W - 64, H - 116); ctx.stroke();
  ctx.fillStyle = '#705C49';
  ctx.font = '500 22px ' + PUNCH_UI;
  ctx.fillText('把推导拆成一步一块 · 每天一道数学一道物理', 64, H - 72);
  ctx.font = '500 19px ' + PUNCH_UI;
  ctx.fillText(AUTHOR + ' · 数理斩', 64, H - 36);
  ctx.textAlign = 'right';
  ctx.fillStyle = '#705C49';
  ctx.font = '500 19px ' + PUNCH_UI;
  ctx.fillText('累计已斩 ' + ov.master + ' 道 · 连续 ' + (S.stat.streak || 0) + ' 天', W - 150, H - 36);
  ctx.textAlign = 'left';

  ctx.save();
  ctx.translate(W - 104, H - 80);
  ctx.rotate(-6 * Math.PI / 180);
  ctx.strokeStyle = '#D8412F';
  ctx.lineWidth = 3;
  ctx.strokeRect(-26, -26, 52, 52);
  ctx.fillStyle = '#D8412F';
  ctx.font = '600 26px ' + PUNCH_KAI;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText('数', 0, 2);
  ctx.restore();

  return cv.toDataURL('image/png');
}

function openWeekReport() {
  let url = '';
  try {
    url = drawWeekReport();
  } catch (e) {
    url = '';
  }
  if (!url) {
    toast('周报图生成失败');
    return;
  }
  const save = function () {
    try {
      const a = document.createElement('a');
      a.href = url;
      a.download = weekReportName();
      document.body.appendChild(a);
      a.click();
      setTimeout(function () {
        if (a.parentNode) a.parentNode.removeChild(a);
      }, 800);
      toast('周报图已保存');
    } catch (e) {
      toast('保存失败，请长按图片');
    }
  };
  openSheet(
    '<h3>近 7 天周报</h3>' +
    '<p class="sheet-sub">长按图片也能保存 · 750×1150</p>' +
    '<img class="punch-preview" alt="数理斩近 7 天周报" src="' + url + '">' +
    '<button class="btn btn-primary btn-block" id="weekSave">保存图片</button>' +
    (navigator.share ? '<button class="btn btn-ghost btn-block" id="weekShare">分享图片</button>' : '')
  );
  const btnSave = $('#weekSave');
  if (btnSave) btnSave.onclick = save;
  const btnShare = $('#weekShare');
  if (btnShare) {
    btnShare.onclick = function () {
      try {
        const file = new File([dataUrlBlob(url)], weekReportName(), { type: 'image/png' });
        if (navigator.canShare && navigator.canShare({ files: [file] })) {
          navigator.share({ files: [file], title: '数理斩周报' }).catch(function () {});
          return;
        }
      } catch (e) { /* 落到保存 */ }
      save();
    };
  }
}
