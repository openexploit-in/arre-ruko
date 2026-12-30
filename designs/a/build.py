"""Design A, "Road sign". Builds docs/next-a.html from messages/*.md. Run: python3 designs/a/build.py [output name]"""
import html, pathlib, re, sys, urllib.parse

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
NAME = "Arre Ruko"
REPO = "https://github.com/openexploit-in/arre-ruko"
PAGE = "https://openexploit-in.github.io/arre-ruko/"
LANGS = [("hl", "Hinglish", "Hinglish", "hi-Latn"), ("hi", "Hindi", "हिंदी", "hi"), ("en", "English", "English", "en")]
SCAMS = [
    ("digital-arrest", "2026-12-27-digital-arrest", {"hl": "Police ki video call", "hi": "पुलिस की वीडियो कॉल", "en": "Police video call"}),
    ("challan", "2026-03-17-challan-apk", {"hl": "Challan ki file", "hi": "चालान की फ़ाइल", "en": "Challan file"}),
    ("customer-care", "fake-helpline", {"hl": "Customer care number", "hi": "कस्टमर केयर नंबर", "en": "Customer care number"}),
]
UI = {
    "hl": dict(name=("Arre", "Ruko"), ask="Kya hua? Tasveer par dabayein", do="Kya karein", how="Thagi kaise hoti hai?",
               pick="Kaunsi thagi?", help="Paise chale gaye? <b>1930</b> par call karein", send="WhatsApp par bhejein", share="Share karein", copy="Link copy karein", done="Copy ho gaya", back="Wapas",
               foot="Sarkari website nahi. Check: 28 Dec 2026.", err="Galti batayein"),
    "hi": dict(name=("अरे", "रुको"), ask="क्या हुआ? तस्वीर पर दबाएँ", do="क्या करें", how="ठगी कैसे होती है?",
               pick="कौन सी ठगी?", help="पैसे चले गए? <b>1930</b> पर कॉल करें", send="WhatsApp पर भेजें", share="शेयर करें", copy="लिंक कॉपी करें", done="कॉपी हो गया", back="वापस",
               foot="सरकारी वेबसाइट नहीं। जाँच: 28 दिसंबर 2026।", err="गलती बताएँ"),
    "en": dict(name=("Arre", "Ruko"), ask="What happened? Tap the picture", do="What to do", how="How the scam works",
               pick="Which scam?", help="Money already gone? Call <b>1930</b>", send="Send on WhatsApp", share="Share", copy="Copy link", done="Copied", back="Back",
               foot="Not a government site. Checked 28 Dec 2026.", err="Report a mistake"),
}


def inline(t):
    t = html.escape(t)
    t = re.sub(r"https?://\S+", lambda m: f'<a href="{m[0]}" rel="noopener">{html.escape(re.sub("^www.", "", urllib.parse.urlsplit(html.unescape(m[0])).netloc))}</a>', t)
    return re.sub(r"\*([^*]+)\*", r"<strong>\1</strong>", t)


def pic(name):
    return f'<svg viewBox="0 0 120 120" aria-hidden="true"><use href="#{name}"/></svg>'


STOP = '<svg viewBox="0 0 200 200" aria-hidden="true"><use href="#stop"/></svg>'


def foot(ui, cls):
    return f'<p class="{cls}"><span>{ui["foot"]}</span> <a href="{REPO}/issues" rel="noopener">{ui["err"]}</a></p>'


def road(ui, act=""):
    """The black road along the bottom of every view: forward, share, 1930, footer facts."""
    return f'<div class="road">{act}<a class="help" href="tel:1930"><span>{ui["help"]}</span></a>{foot(ui, "foot")}</div>'


