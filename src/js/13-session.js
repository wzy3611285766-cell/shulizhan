/* ===== 13 · 练习会话：渲染 / 推导接龙 / 判定 / 结算 ===== */

let SESS = null;

function startSession(set, mode, arg) {
  if (!set || !set.ids || !set.ids.length) {
    SFX.rest();
    toast('这里暂时没有可推的推导');
    return;
  }
  SESS = {
    ids: set.ids,
    order: set.ids.map((_, i) => i),
    /* order 与 slots 一一对应：order 存题目下标，slots 存这一「题位」的稳定 id。
       同一道题被重排到队尾时会多出一个题位，状态按 slot 存，两份互不覆盖。 */
    slots: set.ids.map((_, i) => i),
    slotSeq: set.ids.length,
    i: 0,
    qs: {},
    pick: {},
    ans: {},
    res: {},
    doneSet: {},
    tally: {},
    final: {},
    redo: {},
    frontier: 0,
    hint: {},
    hintTok: {},
    hintUse: {},
    hintWhy: {},
    hintCount: 0,
    busy: 0,
    finished: 0,
    mode: mode || 'today',
    arg: arg,
    title: set.title || '练习',
    why: set.why || {}
  };
  saveState();

  $('#stFoot').classList.remove('hidden');
  $('#btnFav').classList.remove('hidden');
  $('#btnPrev').classList.remove('hidden');
  const track = $('#stProg') ? $('#stProg').parentNode : null;
  if (track) track.setAttribute('aria-label', '本轮进度');
  $('#study').classList.add('on');
  $('#stTitle').textContent = SESS.title;
  $('#stBody').innerHTML = '';
  renderStudy();
}

function curItem() {
  if (!SESS) return null;
  return MAP[SESS.ids[SESS.order[SESS.i]]] || null;
}
function curIdx() {
  return SESS ? SESS.order[SESS.i] : -1;
}
function curSlot() {
  return SESS ? SESS.slots[SESS.i] : -1;
}
function curQ() {
  /* 结算页（i 已走到队尾）也可能会被 resize 等回调摸到，这里必须返回 null */
  if (!SESS || SESS.i >= SESS.order.length) return null;
  const idx = SESS.order[SESS.i];
  if (!(idx >= 0)) return null;
  const it = MAP[SESS.ids[idx]];
  if (!it) return null;
  if (!SESS.qs[idx]) SESS.qs[idx] = makeQuestion(it);
  return SESS.qs[idx];
}
function answeredNow() {
  return !!(SESS && SESS.ans[curSlot()]);
}

