/* ===== 15 · 题库 ===== */

let LIST_FILTER = 'all';
let LIST_Q = '';

const SEARCH_SUGS = ['求根公式', '导数', '正弦定理', '向心力', '逐差法'];

function filterOk(it) {
  const p = rec(it.id);
  if (LIST_FILTER === 'due' && !isDue(it.id)) return false;
  if (LIST_FILTER === 'master' && p.b < MAX_BOX) return false;
  if (LIST_FILTER === 'fav' && !isFav(it.id)) return false;
  if (LIST_FILTER === 'wrong' && !(p.w > p.r)) return false;
  if (LIST_FILTER === 'new' && p.b !== 0) return false;
  return true;
}

/* 相关度：考点命中 > 题干命中 > 步骤命中 > 解析命中 */
function searchScore(it) {
  if (!LIST_Q) return 1;
  const q = LIST_Q;
  const t = it.t.toLowerCase();
  const qq = it.q.toLowerCase();
  if (t === q) return 120;
  if (t.indexOf(q) >= 0) return 100 - Math.min(20, t.indexOf(q));
  if (qq.indexOf(q) >= 0) return 70 - Math.min(20, qq.indexOf(q));
  if (it.a.join(' ').toLowerCase().indexOf(q) >= 0) return 50;
  if ((it.y || []).join(' ').toLowerCase().indexOf(q) >= 0) return 40;
  if (it.e.toLowerCase().indexOf(q) >= 0) return 30;
  return 0;
}

/* 先按原文切段再转义，避免把 <mark> 也转义掉 */
function hi(text) {
  if (!LIST_Q) return esc(text);
  const lower = String(text).toLowerCase();
  const q = LIST_Q;
  let out = '';
  let i = 0;
  while (i < text.length) {
    const k = lower.indexOf(q, i);
    if (k < 0) {
      out += esc(text.slice(i));
      break;
    }
    out += esc(text.slice(i, k)) + '<mark>' + esc(text.slice(k, k + q.length)) + '</mark>';
    i = k + q.length;
  }
  return out;
}

function snippet(text, q, span) {
  const k = text.toLowerCase().indexOf(q);
  if (k < 0) return text;
  const start = Math.max(0, k - 8);
  const end = Math.min(text.length, k + q.length + (span || 24));
  return (start > 0 ? '…' : '') + text.slice(start, end) + (end < text.length ? '…' : '');
}

function matchSnippet(list, q, span) {
  for (let i = 0; i < list.length; i++) {
    if (list[i].toLowerCase().indexOf(q) >= 0) return snippet(list[i], q, span);
  }
  return '';
}

function dotHTML(box) {
  let h = '';
  for (let i = 0; i < MAX_BOX; i++) {
    h += '<i class="dot' + (i < box ? ' full' : '') + '"></i>';
  }
  return h;
}

function emptyListHTML() {
  if (LIST_Q) {
    return '<div class="empty">没搜到「' + esc(LIST_Q) + '」<br>换个关键词，或试试：' +
      '<span class="sug">' + SEARCH_SUGS.map(function (s) {
        return '<button type="button" class="chip" data-sug="' + s + '">' + s + '</button>';
      }).join('') + '</span></div>';
  }
  const msg = {
    fav: '收藏夹还是空的<br>推的时候点右上角 ☆ 收进来',
    due: '今天没有到期的推导<br>去新推两道，或明天再来',
    wrong: '还没有断过的链<br>保持住',
    master: '还没有斩掉的推导<br>推对一次就斩一道',
    new: '新的推导都推过了<br>去复习吧'
  }[LIST_FILTER] || '这里还没有推导';
  return '<div class="empty">' + msg + '</div>';
}

function renderList() {
  const box = $('#itemList');
  if (!box) return;

  const scored = [];
  ALL.forEach(function (it) {
    if (!filterOk(it)) return;
    const score = searchScore(it);
    if (score > 0) scored.push({ it: it, score: score });
  });

  const count = $('#listCount');
  if (count) {
    count.textContent = LIST_Q
      ? scored.length + ' 条结果 / ' + ALL.length + ' 道'
      : scored.length + ' / ' + ALL.length + ' 道';
  }

  if (!scored.length) {
    box.innerHTML = emptyListHTML();
    return;
  }

  let html = '';
  if (LIST_Q) {
    scored.sort(function (a, b) {
      return b.score - a.score || a.it.t.length - b.it.t.length;
    });
    html += '<div class="group-h"><i></i>搜索结果<span>' + scored.length + '</span></div>';
    scored.forEach(function (o) {
      const it = o.it;
      let sub = it.q;
      if (it.q.toLowerCase().indexOf(LIST_Q) < 0) {
        const step = matchSnippet(it.a, LIST_Q, 22) || matchSnippet(it.y || [], LIST_Q, 22);
        if (step) sub = step;
        else if (it.e.toLowerCase().indexOf(LIST_Q) >= 0) sub = matchSnippet([it.e], LIST_Q, 30) || it.e;
      }
      html += '<button type="button" class="row" data-id="' + it.id + '">' +
        '<span class="row-main">' +
          '<span class="row-t">' + hi(it.t) + '</span>' +
          '<span class="row-d">' + hi(plainVec(sub)) + '</span>' +
        '</span>' +
        '<span class="dots">' + dotHTML(rec(it.id).b) + '</span>' +
      '</button>';
    });
    box.innerHTML = html;
    return;
  }

  let lastBook = '';
  scored.forEach(function (o) {
    const it = o.it;
    if (it.b !== lastBook) {
      lastBook = it.b;
      const b = bookOf(it.b);
      const list = itemsOf(it.b);
      const done = list.filter(function (x) { return rec(x.id).b > 0; }).length;
      html += '<div class="group-h' + (it.phy ? ' phy' : '') + '"><i></i>' + esc(b.name) +
        '<span>' + done + '/' + list.length + '</span></div>';
    }
    html += '<button type="button" class="row" data-id="' + it.id + '">' +
      '<span class="row-main">' +
        '<span class="row-t">' + esc(it.t) + '</span>' +
        '<span class="row-d">' + fmtMath(it.q) + '</span>' +
      '</span>' +
      '<span class="dots">' + dotHTML(rec(it.id).b) + '</span>' +
    '</button>';
  });
  box.innerHTML = html;
}

