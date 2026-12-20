/* ===== 12 · 组队与出题 ===== */

function dueIds(bid) {
  return itemsOf(bid)
    .filter((it) => isDue(it.id))
    .sort((a, b) => {
      const pa = rec(a.id);
      const pb = rec(b.id);
      return pa.n - pb.n || pa.b - pb.b;
    })
    .map((it) => it.id);
}
function newIds(bid, n) {
  if (bid) {
    return itemsOf(bid)
      .filter((it) => rec(it.id).b === 0)
      .slice(0, n)
      .map((it) => it.id);
  }
  /* 跨章新题按章节轮转取，避免一次全压在同一章 */
  const buckets = BOOKS.map((b) => itemsOf(b.id).filter((it) => rec(it.id).b === 0));
  const out = [];
  let guard = 0;
  while (out.length < n && guard < 60) {
    let added = false;
    for (let i = 0; i < buckets.length && out.length < n; i++) {
      const next = buckets[i].shift();
      if (next) {
        out.push(next.id);
        added = true;
      }
    }
    guard++;
    if (!added) break;
  }
  return out;
}
function wrongIds() {
  return ALL.filter((it) => {
    const p = rec(it.id);
    return p.w > p.r;
  })
    .sort((a, b) => {
      const pa = rec(a.id);
      const pb = rec(b.id);
      return (pb.w - pb.r) - (pa.w - pa.r);
    })
    .map((it) => it.id);
}

/* 弱项诊断：按断链次数排序，并汇总关联题数（章节或工具）与待重推数 */
function weakTopics() {
  const map = S.stat.breakBy || {};
  return Object.keys(map)
    .map(function (key) {
      const rel = ALL.filter(function (it) {
        return (it.u && it.u.indexOf(key) >= 0) || it.book === key;
      });
      const wrong = rel.filter(function (it) {
        const p = rec(it.id);
        return p.w > p.r;
      }).length;
      return { key: key, n: map[key], rel: rel.length, wrong: wrong };
    })
    .filter(function (x) { return x.n > 0; })
    .sort(function (a, b) {
      return b.n - a.n || b.wrong - a.wrong || (a.key < b.key ? -1 : a.key > b.key ? 1 : 0);
    });
}

/* 按弱项取定向题：先待重推错题，再按最近错误强度，档位低者先来 */
function weakIds(key, n) {
  return ALL.filter(function (it) {
    return (it.u && it.u.indexOf(key) >= 0) || it.book === key;
  }).map(function (it) {
    const p = rec(it.id);
    return { id: it.id, d: p.w - p.r, e: errNow(p), b: p.b };
  }).sort(function (a, b) {
    return (b.d - a.d) || (b.e - a.e) || (a.b - b.b) || (a.id < b.id ? -1 : a.id > b.id ? 1 : 0);
  }).slice(0, n || 6).map(function (x) { return x.id; });
}

/* 回炉优先级：间隔越久越该回来；同样久没练，最近反复错的更靠前。
   错误强度 errNow 按 14 天半衰期衰减，只看真实作答记录，与斩、档位无关。 */
function refreshScore(id) {
  const p = rec(id);
  const age = Math.max(0, todayIdx() - lastSeenOf(id));
  /* 最近错得越多权重越高，封顶 3 倍左右；旧错会自然衰减回 1 倍 */
  const boost = 1 + Math.min(errNow(p), 3) * 0.7;
  return age * boost;
}

/* 基础回炉：学过、今天没碰、也还没到期，按「间隔 × 错误权重」从高到低取。
   一直全对的题会自然排后，但不会消失；反复错的题会明显更早回来。 */
function refreshIds(n, exclude) {
  const t = todayIdx();
  return ALL.filter(function (it) {
    const p = rec(it.id);
    if (!(p.b > 0) || isDue(it.id)) return false;
    if (exclude && exclude.indexOf(it.id) >= 0) return false;
    return lastSeenOf(it.id) < t;
  })
    .map(function (it) { return { id: it.id, s: refreshScore(it.id) }; })
    .sort(function (a, b) { return b.s - a.s; })
    .slice(0, n)
    .map(function (x) { return x.id; });
}

/* 回炉名额：学得越多，回炉越密，但最多 4 道，别把一轮拉得太长 */
function backSlots() {
  const learned = overallStats().learned;
  if (learned >= 36) return 4;
  if (learned >= 18) return 3;
  return 2;
}