function renderStudy() {
  if (!SESS) return;

  if (SESS.i >= SESS.order.length) {
    endSession();
    return;
  }

  SESS.busy = 0;
  SESS.frontier = Math.max(SESS.frontier, SESS.i);

  const slot = curSlot();
  const it = curItem();
  const q = curQ();
  const p = rec(it.id);
  const stat = p.b === 0 ? '未推' : p.b >= MAX_BOX ? '已斩' : '第 ' + p.b + ' 档';
  const hintWhy = SESS.hintWhy[slot];
  /* 初始题位排完后追加的都是本轮的“重考位”，标出来免得同一题二次出现让人发懵 */
  const isRetry = SESS.i >= SESS.ids.length;
  /* 回炉题优先标「回炉」，别再叠一个泛泛的「复习」 */
  const whyTag = !isRetry && SESS.why[it.id];
  const revTag = whyTag
    ? '<span class="qtag review">' + esc(whyTag) + '</span>'
    : (!isRetry && p.b > 0
      ? '<span class="qtag review">' + (p.f === todayIdx() - 1 ? '昨日复习' : '复习') + '</span>'
      : '');
  /* 最近常错：errNow 是会衰减的错误强度，>=1 说明近期真错过；
     把驱动回炉排序的暗信号亮出来，让用户看到这题为什么被顶到前面 */
  const hotTag = (!isRetry && errNow(p) >= 1)
    ? '<span class="qtag hot">最近常错</span>'
    : '';

  $('#stBody').innerHTML =
    '<section class="qcard-main">' +
      '<div class="qmeta">' +
        '<span class="qtag' + (it.phy ? ' phy' : '') + '">' + esc(it.book) + '</span>' +
        (it.lab ? '<span class="qtag lab">实验</span>' : '') +
        (isRetry ? '<span class="qtag retry">重考</span>' : '') +
        revTag +
        hotTag +
        '<span class="qidx">' + esc(it.t) + '</span>' +
      '</div>' +
      '<div class="prompt">' + fmtMath(it.q) + '</div>' +
      '<div class="qnote">推导链 <b>' + q.ans.length + '</b> 步 · ' + (it.tools ? '<b>' + it.tools.length + '</b> 个工具 · ' : '') + '每步都有依据 · 当前 ' + stat + '</div>' +
    '</section>' +
    (it.tools && it.tools.length
      ? '<div class="toolpre"><b>这道要用</b>' +
        it.tools.map(function (t) { return '<span>' + fmtMath(t.n) + '</span>'; }).join('') +
        '<em>先想它们各自负责什么，再排顺序</em></div>'
      : '') +
    '<div class="build-head">' +
      '<span class="build-hint">按推导顺序点选，接成完整链条</span>' +
      '<span class="build-hint" id="placeNum">0/' + q.ans.length + ' 步</span>' +
    '</div>' +
    '<div class="hintbox' + (hintWhy ? '' : ' hidden') + '" id="hintBox" aria-live="polite">' +
      (hintWhy ? '<b>这一步的依据</b>' + fmtMath(hintWhy) : '') +
    '</div>' +
    '<ol class="chain" id="chain"></ol>' +
    '<div id="poolWrap">' +
      '<div class="pool-title">候补步骤 <b id="poolNum">' + q.tokens.length + '</b> 块 · 顺序已打乱</div>' +
      '<div class="pool" id="pool"></div>' +
      '<div class="tip">点已接的步骤可撤回 · 接满 ' + q.ans.length + ' 步自动判定</div>' +
    '</div>' +
    '<div id="verdict"></div>' +
    '<div id="detail"></div>';

  const hintBtn = $('#btnHint');
  if (hintBtn) {
    const hu = SESS.hintUse[slot] || 0;
    hintBtn.disabled = false;
    hintBtn.classList.remove('hidden');
    hintBtn.textContent = hu === 0 ? '提示' : hu === 1 ? '高亮' : '用完';
  }
  const nextBtn = $('#btnNext');
  if (nextBtn) {
    nextBtn.className = 'btn btn-neutral';
    nextBtn.textContent = '不会，看推导';
  }
  $('#stFoot').classList.remove('hidden');
  $('#stScroll').scrollTop = 0;

  paintBuild();
  paintFav(it);
  paintChop(it);
  paintPrev();
  updateChrome();

  if (answeredNow()) showResult(false);
}

function paintFav(it) {
  const btn = $('#btnFav');
  if (!btn || !it) return;
  const on = isFav(it.id);
  btn.textContent = on ? '★' : '☆';
  btn.classList.toggle('on', on);
  btn.setAttribute('aria-pressed', on ? 'true' : 'false');
  btn.setAttribute('aria-label', on ? '取消收藏' : '收藏这道');
}

function favCurrent() {
  if (!SESS) return;
  const it = curItem();
  if (!it) return;
  const on = toggleFav(it.id);
  paintFav(it);
  SFX.tap();
  haptic(8);
  toast(on ? '已收藏 · 首页「我的收藏」可见' : '已取消收藏');
  refreshHome();
}

function paintChop(it) {
  const btn = $('#btnChop');
  if (!btn || !it) return;
  const done = rec(it.id).b >= MAX_BOX;
  btn.textContent = done ? '已斩' : '斩';
  btn.disabled = !!done;
  btn.classList.toggle('done', !!done);
}

function paintPrev() {
  const btn = $('#btnPrev');
  if (!btn) return;
  btn.disabled = !SESS || SESS.i <= 0 || !!SESS.busy;
}

