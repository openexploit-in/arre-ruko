"""Direction C, "The neighbour who knows". Builds docs/next-c.html from ../../messages. Run: python3 build.py [output name]"""
import html, math, pathlib, re, sys, urllib.parse

NAME = "Arre Ruko"
REPO = "https://github.com/openexploit-in/arre-ruko"
PAGE = "https://openexploit-in.github.io/arre-ruko/"
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
LANGS = [("hl", "Hinglish", "Hinglish", "hi-Latn"), ("hi", "Hindi", "हिंदी", "hi"), ("en", "English", "English", "en")]
# Each label is what the reader answers when she asks "Kya hua?"
SCAMS = [
    ("digital-arrest", "2026-12-27-digital-arrest", "call", {"hl": "Police ki video call aayi", "hi": "पुलिस की वीडियो कॉल आई", "en": "Got a video call from the police"}),
    ("challan", "2026-03-17-challan-apk", "file", {"hl": "WhatsApp par challan ki file aayi", "hi": "WhatsApp पर चालान की फ़ाइल आई", "en": "Got a challan file on WhatsApp"}),
    ("customer-care", "fake-helpline", "care", {"hl": "Google par customer care number mila", "hi": "Google पर कस्टमर केयर नंबर मिला", "en": "Found a customer care number on Google"}),
]
UI = {
    "hl": dict(ask="Arre ruko! Kya hua?", pick="Neeche apna jawab chunein", todo="Kya karna hai?", lang="Bhasha",
               help="Paise chale gaye? 1930 par call karein", send="WhatsApp par bhejein", share="Share karein", copy="Link copy karein", done="Copy ho gaya", back="Wapas", how="Yeh thagi kaise hoti hai?",
               foot=("Sarkari website nahi.", "Check: 28 Dec 2026."), err="Galti batayein"),
    "hi": dict(ask="अरे रुको! क्या हुआ?", pick="नीचे अपना जवाब चुनें", todo="क्या करना है?", lang="भाषा",
               help="पैसे चले गए? 1930 पर कॉल करें", send="WhatsApp पर भेजें", share="शेयर करें", copy="लिंक कॉपी करें", done="कॉपी हो गया", back="वापस", how="यह ठगी कैसे होती है?",
               foot=("सरकारी वेबसाइट नहीं।", "जाँच: 28 दिसंबर 2026।"), err="गलती बताएँ"),
    "en": dict(ask="Wait! What happened?", pick="Choose your answer below", todo="What should I do?", lang="Language",
               help="Money already gone? Call 1930", send="Send on WhatsApp", share="Share", copy="Copy link", done="Copied", back="Back", how="How does this scam work?",
               foot=("Not a government site.", "Checked 28 Dec 2026."), err="Report a mistake"),
}


def use(name, box, cls):
    return f'<svg class="{cls}" viewBox="{box}" aria-hidden="true" focusable="false"><use href="#{name}"/></svg>'


AUNTY = '<svg class="aunty" viewBox="0 0 240 320" preserveAspectRatio="xMidYMin slice" aria-hidden="true" focusable="false"><use href="#aunty"/></svg>'
PHONE, SHARE, BACK, GO = use("phone", "0 0 24 24", "ico"), use("share", "0 0 24 24", "ico"), use("back", "0 0 24 24", "ico"), use("go", "0 0 24 24", "ico go")


def rays(cx, cy, r, n):
    """n wedges of light around (cx, cy), as one path."""
    p = lambda k: f"{cx + r * math.cos(k * math.pi / n):.1f} {cy + r * math.sin(k * math.pi / n):.1f}"
    return "".join(f"M{cx} {cy}L{p(2 * i)}L{p(2 * i + 1)}Z" for i in range(n))


def inline(t):
    t = html.escape(t)
    t = re.sub(r"https?://\S+", lambda m: f'<a href="{m[0]}" rel="noopener">{html.escape(re.sub("^www.", "", urllib.parse.urlsplit(html.unescape(m[0])).netloc))}</a>', t)
    return re.sub(r"\*([^*]+)\*", r"<strong>\1</strong>", t)