/* 某一科还没推过的题：最久没碰的章节优先，都没碰过时按天轮转 */
function freshOf(subj, k) {
  const t = todayIdx();
  const chs = BOOKS.filter(function (b) { return b.subj === subj; }).map(function (b) {
    const items = itemsOf(b.id);
    let touched = -1;
    items.forEach(function (it) {
      const p = S.per[it.id];
      if (p && p.b > 0) touched = Math.max(touched, lastSeenOf(it.id));
    });
    return { items: items, touched: touched };
  });
  /* 章节顺序：久没碰的在前；都没碰过时按天轮转，别每天从同一章开头吃 */
  const n = chs.length || 1;
  const rot = t % n;
  chs.forEach(function (c, i) { c.rot = (i - rot + n) % n; });
  chs.sort(function (a, b) {
    return (a.touched - b.touched) || (a.rot - b.rot);
  });
  const out = [];
  chs.forEach(function (c) {
    c.items.forEach(function (it) {
      if (out.length < k && rec(it.id).b === 0) out.push(it.id);
    });
  });
  return out;
}

/* 复习在前、新题在后，交替穿插，避免后半程全是生题 */
function interleave(a, b) {
  const out = [];
  let i = 0;
  let j = 0;
  while (i < a.length || j < b.length) {
    if (i < a.length) out.push(a[i++]);
    if (i < a.length && (i + j) % 2 === 0) out.push(a[i++]);
    if (j < b.length) out.push(b[j++]);
    if (j < b.length && (i + j) % 3 === 0) out.push(b[j++]);
  }
  return out;
}

const SETS = {
  today: function () {
    const d = ensureDaily();
    const pair = [d.math, d.phy].filter(function (id) { return !!id; });
    let fresh = pair.filter(function (id) { return !doneToday(id); });
    const due = dueIds('')
      .filter(function (id) { return pair.indexOf(id) < 0 && !doneToday(id); })
      .slice(0, S.set.review);
    /* 再从「学过但今天还没碰」的题里挑最久没见的，保证基础点定期回炉 */
    const back = refreshIds(backSlots(), pair);
    const why = {};
    back.forEach(function (id) { why[id] = '回炉'; });
    /* 两道都推完、也没有到期项：再推一遍今天这两道 */
    if (!fresh.length && !due.length && !back.length) fresh = pair.slice();
    const newN = fresh.filter(function (id) { return rec(id).b === 0; }).length;
    const revN = due.length + back.length + (fresh.length - newN);
    let title = '今日两道推导';
    if (!fresh.length && (due.length || back.length)) {
      title = due.length && back.length
        ? '到期 ' + due.length + ' + 回炉 ' + back.length
        : back.length ? '基础回炉 · ' + back.length + ' 道' : '到期重推';
    } else if (fresh.length && (due.length || back.length)) {
      title = '今日：新推 ' + newN + ' + 复习 ' + revN;
    }
    return {
      /* 到期复习和回炉穿插在新题前面，别让复习永远排在最后 */
      ids: interleave(due.concat(back), fresh),
      title: title,
      due: due.length,
      fresh: fresh.length,
      back: back.length,
      why: why
    };
  },
  due: function () {
    const due = dueIds('').slice(0, S.set.review);
    const back = refreshIds(backSlots(), due);
    const why = {};
    back.forEach(function (id) { why[id] = '回炉'; });
    return {
      ids: interleave(due, back),
      title: due.length ? (back.length ? '到期重推 · 加回炉' : '到期重推') : '基础回炉',
      due: due.length,
      back: back.length,
      why: why
    };
  },
  /* 补基础：一次多推几个没见过的点，数学/物理交替，按章节轮转 */
  newBase: function (arg) {
    const n = (arg && arg.n) || 6;
    const needPhy = Math.floor(n / 2);
    const needMath = n - needPhy;
    const math = freshOf('数学', needMath);
    const phy = freshOf('物理', needPhy);
    let ids = interleave(math, phy);
    if (ids.length < n) {
      const more = ALL.filter(function (it) {
        return rec(it.id).b === 0 && ids.indexOf(it.id) < 0;
      }).slice(0, n - ids.length).map(function (it) { return it.id; });
      ids = ids.concat(more);
    }
    return { ids: ids, title: '补基础 · ' + ids.length + ' 个新推导' };
  },
  book: function (bid) {
    const b = bookOf(bid);
    const due = dueIds(bid).slice(0, S.set.review);
    const fresh = newIds(bid, 6);
    let ids = interleave(due, fresh);
    /* 全学完又没有到期项：这一章再过一遍，别让入口变成空 */ 
    if (!ids.length) {
      ids = itemsOf(bid)
        .slice()
        .sort(function (x, y) { return rec(x.id).b - rec(y.id).b; })
        .slice(0, 6)
        .map(function (it) { return it.id; });
    }
    return { ids: ids, title: b.name + ' · 推导', due: due.length, fresh: fresh.length };
  },
  bookDue: function (bid) {
    const b = bookOf(bid);
    const due = dueIds(bid).slice(0, S.set.review);
    return { ids: due, title: b.name + ' · 到期重推' };
  },
  wrong: function () {
    const ids = wrongIds().slice(0, 30);
    return { ids: ids, title: '断链重推' };
  },
  /* 弱项专项：按诊断出的弱项（章节或工具）取相关题，最多 6 道 */
  weak: function (arg) {
    const key = arg && arg.key;
    if (!key) return { ids: [], title: '弱项重推' };
    return { ids: weakIds(key, (arg && arg.n) || 6), title: '弱项重推 · ' + key };
  },
  fav: function () {
    return { ids: favIds().slice(0, 30), title: '我的收藏' };
  },
  /* 换一组：从还没斩的题里按「数学 + 物理」配比抽，跳过刚练过的 */
  random: function (arg) {
    arg = arg || {};
    const n = arg.n || 5;
    const skip = arg.skip || [];
    const avail = function (strict) {
      return ALL.filter(function (it) {
        if (skip.indexOf(it.id) >= 0) return false;
        return strict ? rec(it.id).b < MAX_BOX : true;
      });
    };
    let pool = avail(true);
    if (pool.length < n) pool = avail(false);
    if (!pool.length) pool = ALL.slice();
    const needPhy = Math.floor(n / 2);
    const needMath = n - needPhy;
    let picked = shuffle(pool.filter(function (it) { return it.phy; })).slice(0, needPhy)
      .concat(shuffle(pool.filter(function (it) { return !it.phy; })).slice(0, needMath));
    if (picked.length < n) {
      const rest = shuffle(pool.filter(function (it) { return picked.indexOf(it) < 0; }));
      picked = picked.concat(rest.slice(0, n - picked.length));
    }
    /* 数理交替，别前半程全是同一科 */
    picked = interleave(picked.filter(function (it) { return !it.phy; }),
      picked.filter(function (it) { return it.phy; }));
    return {
      ids: picked.map(function (it) { return it.id; }),
      title: '随机换一组 · ' + picked.length + ' 道推导'
    };
  },
  one: function (id) {
    const it = MAP[id];
    return { ids: it ? [id] : [], title: it ? it.t : '单题推导' };
  }
};