function paintBuild() {
  if (!SESS) return;
  const slot = curSlot();
  const q = curQ();
  const it = curItem();
  if (!q || !it) return;

  const played = SESS.pick[slot] || [];
  const ans = SESS.ans[slot];
  const answered = !!ans;
  const ok = answered && !!ans.ok;
  /* 断点之前接对的步骤保持绿色，只有断点及其后才标红 */
  const brokeAt = answered && !ok ? firstBreak(q, (ans && ans.order) || []) : 0;
  const chain = $('#chain');
  const pool = $('#pool');
  if (!chain || !pool) return;

  chain.className = 'chain' + (played.length ? ' has-item' : '') + (answered ? (ok ? ' done-ok' : ' done-bad') : '');
  let html = '';
  for (let k = 0; k < q.ans.length; k++) {
    if (k < played.length) {
      const t = q.tokens[played[k]];
      const stepOk = ok || (brokeAt > 0 && k < brokeAt - 1);
      const cls = answered ? (stepOk ? 'ok' : 'bad') : 'fill';
      const dot = answered ? (stepOk ? '✓' : '✕') : String(k + 1);
      html += '<li class="step ' + cls + '"' + (answered ? '' : ' data-slot="' + k + '" tabindex="0" role="button" aria-label="撤回第 ' + (k + 1) + ' 步"') + '>' +
        '<span class="dot">' + dot + '</span><span class="txt">' + fmtMath(t ? t.txt : '') + '</span></li>';
    } else {
      const tip = answered ? '未接' : (k === played.length ? '从这里接下去' : '待接');
      html += '<li class="step empty"><span class="dot">' + (k + 1) + '</span><span class="txt">' + tip + '</span></li>';
    }
  }
  chain.innerHTML = html;

  /* 金线只连到「下一块要接的步骤」，不再按固定百分比一路窜下去。
     量一下下一个圆点的中心，换算成伪元素（top:20px）内的偏移。 */
  if (played.length) {
    const steps = chain.querySelectorAll('.step');
    const next = steps[Math.min(played.length, steps.length - 1)];
    const dot = next ? next.querySelector('.dot') : null;
    if (dot) {
      const chainTop = chain.getBoundingClientRect().top;
      const dotRect = dot.getBoundingClientRect();
      const stop = Math.max(0, dotRect.top + dotRect.height / 2 - chainTop - 20);
      chain.style.setProperty('--chain-fill', stop + 'px');
    }
  } else {
    chain.style.removeProperty('--chain-fill');
  }

  const rest = q.tokens
    .map((t, i) => ({ t: t, i: i }))
    .filter((o) => played.indexOf(o.i) < 0);

  const hintTok = SESS.hint[slot] && !answered ? SESS.hintTok[slot] : -1;
  pool.innerHTML = rest.length
    ? rest.map((o) =>
        '<button type="button" class="tok' + (o.i === hintTok ? ' hint' : '') + '" data-tok="' + o.i + '" data-txt="' + esc(o.t.txt) + '">' +
        '<span class="tok-t">' + fmtMath(o.t.txt) + '</span></button>'
      ).join('')
    : '<div class="empty">步骤都用上了</div>';

  const placeNum = $('#placeNum');
  if (placeNum) placeNum.textContent = played.length + '/' + q.ans.length + ' 步';
  const poolNum = $('#poolNum');
  if (poolNum) poolNum.textContent = String(rest.length);

  const wrap = $('#poolWrap');
  if (wrap) wrap.classList.toggle('hidden', answered);
}

function updateChrome() {
  if (!SESS) return;
  /* 题位口径：重考位也是一个待完成题位，进度条不会在重考前就满格 */
  const total = SESS.order.length;
  const done = Object.keys(SESS.doneSet).length;
  const pct = total ? Math.round((done / total) * 100) : 0;
  const bar = $('#stProg');
  if (bar) {
    bar.style.width = pct + '%';
    const track = bar.parentNode;
    if (track && track.setAttribute) {
      track.setAttribute('aria-valuenow', String(pct));
    }
  }
  const num = $('#stNum');
  if (num) num.textContent = done + '/' + total;
}

/* ---------- 推导接龙 ---------- */
function placeToken(tokIdx) {
  if (!SESS || SESS.busy || answeredNow()) return;
  const slot = curSlot();
  const q = curQ();
  if (!q) return;
  if (tokIdx < 0 || tokIdx >= q.tokens.length) return;

  const played = SESS.pick[slot] || (SESS.pick[slot] = []);
  if (played.length >= q.ans.length) return;
  if (played.indexOf(tokIdx) >= 0) return;

  played.push(tokIdx);
  SESS.hintTok[slot] = -1;
  SFX.tap();
  haptic(6);
  paintBuild();
  keepStepInView();

  if (played.length === q.ans.length) submitBuild();
}

/* 窄屏上链条经常滚出视口，点完一块等于「没反应」。
   只在刚接的那一块看不见时，把它带回可视区顶部；桌面尺寸下不触发。 */
function keepStepInView() {
  if (!SESS) return;
  const sc = $('#stScroll');
  const chain = $('#chain');
  if (!sc || !chain) return;
  const played = SESS.pick[curSlot()] || [];
  const step = chain.querySelectorAll('.step')[played.length ? played.length - 1 : 0];
  if (!step) return;
  const box = sc.getBoundingClientRect();
  const r = step.getBoundingClientRect();
  if (r.top < box.top + 8) {
    sc.scrollTop += r.top - box.top - 10;
  } else if (r.bottom > box.bottom - 8) {
    sc.scrollTop += r.bottom - box.bottom + 10;
  }
}

