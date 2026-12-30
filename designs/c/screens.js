// Run in Chrome's console on next-c.html itself. Each line should end in "bad=" with nothing after it.
await (async () => {
  const sizes = [[360, 560], [375, 553], [390, 664], [412, 740], [1280, 640]], page = location.pathname, out = [];
  const ids = [...document.querySelectorAll('section,article,article [id]')].map(e => e.id);
  await Promise.all(sizes.map(async ([w, h]) => {
    const f = document.createElement('iframe');
    f.src = page + '?test';
    f.style.cssText = `position:absolute;left:-5000px;top:0;width:${w}px;height:${h}px;border:0`;
    document.body.appendChild(f);
    await new Promise(r => (f.onload = r));
    const W = f.contentWindow, d = W.document, root = d.documentElement, bad = [];
    let min = 99, shared = null, snug = 0;
    Object.defineProperty(W.navigator, 'share', { configurable: true, value: x => ((shared = x), Promise.resolve()) });
    for (const k of ids) {
      W.location.hash = k;
      await new Promise(r => setTimeout(r, 80));
      const fs = parseFloat(root.style.fontSize), over = root.scrollHeight - h, wide = root.scrollWidth - w;
      min = Math.min(min, fs);
      if (root.classList.contains('snug')) snug++;
      if (over > 0 || wide > 0) bad.push(`${k}:${fs}px/${over}/${wide}`);
      if (!d.getElementById(k).offsetHeight) bad.push('HIDDEN ' + k);
      const on = [...d.querySelectorAll('article')].filter(a => a.offsetHeight);
      if (on.length > 1 || (on[0] && !k.startsWith(on[0].id))) bad.push('WRONG ' + k);
      if (![...d.querySelectorAll('footer')].some(e => e.offsetHeight)) bad.push('FOOTER ' + k);
      if (![...d.querySelectorAll('.help')].some(a => a.offsetHeight >= 44)) bad.push('1930 ' + k);
      for (const e of d.querySelectorAll('a,button')) {
        const r = e.getBoundingClientRect();
        if (r.width && !e.closest('footer,.src') && (r.width < 44 || r.height < 44)) bad.push(`SMALL ${k} ${e.className} ${r.width | 0}x${r.height | 0}`);
        if (r.width && (r.right > w || r.left < 0 || e.scrollWidth > e.clientWidth + 1 && e.clientWidth)) bad.push(`CUT ${k} ${e.className}`);
      }
      if (on[0]) {
        shared = null;
        on[0].querySelector('.share').click();
        if (!shared || !shared.url.endsWith('#' + on[0].id)) bad.push('SHARE ' + k);
      }
    }
    out.push(`${w}x${h} views=${ids.length} snug=${snug} smallest=${min}px bad=${bad.join(',')}`);
    f.remove();
  }));
  return out.sort().join('\n');
})();