def card(code, slug, msg, ui):
    """The buttons carry the whole message. A long "already happened" part gets a view of its own;
    a short one is, word for word, the text on the red 1930 button."""
    blocks = msg.split("\n\n")
    assert len(blocks) == 5, (slug, len(blocks))
    title = re.sub(r"[*🚫]", "", blocks[0]).strip()
    intro, steps, after, source = blocks[1:]
    head, *items = steps.split("\n")
    items = [re.fullmatch(r"\d+\. (.*)", i)[1] for i in items]
    question, answer = re.fullmatch(r"\*([^*]+)\* (.*)", after).groups()
    me, q = f"{code}-{slug}", html.escape(question)
    ask = panel = said = ""
    call = html.escape(ui["help"])
    if len(answer) > 80:
        ask = f'<a class="turn" href="#{me}-after">{q}{GO}</a>'
        said = f'<p class="title said">{q}</p>'
        panel = f'<div class="after" id="{me}-after"><h3>{q}</h3><p>{inline(answer)}</p></div>'
    else:
        assert "1930" in answer, slug
        call = inline(after)
    todo = f'<a class="turn todo" href="#{me}">{ui["todo"]}{GO}</a>'
    if panel:
        todo += f'<a class="turn todo back" href="#{me}">{BACK}{ui["back"]}</a>'
    alt = "" if panel else f'<a class="turn alt" href="#{me}-how">{ui["how"]}</a>'
    share = "https://wa.me/?text=" + urllib.parse.quote(msg)
    return (f'<article id="{me}"{"" if panel else ' class="merge"'}><div class="say">{AUNTY}<div class="bubble"><h2 class="title" tabindex="-1">{html.escape(title)}</h2>{said}</div></div>'
            f'<div class="steps"><h3>{inline(head)}</h3><ol>{"".join(f"<li><span>{inline(i)}</span></li>" for i in items)}</ol>'
            f'<div class="turns"><a class="turn" href="#{me}-how">{ui["how"]}{GO}</a>{ask}</div></div>'
            f'<div class="side"><div class="how" id="{me}-how"><h3>{ui["how"]}</h3><p>{inline(intro)}</p></div>{panel}<p class="src">{inline(source)}</p>{todo}</div>'
            f'<div class="act"><a class="btn wa" href="{share}" rel="noopener">{ui["send"]}</a>'
            f'<button type="button" class="btn share" data-share="{html.escape(title, quote=True)}" aria-label="{ui["share"]}" title="{ui["share"]}">{SHARE}</button>{alt}'
            f'<a class="btn help" href="tel:1930">{PHONE}<span>{call}</span></a></div></article>')


def build(out):
    parts = []
    for code, heading, _, tag in LANGS:
        ui, cards, answers = UI[code], [], []
        for slug, name, pic, label in SCAMS:
            src = (ROOT / "messages" / f"{name}.md").read_text()
            m = re.search(rf"^## {heading}\n\n```\n(.*?)\n```", src, re.S | re.M)
            assert m, (name, heading)
            cards.append(card(code, slug, m[1], ui))
            answers.append(f'<li><a href="#{code}-{slug}">{use(pic, "0 0 96 96", "pic")}<span>{label[code]}</span>{GO}</a></li>')
        parts.append(f'<section id="{code}" lang="{tag}"><div class="home"><div class="say">{AUNTY}<div class="bubble"><h2 class="title" tabindex="-1">{ui["ask"]}</h2><p>{ui["pick"]}</p></div></div>'
                     f'<ul class="answers">{"".join(answers)}</ul><div class="act"><a class="btn help" href="tel:1930">{PHONE}<span>{ui["help"]}</span></a></div></div>{"".join(cards)}'
                     f'<footer><span>{ui["foot"][0]} </span><span>{ui["foot"][1]}</span><a href="{REPO}/issues" rel="noopener">{ui["err"]}</a></footer>'
                     f'<dialog aria-label="{ui["share"]}"><p><strong>{ui["share"]}</strong></p><a data-to="https://www.facebook.com/sharer/sharer.php?u=URL">Facebook</a><a data-to="https://x.com/intent/post?text=TEXT&amp;url=URL">X</a>'
                     f'<a data-to="https://t.me/share/url?url=URL&amp;text=TEXT">Telegram</a><button type="button" data-copy data-done="{ui["done"]}">{ui["copy"]}</button><button type="button" data-close>{ui["back"]}</button></dialog></section>')
    nav = "".join(f'<a href="#{c}" data-lang="{c}" data-back="{UI[c]["back"]}" data-label="{UI[c]["lang"]}" lang="{t}">{l}</a>' for c, _, l, t in LANGS)
    page = (HERE / "template.html").read_text()
    for key, val in dict(NAME=html.escape(NAME), NAV=nav, PAGE=PAGE, RAYS=rays(120, 112, 110, 18), BODY="".join(parts)).items():
        page = page.replace("{{" + key + "}}", val)
    assert "{{" not in page
    (ROOT / "docs" / out).write_text(page)
    print(out, len(page), "characters")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "next-c.html")