def card(code, slug, msg, ui):
    blocks = msg.split("\n\n")
    assert len(blocks) == 5, (slug, len(blocks))
    title = re.sub(r"[*🚫]", "", blocks[0]).strip()
    intro, steps, after, source = blocks[1:]
    head, *items = steps.split("\n")
    items = [re.fullmatch(r"\d+\. (.*)", i)[1] for i in items]
    question, answer = re.fullmatch(r"\*([^*]+)\* (.*)", after).groups()
    tabs = "".join(f'<button type="button" data-face="{f}" data-fit>{html.escape(t)}</button>'
                   for f, t in (("steps", ui["do"]), ("how", ui["how"]), ("after", question)))
    plates = "".join(f'<li><span class="n" aria-hidden="true">{n}</span><span class="t">{inline(i)}</span></li>' for n, i in enumerate(items, 1))
    share = "https://wa.me/?text=" + urllib.parse.quote(msg)
    act = (f'<a class="wa" href="{share}" rel="noopener">{ui["send"]}</a><button type="button" class="share" data-share="{html.escape(title, quote=True)}" '
           f'aria-label="{ui["share"]}" title="{ui["share"]}"><svg viewBox="0 0 24 24" aria-hidden="true"><use href="#share"/></svg></button>')
    return (f'<article id="{code}-{slug}" class="view" data-face="steps">'
            f'<div class="board"><div class="scene"><i>{pic("p-" + slug)}</i><i class="halt">{STOP}</i></div><h2 data-fit>{html.escape(title)}</h2></div>'
            f'<div class="tabs">{tabs}</div>'
            f'<div class="faces"><div class="steps"><h3>{inline(head.strip("*"))}</h3><ol>{plates}</ol></div>'
            f'<div class="how"><p>{inline(intro)}</p><p class="src">{inline(source)}</p>{foot(ui, "foot2")}</div>'
            f'<div class="after{" short" if len(answer) < 80 else ""}"><h3>{html.escape(question)}</h3><p>{inline(answer)}</p></div></div>'
            f'{road(ui, act)}</article>')


def build(out):
    parts = []
    for code, heading, _, tag in LANGS:
        ui, cards, signs = UI[code], [], []
        for slug, name, label in SCAMS:
            src = (ROOT / "messages" / f"{name}.md").read_text()
            m = re.search(rf"^## {heading}\n\n```\n(.*?)\n```", src, re.S | re.M)
            assert m, (name, heading)
            signs.append(f'<a href="#{code}-{slug}">{pic("p-" + slug)}<span data-fit>{label[code]}</span></a>')
            cards.append((slug, m[1]))
        signs = "".join(signs)
        langs = "".join(f'<a href="#{c}" data-lang="{c}" lang="{t}">{l}</a>' for c, _, l, t in LANGS)
        a, b = ui["name"]
        parts.append(
            f'<section id="{code}" lang="{tag}"><header><a class="back" href="#{code}"><svg viewBox="0 0 24 24" aria-hidden="true"><use href="#arrow"/></svg>{STOP}<span>{ui["back"]}</span></a>'
            f'<nav class="mini" aria-label="{ui["pick"]}">{signs}</nav><nav class="langs" aria-label="Language">{langs}</nav></header>'
            f'<div class="view home"><div class="hero"><i>{STOP}</i><h1 data-fit>{a} <br>{b}</h1></div>'
            f'<div class="choose"><h2>{ui["ask"]}</h2><nav class="signs" aria-label="{ui["pick"]}">{signs}</nav></div>{road(ui)}</div>'
            + "".join(card(code, s, m, ui) for s, m in cards)
            + f'<dialog aria-label="{ui["share"]}"><p><strong>{ui["share"]}</strong></p><a data-to="https://www.facebook.com/sharer/sharer.php?u=URL">Facebook</a><a data-to="https://x.com/intent/post?text=TEXT&amp;url=URL">X</a>'
            f'<a data-to="https://t.me/share/url?url=URL&amp;text=TEXT">Telegram</a><button type="button" data-copy data-done="{ui["done"]}">{ui["copy"]}</button><button type="button" data-close>{ui["back"]}</button></dialog></section>')
    page = (HERE / "template.html").read_text().replace("{{NAME}}", html.escape(NAME)).replace("{{PAGE}}", PAGE).replace("{{BODY}}", "".join(parts))
    (ROOT / "docs" / out).write_text(page)
    print(out, len(page), "characters")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "next-a.html")
