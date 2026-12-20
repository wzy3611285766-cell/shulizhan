/* ===== 16 · 掌握曲线 ===== */

/* 本周小结：近 7 天推量/新推/复习/活跃天数，并与前 7 天对比 */
function weekDigest() {
  const t = todayIdx();
  const set = {};
  (S.stat.days || []).forEach(function (d) { set[d] = 1; });
  let cur = 0, curNew = 0, curRev = 0, prev = 0, days = 0, prevDays = 0;
  for (let i = 0; i < 7; i++) {
    cur += parseInt(S.stat.hist[t - i], 10) || 0;
    curNew += parseInt(S.stat.newByDay[t - i], 10) || 0;
    curRev += parseInt(S.stat.revByDay[t - i], 10) || 0;
    prev += parseInt(S.stat.hist[t - i - 7], 10) || 0;
    if (set[t - i]) days++;
    if (set[t - i - 7]) prevDays++;
  }
  return { cur: cur, curNew: curNew, curRev: curRev, prev: prev, delta: cur - prev, days: days, prevDays: prevDays };
}

/* 本周复盘后的下一步：待重推弱项 > 到期复习 > 补基础 > 弱项重练 > 今日两道 */
function weekNextAction() {
  const weak = weakTopics();
  if (weak.length && weak[0].wrong > 0) {
    return {
      mode: 'weak',
      arg: { key: weak[0].key },
      text: '下一步：先补弱项「' + weak[0].key + '」· 待重推 ' + weak[0].wrong + ' 道',
      btn: '去补弱项'
    };
  }
  const due = dueIds('').slice(0, S.set.review);
  if (due.length) {
    return { mode: 'due', text: '下一步：有 ' + due.length + ' 道到期，先做复习', btn: '到期复习' };
  }
  const ov = overallStats();
  const unseen = ov.total - ov.learned;
  if (unseen > 0) {
    return {
      mode: 'newBase',
      arg: { n: 6 },
      text: '下一步：还有 ' + unseen + ' 个基础点没推，继续扩面',
      btn: '补基础'
    };
  }
  if (weak.length) {
    return {
      mode: 'weak',
      arg: { key: weak[0].key },
      text: '下一步：把「' + weak[0].key + '」再练一遍',
      btn: '弱项重练'
    };
  }
  return { mode: 'today', text: '下一步：把今天的每日两道接起来', btn: '开始今日推导' };
}

function weekTrendText(wd) {
  return wd.cur === 0
    ? '近 7 天还没有推导，先完成今天的每日两道'
    : wd.prev === 0
      ? '前 7 天还没有记录，这是第一周'
      : wd.delta === 0
        ? '与前 7 天持平（各 ' + wd.cur + ' 道）'
        : '较前 7 天 ' + (wd.delta > 0 ? '+' : '-') + Math.abs(wd.delta) + ' 道';
}