function removeToken(slot) {
  if (!SESS || SESS.busy || answeredNow()) return;
  const s = curSlot();
  const played = SESS.pick[s] || [];
  if (slot < 0 || slot >= played.length) return;
  played.splice(slot, 1);
  SFX.tap();
  paintBuild();
}

function submitBuild() {
  if (!SESS) return;
  const idx = curIdx();
  const slot = curSlot();
  const q = curQ();
  const it = curItem();
  const played = SESS.pick[slot] || [];
  if (SESS.ans[slot]) return;

  const ok = isBuildRight(q, played);
  const ansObj = { order: played.slice(), ok: ok, skip: false };
  SESS.ans[slot] = ansObj;
  SESS.res[slot] = ok ? 1 : 0;
  SESS.final[it.id] = ok ? 1 : 0;
  SESS.doneSet[slot] = 1;

  SESS.tally[slot] = recordAnswer(it.id, ok);
  if (!ok) {
    /* 记下这一次断在哪个工具 / 章节，供曲线页做「最常断的一步」 */
    const bk = countBreak(it, Math.max(0, firstBreak(q, played) - 1));
    if (bk) SESS.tally[slot].breakKey = bk;
    requeue(idx);
  }

  paintBuild();
  showResult(true);
  updateChrome();
  paintChop(it);
  fxStamp(ok);

  if (ok) {
    SFX.correct();
    haptic(12);
    floatText('✓', '#22A05B');
    say('接对了，推导依据已展开');
  } else {
    SFX.wrong();
    haptic([18, 40, 18]);
    floatText('✕', '#D8412F');
    say('前提没接上，正确推导已展开');
    const body = $('#stBody');
    if (body) {
      body.classList.remove('shake');
      void body.offsetWidth;
      body.classList.add('shake');
    }
  }
  saveState();
}

function revealAnswer() {
  if (!SESS || answeredNow()) return;
  const idx = curIdx();
  const slot = curSlot();
  const it = curItem();
  const q = curQ();
  SESS.ans[slot] = { order: (SESS.pick[slot] || []).slice(), ok: false, skip: true };
  SESS.res[slot] = 0;
  SESS.final[it.id] = 0;
  SESS.doneSet[slot] = 1;
  SESS.tally[slot] = recordAnswer(it.id, false);
  requeue(idx);
  paintBuild();
  showResult(true);
  updateChrome();
  SFX.wrong();
  floatText('✕', '#D8412F');
  say('已展开完整推导');
  saveState();
}

function requeue(idx) {
  if (!SESS) return;
  const n = SESS.redo[idx] || 0;
  if (n >= 2) return;
  /* 这道题后面已经排着一个没答的重考位，就别再加一个：同一题同时只挂一个待重考 */
  if (SESS.order.indexOf(idx, SESS.i + 1) > -1) return;
  SESS.redo[idx] = n + 1;
  SESS.order.push(idx);
  SESS.slots.push(SESS.slotSeq++);
}

function recordAnswer(id, ok) {
  /* 先记统计：countAnswer 要靠「答之前 b=0」判断这是不是今日新推 */
  const info = countAnswer(id, ok);
  bump(id, ok);
  checkTodayGoal();
  saveState();
  /* 记下这次作答，斩的时候可以按后端回滚 */
  return { id: id, ok: ok, t: info.t, wasNew: info.wasNew };
}

/* 今日两道都推完：放一次纸屑，一天只放一次 */
function checkTodayGoal() {
  const t = todayIdx();
  if (S.stat.tdHit === t) return;
  const d = ensureDaily();
  if (!d.math || !d.phy || !doneToday(d.math) || !doneToday(d.phy)) return;
  S.stat.tdHit = t;
  saveState();
  setTimeout(function () {
    celebrate(2, 2);
    SFX.todayDone();
  }, 280);
}

/* ---------- 判定后 ---------- */
/* 推导链 + 每步依据，答完 / 题库详情共用 */
function derivHTML(it) {
  return '<ol class="deriv">' + it.a.map(function (s, i) {
    const why = it.y && it.y[i] ? '<span class="why">依据 · ' + fmtMath(it.y[i]) + '</span>' : '';
    const u = it.u && it.u[i] ? '<i class="utag">' + esc(it.u[i]) + '</i>' : '';
    return '<li>' +
      '<span class="dnum">' + (i + 1) + '</span>' +
      '<span class="dmain"><span class="dstep">' + u + fmtMath(s) + '</span>' + why + '</span>' +
    '</li>';
  }).join('') + '</ol>' + deepBtn(it);
}