function openItemSheet(id) {
  const it = MAP[id];
  if (!it) return;
  const p = rec(id);
  const left = p.n - todayIdx();
  const state = p.b === 0 ? '未推'
    : p.b >= MAX_BOX ? '已斩'
    : left <= 0 ? '第 ' + p.b + ' 档 · 已到期'
    : '第 ' + p.b + ' 档 · ' + left + ' 天后到期';
  openSheet(
    '<h3>' + esc(it.t) + '</h3>' +
    '<p class="sheet-sub">' + esc(it.book) + ' · ' + esc(state) + ' · ' + it.a.length + ' 步</p>' +
    '<div class="qbox">' + fmtMath(it.q) + '</div>' +
    '<div class="ansbox">' + derivHTML(it) + '</div>' +
    toolsHTML(it) +
    '<div class="ex">' + fmtMath(it.e) + '</div>' +
    '<div class="meta-line">' +
      '<span class="mini-tag">推对 ' + p.r + '</span>' +
      '<span class="mini-tag">断了 ' + p.w + '</span>' +
      '<span class="mini-tag' + (p.b >= MAX_BOX ? ' ok' : '') + '">' + esc(state) + '</span>' +
    '</div>' +
    '<button class="btn btn-primary btn-block" id="sheetPractice">推这道</button>' +
    '<button class="btn btn-ghost btn-block" id="sheetFav">' + (isFav(id) ? '已收藏 ★' : '收藏这道 ☆') + '</button>' +
    (p.b >= MAX_BOX
      ? '<button class="btn btn-ghost btn-block" id="sheetUnchop">取消已斩 · 重新排期</button>'
      : '<button class="btn btn-ghost btn-block" id="sheetChop">标记为已斩</button>')
  );

  const btn = $('#sheetPractice');
  if (btn) {
    btn.onclick = function () {
      closeSheet();
      startSession(buildSet('one', id), 'one', id);
    };
  }
  const fav = $('#sheetFav');
  if (fav) {
    fav.onclick = function () {
      const on = toggleFav(id);
      fav.textContent = on ? '已收藏 ★' : '收藏这道 ☆';
      SFX.tap();
      toast(on ? '已收藏' : '已取消收藏');
      refreshHome();
    };
  }
  const chop = $('#sheetChop');
  if (chop) {
    chop.onclick = function () {
      markChop(id);
      closeSheet();
      refreshHome();
      renderList();
      renderCurve();
      renderMe();
      SFX.chop();
      toast('已斩 · 30 天后再推一次');
    };
  }
  const unchop = $('#sheetUnchop');
  if (unchop) {
    unchop.onclick = function () {
      const p2 = P(id);
      p2.b = 0;
      p2.n = 0;
      saveState();
      closeSheet();
      refreshHome();
      renderList();
      renderCurve();
      renderMe();
      SFX.undo();
      toast('已退回未推，重新排期');
    };
  }
}

function bindList() {
  const chips = $('#listChips');
  if (chips) {
    chips.onclick = function (e) {
      const c = e.target.closest ? e.target.closest('.chip') : null;
      if (!c) return;
      const f = c.getAttribute('data-f');
      /* 收藏 chip 再点一次回「全部」，和文言斩一致 */
      LIST_FILTER = f === 'fav' && LIST_FILTER === 'fav' ? 'all' : f;
      $$('#listChips .chip').forEach(function (x) {
        x.classList.toggle('on', x.getAttribute('data-f') === LIST_FILTER);
      });
      SFX.tap();
      renderList();
    };
  }

  const search = $('#searchInput');
  if (search) {
    let timer = null;
    const run = function () {
      LIST_Q = search.value.trim().toLowerCase();
      renderList();
    };
    search.addEventListener('input', function () {
      clearTimeout(timer);
      timer = setTimeout(run, 120);
    });
    search.addEventListener('keydown', function (e) {
      if (e.key === 'Enter') {
        clearTimeout(timer);
        run();
      }
    });
  }

  const list = $('#itemList');
  if (list) {
    list.onclick = function (e) {
      const sug = e.target.closest ? e.target.closest('[data-sug]') : null;
      if (sug) {
        const word = sug.getAttribute('data-sug');
        const input = $('#searchInput');
        if (input) input.value = word;
        LIST_Q = word.toLowerCase();
        renderList();
        return;
      }
      const row = e.target.closest ? e.target.closest('.row') : null;
      if (!row) return;
      SFX.tap();
      openItemSheet(row.getAttribute('data-id'));
    };
  }
}
