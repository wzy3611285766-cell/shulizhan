/* ===== 16 · 掌握曲线 ===== */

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

  /* 最常断的一步：综合串联记工具，单专题记章节 */
  const breakBox = $('#breakBox');
  if (breakBox) {
    const map = S.stat.breakBy || {};
    const arr = Object.keys(map)
      .map(function (k) { return [k, map[k]]; })
      .sort(function (a, b) { return b[1] - a[1]; });
    const total = arr.reduce(function (s, o) { return s + o[1]; }, 0);
    const cap = $('#breakCap');
    if (cap) cap.textContent = total ? '共 ' + total + ' 次 · 点一行重推' : '还没有断链';
    if (!arr.length) {
      breakBox.innerHTML = '<div class="break-empty">还没有断过链。接不下去时，系统会记下是哪一步卡住。</div>';
    } else {
      const max = arr[0][1];
      breakBox.innerHTML = arr.slice(0, 4).map(function (o, i) {
        return '<button type="button" class="break-row" data-break="' + esc(o[0]) + '">' +
          '<span class="break-rank">' + (i + 1) + '</span>' +
          '<span class="break-main">' +
            '<span class="break-name">' + esc(o[0]) + '</span>' +
            '<span class="break-track"><i style="width:' + Math.round((o[1] / max) * 100) + '%"></i></span>' +
          '</span>' +
          '<span class="break-num">' + o[1] + ' 次</span>' +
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
}