/* ---------- 第三层：详解（每步三段） ---------- */
function deepReady(it) {
  return !!(it && it.d && it.d.length && it.d.length === it.a.length);
}

function deepRowHTML(label, text, cls) {
  return '<p class="deeprow ' + cls + '"><b>' + label + '</b><span>' + fmtMath(text || '') + '</span></p>';
}

function deepHTML(it) {
  if (!deepReady(it)) return '';
  return '<h3>详解 · ' + esc(it.t) + '</h3>' +
    '<div class="deep-head">' +
      '<p class="sheet-sub">每步三段：为什么想到 / 怎么变过去 / 卡在哪。点一行展开。</p>' +
      '<button type="button" class="deep-toggle" id="deepToggle" aria-expanded="false">展开全部</button>' +
    '</div>' +
    '<div class="deep" id="deepList">' + it.d.map(function (seg, i) {
      return '<details class="deepone"' + (i === 0 ? ' open' : '') + '>' +
        '<summary><i>' + (i + 1) + '</i><span>' + fmtMath(it.a[i]) + '</span></summary>' +
        '<div class="deepbody">' +
          deepRowHTML('为什么', seg.why, 'why') +
          deepRowHTML('怎么变', seg.how, 'how') +
          deepRowHTML('坑在哪', seg.pit, 'pit') +
        '</div>' +
      '</details>';
    }).join('') + '</div>';
}

function deepBtn(it) {
  if (!deepReady(it)) return '';
  return '<button type="button" class="btn-deep" data-deep="' + esc(it.id) + '">还是不懂？看详解 ›</button>';
}

/* 综合串联题才有：每个工具在这道题里具体负责什么 */
function toolsHTML(it) {
  if (!it || !it.tools || !it.tools.length) return '';
  return '<div class="toolbox">' +
    '<h5>工具分工 · 它们各自做了什么</h5>' +
    it.tools.map(function (t) {
      return '<div class="toolrow"><b>' + fmtMath(t.n) + '</b><span>' + fmtMath(t.r) + '</span></div>';
    }).join('') +
  '</div>';
}

function showResult(animate) {
  const slot = curSlot();
  const it = curItem();
  const q = curQ();
  const ans = SESS.ans[slot];
  if (!ans || !it || !q) return;

  const verdict = $('#verdict');
  const detail = $('#detail');
  if (!verdict || !detail) return;

  const broke = ans.ok || ans.chop ? 0 : firstBreak(q, ans.order || []);

  if (ans.chop) {
    verdict.className = 'verdict ok';
    verdict.innerHTML = '<span class="ic"><span>✓</span></span><span>已斩</span><span class="sub">30 天后再推</span>';
  } else if (ans.ok) {
    verdict.className = 'verdict ok';
    verdict.innerHTML = '<span class="ic"><span>✓</span></span><span>推对了</span><span class="sub">' + q.ans.length + ' 步全对</span>';
  } else if (ans.skip) {
    verdict.className = 'verdict bad';
    verdict.innerHTML = '<span class="ic"><span>!</span></span><span>已看推导</span><span class="sub">稍后再推一遍</span>';
  } else {
    verdict.className = 'verdict bad';
    verdict.innerHTML = '<span class="ic"><span>✕</span></span><span>断在第 ' + broke + ' 步</span><span class="sub">先看这一步的前提</span>';
  }

  const hintN = SESS.hintUse[slot] || 0;
  const hintNote = hintN ? '<span class="tagline">这道用了 ' + hintN + ' 次提示</span>' : '';
  const suggestIdx = !ans.ok && !ans.skip ? nextTokenIdx(q, ans.order || []) : -1;
  const breakNote = !ans.ok && !ans.skip && broke > 0
    ? '<p class="break">第 ' + broke + ' 步的前提还没接上 · ' +
      (suggestIdx >= 0
        ? '这一段应当先接：<b>' + fmtMath(q.tokens[suggestIdx].txt) + '</b>'
        : '检查这条链的先后') +
      '</p>'
    : '';
  const tail = '<p class="review">' + fmtMath(it.e) + '</p>' +
    '<div class="tagrow">' +
      '<span class="tagline">' + (ans.ok
        ? (ans.chop ? '手动斩 · 直接拉到最高档' : '整条推导链接对')
        : '按顺序看每一步为什么成立') + '</span>' +
      hintNote +
    '</div>';

  if (ans.ok) {
    detail.innerHTML =
      '<div class="detail">' +
        '<h4>推导链 · 每步依据</h4>' +
        derivHTML(it) +
        toolsHTML(it) +
        tail +
      '</div>';
  } else {
    detail.innerHTML =
      '<div class="detail">' +
        '<h4>正确推导 · 每步依据</h4>' +
        breakNote +
        derivHTML(it) +
        toolsHTML(it) +
        tail +
      '</div>';
  }

  $('#btnHint').disabled = true;
  $('#btnHint').classList.add('hidden');
  const nextBtn = $('#btnNext');
  if (nextBtn) {
    nextBtn.className = 'btn btn-primary';
    nextBtn.textContent = SESS.i >= SESS.order.length - 1 ? '看结算' : '下一道';
  }
  $('#stFoot').classList.remove('hidden');

  if (animate) {
    verdict.classList.add('pop');
    /* 判定结果在链条下方，接完最后一块自动带过去 */
    setTimeout(function () {
      try { verdict.scrollIntoView({ behavior: 'smooth', block: 'center' }); } catch (e) { /* ignore */ }
    }, 60);
  }
}