function buildSet(mode, arg) {
  const fn = SETS[mode] || SETS.today;
  return fn(arg);
}

/* ---------- 出题：只打乱推导步骤，不掺干扰 ---------- */
function makeQuestion(it) {
  const toks = it.a.map((txt, i) => ({ txt: txt, why: (it.y && it.y[i]) || '', k: i }));
  return {
    it: it,
    type: 'build',
    tokens: shuffle(toks),
    ans: it.a.slice()
  };
}

/* 每一步的前提：数据里写 p（0 基下标）；没写就默认只能接上一步。
   这样「先算和还是先算积」这类并列分支，两种顺序都算对。 */
function prereqOf(q, k) {
  const p = q.it && q.it.p;
  if (p && p[k]) return p[k];
  return k > 0 ? [k - 1] : [];
}

function placedKinds(q, placed) {
  const done = {};
  placed.forEach(function (i) {
    const t = q.tokens[i];
    if (t) done[t.k] = 1;
  });
  return done;
}

/* 池中一个「前提已满足」的步骤下标（提示用） */
function nextTokenIdx(q, placed) {
  const done = placedKinds(q, placed);
  for (let i = 0; i < q.tokens.length; i++) {
    if (placed.indexOf(i) >= 0) continue;
    const need = prereqOf(q, q.tokens[i].k);
    if (need.every(function (k) { return done[k]; })) return i;
  }
  return -1;
}

/* 一条合法的完整接法（斩 / 回看时用来还原整条链） */
function correctOrder(q) {
  const order = [];
  const usedTok = {};
  const doneK = {};
  let guard = 0;
  while (order.length < q.tokens.length && guard < 200) {
    let pick = -1;
    for (let i = 0; i < q.tokens.length; i++) {
      if (usedTok[i]) continue;
      const need = prereqOf(q, q.tokens[i].k);
      if (need.every(function (k) { return doneK[k]; })) {
        pick = i;
        break;
      }
    }
    if (pick < 0) break;
    order.push(pick);
    usedTok[pick] = 1;
    doneK[q.tokens[pick].k] = 1;
    guard++;
  }
  return order;
}

/* 判定：每一步的前提都必须在它之前接上 */
function isBuildRight(q, placed) {
  if (placed.length !== q.ans.length) return false;
  return firstBreak(q, placed) === 0;
}

/* 断在第几步（从 1 数，指前提没接上的那一步）；全对返回 0 */
function firstBreak(q, placed) {
  const done = {};
  for (let i = 0; i < placed.length; i++) {
    const t = q.tokens[placed[i]];
    if (!t || done[t.k]) return i + 1;
    const need = prereqOf(q, t.k);
    for (let j = 0; j < need.length; j++) {
      if (!done[need[j]]) return i + 1;
    }
    done[t.k] = 1;
  }
  return placed.length < q.ans.length ? placed.length + 1 : 0;
}
