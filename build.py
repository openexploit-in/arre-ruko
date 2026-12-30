"""Builds docs/index.html from messages/*.md. Run: python3 build.py [output name]"""
import html, pathlib, re, sys, urllib.parse

NAME = "Arre Ruko"
REPO = "https://github.com/openexploit-in/arre-ruko"
PAGE = "https://openexploit-in.github.io/arre-ruko/"
CHANNEL = ""  # the WhatsApp Channel's link; while it is empty, captions give only the channel's name
ROOT = pathlib.Path(__file__).resolve().parent
ICON = '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" aria-hidden="true"><circle cx="18" cy="5" r="3"/><circle cx="6" cy="12" r="3"/><circle cx="18" cy="19" r="3"/><path d="M8.6 10.5l6.8-4M8.6 13.5l6.8 4"/></svg>'
LANGS = [("hl", "Hinglish", "Hinglish", "hi-Latn"), ("hi", "Hindi", "हिंदी", "hi"), ("en", "English", "English", "en")]
# slug, message file, name on the home screen, words inside the drawing: (x, y, size, colour, weight, text), all taken from the messages
SCAMS = [
    ("digital-arrest", "2026-12-27-digital-arrest", {"hl": "Police ki video call", "hi": "पुलिस की वीडियो कॉल", "en": "Police video call"},
     {"hl": ["“Digital arrest”"], "hi": ["“डिजिटल अरेस्ट”"], "en": ["“Digital arrest”"]}, [(120, 48, 18, "#24160e", 700, "middle")]),
    ("challan", "2026-03-17-challan-apk", {"hl": "Challan ki file", "hi": "चालान की फ़ाइल", "en": "Challan file"},
     {"hl": ["Aapka challan", "kata hai"], "hi": ["आपका चालान", "कटा है"], "en": ["Your vehicle challan", "has been generated"]},
     [(34, 158, 17, "#24160e", 500, "start"), (34, 179, 17, "#24160e", 500, "start")]),
    ("customer-care", "fake-helpline", {"hl": "Customer care number", "hi": "कस्टमर केयर नंबर", "en": "Customer care number"},
     {"hl": ["customer care"], "hi": ["कस्टमर केयर"], "en": ["customer care"]}, [(62, 51, 18, "#24160e", 500, "start")]),
]
UI = {
    "hl": dict(ask="Phone par kya dikha?", stamp="Ruko!", do="Kya karein", how="Thagi kaise hoti hai",
               help="Paise chale gaye? 1930 par call karein", send="WhatsApp par bhejein", share="Share karein", save="Photo save karein", lost="*Paise chale gaye?* Turant *1930* par call karein.", spread="Apne ghar walon ko bhi bhejein.", follow="Har Wednesday nayi post. Channel follow karein:", copy="Link copy karein", done="Copy ho gaya", back="Wapas",
               foot="Sarkari website nahi. Check: 28 Dec 2026.", err="Galti batayein"),
    "hi": dict(ask="फ़ोन पर क्या दिखा?", stamp="रुको!", do="क्या करें", how="ठगी कैसे होती है",
               help="पैसे चले गए? 1930 पर कॉल करें", send="WhatsApp पर भेजें", share="शेयर करें", save="फ़ोटो सेव करें", lost="*पैसे चले गए?* तुरंत *1930* पर कॉल करें।", spread="अपने घरवालों को भी भेजें।", follow="हर बुधवार नई पोस्ट। चैनल फ़ॉलो करें:", copy="लिंक कॉपी करें", done="कॉपी हो गया", back="वापस",
               foot="सरकारी वेबसाइट नहीं। जाँच: 28 दिसंबर 2026।", err="गलती बताएँ"),
    "en": dict(ask="What did you see on your phone?", stamp="Stop!", do="What to do", how="How the scam works",
               help="Money already gone? Call 1930", send="Send on WhatsApp", share="Share", save="Save picture", lost="*Money already gone?* Call *1930* at once.", spread="Send this to your family too.", follow="New post every Wednesday. Follow the channel:", copy="Copy link", done="Copied", back="Back",
               foot="Not a government site. Checked 28 Dec 2026.", err="Report a mistake"),
}


def inline(t):
    t = html.escape(t)
    t = re.sub(r"https?://\S+", lambda m: f'<a href="{m[0]}" rel="noopener">{html.escape(re.sub("^www.", "", urllib.parse.urlsplit(html.unescape(m[0])).netloc))}</a>', t)
    return re.sub(r"\*([^*]+)\*", r"<strong>\1</strong>", t)


def picture(code, slug, words, spots):
    text = "".join(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{html.escape(w)}</text>'
                   for w, (x, y, size, fill, weight, anchor) in zip(words[code], spots))
    return f'<svg class="phone" viewBox="0 0 240 400" preserveAspectRatio="xMidYMin slice"><use href="#p-{slug}"/>{text}</svg>'