/* ---------- 推进 ---------- */
function advance() {
  if (!SESS) return;
  SESS.i++;
  if (SESS.i >= SESS.order.length) {
    endSession();
  } else {
    renderStudy();
  }
}

function nextQuestion() {
  if (!SESS || SESS.busy || SESS.finished) return;
  if (!answeredNow()) {
    /* 回看旧题时往后翻，不该把没答的题直接判错 */
    if (SESS.i < SESS.frontier) {
      advance();
      return;
    }
    revealAnswer();
    return;
  }
  SFX.tap();
  advance();
}

function prevQuestion() {
  if (!SESS || SESS.busy || SESS.finished || SESS.i <= 0) return;
  SESS.i--;
  SFX.tap();
  renderStudy();
}

/* 斩：自认已经会了，直接拉到最高档，不再排期 */
function chopCurrent() {
  if (!SESS || SESS.busy || SESS.finished) return;
  const it = curItem();
  if (!it) return;
  const idx = curIdx();
  const slot = curSlot();
  if (rec(it.id).b >= MAX_BOX) {
    toast('这道已经斩过了');
    return;
  }

  SESS.busy = 1;
  paintPrev();
  if (!answeredNow()) {
    const ord = correctOrder(curQ());
    SESS.pick[slot] = ord;
    SESS.ans[slot] = { order: ord.slice(), ok: true, chop: true };
    /* 斩不是一次作答：不计入推对率，只影响掌握档位与打卡 */
  }
  markChop(it.id);
  /* 把这道题本轮的失败尝试从统计里回滚：斩是最终结论，不留「断」的记录 */
  Object.keys(SESS.tally).forEach(function (k) {
    const info = SESS.tally[k];
    if (info && info.id === it.id && !info.ok) {
      uncountAnswer(info);
      delete SESS.tally[k];
    }
  });
  markDay();
  S.stat.lastId = it.id;
  saveState();
  checkTodayGoal();
  /* 斩是「自认已掌握」的主动确认：本轮结算算拿下，不再算断 */
  SESS.final[it.id] = 1;
  SESS.doneSet[slot] = 1;
  SESS.res[slot] = 1;

  /* 之前答错排到队尾的那次重考位也一并撤掉，它的状态跟着 slot 一起清 */
  const pos = SESS.order.indexOf(idx, SESS.i + 1);
  if (pos > -1) {
    const dead = SESS.slots[pos];
    SESS.order.splice(pos, 1);
    SESS.slots.splice(pos, 1);
    delete SESS.pick[dead];
    delete SESS.ans[dead];
    delete SESS.res[dead];
    delete SESS.doneSet[dead];
    delete SESS.tally[dead];
    delete SESS.hint[dead];
    delete SESS.hintTok[dead];
    delete SESS.hintUse[dead];
    delete SESS.hintWhy[dead];
  }

  paintChop(it);
  updateChrome();
  SFX.chop();
  haptic(22);
  fxChop($('.qcard-main'));
  toast('已斩 · 30 天后再推一次');
  say('已斩，这道 30 天后再推');

  setTimeout(function () {
    if (!SESS) return;
    SESS.busy = 0;
    advance();
  }, 660);
}

