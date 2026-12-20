# -*- coding: utf-8 -*-
"""数理斩 2.0 · 无头浏览器自检

把产物复制成临时测试页，注入一段脚本自动跑：
  首页两道 → 单题接龙（全对 / 反序）→ 提示 → 重考 → 斩 + 庆祝
  → 打卡图 → 曲线 / 搜索 / 详情 / 我的
用 Chrome/Edge 的 --dump-dom 取回结果。

用法：python tools/check.py
"""
import os
import re
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, '数理斩2.0.0.html')

CHROME_CANDIDATES = [
    r'C:\Program Files\Google\Chrome\Application\chrome.exe',
    r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe',
    r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
    r'C:\Program Files\Microsoft\Edge\Application\msedge.exe',
]

TEST_JS = r"""
<script>
(function(){
  var LOG=[];
  function L(s){ LOG.push(s); }
  window.addEventListener('error', function(e){ L('JS-ERROR: '+e.message+' @'+e.lineno); });
  var oe=console.error; console.error=function(){ L('CONSOLE-ERROR: '+Array.prototype.join.call(arguments,' ')); oe.apply(console,arguments); };
  var ow=console.warn; console.warn=function(){ var m=Array.prototype.join.call(arguments,' '); if(m.indexOf('数据自检')>=0) L(m); ow.apply(console,arguments); };
  function q(s){ return document.querySelector(s); }
  function qa(s){ return Array.prototype.slice.call(document.querySelectorAll(s)); }
  function T(el){ return el ? (el.textContent||'').trim() : ''; }
  function clickTok(t){
    var b=qa('#pool .tok').filter(function(x){ return x.getAttribute('data-txt')===t || T(x)===t; })[0];
    if(!b){ L('MISS-TOKEN: '+t); return false; }
    b.click(); return true;
  }
  function report(){
    var pre=document.createElement('pre');
    pre.id='TESTOUT';
    pre.textContent=LOG.join('\n');
    document.body.innerHTML='';
    document.body.appendChild(pre);
  }
  function phase1(){
    var all=window.DATA_MATH.concat(window.DATA_PHYSICS);
    var ids={}; var dup=0; var badWhy=0; var min=99;
    all.forEach(function(x){
      if(ids[x.id]) dup++;
      ids[x.id]=1;
      if(x.a.length<min) min=x.a.length;
      if(!x.y || x.y.length!==x.a.length) badWhy++;
    });
    L('data='+window.DATA_MATH.length+'+'+window.DATA_PHYSICS.length);
    L('dup='+dup);
    L('min-steps='+min);
    L('why-mismatch='+badWhy);
    var deepN=0, deepBad=0, deepChars=0, deepSteps=0, deepShort=0;
    all.forEach(function(x){
      if(!x.d || x.d.length!==x.a.length){ deepBad++; return; }
      deepN++;
      x.d.forEach(function(sg){
        if(!sg || !sg.why || !sg.how || !sg.pit){ deepBad++; return; }
        deepSteps++;
        var w=(sg.why||'').length, h=(sg.how||'').length, p=(sg.pit||'').length;
        deepChars += w + h + p;
        if(w<15||h<12||p<12) deepShort++;
      });
    });
    L('deep='+deepN+'/'+all.length);
    L('deep-bad='+deepBad);
    L('deep-short='+deepShort);
    L('deep-avg='+Math.round(deepChars/(deepSteps||1)));
    L('books='+qa('#bookGrid .book').length);
    L('daily-cards='+qa('#dailyList .dcard').length);
    L('toolstrip='+(q('#dailyTool')?1:0));
    L('tool-text='+T(q('#toolToday')).length);
    L('weak-home-hidden='+(q('#btnWeakTopic') && q('#btnWeakTopic').classList.contains('hidden')?1:0));
    L('plan='+T(q('#planNum')));
    var d=window.__SLZ.state().daily;
    L('daily-subj='+((d && d.math && d.math.indexOf('m-')===0 && d.phy && d.phy.indexOf('p-')===0)?'ok':'bad'));
    var set=window.__SLZ.build('today');
    L('today-queue='+set.ids.length);
    L('today-back='+set.back);
    L('today-first='+((set.ids[0]===d.math && set.ids[1]===d.phy)?'ok':'bad'));
    var nb=window.__SLZ.build('newBase');
    L('newbase='+nb.ids.length+'/'+nb.ids.filter(function(x){return x.indexOf('m-')===0;}).length);

    var it=window.DATA_MATH.filter(function(x){ return x.id==='m-alg-01'; })[0];
    window.__SLZ.start(window.__SLZ.build('one','m-alg-01'),'one','m-alg-01');
    L('open='+(q('#study').classList.contains('on')?1:0));
    L('slots='+qa('#chain .step').length+' pool='+qa('#pool .tok').length+' extra='+(qa('#pool .tok').length-qa('#chain .step').length));
    q('#btnFav').click();
    L('fav-on='+(window.__SLZ.state().fav['m-alg-01']?1:0));
    q('#btnFav').click();
    it.a.forEach(function(s){ clickTok(s); });
    setTimeout(phase2, 650);
  }
  function phase2(){
    L('ok-verdict='+q('#verdict').className);
    L('ok-steps='+qa('#detail .deriv li').length);
    L('ok-why='+qa('#detail .why').length);
    L('ok-next='+T(q('#btnNext')));
    L('rec='+JSON.stringify(window.__SLZ.state().per['m-alg-01']));
    /* 今天刚练过的题不该当天回炉 */
    L('back-same-day='+window.__SLZ.build('due').back);
    /* 第三层详解：按钮 → 弹层 → 每步三段 */
    var db=q('#detail .btn-deep');
    L('deep-btn='+(db?1:0));
    if(db){
      db.click();
      L('deep-open='+(q('#mask').classList.contains('on')?1:0));
      L('deep-steps='+qa('#sheetBody .deepone').length);
      L('deep-rows='+qa('#sheetBody .deeprow').length);
      L('deep-first-open='+(q('#sheetBody .deepone[open]')?1:0));
      if(q('#sheetX')) q('#sheetX').click();
    }
    q('#btnNext').click();
    setTimeout(phase3, 320);
  }
  function phase3(){
    L('finish='+(q('.finish')?1:0));
    L('finish-weak-none='+(q('#weakNote')?0:1));
    L('finish-rows='+qa('#stBody .fl-row').length);
    L('finish-row-st='+T(q('#stBody .fl-st')));
    L('punch-btn='+(q('#btnPunch')?1:0));
    q('#btnPunch').click();
    setTimeout(function(){
      var im=q('#sheetBody img');
      L('punch-img='+(im && im.src.indexOf('data:image/png')===0?1:0));
      if(q('#sheetX')) q('#sheetX').click();
      var rndBtn=q('#btnRandom');
      L('random-btn='+(rndBtn?1:0));
      if(rndBtn) rndBtn.click();
      setTimeout(function(){
        var rs=window.__SLZ.session();
        L('random-n='+(rs?rs.ids.length:0));
        L('random-study='+(q('#study').classList.contains('on')?1:0));
        q('#btnClose').click();
        setTimeout(phase4, 220);
      }, 320);
    }, 650);
  }
  function phase4(){
    var it=window.DATA_MATH.filter(function(x){ return x.id==='m-tri-04'; })[0];
    window.__SLZ.start(window.__SLZ.build('one','m-tri-04'),'one','m-tri-04');
    q('#btnHint').click();
    q('#btnHint').click();
    it.a.slice().reverse().forEach(function(s){ clickTok(s); });
    setTimeout(phase5, 650);
  }
  function phase5(){
    L('bad-verdict='+q('#verdict').className);
    L('bad-break='+(q('#detail .break')?1:0));
    L('bad-steps='+qa('#detail .deriv li').length);
    L('requeue='+window.__SLZ.session().order.length);
    q('#btnNext').click();
    setTimeout(phase6, 320);
  }
  function phase6(){
    L('retry-empty='+qa('#chain .step.empty').length);
    L('retry-pool='+qa('#pool .tok').length);
    L('retry-hint='+T(q('#btnHint')));
    L('retry-hintbox='+(q('#hintBox').classList.contains('hidden')?1:0));
    L('retry-tag='+T(q('#stBody .qtag.retry')));
    window.__SLZ.start(window.__SLZ.build('one','m-fn-01'),'one','m-fn-01');
    q('#btnHint').click();
    L('hint-why='+(q('#hintBox') && !q('#hintBox').classList.contains('hidden')?1:0));
    L('hint-why-text='+(T(q('#hintBox')).indexOf('依据')>=0?1:0));
    L('hint-first='+window.__SLZ.session().hintCount);
    L('hint-highlight-1='+(q('#pool .tok.hint')?1:0));
    q('#btnHint').click();
    L('hint='+(q('#pool .tok.hint')?1:0));
    L('hint-count='+window.__SLZ.session().hintCount);
    q('#btnHint').click();
    L('hint-cap='+window.__SLZ.session().hintCount);
    q('#btnClose').click();

    /* 坐标数量积与定义数量积是并列支路：先定义、后坐标也应当算对 */
    var it3=window.DATA_MATH.filter(function(x){ return x.id==='m-tri-01'; })[0];
    window.__SLZ.start(window.__SLZ.build('one','m-tri-01'),'one','m-tri-01');
    [0,2,1,3].forEach(function(k){ clickTok(it3.a[k]); });
    L('vec-tags='+qa('#chain .vec').length);
    L('vec-raw='+(T(q('#chain')).indexOf('→')<0?1:0));
    /* 向量箭头几何回归：按 1em 字形盒定位，横线与箭头中心对齐，不随行高悬浮 */
    var _vEl=q('#chain .vec');
    if(_vEl){
      var _vFs=parseFloat(getComputedStyle(_vEl).fontSize)||1;
      var _vB=getComputedStyle(_vEl,'::before'), _vA=getComputedStyle(_vEl,'::after');
      var _vT=parseFloat(_vB.top)||0, _vH=parseFloat(_vB.height)||0;
      var _vAT=parseFloat(_vA.top)||0, _vAB=parseFloat(_vA.borderTopWidth)||0;
      L('vec-box-h='+(_vEl.getBoundingClientRect().height/_vFs).toFixed(2));
      L('vec-line-top='+(-_vT/_vFs).toFixed(2));
      L('vec-line-h='+(_vH/_vFs).toFixed(2));
      L('vec-arrow-top='+(-_vAT/_vFs).toFixed(2));
      L('vec-arrow-by='+(_vAB/_vFs).toFixed(2));
      L('vec-line-mid='+((_vT+_vH/2)/_vFs).toFixed(2));
      L('vec-arrow-mid='+((_vAT+_vAB)/_vFs).toFixed(2));
    } else {
      L('vec-miss=1');
    }
    setTimeout(phase6b, 650);
  }
  function phase6b(){
    L('alt-verdict='+q('#verdict').className);
    L('alt-steps='+qa('#detail .deriv li').length);
    L('detail-vec='+qa('#detail .vec').length);
    L('detail-raw='+(T(q('#detail')).indexOf('→')<0?1:0));
    q('#btnClose').click();

    var sy=window.DATA_MATH.filter(function(x){ return x.id==='m-syn-01'; })[0];
    window.__SLZ.start(window.__SLZ.build('one','m-syn-01'),'one','m-syn-01');
    L('syn-toolpre='+qa('.toolpre span').length);
    sy.a.forEach(function(s){ clickTok(s); });
    setTimeout(phase6c, 650);
  }
  function phase6c(){
    L('syn-verdict='+q('#verdict').className);
    L('syn-steps='+qa('#detail .deriv li').length);
    L('syn-utags='+qa('#detail .utag').length);
    L('syn-toolbox='+(q('#detail .toolbox')?1:0));
    L('syn-tools='+qa('#detail .toolrow').length);
    q('#btnClose').click();

    /* 工具分工里的向量也要走头顶箭头，不能残留 →AB */
    var sy7=window.DATA_MATH.filter(function(x){ return x.id==='m-syn-07'; })[0];
    window.__SLZ.start(window.__SLZ.build('one','m-syn-07'),'one','m-syn-07');
    sy7.a.forEach(function(s){ clickTok(s); });
    setTimeout(phase6d, 650);
  }
  function phase6d(){
    L('tool-verdict='+q('#verdict').className);
    L('tool-vec='+qa('#detail .toolbox .vec').length);
    L('tool-raw='+(T(q('#detail .toolbox')).indexOf('→')<0?1:0));
    q('#btnClose').click();

    var d=window.__SLZ.state().daily;
    window.__SLZ.start(window.__SLZ.build('one',d.math),'one',d.math);
    q('#btnChop').click();
    setTimeout(function(){
      L('chop-box='+window.__SLZ.state().per[d.math].b);
      window.__SLZ.start(window.__SLZ.build('one',d.phy),'one',d.phy);
      q('#btnChop').click();
      setTimeout(function(){
        L('chop-box2='+window.__SLZ.state().per[d.phy].b);
        L('celebrate='+(q('#celebrate').classList.contains('on')?1:0));
        q('#btnClose').click();
        var tb=q('#btnToday');
        L('today-label='+T(tb));
        if(tb) tb.click();
        L('review-sheet='+(q('#mask').classList.contains('on')?1:0));
        L('review-go='+(q('#reviewAgain')?1:0));
        L('review-blocks='+qa('#sheetBody .drv').length);
        if(q('#sheetX')) q('#sheetX').click();
        setTimeout(phase7, 220);
      }, 950);
    }, 950);
  }
  function phase7(){
    /* 固定近 14 天数据：本 7 天共 5 道（新推 3 / 复习 2），前 7 天 4 道；活跃 2 天 */
    var _tW=Math.floor((Date.now()-new Date(2020,0,1).getTime())/86400000);
    var _stW=window.__SLZ.state();
    _stW.stat.hist={}; _stW.stat.newByDay={}; _stW.stat.revByDay={};
    _stW.stat.hist[_tW-1]=3; _stW.stat.newByDay[_tW-1]=2; _stW.stat.revByDay[_tW-1]=1;
    _stW.stat.hist[_tW-3]=2; _stW.stat.newByDay[_tW-3]=1; _stW.stat.revByDay[_tW-3]=1;
    _stW.stat.hist[_tW-8]=4; _stW.stat.newByDay[_tW-8]=1; _stW.stat.revByDay[_tW-8]=3;
    _stW.stat.days=[_tW-9,_tW-2,_tW];
    document.querySelector('[data-tab="curve"]').click();
    L('curve='+(q('#pg-curve').classList.contains('on')?1:0));
    L('bars='+qa('#bookBars .bar-row').length);
    L('week-count='+T(q('#wdCount')));
    L('week-mix='+T(q('#wdMix')));
    L('week-days='+T(q('#wdDays')));
    L('week-trend='+T(q('#wdTrend')));
    L('week-next='+T(q('#wdNextText')));
    L('week-next-btn='+T(q('#wdNext')));
    var _wdN=q('#wdNext'); if(_wdN) _wdN.click();
    L('week-next-open='+(q('#study').classList.contains('on')?1:0));
    L('week-next-title='+T(q('#stTitle')));
    L('week-next-count='+T(q('#stNum')));
    q('#btnClose').click();
    /* 周报图：点「保存周报图」打开弹层，预览必须是 PNG，并带保存按钮 */
    L('week-report-btn='+T(q('#wdReport')));
    var _wr=q('#wdReport'); if(_wr) _wr.click();
    var _wrImg=q('#sheetBody img');
    L('week-report-open='+(q('#mask').classList.contains('on')?1:0));
    L('week-report-img='+(_wrImg && _wrImg.src.indexOf('data:image/png')===0?1:0));
    L('week-report-alt='+(_wrImg?_wrImg.getAttribute('alt'):'MISS'));
    L('week-save='+(q('#weekSave')?1:0));
    if(q('#sheetX')) q('#sheetX').click();
    var barRow=q('#bookBars .bar-row');
    if(barRow) barRow.click();
    L('curve-book-open='+(q('#mask').classList.contains('on')?1:0));
    L('curve-book-title='+T(q('#sheetBody h3')));
    L('curve-book-start='+(q('#sheetStart')?1:0));
    if(q('#sheetX')) q('#sheetX').click();
    L('curve-book-closed='+(q('#mask').classList.contains('on')?0:1));
    L('break-rows='+qa('#breakBox .break-row').length);
    L('break-name='+T(q('#breakBox .break-name')));
    L('break-cap='+T(q('#breakCap')));
    L('break-meta='+T(q('#breakBox .break-meta')));
    var _weakSet=window.__SLZ.build('weak',{key:'三角函数'});
    L('weak-set='+_weakSet.ids.length);
    L('weak-first='+(_weakSet.ids[0]||'MISS'));
    L('weak-title='+_weakSet.title);
    var brow=q('#breakBox .break-row');
    if(brow) brow.click();
    L('break-open='+(q('#study').classList.contains('on')?1:0));
    L('break-title='+T(q('#stTitle')));
    if(q('#btnClose')) q('#btnClose').click();
    document.querySelector('[data-tab="list"]').click();
    var s=q('#searchInput');
    s.value='导数';
    s.dispatchEvent(new Event('input'));
    setTimeout(function(){
      L('search-rows='+qa('#itemList .row').length);
      var row=q('#itemList .row');
      if(row) row.click();
      setTimeout(function(){
        L('sheet='+(q('#mask').classList.contains('on')?1:0));
        L('sheet-steps='+qa('#sheetBody .deriv li').length);
        L('sheet-why='+qa('#sheetBody .why').length);
        if(q('#sheetX')) q('#sheetX').click();
        document.querySelector('[data-tab="me"]').click();
        setTimeout(function(){
          L('me-total='+T(q('#meTotal')));
          L('heat-cells='+qa('#heatGrid .heat-cell').length);
          L('heat-today='+(q('#heatGrid .heat-cell.today')?1:0));
          L('heat-cap='+(T(q('#heatCap')).indexOf('天有推导')>=0?1:0));
          var fwb=q('#btnFrameworkMe');
          if(fwb) fwb.click();
          L('fw-sheet='+(q('#mask').classList.contains('on')?1:0));
          L('fw-rows='+qa('#sheetBody .fw-list > div').length);
          L('fw-go='+(q('#fwGo')?1:0));
          if(q('#sheetX')) q('#sheetX').click();
          var tc=q('#dailyTool');
          if(tc) tc.click();
          L('tool-sheet='+(q('#mask').classList.contains('on')?1:0));
          L('tool-ex='+(q('#toolGo')?1:0));
          if(q('#sheetX')) q('#sheetX').click();
          L('social-items='+qa('.me-social .social-item').length);
          L('social-svg='+qa('.me-social .social-item svg').length);
          L('social-douyin='+(T(q('.me-social')).indexOf('王振宇-')>=0?1:0));
          L('social-github='+(T(q('.me-social')).indexOf('wzy3611285766-cell')>=0?1:0));
          L('watermark='+T(q('#wm')));

          /* 模拟“昨天新学、今天到期”：应该出现在待复习、今日队列里 */
          var st=window.__SLZ.state();
          var now=Math.floor((Date.now()-new Date(2020,0,1).getTime())/86400000);
          var cand=['m-tri-02','m-tri-03','m-tri-05','m-tri-06'];
          var dueId=cand.filter(function(x){ return x!==st.daily.math && x!==st.daily.phy; })[0];
          st.per[dueId]={b:1,n:now,r:1,w:0,f:now-1};
          document.querySelector('[data-tab="home"]').click();
          L('home-hot-clean='+(T(q('#qDueNum')).indexOf('最近常错')<0?1:0));
          L('due-hero='+T(q('#revToday')));
          L('due-done='+T(q('#revDone')));
          L('due-btn='+T(q('#btnToday')));
          L('due-link='+(q('#btnReviewToday') && !q('#btnReviewToday').classList.contains('hidden')?1:0));
          L('weak-btn='+(q('#btnWeakTopic') && !q('#btnWeakTopic').classList.contains('hidden')?1:0));
          L('weak-btn-text='+T(q('#btnWeakTopic')));
          var _wb=q('#btnWeakTopic'); if(_wb) _wb.click();
          L('weak-open='+(q('#study').classList.contains('on')?1:0));
          L('weak-open-title='+T(q('#stTitle')));
          L('weak-open-count='+T(q('#stNum')));
          q('#btnClose').click();
          var ts=window.__SLZ.build('today');
          L('due-in-today='+(ts.ids.indexOf(dueId)>=0?1:0));
          L('due-title='+ts.title);
          q('#btnToday').click();
          L('due-open='+(q('#study').classList.contains('on')?1:0));
          L('due-tag='+(T(q('#stBody .qmeta')).indexOf('昨日复习')>=0?1:0));
          q('#btnClose').click();

          /* 最近常错：近期有错误记忆的题应亮「最近常错」，干净题不亮 */
          var hotId='m-alg-01', cleanId='m-tri-04';
          var st2=window.__SLZ.state();
          st2.per[hotId]={b:2,n:now-5,r:1,w:3,e:2,ed:now};
          st2.per[cleanId]={b:2,n:now-5,r:3,w:0,e:0,ed:now-20};
          window.__SLZ.start(window.__SLZ.build('one',hotId),'one',hotId);
          L('hot-tag='+(T(q('#stBody .qmeta')).indexOf('最近常错')>=0?1:0));
          q('#btnClose').click();
          window.__SLZ.start(window.__SLZ.build('one',cleanId),'one',cleanId);
          L('clean-tag='+(T(q('#stBody .qmeta')).indexOf('最近常错')>=0?1:0));
          q('#btnClose').click();
          document.querySelector('[data-tab="home"]').click();
          L('home-hot='+(T(q('#qDueNum')).indexOf('最近常错 1 道')>=0?1:0));
          L('weak-btn-text2='+T(q('#btnWeakTopic')));

          /* 窄屏 360：长汇总文案不能把「道」挤成孤字（text-wrap:pretty 回归） */
          var extra=window.DATA_MATH.filter(function(x){
            return x.id!==st2.daily.math && x.id!==st2.daily.phy;
          }).slice(0,4);
          extra.forEach(function(x){
            st2.per[x.id]={b:2,n:now,r:1,w:0,f:now-1,e:3,ed:now};
          });
          document.querySelector('[data-tab="home"]').click();
          var appEl=q('#app');
          var ow=appEl.style.width, om=appEl.style.maxWidth, og=appEl.style.margin;
          appEl.style.width='360px'; appEl.style.maxWidth='360px'; appEl.style.margin='0';
          var nEl=q('#qDueNum');
          void appEl.offsetWidth;
          var lts=[], cur='', ltop=null, tn=nEl.firstChild;
          if(tn && tn.nodeType===3){
            var ss=tn.textContent;
            for(var ci=0;ci<ss.length;ci++){
              var rr=document.createRange();
              rr.setStart(tn,ci); rr.setEnd(tn,ci+1);
              var rct=rr.getBoundingClientRect();
              if(ltop===null) ltop=rct.top;
              if(Math.abs(rct.top-ltop)>1){ lts.push(cur); cur=''; ltop=rct.top; }
              cur+=ss[ci];
            }
            if(cur) lts.push(cur);
          }
          L('narrow-lines='+lts.length);
          L('narrow-orphan='+lts.filter(function(s){ return s.trim().length===1; }).length);
          L('narrow-clip='+(nEl.scrollWidth>nEl.clientWidth+1?1:0));
          L('narrow-overflow='+(appEl.scrollWidth>appEl.clientWidth+1?1:0));
          appEl.style.width=ow; appEl.style.maxWidth=om; appEl.style.margin=og;

          /* 亮/暗主题对比度回归：关键文本不得低于 WCAG AA 4.5 */
          (function themeContrast(){
            function _rgba(c){c=(c||'').trim();if(!c)return null;if(c==='transparent'||c.indexOf('rgba(0, 0, 0, 0)')===0||c.indexOf('rgba(0,0,0,0)')===0)return [0,0,0,0];if(c.charAt(0)==='#'){var h=c.slice(1);if(h.length===3)h=h.split('').map(function(x){return x+x}).join('');return [parseInt(h.slice(0,2),16),parseInt(h.slice(2,4),16),parseInt(h.slice(4,6),16),1];}var m=c.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)(?:,\s*([\d.]+))?\)/);return m?[+m[1],+m[2],+m[3],m[4]===undefined?1:+m[4]]:null;}
            function _over(fg,bg){var a=fg[3];return[Math.round(fg[0]*a+bg[0]*(1-a)),Math.round(fg[1]*a+bg[1]*(1-a)),Math.round(fg[2]*a+bg[2]*(1-a)),1];}
            function _effBg(el){var chain=[];var n=el;while(n){chain.unshift(n);n=n.parentElement;}var cur=[0,0,0,0];for(var i=0;i<chain.length;i++){var b=_rgba(getComputedStyle(chain[i]).backgroundColor);if(b)cur=_over(b,cur);}return cur;}
            function _lk(r){r/=255;return r<=0.03928?r/12.92:Math.pow((r+0.055)/1.055,2.4);}
            function _ct(a,b){var L1=0.2126*_lk(a[0])+0.7152*_lk(a[1])+0.0722*_lk(a[2]),L2=0.2126*_lk(b[0])+0.7152*_lk(b[1])+0.0722*_lk(b[2]);return (Math.max(L1,L2)+0.05)/(Math.min(L1,L2)+0.05);}
            var ctSels=['.qtag','.qtag.hot','.qtag.review','.qtag.retry','.qtag.lab','.card-h','.card-d','#qDueNum','#qWrongNum','#qNewNum','#qFavNum','.subj','.subj-meta','.book-name','.book-meta','.heat-cell','.tab','.tab.on','mark','.deep .how','.deep .why','.deep .pit','.deeprow b','.ans-t','.step-num','.why-label','#wdCount','#wdMix','#wdDays','#wdTrend','#wdNextText','#wdNext','#wdReport'];
            function _scan(){
              var min=99,cnt=0,bad=[];
              document.querySelectorAll(ctSels.join(',')).forEach(function(el){
                var t=(el.textContent||'').replace(/\s+/g,' ').trim(); if(!t) return;
                var bgs=getComputedStyle(el).backgroundColor; if(bgs.indexOf('gradient')>=0) return;
                var fgRaw=_rgba(getComputedStyle(el).color),bg=_effBg(el); if(!fgRaw||!bg) return;
                var fg=fgRaw[3]<1?_over(fgRaw,bg):fgRaw;
                var cr=_ct(fg,bg); cnt++; if(cr<min) min=cr;
                if(cr<4.5) bad.push(el.tagName.toLowerCase()+'.'+(el.className||'').toString().trim().replace(/\s+/g,'.')+'|'+getComputedStyle(el).color+'|rgb('+bg[0]+','+bg[1]+','+bg[2]+')');
              });
              return {min:min,cnt:cnt,bad:bad};
            }
            function _crOf(sel){
              var el=q(sel); if(!el) return 0;
              var fgRaw=_rgba(getComputedStyle(el).color),bg=_effBg(el); if(!fgRaw||!bg) return 0;
              var fg=fgRaw[3]<1?_over(fgRaw,bg):fgRaw;
              return _ct(fg,bg);
            }
            window.__SLZ.start(window.__SLZ.build('one','m-alg-01'),'one','m-alg-01');
            setTimeout(function(){
              var _db=q('.deep-btn'); if(_db) _db.click();
              setTimeout(function(){
                /* 先量亮色（默认主题），再切暗色，选择器与算法完全一致 */
                var lt=_scan();
                L('lt-tab-on='+_crOf('.tab.on').toFixed(2));
                L('lt-contrast-min='+lt.min.toFixed(2));
                L('lt-contrast-count='+lt.cnt);
                L('lt-contrast-bad='+lt.bad.length);
                if(lt.bad.length) L('lt-contrast-bad-el='+lt.bad.join('; '));
                document.documentElement.setAttribute('data-theme','dark');
                void document.documentElement.offsetWidth;
                /* 暗色主题对比度回归：关键文本在暗色下不得低于 WCAG AA 4.5 */
                var dk=_scan();
                /* 暗色激活底栏对比度（主导航激活态必须可读） */
                L('dk-tab-on='+_crOf('.tab.on').toFixed(2));
                L('dk-contrast-min='+dk.min.toFixed(2));
                L('dk-contrast-count='+dk.cnt);
                L('dk-contrast-bad='+dk.bad.length);
                if(dk.bad.length) L('dk-contrast-bad-el='+dk.bad.slice(0,12).join(','));
                if(q('#btnClose')) q('#btnClose').click();
                document.documentElement.setAttribute('data-theme','light');
                void document.documentElement.offsetWidth;
                /* 实验/重考标签回归：反序制造断链 → 进入重考位，真实渲染 .qtag.lab / .qtag.retry */
                var allItems=window.DATA_MATH.concat(window.DATA_PHYSICS);
                var labIt=allItems.filter(function(x){ return x.b==='exp'; })[0];
                if(!labIt){
                  L('TAG-MISS: 题库里找不到实验题');
                  L('foot='+(T(q('#footCount')).indexOf('道')>=0?1:0));
                  L('theme='+document.documentElement.getAttribute('data-theme'));
                  report();
                  return;
                }
                var labId=labIt.id;
                window.__SLZ.start(window.__SLZ.build('one',labId),'one',labId);
                setTimeout(function(){
                  labIt.a.slice().reverse().forEach(function(s){ clickTok(s); });
                  setTimeout(function(){
                    L('tag-verdict='+q('#verdict').className);
                    q('#btnNext').click();
                    setTimeout(function(){
                      var ltLabT=T(q('#stBody .qtag.lab')), ltRetT=T(q('#stBody .qtag.retry'));
                      L('tag-lab-text='+(ltLabT||'MISS'));
                      L('tag-retry-text='+(ltRetT||'MISS'));
                      if(!ltLabT||!ltRetT) L('TAG-MISS: 实验/重考标签没有真实渲染');
                      L('lt-tag-lab='+_crOf('#stBody .qtag.lab').toFixed(2));
                      L('lt-tag-retry='+_crOf('#stBody .qtag.retry').toFixed(2));
                      document.documentElement.setAttribute('data-theme','dark');
                      void document.documentElement.offsetWidth;
                      L('dk-tag-lab='+_crOf('#stBody .qtag.lab').toFixed(2));
                      L('dk-tag-retry='+_crOf('#stBody .qtag.retry').toFixed(2));
                      document.documentElement.setAttribute('data-theme','light');
                      void document.documentElement.offsetWidth;
                      /* 琥珀色小字回归：首页链接 / 提示框依据标题 / 我的设置值 */
                      if(q('#btnClose')) q('#btnClose').click();
                      L('linkbtn-text='+T(q('#btnFramework')));
                      L('lt-linkbtn='+_crOf('#btnFramework').toFixed(2));
                      document.documentElement.setAttribute('data-theme','dark');
                      void document.documentElement.offsetWidth;
                      L('dk-linkbtn='+_crOf('#btnFramework').toFixed(2));
                      document.documentElement.setAttribute('data-theme','light');
                      void document.documentElement.offsetWidth;
                      /* 首页快捷卡片图标回归（非文本图形 WCAG 1.4.11 ≥3:1，金色图标目标 ≥4.5） */
                      L('ico-gold-text='+(T(q('.qcard-ico.tint-gold'))||'MISS'));
                      L('ico-blue-text='+(T(q('.qcard-ico.tint-blue'))||'MISS'));
                      L('ico-red-text='+(T(q('.qcard-ico.tint-red'))||'MISS'));
                      if(!T(q('.qcard-ico.tint-gold'))||!T(q('.qcard-ico.tint-blue'))||!T(q('.qcard-ico.tint-red'))) L('TAG-MISS: 首页快捷卡片图标没有真实渲染');
                      L('lt-ico-gold='+_crOf('.qcard-ico.tint-gold').toFixed(2));
                      L('lt-ico-blue='+_crOf('.qcard-ico.tint-blue').toFixed(2));
                      L('lt-ico-red='+_crOf('.qcard-ico.tint-red').toFixed(2));
                      document.documentElement.setAttribute('data-theme','dark');
                      void document.documentElement.offsetWidth;
                      L('dk-ico-gold='+_crOf('.qcard-ico.tint-gold').toFixed(2));
                      L('dk-ico-blue='+_crOf('.qcard-ico.tint-blue').toFixed(2));
                      L('dk-ico-red='+_crOf('.qcard-ico.tint-red').toFixed(2));
                      document.documentElement.setAttribute('data-theme','light');
                      void document.documentElement.offsetWidth;
                      window.__SLZ.start(window.__SLZ.build('one','m-alg-01'),'one','m-alg-01');
                      q('#btnHint').click();
                      setTimeout(function(){
                        L('hint-b-text='+T(q('#hintBox b')));
                        L('lt-hint-b='+_crOf('#hintBox b').toFixed(2));
                        document.documentElement.setAttribute('data-theme','dark');
                        void document.documentElement.offsetWidth;
                        L('dk-hint-b='+_crOf('#hintBox b').toFixed(2));
                        document.documentElement.setAttribute('data-theme','light');
                        void document.documentElement.offsetWidth;
                        if(q('#btnClose')) q('#btnClose').click();
                        /* 人为置今日 1 次推导，让「今日」格稳定落在低活动档 l1 today */
                        var _heatDay=Math.floor((Date.now()-new Date(2020,0,1).getTime())/86400000);
                        var _heatSt=window.__SLZ.state();
                        _heatSt.stat.newByDay[_heatDay]=1;
                        _heatSt.stat.revByDay[_heatDay]=0;
                        var _meTab=q('[data-tab="me"]'); if(_meTab) _meTab.click();
                        setTimeout(function(){
                          L('setrow-v-text='+T(q('.setrow-v')));
                          L('lt-setrow-v='+_crOf('.setrow-v').toFixed(2));
                          document.documentElement.setAttribute('data-theme','dark');
                          void document.documentElement.offsetWidth;
                        L('dk-setrow-v='+_crOf('.setrow-v').toFixed(2));
                        document.documentElement.setAttribute('data-theme','light');
                        void document.documentElement.offsetWidth;
                        /* 热力图今日格回归：暗色低活动档（l1）日期数字不得低于 4.5 */
                        var _heatCell=q('#heatGrid .heat-cell.today');
                        L('heat-today-cls='+(_heatCell?_heatCell.className:'MISS'));
                        L('heat-today-text='+(_heatCell?T(_heatCell):'MISS'));
                        L('lt-heat-today='+_crOf('#heatGrid .heat-cell.today').toFixed(2));
                        document.documentElement.setAttribute('data-theme','dark');
                        void document.documentElement.offsetWidth;
                        L('dk-heat-today='+_crOf('#heatGrid .heat-cell.today').toFixed(2));
                        document.documentElement.setAttribute('data-theme','light');
                        void document.documentElement.offsetWidth;
                        /* 步骤圆点回归：正确链（✓）与断链（✕）的圆点符号双主题不得低于 4.5 */
                        var _algIt=window.DATA_MATH.filter(function(x){ return x.id==='m-alg-01'; })[0];
                        window.__SLZ.start(window.__SLZ.build('one','m-alg-01'),'one','m-alg-01');
                        setTimeout(function(){
                          _algIt.a.forEach(function(s){ clickTok(s); });
                          setTimeout(function(){
                            var _okDot=q('#chain .step.ok .dot');
                            L('step-ok-text='+(_okDot?T(_okDot):'MISS'));
                            L('lt-step-ok-dot='+_crOf('#chain .step.ok .dot').toFixed(2));
                            document.documentElement.setAttribute('data-theme','dark');
                            void document.documentElement.offsetWidth;
                            L('dk-step-ok-dot='+_crOf('#chain .step.ok .dot').toFixed(2));
                            document.documentElement.setAttribute('data-theme','light');
                            void document.documentElement.offsetWidth;
                            /* 作答结果条图标回归：✓ / ✕ 在暗色圆底上不得低于 4.5 */
                            var _okSym=q('#verdict.ok .ic span');
                            L('verdict-ok-text='+(_okSym?T(_okSym):'MISS'));
                            L('lt-verdict-ok='+_crOf('#verdict.ok .ic span').toFixed(2));
                            document.documentElement.setAttribute('data-theme','dark');
                            void document.documentElement.offsetWidth;
                            L('dk-verdict-ok='+_crOf('#verdict.ok .ic span').toFixed(2));
                            document.documentElement.setAttribute('data-theme','light');
                            void document.documentElement.offsetWidth;
                            /* 详解弹层回归：亮色「怎么变」标签与暗色展开步骤序号不得低于 4.5 */
                            var _deepBtn=q('#detail .btn-deep');
                            if(_deepBtn) _deepBtn.click();
                            var _howB=q('#sheetBody .deeprow.how b');
                            var _openI=q('#sheetBody .deepone[open] summary i');
                            L('deep-how-text='+(_howB?T(_howB):'MISS'));
                            L('deep-open-text='+(_openI?T(_openI):'MISS'));
                            L('lt-deep-how-b='+_crOf('#sheetBody .deeprow.how b').toFixed(2));
                            L('lt-deep-open-i='+_crOf('#sheetBody .deepone[open] summary i').toFixed(2));
                            document.documentElement.setAttribute('data-theme','dark');
                            void document.documentElement.offsetWidth;
                            L('dk-deep-how-b='+_crOf('#sheetBody .deeprow.how b').toFixed(2));
                            L('dk-deep-open-i='+_crOf('#sheetBody .deepone[open] summary i').toFixed(2));
                            document.documentElement.setAttribute('data-theme','light');
                            void document.documentElement.offsetWidth;
                            /* 详解「展开全部 / 收起全部」回归：真实点击切换所有步骤并同步按钮 */
                            var _dt=q('#deepToggle');
                            L('deep-toggle-text='+(_dt?T(_dt):'MISS'));
                            L('deep-toggle-before='+qa('#sheetBody .deepone[open]').length);
                            L('lt-deep-toggle='+_crOf('#deepToggle').toFixed(2));
                            document.documentElement.setAttribute('data-theme','dark');
                            void document.documentElement.offsetWidth;
                            L('dk-deep-toggle='+_crOf('#deepToggle').toFixed(2));
                            document.documentElement.setAttribute('data-theme','light');
                            void document.documentElement.offsetWidth;
                            if(_dt) _dt.click();
                            L('deep-toggle-after-open='+qa('#sheetBody .deepone[open]').length);
                            L('deep-toggle-text-open='+T(q('#deepToggle')));
                            L('deep-toggle-aria='+(q('#deepToggle')?q('#deepToggle').getAttribute('aria-expanded'):'MISS'));
                            if(_dt) _dt.click();
                            L('deep-toggle-after-close='+qa('#sheetBody .deepone[open]').length);
                            L('deep-toggle-text-close='+T(q('#deepToggle')));
                            if(q('#sheetX')) q('#sheetX').click();
                            if(q('#btnClose')) q('#btnClose').click();
                            var _triIt=window.DATA_MATH.filter(function(x){ return x.id==='m-tri-04'; })[0];
                            window.__SLZ.start(window.__SLZ.build('one','m-tri-04'),'one','m-tri-04');
                            setTimeout(function(){
                              _triIt.a.slice().reverse().forEach(function(s){ clickTok(s); });
                              setTimeout(function(){
                                var _badDot=q('#chain .step.bad .dot');
                                L('step-bad-text='+(_badDot?T(_badDot):'MISS'));
                                L('lt-step-bad-dot='+_crOf('#chain .step.bad .dot').toFixed(2));
                                document.documentElement.setAttribute('data-theme','dark');
                                void document.documentElement.offsetWidth;
                                L('dk-step-bad-dot='+_crOf('#chain .step.bad .dot').toFixed(2));
                                document.documentElement.setAttribute('data-theme','light');
                                void document.documentElement.offsetWidth;
                                var _badSym=q('#verdict.bad .ic span');
                                L('verdict-bad-text='+(_badSym?T(_badSym):'MISS'));
                                L('lt-verdict-bad='+_crOf('#verdict.bad .ic span').toFixed(2));
                                document.documentElement.setAttribute('data-theme','dark');
                                void document.documentElement.offsetWidth;
                                L('dk-verdict-bad='+_crOf('#verdict.bad .ic span').toFixed(2));
                                document.documentElement.setAttribute('data-theme','light');
                                void document.documentElement.offsetWidth;
                                if(q('#btnClose')) q('#btnClose').click();
                                var _homeTab=q('[data-tab="home"]'); if(_homeTab) _homeTab.click();
                                /* 收藏快捷卡图标回归：★ 在浅琥珀底上双主题不得低于 4.5 */
                                var _favIco=q('#qFav .qcard-ico');
                                L('qcard-ico-text='+(_favIco?T(_favIco):'MISS'));
                                L('lt-qcard-ico='+_crOf('#qFav .qcard-ico').toFixed(2));
                                document.documentElement.setAttribute('data-theme','dark');
                                void document.documentElement.offsetWidth;
                                L('dk-qcard-ico='+_crOf('#qFav .qcard-ico').toFixed(2));
                                document.documentElement.setAttribute('data-theme','light');
                                void document.documentElement.offsetWidth;
                                /* 弱项组结算复盘回归：带 1 道练对，另一道仍待重推 → 标出拿下与剩余 */
                                var _wNow=Math.floor((Date.now()-new Date(2020,0,1).getTime())/86400000);
                                var _wSt=window.__SLZ.state();
                                _wSt.stat.breakBy['三角函数']=1;
                                _wSt.per['m-tri-04']={b:1,n:_wNow,r:0,w:1,f:_wNow};
                                _wSt.per['m-tri-05']={b:1,n:_wNow,r:0,w:1,f:_wNow};
                                var _wSet=window.__SLZ.build('weak',{key:'三角函数',n:1});
                                L('weak-finish-set='+_wSet.ids.length);
                                window.__SLZ.start(_wSet,'weak',{key:'三角函数',n:1});
                                var _wIt=window.DATA_MATH.filter(function(x){ return x.id==='m-tri-04'; })[0];
                                _wIt.a.forEach(function(s){ clickTok(s); });
                                var _wNext=q('#btnNext'); if(_wNext) _wNext.click();
                                L('weak-finish='+(T(q('.finish .cap'))==='本轮完成'?1:0));
                                L('weak-note='+T(q('#weakNote')));
                                L('lt-weak-note='+_crOf('#weakNote').toFixed(2));
                                document.documentElement.setAttribute('data-theme','dark');
                                void document.documentElement.offsetWidth;
                                L('dk-weak-note='+_crOf('#weakNote').toFixed(2));
                                document.documentElement.setAttribute('data-theme','light');
                                void document.documentElement.offsetWidth;
                                L('foot='+(T(q('#footCount')).indexOf('道')>=0?1:0));
                                L('theme='+document.documentElement.getAttribute('data-theme'));
                                report();
                              },650);
                            },260);
                          },650);
                        },260);
                      },260);
                      },200);
                    },320);
                  },620);
                },260);
              },260);
            },260);
          })();
        }, 220);
      }, 260);
    }, 320);
  }
  setTimeout(phase1, 300);
})();
</script>
"""


