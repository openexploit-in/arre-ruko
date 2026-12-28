// Run in Chrome's console on the Arre Ruko page itself. Each line should end in "bad=" with nothing after it.
await (async () => {
  const sizes = [[360, 560], [375, 553], [390, 664], [412, 740], [1280, 640]], page = location.pathname, out = [];
  const ids = [...document.querySelectorAll('article')].map(a => a.id);
  await Promise.all(sizes.map(async ([w, h]) => {
    const f = document.createElement('iframe');
    f.src = page + '?test';
    f.style.cssText = `position:absolute;left:-5000px;top:0;width:${w}px;height:${h}px;border:0`;
    document.body.appendChild(f);
    await new Promise(r => (f.onload = r));
    const W = f.contentWindow, d = W.document, root = d.documentElement, bad = [];
    let views = 0, min = 99, shared = null;
    Object.defineProperty(W.navigator, 'share', { configurable: true, value: x => ((shared = x), Promise.resolve()) });
    const look = k => {
      views++;
      const fs = parseFloat(root.style.fontSize), over = root.scrollHeight - h, wide = root.scrollWidth - w;
      min = Math.min(min, fs);
      if (over > 0 || wide > 0) bad.push(`${k}:${fs}px/${over}/${wide}`);
    };
    for (const k of ids) {
      W.location.hash = k;
      await new Promise(r => setTimeout(r, 60));
      const on = [...d.querySelectorAll('article')].filter(a => a.offsetHeight), a = on[0];
      if (on.length !== 1 || a.id !== k) { bad.push('WRONG ' + k); continue; }
      look(k);
      shared = null;
      a.querySelector('.share').click();
      if (!shared || !shared.url.endsWith('#' + k)) bad.push('SHARE ' + k);
      if (root.classList.contains('tight')) { a.querySelector('.ask').click(); look(k + '+how'); a.querySelector('.intro [data-how]').click(); }
      const q = a.querySelector('.q');
      if (q) { q.click(); look(k + '+after'); a.querySelector('.after button').click(); }
    }
    out.push(`${w}x${h} views=${views} smallest=${min}px bad=${bad.join(',')}`);
    f.remove();
  }));
  return out.sort().join('\n');
})();
