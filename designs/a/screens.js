// Run in Chrome's console on next-a.html itself. Each line should end in "bad=" with nothing after it.
await (async () => {
  const sizes = [[360, 560], [375, 553], [390, 664], [412, 740], [1280, 640]], page = location.pathname, out = [];
  const homes = [...document.querySelectorAll('section')].map(s => s.id), ids = [...document.querySelectorAll('article')].map(a => a.id);
  await Promise.all(sizes.map(async ([w, h]) => {
    const f = document.createElement('iframe');
    f.src = page + '?test';
    f.style.cssText = `position:absolute;left:-5000px;top:0;width:${w}px;height:${h}px;border:0`;
    document.body.appendChild(f);
    await new Promise(r => (f.onload = r));
    const W = f.contentWindow, d = W.document, root = d.documentElement, bad = [], looks = {};
    let views = 0, min = 99, shared = null;
    Object.defineProperty(W.navigator, 'share', { configurable: true, value: x => ((shared = x), Promise.resolve()) });
    const seen = e => e.getClientRects().length && W.getComputedStyle(e).visibility === 'visible';
    const look = k => {
      views++;
      const fs = parseFloat(root.style.fontSize), over = root.scrollHeight - h, wide = root.scrollWidth - w;
      const name = root.className.replace(/\bjs\b/, '').trim() || 'full';
      looks[name] = (looks[name] || 0) + 1;
      min = Math.min(min, fs);
      if (over > 0 || wide > 0) bad.push(`SCROLL ${k}:${fs}px/${over}/${wide}`);
      if (![...d.querySelectorAll('a.help')].some(seen)) bad.push('NO1930 ' + k);
      for (const e of d.querySelectorAll('main a,main button,h1,h2,h3,.view p,.t')) {
        if (!seen(e)) continue;
        const b = e.getBoundingClientRect(), what = `${k} ${e.textContent.trim().slice(0, 20)} ${Math.round(b.width)}x${Math.round(b.height)}`;
        if (/^(A|BUTTON)$/.test(e.tagName) && (b.height < 43.5 || b.width < 43.5)) bad.push('SMALL ' + what);
        if (b.left < -1 || b.right > w + 1 || b.bottom > h + 1) bad.push('OUT ' + what);
        if (e.scrollWidth > e.clientWidth + 1) bad.push('CLIP ' + what);
        if (parseFloat(W.getComputedStyle(e).fontSize) < (e.closest('.src,.foot,.foot2') ? 13 : 16)) bad.push('TINY ' + what);
      }
    };
    const go = async k => { W.location.hash = k; await new Promise(r => setTimeout(r, 60)); };
    for (const k of homes) {
      await go(k);
      const v = [...d.querySelectorAll('.view')].filter(seen);
      if (v.length !== 1 || !v[0].matches('#' + k + ' .home')) bad.push('HOME ' + k);
      look(k);
    }
    for (const k of ids) {
      await go(k);
      const on = [...d.querySelectorAll('article')].filter(seen), a = on[0];
      if (on.length !== 1 || a.id !== k) { bad.push('WRONG ' + k); continue; }
      shared = null;
      a.querySelector('.share').click();
      if (!shared || !shared.url.endsWith('#' + k)) bad.push('SHARE ' + k);
      for (const face of ['how', 'after', 'steps']) {
        const b = a.querySelector(`.tabs [data-face=${face}]`);
        if (seen(b)) b.click();
        if (!seen(a.querySelector('.faces .' + face))) bad.push(`HIDDEN ${k} ${face}`);
        look(k + '+' + face);
      }
    }
    out.push(`${w}x${h} views=${views} looks=${JSON.stringify(looks)} smallest=${min}px bad=${bad.join(', ')}`);
    f.remove();
  }));
  return out.sort().join('\n');
})();
