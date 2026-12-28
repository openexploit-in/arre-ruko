"""Builds docs/index.html from messages/*.md. Run: python3 build.py"""
import html, pathlib, re, urllib.parse

NAME = "Arre Ruko"
REPO = "https://github.com/openexploit-in/arre-ruko"
CHECKED = {"hi": "28 दिसंबर 2026", "hl": "28 December 2026", "en": "28 December 2026"}
ROOT = pathlib.Path(__file__).parent
ORDER = ["2026-12-27-digital-arrest", "2026-03-17-challan-apk", "fake-helpline"]
LANGS = [("hl", "Hinglish", "Hinglish", "hi-Latn"), ("hi", "Hindi", "हिंदी", "hi"), ("en", "English", "English", "en")]
UI = {
    "hi": dict(tag="यह ठगी है क्या? अब क्या करें?", intro="ठगी के आम तरीके, आसान भाषा में। पढ़ें, और घरवालों को WhatsApp पर भेजें।", help="पैसे चले गए? तुरंत 1930 पर कॉल करें", send="WhatsApp पर भेजें", copy="कॉपी करें", done="कॉपी हो गया",
               foot="यह सरकारी वेबसाइट नहीं है। हर जानकारी सरकारी स्रोत से ली गई है, जिसका लिंक साथ में है। जाँच की तारीख: {d}।", err="गलती दिखी? बताएँ"),
    "hl": dict(tag="Yeh thagi hai kya? Ab kya karein?", intro="Thagi ke aam tareeke, aasan bhasha mein. Padhein, aur gharwalon ko WhatsApp par bhejein.", help="Paise chale gaye? Turant 1930 par call karein", send="WhatsApp par bhejein", copy="Copy karein", done="Copy ho gaya",
               foot="Yeh sarkari website nahi hai. Har jaankari sarkari source se li gayi hai, jiska link saath mein hai. Check ki date: {d}.", err="Galti dikhi? Batayein"),
    "en": dict(tag="Is this a scam? What do I do now?", intro="Common scams in plain words. Read one, then send it to your family on WhatsApp.", help="Money already gone? Call 1930 now", send="Send on WhatsApp", copy="Copy", done="Copied",
               foot="This is not a government website. Every fact comes from an official source, linked with it. Checked on {d}.", err="Seen a mistake? Tell us"),
}


def inline(t):
    t = html.escape(t)
    t = re.sub(r"https?://\S+", lambda m: f'<a href="{m[0]}" rel="noopener">{html.escape(re.sub("^www.", "", urllib.parse.urlsplit(html.unescape(m[0])).netloc))}</a>', t)
    return re.sub(r"\*([^*]+)\*", r"<strong>\1</strong>", t)


def card(msg, ui):
    lines = msg.split("\n")
    title = re.sub(r"[*🚫]", "", lines[0]).strip()
    out, items = [], []
    for line in lines[1:] + [""]:
        m = re.match(r"\d+\. (.*)", line)
        if m:
            items.append(f"<li>{inline(m[1])}</li>")
            continue
        if items:
            out.append("<ol>" + "".join(items) + "</ol>")
            items = []
        if line.strip():
            out.append(f"<p>{inline(line)}</p>")
    share = "https://wa.me/?text=" + urllib.parse.quote(msg)
    return (f'<article><h2>{html.escape(title)}</h2>{"".join(out)}<div class="act"><a class="wa" href="{share}" rel="noopener">{ui["send"]}</a>'
            f'<button type="button" data-msg="{html.escape(msg, quote=True)}" data-done="{ui["done"]}">{ui["copy"]}</button></div></article>')


def build():
    parts = []
    for code, head, label, tag in LANGS:
        ui, cards = UI[code], []
        for name in ORDER:
            src = (ROOT / "messages" / f"{name}.md").read_text()
            m = re.search(rf"^## {head}\n\n```\n(.*?)\n```", src, re.S | re.M)
            assert m, (name, head)
            cards.append(card(m[1], ui))
        parts.append(f'<section id="{code}" lang="{tag}"><p class="tag">{ui["tag"]}</p><p class="intro">{ui["intro"]}</p><a class="help" href="tel:1930">{ui["help"]}</a>'
                     + "".join(cards) + f'<footer><p>{ui["foot"].format(d=CHECKED[code])}</p><p><a href="{REPO}/issues" rel="noopener">{ui["err"]}</a></p></footer></section>')
    nav = "".join(f'<a href="#{c}" lang="{t}">{l}</a>' for c, _, l, t in LANGS)
    page = (ROOT / "template.html").read_text().replace("{{NAME}}", html.escape(NAME)).replace("{{NAV}}", nav).replace("{{BODY}}", "".join(parts))
    (ROOT / "docs").mkdir(exist_ok=True)
    (ROOT / "docs" / "index.html").write_text(page)
    print(len(page), "characters")


if __name__ == "__main__":
    build()