function renderCurve() {
  const ov = overallStats();
  const pct = ov.pct;

  const pctEl = $('#masterPct');
  if (pctEl) pctEl.textContent = pct;
  const ring = $('#masterRing');
  if (ring) {
    ring.style.setProperty('--p', pct);
    const span = ring.querySelector('span');
    if (span) span.textContent = pct + '%';
  }

  const set = function (sel, v) {
    const el = $(sel);
    if (el) el.textContent = v;
  };
  set('#lgNew', ov.total - ov.learned);
  set('#lgLearn', ov.learned - ov.master);
  set('#lgDone', ov.master);

  /* 各章掌握度 */
  const bars = $('#bookBars');
  if (bars) {
    bars.innerHTML = BOOKS.map((b) => {
      const st = bookStats(b.id);
      return '<button type="button" class="bar-row" data-book="' + esc(b.id) + '" aria-label="' + esc(b.name) + ' 掌握度 ' + st.pct + '%，查看这一章">' +
        '<span class="bar-name">' + esc(b.short) + '</span>' +
        '<span class="bar-track"><i class="bar-fill' + (b.subj === '物理' ? ' phy' : '') + '" style="width:' + st.pct + '%"></i></span>' +
        '<span class="bar-num">' + st.pct + '%</span>' +
      '</button>';
    }).join('');
  }

  /* 弱项诊断：按断链次数排，标出关联题数与待重推数，点一行定向重推 */
  const breakBox = $('#breakBox');
  if (breakBox) {
    const weak = weakTopics();
    const total = weak.reduce(function (s, o) { return s + o.n; }, 0);
    const cap = $('#breakCap');
    if (cap) cap.textContent = total ? '共 ' + total + ' 次 · 点一行重推' : '还没有断链';
    if (!weak.length) {
      breakBox.innerHTML = '<div class="break-empty">还没有断过链。接不下去时，系统会记下是哪一步卡住。</div>';
    } else {
      const max = weak[0].n;
      breakBox.innerHTML = weak.slice(0, 4).map(function (o, i) {
        return '<button type="button" class="break-row" data-break="' + esc(o.key) + '" aria-label="' + esc(o.key) + ' 断链 ' + o.n + ' 次，相关 ' + o.rel + ' 题，待重推 ' + o.wrong + ' 道，点一下定向重推">' +
          '<span class="break-rank">' + (i + 1) + '</span>' +
          '<span class="break-main">' +
            '<span class="break-name">' + esc(o.key) + '</span>' +
            '<span class="break-track"><i style="width:' + Math.round((o.n / max) * 100) + '%"></i></span>' +
            '<span class="break-meta">相关 ' + o.rel + ' 题 · 待重推 ' + o.wrong + ' 道</span>' +
          '</span>' +
          '<span class="break-num">' + o.n + ' 次</span>' +
        '</button>';
      }).join('');
    }
  }

  /* 未来 7 天到期 */
  const dueBox = $('#dueBars');
  if (dueBox) {
    const t = todayIdx();
    const buckets = [0, 0, 0, 0, 0, 0, 0];
    ALL.forEach((it) => {
      const p = rec(it.id);
      if (p.b <= 0) return;
      let d = p.n - t;
      if (d < 0) d = 0;
      if (d <= 6) buckets[d]++;
    });
    const max = Math.max(1, buckets[0], buckets[1], buckets[2], buckets[3], buckets[4], buckets[5], buckets[6]);
    const labels = ['今', '1', '2', '3', '4', '5', '6'];
    dueBox.innerHTML = '<div class="colchart">' + buckets.map((n, i) =>
      '<div class="col' + (n ? '' : ' zero') + '">' +
        '<span class="col-num">' + (n || '') + '</span>' +
        '<span class="col-bar" style="height:' + Math.round((n / max) * 68) + 'px"></span>' +
        '<span class="col-lab">' + labels[i] + '</span>' +
      '</div>'
    ).join('') + '</div>';
  }

  /* 近 7 天练习 */
  const weekBox = $('#weekBars');
  if (weekBox) {
    const t = todayIdx();
    const days = [];
    const counts = [];
    let sum = 0;
    let nSum = 0;
    let rSum = 0;
    const wd = ['日', '一', '二', '三', '四', '五', '六'];
    for (let i = 6; i >= 0; i--) {
      const d = new Date(Date.now() - i * DAY_MS);
      days.push(wd[d.getDay()]);
      const n = parseInt(S.stat.hist[t - i], 10) || 0;
      counts.push(n);
      sum += n;
      nSum += parseInt(S.stat.newByDay[t - i], 10) || 0;
      rSum += parseInt(S.stat.revByDay[t - i], 10) || 0;
    }
    const max = Math.max(1, Math.max.apply(null, counts));
    weekBox.innerHTML = '<div class="colchart">' + counts.map((n, i) =>
      '<div class="col' + (n ? '' : ' zero') + '">' +
        '<span class="col-num">' + (n || '') + '</span>' +
        '<span class="col-bar" style="height:' + Math.round((n / max) * 68) + 'px"></span>' +
        '<span class="col-lab">' + days[i] + '</span>' +
      '</div>'
    ).join('') + '</div>';
    const wsum = $('#weekSum');
    if (wsum) wsum.textContent = sum + ' 道 · 新推 ' + nSum + ' / 复习 ' + rSum;
  }

  /* 本周小结卡片：与上方近 7 天柱状图同口径 */
  const digest = $('#weekDigest');
  if (digest) {
    const wd = weekDigest();
    set('#wdCount', String(wd.cur));
    set('#wdMix', '新推 ' + wd.curNew + ' · 复习 ' + wd.curRev);
    set('#wdDays', '活跃 ' + wd.days + ' 天');
    set('#wdTrend', weekTrendText(wd));
    const next = weekNextAction();
    set('#wdNextText', next.text);
    set('#wdNext', next.btn);
  }
}
