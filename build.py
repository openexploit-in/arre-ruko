"""Builds docs/index.html from messages/*.md. Run: python3 build.py [output name]"""
import html, pathlib, re, sys, urllib.parse

NAME = "Arre Ruko"
REPO = "https://github.com/openexploit-in/arre-ruko"
PAGE = "https://openexploit-in.github.io/arre-ruko/"
ICON = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="M8.6 10.5l6.8-4M8.6 13.5l6.8 4"/></svg>'
ROOT = pathlib.Path(__file__).parent
LANGS = [("hl", "Hinglish", "Hinglish", "hi-Latn"), ("hi", "Hindi", "हिंदी", "hi"), ("en", "English", "English", "en")]
SCAMS = [
    ("digital-arrest", "2026-12-27-digital-arrest", {"hl": "Police ki video call", "hi": "पुलिस की वीडियो कॉल", "en": "Police video call"}),
    ("challan", "2026-03-17-challan-apk", {"hl": "Challan ki file", "hi": "चालान की फ़ाइल", "en": "Challan file"}),
    ("customer-care", "fake-helpline", {"hl": "Customer care number", "hi": "कस्टमर केयर नंबर", "en": "Customer care number"}),
]
UI = {
    "hl": dict(pick="Kaunsi thagi?", help="Paise chale gaye? 1930 par call karein", send="WhatsApp par bhejein", share="Share karein", copy="Link copy karein", done="Copy ho gaya", back="Wapas", how="Yeh thagi kaise hoti hai?",
               foot="Sarkari website nahi. Check: 28 Dec 2026.", err="Galti batayein"),
    "hi": dict(pick="कौन सी ठगी?", help="पैसे चले गए? 1930 पर कॉल करें", send="WhatsApp पर भेजें", share="शेयर करें", copy="लिंक कॉपी करें", done="कॉपी हो गया", back="वापस", how="यह ठगी कैसे होती है?",
               foot="सरकारी वेबसाइट नहीं। जाँच: 28 दिसंबर 2026।", err="गलती बताएँ"),
    "en": dict(pick="Which scam?", help="Money already gone? Call 1930", send="Send on WhatsApp", share="Share", copy="Copy link", done="Copied", back="Back", how="How does this scam work?",
               foot="Not a government site. Checked 28 Dec 2026.", err="Report a mistake"),
}


def inline(t):
    t = html.escape(t)
    t = re.sub(r"https?://\S+", lambda m: f'<a href="{m[0]}" rel="noopener">{html.escape(re.sub("^www.", "", urllib.parse.urlsplit(html.unescape(m[0])).netloc))}</a>', t)
    return re.sub(r"\*([^*]+)\*", r"<strong>\1</strong>", t)


def card(code, slug, msg, ui):
    """The buttons carry the whole message. On screen, a long "it already happened" part gets its own tap;
    a short one only says "call 1930", which the red button on every screen already does."""
    blocks = msg.split("\n\n")
    title = re.sub(r"[*🚫]", "", blocks[0]).strip()
    assert len(blocks) == 5, (slug, len(blocks))
    intro, steps, after, source = blocks[1:]
    head, *items = steps.split("\n")
    items = [re.fullmatch(r"\d+\. (.*)", i)[1] for i in items]
    main = f'<div class="intro"><p>{inline(intro)}</p><button type="button" class="more" data-how>{ui["back"]}</button></div><div class="steps"><p>{inline(head)}</p><ol>{"".join(f"<li>{inline(i)}</li>" for i in items)}</ol><button type="button" class="more ask" data-how>{ui["how"]}</button></div>'
    question, answer = re.fullmatch(r"\*([^*]+)\* (.*)", after).groups()
    extra = more = ""
    if len(answer) > 80:
        more = f'<button type="button" class="q" data-more>{html.escape(question)}</button>'
        extra = f'<div class="after"><p><strong>{html.escape(question)}</strong></p><p>{inline(answer)}</p><button type="button" class="more" data-more>{ui["back"]}</button></div>'
    else:
        assert "1930" in answer, slug
    share = "https://wa.me/?text=" + urllib.parse.quote(msg)
    return (f'<article id="{code}-{slug}"><h2>{html.escape(title)}</h2><div class="main">{main}</div>{extra}<p class="src">{inline(source)}</p>'
            f'<div class="act{" two" if more else ""}"><a class="wa" href="{share}" rel="noopener">{ui["send"]}</a>{more}'
            f'<button type="button" class="share" data-share="{html.escape(title, quote=True)}" aria-label="{ui["share"]}" title="{ui["share"]}">{ICON}</button></div></article>')


def build(out):
    parts = []
    for code, heading, _, tag in LANGS:
        ui, cards, tabs = UI[code], [], []
        for slug, name, label in SCAMS:
            src = (ROOT / "messages" / f"{name}.md").read_text()
            m = re.search(rf"^## {heading}\n\n```\n(.*?)\n```", src, re.S | re.M)
            assert m, (name, heading)
            cards.append(card(code, slug, m[1], ui))
            tabs.append(f'<a href="#{code}-{slug}">{label[code]}</a>')
        parts.append(f'<section id="{code}" lang="{tag}"><nav class="tabs" aria-label="{ui["pick"]}">{"".join(tabs)}</nav>{"".join(cards)}'
                     f'<a class="help" href="tel:1930">{ui["help"]}</a><footer>{ui["foot"]} <a href="{REPO}/issues" rel="noopener">{ui["err"]}</a></footer>'
                     f'<dialog><p><strong>{ui["share"]}</strong></p><a data-to="https://www.facebook.com/sharer/sharer.php?u=URL">Facebook</a><a data-to="https://x.com/intent/post?text=TEXT&amp;url=URL">X</a>'
                     f'<a data-to="https://t.me/share/url?url=URL&amp;text=TEXT">Telegram</a><button type="button" data-copy data-done="{ui["done"]}">{ui["copy"]}</button><button type="button" data-close>{ui["back"]}</button></dialog></section>')
    nav = "".join(f'<a href="#{c}" data-lang="{c}" lang="{t}">{l}</a>' for c, _, l, t in LANGS)
    page = (ROOT / "template.html").read_text().replace("{{NAME}}", html.escape(NAME)).replace("{{NAV}}", nav).replace("{{PAGE}}", PAGE).replace("{{BODY}}", "".join(parts))
    (ROOT / "docs" / out).write_text(page)
    print(out, len(page), "characters")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "index.html")
