/* ===== 17 · 我的 / 设置 / 备份 ===== */

function renderMe() {
  const set = function (sel, v) {
    const el = $(sel);
    if (el) el.textContent = v;
  };
  set('#meTotal', S.stat.total);
  set('#meRight', S.stat.right);
  set('#meDays', S.stat.days.length);
  set('#meStreak', S.stat.streak);

  $$('#segReview button').forEach((b) => {
    b.classList.toggle('on', parseInt(b.getAttribute('data-v'), 10) === S.set.review);
  });
  $$('#segTheme button').forEach((b) => {
    b.classList.toggle('on', b.getAttribute('data-v') === S.set.theme);
  });

  const sw = $('#swAudio');
  if (sw) sw.setAttribute('aria-checked', S.set.audio ? 'true' : 'false');

  renderHeat();
}

/* 最近 14 天的推导热力图：颜色深浅只看当天推了几道 */
function renderHeat() {
  const grid = $('#heatGrid');
  if (!grid) return;
  const t = todayIdx();
  const pad = function (n) { return (n < 10 ? '0' : '') + n; };
  let active = 0;
  const cells = [];
  for (let d = t - 13; d <= t; d++) {
    const nw = S.stat.newByDay[d] || 0;
    const rv = S.stat.revByDay[d] || 0;
    const n = nw + rv;
    if (n > 0) active++;
    const lv = n === 0 ? 0 : n <= 2 ? 1 : n <= 5 ? 2 : 3;
    const dt = dateOfIdx(d);
    const label = pad(dt.getMonth() + 1) + '-' + pad(dt.getDate()) + ' · 新推 ' + nw + ' / 复习 ' + rv;
    cells.push('<div class="heat-cell l' + lv + (d === t ? ' today' : '') + '" title="' + label + '">' +
      '<span>' + dt.getDate() + '</span></div>');
  }
  grid.innerHTML = cells.join('');
  const cap = $('#heatCap');
  if (cap) cap.textContent = '近 14 天 · ' + active + ' 天有推导';
}

function bindMe() {
  const review = $('#segReview');
  if (review) {
    review.onclick = function (e) {
      const b = e.target.closest ? e.target.closest('button') : null;
      if (!b) return;
      S.set.review = parseInt(b.getAttribute('data-v'), 10) || 30;
      saveState();
      SFX.tap();
      renderMe();
    };
  }

  const theme = $('#segTheme');
  if (theme) {
    theme.onclick = function (e) {
      const b = e.target.closest ? e.target.closest('button') : null;
      if (!b) return;
      setTheme(b.getAttribute('data-v'));
      SFX.tap();
    };
  }

  const audio = $('#swAudio');
  if (audio) {
    audio.onclick = function () {
      S.set.audio = S.set.audio ? 0 : 1;
      saveState();
      renderMe();
      if (S.set.audio) SFX.tap();
      toast(S.set.audio ? '音效已开' : '音效已关');
    };
  }

  const fw = $('#btnFrameworkMe');
  if (fw) {
    fw.onclick = function () {
      SFX.tap();
      openFramework();
    };
  }

  const punch = $('#btnPunchMe');
  if (punch) punch.onclick = openPunch;

  const exp = $('#btnExport');
  if (exp) exp.onclick = openExport;

  const imp = $('#btnImport');
  if (imp) imp.onclick = openImport;

  const reset = $('#btnReset');
  if (reset) {
    reset.onclick = function () {
      openSheet(
        '<h3>清空进度？</h3>' +
        '<p class="sheet-sub">会删掉全部档位、正确率和打卡记录，推导库本身不动。此操作不可撤销。</p>' +
        '<button class="btn btn-primary btn-block" id="doReset" style="background:var(--red);color:#fff;box-shadow:none">确认清空</button>' +
        '<button class="btn btn-ghost btn-block" id="cancelReset">再想想</button>'
      );
      const yes = $('#doReset');
      if (yes) {
        yes.onclick = function () {
          /* 旧 key 一起清掉，否则 loadState 会把迁移过的旧档又搬回来 */
          try { localStorage.removeItem(KEY); localStorage.removeItem(LEGACY_KEY); } catch (e) { /* ignore */ }
          S = loadState();
          closeSheet();
          refreshAll();
          toast('进度已清空');
        };
      }
      const no = $('#cancelReset');
      if (no) no.onclick = closeSheet;
    };
  }
}

