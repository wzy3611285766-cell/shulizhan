/* ===== 19 · 启动与全局绑定 ===== */

function effectiveTheme() {
  if (S.set.theme === 'auto') {
    return window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }
  return S.set.theme;
}

function applyTheme() {
  const t = effectiveTheme();
  document.documentElement.setAttribute('data-theme', t);
  const meta = document.querySelector('meta[name="theme-color"]');
  if (meta) meta.setAttribute('content', t === 'dark' ? '#17130F' : '#FFF8E9');
}

function setTheme(v) {
  S.set.theme = ['light', 'dark', 'auto'].indexOf(v) >= 0 ? v : 'light';
  saveState();
  applyTheme();
  renderMe();
}

function refreshAll() {
  refreshHome();
  renderList();
  renderCurve();
  renderMe();
}

function switchTab(name) {
  $$('.tab').forEach(function (b) {
    const on = b.getAttribute('data-tab') === name;
    b.classList.toggle('on', on);
    b.setAttribute('aria-selected', on ? 'true' : 'false');
  });
  $$('.page').forEach(function (p) {
    p.classList.toggle('on', p.id === 'pg-' + name);
  });
  const page = $('#pg-' + name);
  if (page) page.scrollTop = 0;
  if (name === 'home') refreshHome();
  if (name === 'list') renderList();
  if (name === 'curve') renderCurve();
  if (name === 'me') renderMe();
}

/* 详解弹层：一键展开/收起全部步骤，并随单行开合同步按钮文案 */
function bindDeepToggle() {
  const btn = $('#deepToggle');
  if (!btn) return;
  const all = $$('#sheetBody .deepone');
  if (!all.length) return;
  const sync = function () {
    const openAll = all.every(function (d) { return d.open; });
    btn.textContent = openAll ? '收起全部' : '展开全部';
    btn.setAttribute('aria-expanded', openAll ? 'true' : 'false');
  };
  btn.onclick = function () {
    const openAll = all.every(function (d) { return d.open; });
    all.forEach(function (d) { d.open = !openAll; });
    SFX.tap();
    sync();
  };
  all.forEach(function (d) { d.addEventListener('toggle', sync); });
  sync();
}

