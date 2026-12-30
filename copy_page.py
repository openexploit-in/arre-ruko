"""Builds docs/copy.html (the channel's texts with a copy button each, for posting from the phone) and CHANNEL.md (the same texts). Run: python3 copy_page.py"""
import html, pathlib, re

from build import PAGE, caption

ROOT = pathlib.Path(__file__).resolve().parent
ABOUT = """Thagi se bachne ke aasan message, family ko forward karne ke liye. Hinglish, Hindi aur English mein. Har message ke saath sarkari source.

Paise chale gaye? Turant 1930 par call karein.

Yeh sarkari channel nahi hai.
https://openexploit-in.github.io/arre-ruko/"""
POSTS = [("Post 1 (30 Dec): police video call", "2026-12-27-digital-arrest", "digital-arrest"), ("Post 2 (6 Jan): challan file", "2026-03-17-challan-apk", "challan"), ("Post 3 (13 Jan): customer care number", "fake-helpline", "customer-care")]


def post(name, slug):
    title = re.search(r"^## Hinglish\n\n```\n(.*?)\n", (ROOT / "messages" / f"{name}.md").read_text(encoding="utf-8"), re.S | re.M)[1]
    return caption(re.sub(r"[*🚫]", "", title).strip(), "hl", slug) + f"{PAGE}#hl-{slug}"


def picture(slug):
    return f'<p>1. Press and hold the picture to save it. 2. Copy the text for the caption.</p><img class="post" src="post-{slug}.png" alt="">' if slug else ""


texts = [("Channel description", ABOUT, None)] + [(label, post(name, slug), slug) for label, name, slug in POSTS]
blocks = "".join(f'<section><h2>{html.escape(t)}</h2>{picture(slug)}<button type="button">Copy</button><textarea readonly rows="7">{html.escape(b)}</textarea></section>' for t, b, slug in texts)
(ROOT / "docs" / "copy.html").write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Arre Ruko: copy</title>
<style>:root{{color-scheme:only light}}body{{margin:0 auto;max-width:560px;padding:14px;background:#fff8ea;color:#24160e;font:18px/1.45 system-ui,sans-serif}}h2{{font-size:20px;margin:22px 0 8px}}p{{margin:0 0 8px}}img{{width:180px;border-radius:16px;display:block}}img.post{{width:100%;margin-bottom:10px}}
button{{width:100%;min-height:54px;border:0;border-radius:14px;background:#0b6b3a;color:#fff;font:700 19px system-ui,sans-serif}}textarea{{width:100%;box-sizing:border-box;margin-top:8px;padding:10px;border:2px solid #d9c6a8;border-radius:12px;background:#fff;color:inherit;font:16px/1.4 system-ui,sans-serif}}</style></head>
<body><h2>Channel photo (press and hold to save)</h2><img src="channel.png" alt="Red stop hand on yellow">{blocks}
<script>
document.addEventListener('click',function(e){{
  var b=e.target.closest('button');if(!b)return;var t=b.nextElementSibling;
  function say(w){{b.textContent=w;setTimeout(function(){{b.textContent='Copy'}},2500)}}
  function old(){{t.focus();t.setSelectionRange(0,t.value.length);say(document.execCommand('copy')?'Copied':'Text is selected: tap Copy in the menu')}}
  if(navigator.clipboard)navigator.clipboard.writeText(t.value).then(function(){{say('Copied')}},old);else old();
}});
</script></body></html>
""", encoding="utf-8")

notes = f"# WhatsApp Channel: texts to paste\n\nMade by `copy_page.py`. Photo: [channel.png]({PAGE}channel.png)\n\nOne post every Wednesday, in this order: the picture (drawn by `post_images.py`) with this short caption.\n"
for t, b, slug in [("Channel name", "Arre Ruko", None)] + texts:
    notes += f"\n## {t}\n\n" + (f"Picture: [post-{slug}.png]({PAGE}post-{slug}.png)\n\n" if slug else "") + f"```\n{b}\n```\n"
(ROOT / "CHANNEL.md").write_text(notes, encoding="utf-8")
