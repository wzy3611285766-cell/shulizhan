/* ============================================================
   作者名片条 · 无依赖组件
   ------------------------------------------------------------
   取自 linktree-social-card 技能的 `assets/social-card.js`。
   容器挂 `data-social-card`，脚本自己找上门；点一下复制账号。
   账号在下方 LINKS 里改；图标是内联 SVG，断网也能画。
   ============================================================ */
(function (global, doc) {
  'use strict';

  /* ---- 官方品牌 mark 的实心路径（不是描边画出来的线条图） ---- */
  var PATH_GITHUB =
    'M12 .297c-6.63 0-12 5.373-12 12 0 5.303 3.438 9.8 8.205 11.385.6.113.82-.258.82-.577 ' +
    '0-.285-.01-1.04-.015-2.04-3.338.724-4.042-1.61-4.042-1.61C4.422 18.07 3.633 17.7 ' +
    '3.633 17.7c-1.087-.744.084-.729.084-.729 1.205.084 1.838 1.236 1.838 1.236 1.07 ' +
    '1.835 2.809 1.305 3.495.998.108-.776.417-1.305.76-1.605-2.665-.3-5.466-1.332-5.466-5.93 ' +
    '0-1.31.465-2.38 1.235-3.22-.135-.303-.54-1.523.105-3.176 0 0 1.005-.322 3.3 1.23.96-.267 ' +
    '1.98-.399 3-.405 1.02.006 2.04.138 3 .405 2.28-1.552 3.285-1.23 3.285-1.23.645 ' +
    '1.653.24 2.873.12 3.176.765.84 1.23 1.91 1.23 3.22 0 4.61-2.805 5.625-5.475 5.92.42.36.81 ' +
    '1.096.81 2.22 0 1.606-.015 2.896-.015 3.286 0 .315.21.69.825.57C20.565 22.092 24 17.592 ' +
    '24 12.297c0-6.627-5.373-12-12-12';
  var PATH_NOTE =
    'M12.525.02c1.31-.02 2.61-.01 3.91-.02.08 1.53.63 3.09 1.75 4.17 1.12 1.11 2.7 1.62 4.24 ' +
    '1.79v4.03c-1.44-.05-2.89-.35-4.2-.97-.57-.26-1.1-.59-1.62-.93-.01 2.92.01 5.84-.02 ' +
    '8.75-.08 1.4-.54 2.79-1.35 3.94-1.31 1.92-3.58 3.17-5.91 3.21-1.43.08-2.86-.31-4.08-1.03-2.02-1.19-3.44-3.37-3.65-5.71-.02-.5-.03-1-.01-1.49.18-1.9 ' +
    '1.12-3.72 2.58-4.96 1.66-1.44 3.98-2.13 6.15-1.72.02 1.48-.04 2.96-.04 4.44-.99-.32-2.15-.23-3.02.37-.63.41-1.11 ' +
    '1.04-1.36 1.75-.21.51-.15 1.07-.14 1.61.24 1.64 1.82 3.02 3.5 2.87 1.12-.01 2.19-.66 ' +
    '2.77-1.61.19-.33.4-.67.41-1.06.1-1.79.06-3.57.07-5.36.01-4.03-.01-8.05.02-12.07z';

  var ICONS = {
    github:
      '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="' + PATH_GITHUB + '"/></svg>',
    douyin:
      '<svg viewBox="0 0 24 24" aria-hidden="true">' +
      '<g transform="translate(12 12) scale(.88) translate(-12 -12)">' +
      '<path class="dy-cyan" fill="#25F4EE" transform="translate(-.9 .6)" d="' + PATH_NOTE + '"/>' +
      '<path class="dy-red" fill="#FE2C55" transform="translate(.9 -.6)" d="' + PATH_NOTE + '"/>' +
      '<path class="dy-ink" fill="#161823" d="' + PATH_NOTE + '"/>' +
      '</g></svg>'
  };

  /* 默认账号：要换就改这里，或运行时 SocialCard.setLinks([...]) */
  var LINKS = [
    { id: 'douyin', name: '抖音', icon: 'douyin', handle: '王振宇-', copy: '王振宇-', url: '' },
    { id: 'github', name: 'GitHub', icon: 'github', handle: 'wzy3611285766-cell',
      copy: 'wzy3611285766-cell', url: 'https://github.com/wzy3611285766-cell' }
  ];

  var CFG = {
    openUrl: false,
    onCopy: null
  };

  var MOUNTED = [];

  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) {
      return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c];
    });
  }

  function copyText(t, cb) {
    var fallback = function () {
      var ok = false;
      try {
        var ta = doc.createElement('textarea');
        ta.value = t;
        ta.setAttribute('readonly', '');
        ta.style.cssText = 'position:fixed;left:-9999px;top:0;opacity:0';
        doc.body.appendChild(ta);
        ta.select();
        ta.setSelectionRange(0, t.length);
        ok = doc.execCommand('copy');
        doc.body.removeChild(ta);
      } catch (e) { ok = false; }
      if (cb) cb(ok);
    };
    try {
      if (global.navigator.clipboard && global.navigator.clipboard.writeText) {
        global.navigator.clipboard.writeText(t).then(function () { if (cb) cb(true); }, fallback);
        return;
      }
    } catch (e) {}
    fallback();
  }

  function iconOf(it) {
    var ic = it.icon || it.id || '';
    if (ic.charAt(0) === '<') return ic;
    return ICONS[ic] || '';
  }

  function paint(box) {
    var links = box.__scLinks || LINKS;
    var html = '';
    for (var i = 0; i < links.length; i++) {
      var it = links[i];
      var label = (it.name ? it.name + ' · ' : '') + it.handle;
      html += '<button type="button" class="social-item" data-soc="' + i + '" aria-label="' +
        esc(label + '，点击复制账号') + '">' + iconOf(it) +
        '<span class="soc-name">' + esc(it.handle) + '</span>' +
        '<span class="soc-tip">已复制</span></button>';
    }
    box.innerHTML = html;
    var btns = box.querySelectorAll('.social-item');
    for (var j = 0; j < btns.length; j++) bind(btns[j], links[j]);
  }

  function bind(btn, it) {
    btn.onclick = function () {
      if (CFG.openUrl && it.url) {
        global.open(it.url, '_blank', 'noopener');
        return;
      }
      var text = it.copy || it.handle;
      copyText(text, function (ok) {
        if (ok) {
          btn.classList.add('copied');
          clearTimeout(btn.__scT);
          btn.__scT = setTimeout(function () { btn.classList.remove('copied'); }, 1600);
        }
        if (CFG.onCopy) CFG.onCopy(text, ok);
      });
    };
  }

  function mount(target, links) {
    var list = typeof target === 'string' ? doc.querySelectorAll(target) : [target];
    for (var i = 0; i < list.length; i++) {
      var box = list[i];
      if (!box) continue;
      if (links) box.__scLinks = links;
      if (MOUNTED.indexOf(box) < 0) MOUNTED.push(box);
      paint(box);
    }
    return list[0] || null;
  }

  function mountAll() {
    var boxes = doc.querySelectorAll('[data-social-card]');
    for (var i = 0; i < boxes.length; i++) {
      MOUNTED.push(boxes[i]);
      paint(boxes[i]);
    }
    if (!boxes.length) {
      var legacy = doc.getElementById('meSocial');
      if (legacy) mount(legacy);
    }
  }

  function refresh() {
    for (var i = 0; i < MOUNTED.length; i++) paint(MOUNTED[i]);
  }

  global.SocialCard = {
    links: LINKS,
    icons: ICONS,
    config: CFG,
    mount: mount,
    refresh: refresh,
    setLinks: function (arr) { LINKS = arr; global.SocialCard.links = arr; refresh(); return arr; },
    addIcon: function (name, svg) { ICONS[name] = svg; return ICONS; }
  };

  if (doc.readyState === 'loading') {
    doc.addEventListener('DOMContentLoaded', mountAll);
  } else {
    mountAll();
  }
})(window, document);