function boot() {
  applyTheme();
  const wm = $('#wm');
  if (wm) wm.textContent = AUTHOR;
  bindHome();
  bindList();
  bindMe();

  $$('.tab').forEach(function (t) {
    t.onclick = function () {
      SFX.tap();
      closeSheet();
      switchTab(t.getAttribute('data-tab'));
    };
  });

  const close = $('#btnClose');
  if (close) close.onclick = closeStudy;
  const next = $('#btnNext');
  if (next) next.onclick = nextQuestion;
  const prev = $('#btnPrev');
  if (prev) prev.onclick = prevQuestion;
  const hint = $('#btnHint');
  if (hint) hint.onclick = showHint;
  const fav = $('#btnFav');
  if (fav) fav.onclick = favCurrent;
  const chop = $('#btnChop');
  if (chop) chop.onclick = chopCurrent;

  /* 第三层详解：任何地方点「还是不懂？看详解」都从同一个入口开 */
  document.addEventListener('click', function (e) {
    const btn = e.target && e.target.closest ? e.target.closest('[data-deep]') : null;
    if (!btn) return;
    const it = MAP[btn.getAttribute('data-deep')];
    if (!it || !deepReady(it)) return;
    SFX.tap();
    openSheet(deepHTML(it));
    bindDeepToggle();
  });

  const body = $('#stBody');
  if (body) {
    body.onclick = onStudyClick;
    body.addEventListener('keydown', function (e) {
      if (e.key !== 'Enter' && e.key !== ' ') return;
      const slot = e.target.closest ? e.target.closest('[data-slot]') : null;
      if (!slot) return;
      e.preventDefault();
      removeToken(parseInt(slot.getAttribute('data-slot'), 10));
    });
  }

  /* 各章掌握度：点一行打开该章详情（与首页章节卡同一入口） */
  const bookBars = $('#bookBars');
  if (bookBars) {
    bookBars.onclick = function (e) {
      const row = e.target.closest ? e.target.closest('[data-book]') : null;
      if (!row) return;
      SFX.tap();
      openBookSheet(row.getAttribute('data-book'));
    };
  }

  /* 弱项诊断：点一行，按该弱项定向组卷重推 */
  const breakBox = $('#breakBox');
  if (breakBox) {
    breakBox.onclick = function (e) {
      const row = e.target.closest ? e.target.closest('[data-break]') : null;
      if (!row) return;
      const key = row.getAttribute('data-break');
      const set = buildSet('weak', { key: key });
      if (!set.ids.length) {
        toast('这一类暂时没有可重推的题');
        return;
      }
      SFX.tap();
      startSession(set, 'weak', { key: key });
    };
  }

  /* 本周小结 · 保存周报图 */
  const wdReport = $('#wdReport');
  if (wdReport) wdReport.onclick = function () {
    SFX.tap();
    openWeekReport();
  };

  /* 本周小结 · 下一步：按复盘建议直接组卷进入练习 */
  const wdNext = $('#wdNext');
  if (wdNext) wdNext.onclick = function () {
    const act = weekNextAction();
    const set = buildSet(act.mode, act.arg);
    if (!set.ids.length) {
      toast('这里暂时没有可推的推导');
      return;
    }
    SFX.tap();
    startSession(set, act.mode, act.arg);
  };

  const mask = $('#mask');
  if (mask) {
    mask.onclick = function (e) {
      if (e.target === mask) closeSheet();
    };
    mask.addEventListener('keydown', function (e) {
      if (e.key !== 'Tab') return;
      const f = $$('#sheetBody button, #sheetBody textarea, #sheetBody input')
        .filter(function (x) { return !x.disabled && x.offsetParent !== null; });
      if (!f.length) return;
      const first = f[0];
      const last = f[f.length - 1];
      if (document.activeElement === $('#sheet')) {
        e.preventDefault();
        (e.shiftKey ? last : first).focus();
        return;
      }
      if (e.shiftKey && document.activeElement === first) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault();
        first.focus();
      }
    });
  }

  document.addEventListener('keydown', function (e) {
    /* Esc 放在输入框判断之前：导入/导出弹层里光标在 textarea 时也要能关 */
    if (e.key === 'Escape') {
      if ($('#mask').classList.contains('on')) closeSheet();
      return;
    }
    const tag = (e.target && e.target.tagName) || '';
    if (tag === 'INPUT' || tag === 'TEXTAREA') return;
    if (!SESS || SESS.finished || SESS.busy) return;
    /* Ctrl/Cmd/Alt 组合键留给浏览器，别让 Ctrl+Z 变成“斩”、Ctrl+F 变成“收藏” */
    if (e.ctrlKey || e.metaKey || e.altKey) return;

    if (e.key === 'ArrowLeft') {
      e.preventDefault();
      prevQuestion();
      return;
    }
    if (e.key === 'ArrowRight') {
      /* 未作答时和空格/Enter 同口径：不把 → 当成“放弃”的别名；回看旧题仍可翻页 */
      if (!answeredNow() && SESS.i >= SESS.frontier) return;
      e.preventDefault();
      nextQuestion();
      return;
    }
    if (e.key === ' ' || e.key === 'Enter') {
      if (e.target && e.target.closest && e.target.closest('button, [data-slot]')) return;
      /* 还没作答时空格/Enter 只是「放弃」的别名，容易误触记错；交给明确按钮 */
      if (!answeredNow() && SESS.i >= SESS.frontier) return;
      if (e.repeat) return;
      e.preventDefault();
      nextQuestion();
      return;
    }
    if (e.repeat) return;
    const k = (e.key || '').toLowerCase();
    if (k === 'z') {
      e.preventDefault();
      chopCurrent();
    } else if (k === 'f') {
      e.preventDefault();
      favCurrent();
    } else if (k === 'h') {
      e.preventDefault();
      showHint();
    }
  });

  /* 跨零点 / 切回前台，重新算一遍到期与今日进度 */
  document.addEventListener('visibilitychange', function () {
    if (!document.hidden) refreshAll();
  });

  /* 横竖屏切换后步骤高度会变，金线要按新的圆点位置重算 */
  let resizeT = null;
  window.addEventListener('resize', function () {
    clearTimeout(resizeT);
    resizeT = setTimeout(function () {
      if (SESS) paintBuild();
    }, 120);
  });
  setInterval(function () {
    if (!document.hidden && !SESS) refreshHome();
  }, 60000);

  /* 首次交互再解锁音频，避免浏览器自动播放限制 */
  document.addEventListener('pointerdown', function unlock() {
    audioCtx();
  }, { once: true });

  if (window.matchMedia) {
    const mq = window.matchMedia('(prefers-color-scheme: dark)');
    const onChange = function () {
      if (S.set.theme === 'auto') applyTheme();
    };
    if (mq.addEventListener) mq.addEventListener('change', onChange);
    else if (mq.addListener) mq.addListener(onChange);
  }

  refreshAll();
  validateData();

  /* 数量都从题库算，别在页面上写死 */
  const mathN = ALL.filter(function (it) { return it.subj === '数学'; }).length;
  const phyN = ALL.filter(function (it) { return it.subj === '物理'; }).length;
  const expN = ALL.filter(function (it) { return it.lab; }).length;
  const fc = $('#footCount');
  if (fc) fc.textContent = '数学 ' + mathN + ' 道 · 物理 ' + phyN + ' 道（含 ' + expN + ' 道实验）';
  const bt = $('#bookTotal');
  if (bt) {
    const mc = BOOKS.filter(function (b) { return b.subj === '数学'; }).length;
    const pc = BOOKS.filter(function (b) { return b.subj === '物理'; }).length;
    bt.textContent = '数学 ' + mc + ' 章 · 物理 ' + pc + ' 章';
  }

  /* 先落盘再报结果：写盘失败时不谎称“已迁移”，只保留存储告警 */
  const needSave = MIGRATED || UPGRADED || PENDING_NOTE || !S.seen;
  const firstRun = !S.seen;
  const note = PENDING_NOTE;
  PENDING_NOTE = '';
  S.seen = 1;
  const saved = needSave ? saveState() : true;
  if (saved) {
    if (note) toast(note);
    else if (MIGRATED) toast('进度已迁移到新存档');
    else if (firstRun) toast('每天一道数学 + 一道物理 · 把推导步骤接成链');
  }

  /* 调试口：控制台手动开一组推导 */
  window.__SLZ = {
    start: startSession,
    build: buildSet,
    state: function () { return S; },
    session: function () { return SESS; }
  };
}

boot();