# A scam whose first aid is more than "call 1930" gets its own caption line, shortened from its message.
LOST = {("challan", "hl"): "*App install ho gaya?* Mobile data aur Wi-Fi band karein, doosre phone se bank ko batayein. Paise gaye hon to turant *1930* par call karein.",
        ("challan", "hi"): "*ऐप इंस्टॉल हो गया?* मोबाइल डेटा और Wi-Fi बंद करें, दूसरे फ़ोन से बैंक को बताएँ। पैसे गए हों तो तुरंत *1930* पर कॉल करें।",
        ("challan", "en"): "*Already installed it?* Turn off mobile data and Wi-Fi, and tell your bank from another phone. If money has gone, call *1930* at once."}


def caption(title, code, slug):
    """Goes under the shared picture. No website link (owner's call, 2026-12-30): only the channel."""
    follow = f'{UI[code]["follow"]} *{NAME}*' + (f"\n{CHANNEL}" if CHANNEL else "")
    return f'*{title}* 🚫\n\n{LOST.get((slug, code), UI[code]["lost"])}\n\n{UI[code]["spread"]}\n\n{follow}'


def card(code, slug, msg, ui, pic):
    """The buttons carry the whole message. On screen: picture and title always, then three parts, side by side
    on a laptop and one tap apart on a phone."""
    blocks = msg.split("\n\n")
    title = re.sub(r"[*🚫]", "", blocks[0]).strip()
    assert len(blocks) == 5, (slug, len(blocks))
    intro, steps, after, source = blocks[1:]
    head, *items = steps.split("\n")
    items = [re.fullmatch(r"\d+\. (.*)", i)[1] for i in items]
    question, answer = re.fullmatch(r"\*([^*]+)\* (.*)", after).groups()
    send = "https://wa.me/?text=" + urllib.parse.quote(msg)
    tab = lambda key, label: f'<button type="button" data-part="{key}" aria-pressed="{"true" if key == "steps" else "false"}">{html.escape(label)}</button>'
    return (f'<article id="{code}-{slug}" class="{slug}" data-part="steps">'
            f'<div class="pic" aria-hidden="true">{pic}<span class="stamp">{ui["stamp"]}</span></div><h2>{html.escape(title)}</h2>'
            f'<div class="body"><div class="tabs">{tab("steps", ui["do"])}{tab("how", ui["how"])}{tab("after", question)}</div>'
            f'<div class="how"><p>{inline(intro)}</p></div>'
            f'<div class="steps"><p>{inline(head)}</p><ol>{"".join(f"<li>{inline(i)}</li>" for i in items)}</ol></div>'
            f'<div class="after"><p><strong>{html.escape(question)}</strong> {inline(answer)}</p></div>'
            f'<p class="src">{inline(source)}</p>'
            f'<div class="act"><a class="wa" href="{html.escape(send)}" rel="noopener">{ui["send"]}</a>'
            f'<button type="button" class="share" data-share="{html.escape(title, quote=True)}" data-caption="{html.escape(caption(title, code, slug), quote=True)}" aria-label="{ui["share"]}" title="{ui["share"]}">{ICON}</button></div></div></article>')


def build(out):
    parts = []
    for code, heading, _, tag in LANGS:
        ui, cards, tiles = UI[code], [], []
        for slug, name, label, words, spots in SCAMS:
            src = (ROOT / "messages" / f"{name}.md").read_text(encoding="utf-8")
            m = re.search(rf"^## {heading}\n\n```\n(.*?)\n```", src, re.S | re.M)
            assert m, (name, heading)
            pic = picture(code, slug, words, spots)
            cards.append(card(code, slug, m[1], ui, pic))
            tiles.append(f'<a class="tile {slug}" href="#{code}-{slug}"><span class="pic" aria-hidden="true">{pic}</span><span class="name">{label[code]}</span></a>')
        parts.append(f'<section id="{code}" lang="{tag}" data-back="{ui["back"]}" data-note="{re.split("[.।]", ui["foot"])[0]}"><div class="home"><h2>{ui["ask"]}</h2><div class="tiles">{"".join(tiles)}</div></div>{"".join(cards)}'
                     f'<div class="base"><a class="help" href="tel:1930"><svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><use href="#p-call"/></svg><span>{ui["help"]}</span></a>'
                     f'<footer><span>{ui["foot"]}</span> <a href="{REPO}/issues" rel="noopener">{ui["err"]}</a></footer></div>'
                     f'<dialog><p><strong>{ui["share"]}</strong></p><a data-save download="arre-ruko.png" hidden>{ui["save"]}</a><a data-to="https://www.facebook.com/sharer/sharer.php?u=URL">Facebook</a><a data-to="https://x.com/intent/post?text=TEXT&amp;url=URL">X</a>'
                     f'<a data-to="https://t.me/share/url?url=URL&amp;text=TEXT">Telegram</a><button type="button" data-copy data-done="{ui["done"]}">{ui["copy"]}</button><button type="button" data-close>{ui["back"]}</button></dialog></section>')
    nav = "".join(f'<a href="#{c}" data-lang="{c}" lang="{t}">{l}</a>' for c, _, l, t in LANGS)
    page = (ROOT / "template.html").read_text(encoding="utf-8").replace("{{NAME}}", html.escape(NAME)).replace("{{NAV}}", nav).replace("{{PAGE}}", PAGE).replace("{{BODY}}", "".join(parts))
    (ROOT / "docs" / out).write_text(page, encoding="utf-8")
    print(out, len(page), "characters")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else "index.html")
