"""Draws docs/post-<scam>.png, the picture for each WhatsApp Channel post, from the site's drawings and the checked messages.
Needs ffmpeg with librsvg. Run: python3 post_images.py"""
import html, pathlib, re, subprocess, tempfile, urllib.parse

from build import SCAMS, UI

ROOT = pathlib.Path(__file__).resolve().parent
W, H, M, INK = 1080, 1350, 60, "#24160e"
TINT = {"digital-arrest": "#ffbf3f", "challan": "#86d6bd", "customer-care": "#96caf5"}
DEFS = re.search(r"<defs>.*?</defs>", (ROOT / "template.html").read_text(encoding="utf-8"), re.S)[0]
WIDE, THIN = set("mwMWOQGDCNH@%"), set("iljtfrI.,:;'!|()/- ")


def width(text, size):
    return size * sum(.86 if c in WIDE else .33 if c in THIN else .6 for c in text)


def wrap(text, size, room):
    lines = [""]
    for word in text.split():
        longer = f"{lines[-1]} {word}".strip()
        if lines[-1] and width(longer, size) > room:
            lines.append(word)
        else:
            lines[-1] = longer
    return lines


def text(x, y, size, words, weight=700, fill=INK, anchor="start"):
    return f'<text x="{x}" y="{y:.1f}" font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{html.escape(words)}</text>'


def picture(slug, name, words, spots):
    ui = UI["hl"]
    msg = re.search(r"^## Hinglish\n\n```\n(.*?)\n```", (ROOT / "messages" / f"{name}.md").read_text(encoding="utf-8"), re.S | re.M)[1]
    title, _, steps, _, source = msg.split("\n\n")
    title = re.sub(r"[*🚫]", "", title).strip()
    head, *items = steps.split("\n")
    items = [re.sub(r"^\d+\. ", "", i) for i in items]
    label, link = source.split(": ", 1)
    site = re.sub("^www.", "", urllib.parse.urlsplit(link).netloc)
    out = [f'<rect width="{W}" height="{H}" fill="#fff8ea"/>', f'<svg x="{M}" y="24" width="86" height="86" viewBox="0 0 48 48"><use href="#p-hand"/></svg>', text(M + 104, 86, 54, "Arre Ruko", 900)]
    # coloured band: the phone, the stamp and the title
    top, band = 132, 560
    out.append(f'<rect y="{top}" width="{W}" height="{band}" fill="{TINT[slug]}"/>')
    inside = "".join(text(x, y, size, w, weight, fill, anchor) for w, (x, y, size, fill, weight, anchor) in zip(words["hl"], spots))
    out.append(f'<svg x="{M}" y="{top + 30}" width="348" height="{band - 30}" viewBox="0 0 240 {(band - 30) * 240 / 348:.1f}"><use href="#p-{slug}"/>{inside}</svg>')
    out.append(f'<g transform="translate({M + 174} {top + band - 118}) rotate(-9)"><rect x="-176" y="-70" width="352" height="140" rx="16" fill="#c01920"/><rect x="-167" y="-61" width="334" height="122" rx="10" fill="none" stroke="#fff" stroke-width="5"/>{text(0, 34, 98, ui["stamp"], 900, "#fff", "middle")}</g>')
    x, size = 460, 72
    while len(lines := wrap(title, size, W - x - 40)) * size * 1.25 > band - 60 or max(width(l, size) for l in lines) > W - x - 40:
        size -= 1
    y = top + band / 2 - len(lines) * size * 1.25 / 2 + size * .95
    out += [text(x, y + n * size * 1.25, size, l, 900) for n, l in enumerate(lines)]
    # steps, at the largest size that fits
    start, end = top + band + 26, 1160
    for size in range(62, 29, -1):
        rows = [wrap(i, size, W - 2 * M - size * 1.75) for i in items]
        tall = size * 1.5 + sum(len(r) * size * 1.28 + size * .3 for r in rows)
        if tall <= end - start:
            break
    else:
        raise SystemExit(f"{slug}: steps don't fit")
    y = start + (end - start - tall) / 2 + size
    out.append(text(M, y, size, head.strip("*"), 900))
    y += size * 1.5
    for n, row in enumerate(rows, 1):
        r = size * .62
        out.append(f'<circle cx="{M + r}" cy="{y - size * .36:.1f}" r="{r}" fill="{INK}"/>' + text(M + r, y - size * .36 + size * .28, size * .8, str(n), 900, "#fff", "middle"))
        for line in row:
            out.append(text(M + size * 1.75, y, size, line, 500))
            y += size * 1.28
        y += size * .3
    out.append(f'<rect x="{M}" y="1176" width="{W - 2 * M}" height="92" rx="24" fill="#c01920"/>' + text(W / 2, 1238, 44, ui["help"], 900, "#fff", "middle"))
    out.append(text(M, 1316, 27, f"{label}: {site}", 500, "#5f4a3c") + text(W - M, 1316, 27, "Sarkari channel nahi", 500, "#5f4a3c", "end"))
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="Noto Sans CJK SC">{DEFS}{"".join(out)}</svg>'


for slug, name, _, words, spots in SCAMS:
    with tempfile.TemporaryDirectory() as tmp:
        svg = pathlib.Path(tmp) / "post.svg"
        svg.write_text(picture(slug, name, words, spots), encoding="utf-8")
        target = ROOT / "docs" / f"post-{slug}.png"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", str(svg), "-frames:v", "1", "-pix_fmt", "rgb24", str(target)], check=True)
        print(target.name, target.stat().st_size)