BAD_WORDS = ['显然', '易得', '同理可得', '不难看出', '众所周知', '化简得', '整理得']


def copy_lint():
    """详解文案检查：只扫三段正文，不扫文件头注释里的示例。"""
    src = os.path.join(ROOT, 'src', '07-data-deep.js')
    try:
        with open(src, 'r', encoding='utf-8') as f:
            text = f.read()
    except IOError:
        return []
    hits = []
    for m in re.finditer(r"(?:why|how|pit): '((?:[^'\\]|\\.)*)'", text):
        s = m.group(1)
        for w in BAD_WORDS:
            if w in s:
                hits.append((w, s[:18]))
    return hits


def find_browser():
    for p in CHROME_CANDIDATES:
        if os.path.exists(p):
            return p
    return None


def main():
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass
    if not os.path.exists(SRC):
        print('[check] 缺少产物，先运行 python tools/build.py')
        return 2
    with open(SRC, 'r', encoding='utf-8') as f:
        html = f.read()
    html = html.replace('</body>', TEST_JS + '\n</body>')
    tmpdir = tempfile.mkdtemp(prefix='slz_check_')
    page = os.path.join(tmpdir, 'test.html')
    with open(page, 'w', encoding='utf-8') as f:
        f.write(html)

    browser = find_browser()
    if not browser:
        print('[check] 没找到 Chrome/Edge')
        return 2

    cmd = [
        browser,
        '--headless=new',
        '--disable-gpu',
        '--no-first-run',
        '--no-default-browser-check',
        '--user-data-dir=' + os.path.join(tmpdir, 'profile'),
        '--virtual-time-budget=16000',
        '--dump-dom',
        'file:///' + page.replace('\\', '/'),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8', errors='replace')
    dom = r.stdout
    m = re.search(r'<pre id="TESTOUT">(.*?)</pre>', dom, re.S)
    if not m:
        print('[check] 没拿到测试结果，可能是脚本崩溃')
        print((r.stderr or '')[-1500:])
        print('临时页面：', page)
        return 1
    out = m.group(1)
    print(out)

    bad = [ln for ln in out.splitlines()
           if 'JS-ERROR' in ln or 'CONSOLE-ERROR' in ln or 'MISS-TOKEN' in ln or '数据自检' in ln or 'TAG-MISS' in ln]

    def need(text, msg):
        if text not in out:
            bad.append(msg)

    need('data=54+35', '题库条数不是 54+35')
    need('dup=0', '有重复 id')
    need('why-mismatch=0', '有题目的依据条数与步骤不一致')
    need('deep=89/89', '详解没有覆盖全部题目')
    need('deep-bad=0', '有题目的详解条数不对或三段不全')
    need('deep-btn=1', '正确推导下面没有详解入口')
    need('deep-open=1', '点「看详解」没有打开弹层')
    need('deep-steps=6', '详解弹层的步骤数不对')
    need('deep-rows=18', '详解弹层的三段数量不对')
    need('deep-first-open=1', '详解弹层第一步没有默认展开')
    need('deep-short=0', '有详解段短到不成句')
    need('min-steps=3', '有推导少于 3 步')
    need('books=11', '章节卡数量不对')
    need('daily-cards=2', '首页今日推导卡不是 2 张')
    need('toolstrip=1', '首页没有今天的工具条')
    need('plan=2', '今日目标不是 2')
    need('daily-subj=ok', '每日两道不是一数学一物理')
    need('today-first=ok', '今日队列没有把两道推导排在前面')
    need('today-back=0', '全新存档不应该有回炉题')
    need('newbase=6/3', '补基础没有按 3 数学 3 物理取题')
    need('back-same-day=0', '今天刚练过的题被当天回炉了')
    need('extra=0', '候补区混进了非答案步骤')
    need('ok-verdict=verdict ok', '正确路径未通过')
    need('ok-steps=6', '正确后推导链没有 6 步')
    need('ok-why=6', '正确后依据没有展开 6 条')
    need('fav-on=1', '收藏开关不对')
    need('finish-rows=1', '结算页逐题清单数量不对')
    need('finish-row-st=推对', '结算页逐题状态不对')
    need('finish-weak-none=1', '普通练习的结算页不应出现弱项复盘')
    need('weak-finish-set=1', '弱项定向组卷没有按限定题数取题')
    need('weak-finish=1', '弱项组结算页没有出现')
    need('weak-note=弱项「三角函数」本轮拿下 1 / 1 道 · 待重推剩 1 道', '弱项组结算没有标出本轮拿下数与剩余待重推数')
    need('punch-img=1', '打卡图没有生成 PNG')
    need('random-btn=1', '结算页没有随机换一组')
    need('random-n=5', '随机换一组数量不对')
    need('random-study=1', '随机换一组没有进入练习')
    need('bad-verdict=verdict bad', '错误路径未通过')
    need('bad-break=1', '断链没有指出断点')
    need('bad-steps=6', '正确推导没有展开 6 步')
    need('retry-empty=6', '断链后重考没有重置')
    need('retry-pool=6', '断链后候补步骤数量不对')
    need('retry-hint=提示', '重考没有清掉上一次的提示状态')
    need('retry-hintbox=1', '重考还留着上一次的依据框')
    need('retry-tag=重考', '重考位没有标出「重考」')
    need('hint-why=1', '第一次提示没有给依据')
    need('hint-why-text=1', '提示框里没有「依据」二字')
    need('hint-first=1', '第一次提示的计数不对')
    need('hint-highlight-1=0', '第一次提示就把答案高亮了')
    need('hint=1', '第二次提示没有高亮可接步骤')
    need('hint-count=2', '提示次数超过两层')
    need('hint-cap=2', '提示用完后还能继续加次数')
    need('alt-verdict=verdict ok', '并列分支换顺序后被误判为错')
    need('alt-steps=4', '并列分支的推导链没有展开 4 步')
    need('vec-tags=4', '步骤里的向量没有画成头顶箭头')
    need('vec-raw=1', '链条里还残留 →OP 的旧写法')
    def _vecNum(key):
        vm = re.search(key + r'=(-?[\d.]+)', out)
        return float(vm.group(1)) if vm else None
    for key, desc, want, tol in [
        ('vec-box-h', '向量符号没有按 1em 字形盒定位（行高会把箭头顶得太高）', 1.00, 0.01),
        ('vec-line-top', '向量横线没有贴在字形上方', 0.20, 0.01),
        ('vec-line-h', '向量横线粗细比例不对', 0.08, 0.01),
        ('vec-arrow-top', '向量箭头没有贴在字形上方', 0.32, 0.01),
        ('vec-arrow-by', '向量箭头半高比例不对', 0.16, 0.02),
    ]:
        vv = _vecNum(key)
        if vv is None or abs(vv - want) > tol:
            bad.append('%s（现在 %s，应在 %.2f±%.2f）' % (desc, vv if vv is not None else '?', want, tol))
    _vlm, _vam = _vecNum('vec-line-mid'), _vecNum('vec-arrow-mid')
    if _vlm is None or _vam is None or abs(_vlm - _vam) > 0.025:
        bad.append('向量横线与箭头中心没有对齐（line=%s arrow=%s）' % (_vlm, _vam))
    if 'vec-miss=1' in out:
        bad.append('链条里没有取到 .vec 测量样本')
    need('detail-vec=4', '正确推导里的向量没有画成头顶箭头')
    need('detail-raw=1', '正确推导里还残留 →OP 的旧写法')
    need('syn-toolpre=4', '综合串联题作答前没有列出 4 个工具')
    need('syn-verdict=verdict ok', '综合串联题的正确链没有判定通过')
    need('syn-steps=7', '综合串联题的推导链没有 7 步')
    need('syn-utags=7', '综合串联题的步骤没有工具标签')
    need('syn-toolbox=1', '综合串联题没有出现工具分工卡')
    need('syn-tools=4', '工具分工卡的工具数量不对')
    need('tool-verdict=verdict ok', '向量综合题的链没有判对')
    need('tool-vec=2', '工具分工里的向量没有画成头顶箭头')
    need('tool-raw=1', '工具分工里还残留 →AB 的旧写法')
    need('chop-box=6', '数学那道斩没有拉到最高档')
    need('chop-box2=6', '物理那道斩没有拉到最高档')
    need('celebrate=1', '今日两道完成没有庆祝')
    need('today-label=复盘今日两道', '两道完成后按钮没有变成复盘')
    need('review-sheet=1', '今日复盘弹层没打开')
    need('review-go=1', '今日复盘缺少再推一遍')
    need('review-blocks=2', '今日复盘不是两道推导')
    need('curve=1', '曲线页没打开')
    need('week-count=5', '本周小结的推导道数不对')
    need('week-mix=新推 3 · 复习 2', '本周小结的新推/复习拆分不对')
    need('week-days=活跃 2 天', '本周小结的活跃天数不对')
    need('week-trend=较前 7 天 +1 道', '本周小结没有与前 7 天对比')
    need('week-next=下一步：先补弱项「三角函数」· 待重推 1 道', '本周小结没有给出下一步建议')
    need('week-next-btn=去补弱项', '本周小结的下一步按钮文案不对')
    need('week-next-open=1', '点本周小结下一步没有进入练习')
    need('week-next-title=弱项重推 · 三角函数', '本周小结下一步没有进入对应弱项组')
    need('week-next-count=0/6', '本周小结下一步的组卷题数不对')
    need('week-report-btn=保存周报图', '本周小结缺少保存周报图入口')
    need('week-report-open=1', '点保存周报图没有打开弹层')
    need('week-report-img=1', '周报图没有生成 PNG 预览')
    need('week-report-alt=数理斩近 7 天周报', '周报图预览缺少替代文字')
    need('week-save=1', '周报图弹层缺少保存图片按钮')
    need('bars=11', '各章掌握度不是 11 行')
    need('curve-book-open=1', '曲线页点章节条没有打开该章详情')
    need('curve-book-title=代数与方程', '曲线页章节条打开的不是对应章节')
    need('curve-book-start=1', '章节详情缺少开始这一模块入口')
    need('curve-book-closed=1', '章节详情没有关闭')
    need('break-rows=1', '断链统计没有记下断的那一步')
    need('break-name=三角函数', '断链统计没有落到对应章节')
    need('break-cap=共 1 次', '断链统计的总数不对')
    need('break-meta=相关 14 题 · 待重推 1 道', '弱项诊断没有给出关联题数与待重推数')
    need('weak-set=6', '弱项定向组卷数量不对')
    need('weak-first=m-tri-04', '弱项定向组卷没有把待重推的题排在最前')
    need('weak-title=弱项重推 · 三角函数', '弱项定向组卷的标题不对')
    need('break-open=1', '点弱项行没有打开定向重推')
    need('break-title=弱项重推 · 三角函数', '弱项重推的标题不对')
    need('sheet=1', '题库详情没打开')

    mavg = re.search(r'deep-avg=(\d+)', out)
    if not mavg or int(mavg.group(1)) < 80:
        bad.append('详解平均每步不足 80 字（现在 %s）' % (mavg.group(1) if mavg else '?'))

    for w, s in copy_lint():
        bad.append('详解里出现禁用词「%s」：%s…' % (w, s))

    mtool = re.search(r'tool-text=(\d+)', out)
    if not mtool or int(mtool.group(1)) < 1:
        bad.append('今天的工具没有名字')

    mrows = re.search(r'search-rows=(\d+)', out)
    if not mrows or int(mrows.group(1)) < 1:
        bad.append('搜索没有返回结果')

    msteps = re.search(r'sheet-steps=(\d+)', out)
    mwhy = re.search(r'sheet-why=(\d+)', out)
    if not msteps or not mwhy or int(msteps.group(1)) < 3 or msteps.group(1) != mwhy.group(1):
        bad.append('详情里的步骤与依据数量不一致')

    me = re.search(r'me-total=(\d+)', out)
    if not me or int(me.group(1)) < 1:
        bad.append('我的页累计推导没有增加')
    need('heat-cells=14', '最近 14 天的格子数量不对')
    need('heat-today=1', '今天没有在热力图上标出来')
    need('heat-cap=1', '热力图没有统计文案')
    need('fw-sheet=1', '知识框架弹层没打开')
    need('fw-rows=16', '知识框架的条目数量不对')
    need('fw-go=1', '知识框架缺少去练习的入口')
    need('tool-sheet=1', '今天的工具弹层没打开')
    need('tool-ex=1', '今天的工具缺少示例入口')
    need('social-items=2', '作者名片不是两个账号')
    need('social-svg=2', '作者名片图标没有渲染成 SVG')
    need('social-douyin=1', '抖音账号没有进名片')
    need('social-github=1', 'GitHub 账号没有进名片')
    need('watermark=王振宇', '页面水印没有显示作者名')
    need('due-hero=1', '首页没有显示待复习数量')
    need('due-btn=继续复习（1）', '有到期复习时按钮没有切到继续复习')
    need('due-link=1', '有到期复习时没有复盘入口')
    need('weak-home-hidden=1', '没有断链时首页误显示弱项入口')
    need('weak-btn=1', '有弱项时首页没有显示弱项入口')
    need('weak-btn-text=弱项先补：三角函数 · 待重推 1 道', '首页弱项入口没有带出最弱项与待重推数')
    need('weak-open=1', '点首页弱项入口没有进入练习')
    need('weak-open-title=弱项重推 · 三角函数', '首页弱项入口没有进入对应定向组卷')
    need('weak-open-count=0/6', '首页弱项入口的定向组卷题数不对')
    need('weak-btn-text2=弱项先补：三角函数 · 待重推 0 道', '首页弱项入口的待重推数没有随状态刷新')
    need('due-in-today=1', '到期的旧题没有进入今日队列')
    need('due-open=1', '点继续复习没有打开')
    need('due-tag=1', '昨日新学的题没有昨日复习标记')
    need('hot-tag=1', '有近期错误记忆的题没有亮「最近常错」')
    need('clean-tag=0', '干净题误亮了「最近常错」')
    need('home-hot-clean=1', '没有常错题时首页误显示常错数量')
    need('home-hot=1', '首页复习汇总没有显示最近常错数量')
    need('narrow-orphan=0', '窄屏 360 汇总文案出现单字孤行')
    need('narrow-clip=0', '窄屏 360 汇总文案被裁切')
    need('narrow-overflow=0', '窄屏 360 首页出现横向溢出')
    need('dk-contrast-bad=0', '暗色主题下存在对比度低于 4.5 的文本')
    mdkc = re.search(r'dk-contrast-count=(\d+)', out)
    if not mdkc or int(mdkc.group(1)) < 20:
        bad.append('暗色对比度扫描没有取到足够的文本样本（现在 %s）' % (mdkc.group(1) if mdkc else '?'))
    mdk = re.search(r'dk-contrast-min=([\d.]+)', out)
    if not mdk or float(mdk.group(1)) < 4.5:
        bad.append('暗色主题最低对比度不足 4.5（现在 %s）' % (mdk.group(1) if mdk else '?'))
    mdkt = re.search(r'dk-tab-on=([\d.]+)', out)
    if not mdkt or float(mdkt.group(1)) < 4.5:
        bad.append('暗色激活底栏对比度不足 4.5（现在 %s）' % (mdkt.group(1) if mdkt else '?'))
    mlt = re.search(r'lt-tab-on=([\d.]+)', out)
    if not mlt or float(mlt.group(1)) < 4.5:
        bad.append('亮色激活底栏对比度不足 4.5（现在 %s）' % (mlt.group(1) if mlt else '?'))
    need('lt-contrast-bad=0', '亮色主题下存在对比度低于 4.5 的文本')
    mltc = re.search(r'lt-contrast-count=(\d+)', out)
    if not mltc or int(mltc.group(1)) < 20:
        bad.append('亮色对比度扫描没有取到足够的文本样本（现在 %s）' % (mltc.group(1) if mltc else '?'))
    mltmin = re.search(r'lt-contrast-min=([\d.]+)', out)
    if not mltmin or float(mltmin.group(1)) < 4.5:
        bad.append('亮色主题最低对比度不足 4.5（现在 %s）' % (mltmin.group(1) if mltmin else '?'))
    need('tag-lab-text=实验', '实验标签没有真实渲染')
    need('tag-retry-text=重考', '重考标签没有真实渲染')
    need('tag-verdict=verdict bad', '实验题反序点选没有进入断链判定')
    for desc, key in [
        ('亮色实验标签', 'lt-tag-lab'),
        ('亮色重考标签', 'lt-tag-retry'),
        ('暗色实验标签', 'dk-tag-lab'),
        ('暗色重考标签', 'dk-tag-retry'),
        ('亮色框架链接', 'lt-linkbtn'),
        ('暗色框架链接', 'dk-linkbtn'),
        ('亮色提示依据标题', 'lt-hint-b'),
        ('暗色提示依据标题', 'dk-hint-b'),
        ('亮色设置值', 'lt-setrow-v'),
        ('暗色设置值', 'dk-setrow-v'),
        ('亮色正确圆点', 'lt-step-ok-dot'),
        ('暗色正确圆点', 'dk-step-ok-dot'),
        ('亮色错误圆点', 'lt-step-bad-dot'),
        ('暗色错误圆点', 'dk-step-bad-dot'),
        ('亮色收藏快捷卡图标', 'lt-qcard-ico'),
        ('暗色收藏快捷卡图标', 'dk-qcard-ico'),
        ('亮色热力图今日格', 'lt-heat-today'),
        ('暗色热力图今日格', 'dk-heat-today'),
        ('亮色正确结果条图标', 'lt-verdict-ok'),
        ('暗色正确结果条图标', 'dk-verdict-ok'),
        ('亮色错误结果条图标', 'lt-verdict-bad'),
        ('暗色错误结果条图标', 'dk-verdict-bad'),
        ('亮色详解「怎么变」标签', 'lt-deep-how-b'),
        ('亮色详解展开步骤序号', 'lt-deep-open-i'),
        ('暗色详解「怎么变」标签', 'dk-deep-how-b'),
        ('暗色详解展开步骤序号', 'dk-deep-open-i'),
        ('亮色详解展开全部按钮', 'lt-deep-toggle'),
        ('暗色详解展开全部按钮', 'dk-deep-toggle'),
        ('亮色弱项结算复盘', 'lt-weak-note'),
        ('暗色弱项结算复盘', 'dk-weak-note'),
    ]:
        mm = re.search(key + r'=([\d.]+)', out)
        if not mm or float(mm.group(1)) < 4.5:
            bad.append('%s对比度不足 4.5（现在 %s）' % (desc, mm.group(1) if mm else '?'))
    need('linkbtn-text=框架', '首页框架文字链接没有真实渲染')
    need('hint-b-text=这一步的依据', '提示框依据标题没有真实渲染')
    need('setrow-v-text=1 数学 + 1 物理', '设置行的当前值没有真实渲染')
    need('step-ok-text=✓', '正确步骤的圆点符号没有真实渲染')
    need('step-bad-text=✕', '错误步骤的圆点符号没有真实渲染')
    need('verdict-ok-text=✓', '正确结果条的图标符号没有真实渲染')
    need('verdict-bad-text=✕', '错误结果条的图标符号没有真实渲染')
    need('qcard-ico-text=★', '首页收藏快捷卡图标没有真实渲染')
    need('heat-today-cls=heat-cell l1 today', '热力图今日格没有落在低活动档 l1 today')
    if not re.search(r'heat-today-text=\d+', out):
        bad.append('热力图今日格没有渲染日期数字')
    need('deep-how-text=怎么变', '详解弹层的「怎么变」标签没有真实渲染')
    need('deep-open-text=1', '详解弹层展开步骤的序号没有真实渲染')
    need('deep-toggle-text=展开全部', '详解弹层默认没有「展开全部」按钮')
    need('deep-toggle-before=1', '详解弹层默认应只展开第一步')
    need('deep-toggle-after-open=6', '点「展开全部」没有展开全部步骤')
    need('deep-toggle-text-open=收起全部', '展开全部后按钮文案没有变成「收起全部」')
    need('deep-toggle-aria=true', '展开全部后按钮 aria-expanded 没有更新')
    need('deep-toggle-after-close=0', '点「收起全部」没有收起全部步骤')
    need('deep-toggle-text-close=展开全部', '收起全部后按钮文案没有恢复「展开全部」')
    need('foot=1', '我的页页脚没有题库统计')

    if bad:
        print('\n[check] FAIL')
        for b in bad:
            print(' -', b)
        return 1
    print('\n[check] PASS')
    return 0


if __name__ == '__main__':
    sys.exit(main())