function backupFileName() {
  const d = new Date();
  const p = function (n) { return (n < 10 ? '0' : '') + n; };
  return '数理斩备份-' + d.getFullYear() + '-' + p(d.getMonth() + 1) + '-' + p(d.getDate()) + '.json';
}

function downloadBackup(text) {
  try {
    const blob = new Blob([text], { type: 'application/json;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = backupFileName();
    document.body.appendChild(a);
    a.click();
    setTimeout(function () {
      if (a.parentNode) a.parentNode.removeChild(a);
      URL.revokeObjectURL(url);
    }, 800);
    toast('备份文件已下载');
  } catch (e) {
    toast('下载失败，请复制文本');
  }
}

function openExport() {
  const text = JSON.stringify(S);
  openSheet(
    '<h3>备份进度</h3>' +
    '<p class="sheet-sub">复制文本或下载文件收好；换设备时用「恢复进度」还原。</p>' +
    '<textarea id="expText" readonly>' + esc(text) + '</textarea>' +
    '<button class="btn btn-primary btn-block" id="btnCopy">复制到剪贴板</button>' +
    '<button class="btn btn-ghost btn-block" id="btnDownload">下载备份文件</button>'
  );
  const dl = $('#btnDownload');
  if (dl) {
    dl.onclick = function () { downloadBackup(text); };
  }
  const btn = $('#btnCopy');
  if (btn) {
    btn.onclick = function () {
      const ta = $('#expText');
      const done = function () { toast('已复制'); };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done, function () {
          if (ta) { ta.focus(); ta.select(); }
          toast('请长按文本手动复制');
        });
      } else {
        if (ta) { ta.focus(); ta.select(); }
        try {
          document.execCommand('copy');
          done();
        } catch (e) {
          toast('请长按文本手动复制');
        }
      }
    };
  }
}

function openImport() {
  openSheet(
    '<h3>恢复进度</h3>' +
    '<p class="sheet-sub">粘贴备份文本，或选一个备份文件；会覆盖当前进度。</p>' +
    '<textarea id="impText" placeholder="粘贴备份文本…"></textarea>' +
    '<input type="file" id="impFile" accept=".json,application/json" class="hidden">' +
    '<button class="btn btn-ghost btn-block" id="btnPickFile">选择备份文件</button>' +
    '<button class="btn btn-primary btn-block" id="btnDoImport">覆盖并恢复</button>'
  );
  const file = $('#impFile');
  const pick = $('#btnPickFile');
  if (pick && file) {
    pick.onclick = function () { file.click(); };
    file.onchange = function () {
      const f = file.files && file.files[0];
      if (!f) return;
      const reader = new FileReader();
      reader.onload = function () {
        const ta = $('#impText');
        if (ta) ta.value = String(reader.result || '');
        toast('文件已读入，点「覆盖并恢复」');
      };
      reader.onerror = function () { toast('文件读取失败'); };
      reader.readAsText(f, 'utf-8');
    };
  }
  const btn = $('#btnDoImport');
  if (btn) {
    btn.onclick = function () {
      const ta = $('#impText');
      const raw = ta ? ta.value.trim() : '';
      if (!raw) {
        toast('先粘贴备份文本');
        return;
      }
      let data = null;
      try {
        data = JSON.parse(raw);
      } catch (e) {
        data = null;
      }
      if (!data || typeof data !== 'object' || !data.per || typeof data.per !== 'object') {
        toast('这段文本不是有效备份');
        return;
      }
      try {
        localStorage.setItem(KEY, JSON.stringify(data));
      } catch (e) {
        toast('保存失败，可能是存储空间不足');
        return;
      }
      S = loadState();
      pruneFavState();
      saveState();
      closeSheet();
      refreshAll();
      if (PENDING_NOTE) {
        toast(PENDING_NOTE);
        PENDING_NOTE = '';
      } else {
        toast('进度已恢复');
      }
    };
  }
}