function endSession() {
  if (!SESS) return;
  SESS.finished = 1;

  const ids = [];
  const seen = {};
  SESS.ids.forEach((id) => {
    if (!seen[id]) {
      seen[id] = 1;
      ids.push(id);
    }
  });
  let ok = 0;
  let bad = 0;
  ids.forEach((id) => {
    if (SESS.final[id] === 1) ok++;
    else if (SESS.final[id] === 0) bad++;
  });
  const total = ids.length;
  const rate = total ? Math.round((ok / total) * 100) : 0;
  const newToday = S.stat.newByDay[todayIdx()] || 0;
  const wrongList = ids.filter(function (id) { return SESS.final[id] === 0; });
  /* 弱项专项结算：标出该项本轮拿下数与练完后剩余待重推数 */
  const weakKey = SESS.mode === 'weak' && SESS.arg && SESS.arg.key ? SESS.arg.key : '';
  const weakLeft = weakKey
    ? (weakTopics().filter(function (w) { return w.key === weakKey; })[0] || { wrong: 0 }).wrong
    : 0;

  /* 本轮逐题：按队列顺序去重，状态取整轮最后一次结论 */
  const att = {};
  SESS.order.forEach(function (idx, pos) {
    if (SESS.ans[SESS.slots[pos]]) att[SESS.ids[idx]] = (att[SESS.ids[idx]] || 0) + 1;
  });
  const seenRow = {};
  const rows = [];
  SESS.order.forEach(function (idx, pos) {
    const it = MAP[SESS.ids[idx]];
    if (!it || seenRow[it.id]) return;
    seenRow[it.id] = 1;
    const slot = SESS.slots[pos];
    let cls = 'bad';
    let txt = '断了';
    if (rec(it.id).b >= MAX_BOX) {
      cls = 'chop';
      txt = '已斩';
    } else if (SESS.final[it.id] === 1) {
      cls = 'ok';
      txt = '推对';
    } else {
      const ans = SESS.ans[slot];
      if (ans && ans.skip) {
        cls = 'skip';
        txt = '已看推导';
      } else if (ans && !ans.ok) {
        const qq = SESS.qs[idx] || makeQuestion(it);
        const k = firstBreak(qq, ans.order || []);
        txt = k > 0 ? '断在第 ' + k + ' 步' : '断了';
      } else if (!ans) {
        cls = 'skip';
        txt = '未完成';
      }
    }
    rows.push({ id: it.id, it: it, cls: cls, txt: txt, att: att[it.id] || 0 });
  });

  SFX.finish();
  const bar = $('#stProg');
  if (bar) bar.style.width = rate + '%';
  const track = bar ? bar.parentNode : null;
  if (track) {
    track.setAttribute('aria-label', '本轮正确率');
    track.setAttribute('aria-valuenow', String(rate));
  }
  const num = $('#stNum');
  if (num) num.textContent = ok + '/' + total;

  $('#stBody').innerHTML =
    '<section class="finish">' +
      '<div class="finish-seal" aria-hidden="true">' + (rate >= 80 ? '斩' : '过') + '</div>' +
      '<div class="cap">本轮完成</div>' +
      '<div class="big">' + ok + '</div>' +
      '<div class="sub">拿下 ' + ok + ' 道 · 断了 ' + bad + ' 道 · 拿下率 ' + rate + '%</div>' +
      (SESS.hintCount ? '<div class="sub">本轮用了 ' + SESS.hintCount + ' 次提示</div>' : '') +
      '<div class="fstats">' +
        '<div><b>' + total + '</b><span>本轮道数</span></div>' +
        '<div><b>' + newToday + '</b><span>今日新推</span></div>' +
        '<div><b>' + S.stat.streak + '</b><span>连续天数</span></div>' +
      '</div>' +
      (weakKey ? '<div class="weak-note" id="weakNote">弱项「' + esc(weakKey) + '」本轮拿下 ' + ok + ' / ' + total + ' 道 · 待重推剩 ' + weakLeft + ' 道</div>' : '') +
    '</section>' +
    '<div class="finish-actions">' +
      '<button class="btn btn-primary" id="btnAgain">再来一组</button>' +
      '<button class="btn btn-ghost btn-block" id="btnRandom">随机换 5 道 · 换组推导</button>' +
      '<div class="row2">' +
        (wrongList.length ? '<button class="btn btn-ghost" id="btnFixWrong">只练没拿下（' + wrongList.length + '）</button>' : '') +
        '<button class="btn btn-ghost" id="btnBackHome">回首页</button>' +
      '</div>' +
      '<button class="btn btn-ghost btn-block" id="btnPunch">生成今日打卡图</button>' +
    '</div>' +
    '<div class="finish-list-head">本轮逐题<em>点开回看完整推导</em></div>' +
    '<div class="finish-list">' +
      rows.map(function (r, i) {
        return '<button type="button" class="fl-row" data-review="' + r.id + '">' +
          '<span class="fl-i">' + (i + 1) + '</span>' +
          '<span class="fl-main">' +
            '<span class="fl-t">' + esc(r.it.t) + '</span>' +
            '<span class="fl-d">' + esc(r.it.book) + ' · ' + r.it.a.length + ' 步' +
              (r.att > 1 ? ' · 试了 ' + r.att + ' 次' : '') + '</span>' +
          '</span>' +
          '<span class="fl-st ' + r.cls + '">' + esc(r.txt) + '</span>' +
        '</button>';
      }).join('') +
    '</div>';
  $('#stFoot').classList.add('hidden');
  $('#btnFav').classList.add('hidden');
  $('#btnPrev').classList.add('hidden');
  $('#stScroll').scrollTop = 0;
  $('#stTitle').textContent = '本轮结算';

  const again = $('#btnAgain');
  if (again) {
    again.onclick = function () {
      /* 随机组再来一轮时，跳过刚练过的这几道，保证换题 */
      const arg = SESS.mode === 'random' ? { n: 5, skip: SESS.ids.slice() } : SESS.arg;
      const set = buildSet(SESS.mode, arg);
      if (!set.ids.length) {
        toast('这一组暂时没有可推的了');
        return;
      }
      startSession(set, SESS.mode, arg);
    };
  }
  const rnd = $('#btnRandom');
  if (rnd) {
    rnd.onclick = function () {
      const set = buildSet('random', { n: 5, skip: SESS.ids.slice() });
      if (!set.ids.length) {
        toast('题库都练过了 · 去推导库挑一道');
        return;
      }
      SFX.tap();
      startSession(set, 'random');
    };
  }
  $$('#stBody .fl-row').forEach(function (row) {
    row.onclick = function () {
      SFX.tap();
      openItemSheet(row.getAttribute('data-review'));
    };
  });
  const fix = $('#btnFixWrong');
  if (fix) {
    fix.onclick = function () {
      if (!wrongList.length) return;
      startSession({ ids: wrongList, title: '本轮没拿下' }, 'wrong');
    };
  }
  const back = $('#btnBackHome');
  if (back) back.onclick = closeStudy;
  const punch = $('#btnPunch');
  if (punch) punch.onclick = openPunch;

  refreshHome();
  renderList();
  renderCurve();
  renderMe();
}

