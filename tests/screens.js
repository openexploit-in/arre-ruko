// Run in Chrome's console on the Arre Ruko page itself. Each line should end in "bad=" with nothing after it.
await (async () => {
  const sizes = [[360, 560], [375, 553], [390, 664], [412, 740], [1280, 640]], page = location.pathname, out = [];
  const homes = [...document.querySelectorAll('section')].map(s => s.id), ids = [...document.querySelectorAll('article')].map(a => a.id);
  await Promise.all(sizes.map(async ([w, h]) => {
    const f = document.createElement('iframe');
    f.src = page + '?test=' + Date.now();
    f.style.cssText = `position:absolute;left:-5000px;top:0;width:${w}px;height:${h}px;border:0`;
    document.body.appendChild(f);
    await new Promise(r => (f.onload = r));
    const W = f.contentWindow, d = W.document, root = d.documentElement, bad = [], looks = {};
    let views = 0, min = 99, shared = null;
    Object.defineProperty(W.navigator, 'canShare', { configurable: true, value: () => true });
    Object.defineProperty(W.navigator, 'share', { configurable: true, value: x => ((shared = x), Promise.resolve()) });
    const look = k => {
      views++;
      const fs = parseFloat(root.style.fontSize), over = root.scrollHeight - h, wide = root.scrollWidth - w;
      const name = root.className.replace(/\b(js|inside)\b/g, '').trim() || 'side';
      looks[name] = (looks[name] || 0) + 1;
      min = Math.min(min, fs);
      if (over > 0 || wide > 0) bad.push(`${k}:${fs}px/${over}/${wide}`);
      for (const e of d.querySelectorAll('body a,body button')) {
        const b = e.getBoundingClientRect();
        if (b.width && (b.height < 43.5 || b.width < 43.5)) bad.push(`SMALL ${k} ${e.textContent.trim()} ${Math.round(b.width)}x${Math.round(b.height)}`);
        if (b.width && (b.left < -1 || b.right > w + 1 || b.bottom > h + 1)) bad.push(`OUT ${k} ${e.textContent.trim()}`);
        if (b.width && e.scrollWidth > e.clientWidth + 1 && getComputedStyle(e).display !== 'inline') bad.push(`CLIP ${k} ${e.textContent.trim()}`);
      }
    };
    const go = async k => { W.location.hash = k; await new Promise(r => setTimeout(r, 60)); };
    for (const k of homes) { await go(k); if (d.querySelectorAll('.home.on').length !== 1) bad.push('HOME ' + k); look(k); }
    for (const k of ids) {
      await go(k);
      const on = [...d.querySelectorAll('article')].filter(a => a.offsetHeight), a = on[0];
      if (on.length !== 1 || a.id !== k) { bad.push('WRONG ' + k); continue; }
      shared = null;
      a.querySelector('.share').click();
      for (let i = 0; i < 100 && !shared; i++) await new Promise(r => setTimeout(r, 50));
      const pic = shared && shared.files && shared.files[0];
      if (!pic || !/^\*.+\*[^]+\*1930\*[^]+\*Arre Ruko\*(\nhttps:\/\/whatsapp\.com\/channel\/\S+)?$/.test(shared.text) || !pic.name.includes(k) || pic.size < 30000) bad.push('SHARE ' + k);
      for (const b of a.querySelectorAll('.tabs button')) {
        if (!root.classList.contains('all')) b.click();
        if (!a.querySelector('.' + b.dataset.part).offsetHeight) bad.push('HIDDEN ' + k + b.dataset.part);
        look(k + '+' + b.dataset.part);
      }
    }
    out.push(`${w}x${h} views=${views} looks=${JSON.stringify(looks)} smallest=${min}px bad=${bad.join(',')}`);
    f.remove();
  }));
  return out.sort().join('\n');
})();