function closeStudy() {
  if (!SESS) return;
  SESS = null;
  $('#study').classList.remove('on');
  $('#stBody').innerHTML = '';
  $('#stFoot').classList.remove('hidden');
  refreshHome();
  renderList();
  renderCurve();
  renderMe();
}

/* ---------- 学习层点击 ---------- */
function onStudyClick(e) {
  if (!SESS) return;
  const tok = e.target.closest ? e.target.closest('[data-tok]') : null;
  if (tok) {
    placeToken(parseInt(tok.getAttribute('data-tok'), 10));
    return;
  }
  const slot = e.target.closest ? e.target.closest('[data-slot]') : null;
  if (slot) {
    removeToken(parseInt(slot.getAttribute('data-slot'), 10));
  }
}

function showHint() {
  if (!SESS || SESS.busy || SESS.finished || answeredNow()) return;
  const slot = curSlot();
  const q = curQ();
  const played = SESS.pick[slot] || [];
  const next = nextTokenIdx(q, played);
  if (next < 0) {
    toast('先把接错的那块撤回来');
    return;
  }

  const used = SESS.hintUse[slot] || 0;
  const btn = $('#btnHint');

  /* 第一层只给依据，步骤还得自己认；第二层才在候补区高亮 */
  if (used === 0) {
    const tok = q.tokens[next];
    const why = tok.why || (q.it.y && q.it.y[tok.k]) || '';
    SESS.hintWhy[slot] = why || '先看这一步的前提条件';
    SESS.hintUse[slot] = 1;
    SESS.hintCount++;
    SFX.hint();
    const box = $('#hintBox');
    if (box) {
      box.innerHTML = '<b>这一步的依据</b>' + fmtMath(SESS.hintWhy[slot]);
      box.classList.remove('hidden');
      try { box.scrollIntoView({ behavior: 'smooth', block: 'center' }); } catch (e) { /* ignore */ }
    }
    if (btn) btn.textContent = '高亮';
    toast('依据给了，步骤还得自己找');
    say('下一步的依据已展开');
    return;
  }

  if (used === 1) {
    SESS.hint[slot] = 1;
    SESS.hintTok[slot] = next;
    SESS.hintUse[slot] = 2;
    SESS.hintCount++;
    SFX.hint();
    paintBuild();
    if (btn) btn.textContent = '用完';
    toast('一个可以接的步骤已高亮');
    say('前提已满足的步骤已在候补区高亮');
    return;
  }

  toast('提示已经到位，先自己把这一步接上');
}
