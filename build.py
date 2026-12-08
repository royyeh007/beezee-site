"""Builds the BeeZee website into public/.

    pip install markdown
    python build.py

Fill in SETTINGS once and every page picks it up. Anything still in
[BRACKETS] shows highlighted on the page so it is easy to spot.
The legal texts in content/ come from docs/legal/ in the app repo.
"""

import html
import pathlib
import re

import markdown

# ---- Fill these in -------------------------------------------------------
SETTINGS = {
    "[SUPPORT EMAIL]": "support@getbeezee.app",
    "[OWNER LEGAL NAME]": "",  # e.g. "TD Solve LLC"
    '[OWNER LEGAL NAME, e.g. "TD Solve LLC"]': "",  # same value as above
    "[POSTAL ADDRESS]": "",
    "[DATE]": "",  # effective date, e.g. "December 13, 2026"
}
APP_STORE_URL = ""  # set on launch day; until then the page says "Coming soon"
# --------------------------------------------------------------------------

ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "public"

LEGAL = [
    ("privacy", "Privacy Policy"),
    ("terms", "Terms of Use"),
    ("delete-account", "Delete your account"),
]


def fill(text: str) -> str:
    # The name placeholder with an example is filled from the plain one.
    name = SETTINGS.get("[OWNER LEGAL NAME]")
    if name:
        SETTINGS['[OWNER LEGAL NAME, e.g. "TD Solve LLC"]'] = name
    for key, value in SETTINGS.items():
        if value:
            text = text.replace(key, value)
    return text


def mark_blanks(page_html: str) -> str:
    # Highlight any [BRACKETED] blank left, but not markdown link text.
    return re.sub(r"\[([A-Z0-9][^\]<>]{0,120})\]", r'<mark class="blank">[\1]</mark>', page_html)


def page(title: str, body: str, description: str, home: bool = False) -> str:
    email = SETTINGS["[SUPPORT EMAIL]"] or "[SUPPORT EMAIL]"
    sprite = (ROOT / "content" / "sprite.svg").read_text()
    script = '<script src="site.js" defer></script>' if home else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:image" content="https://getbeezee.app/og.png">
<meta name="theme-color" content="#FFC83D">
<link rel="icon" href="bee.svg" type="image/svg+xml">
<link rel="preload" href="fonts/Fredoka.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="style.css">
{script}
</head>
<body class="{'home' if home else 'doc'}">
{sprite.replace('</svg>', HEX_SYMBOL + '</svg>', 1)}
<header class="top">
  <a class="brand" href="index.html"><span class="zee logo"><img class="w" src="bee-wings.svg" alt=""><img src="bee-body.svg" alt=""></span>BeeZee</a>
  <nav><a href="index.html#how">How it works</a><a href="index.html#pricing">Pricing</a><a href="support.html">Help</a></nav>
</header>
<main>
{body}
</main>
<footer>
  <div class="f-in">
    <a class="brand small" href="index.html"><img src="bee.svg" alt="" width="28" height="28">BeeZee</a>
    <p class="f-links"><a href="privacy.html">Privacy</a><a href="terms.html">Terms</a><a href="support.html">Help</a><a href="delete-account.html">Delete account</a></p>
    <p>Questions? <a href="mailto:{html.escape(email)}">{html.escape(email)}</a></p>
    <p class="made">Made with honey for families everywhere.</p>
  </div>
</footer>
</body>
</html>
"""


def hexpts(cx, cy, r):
    import math
    return " ".join(f"{cx + r * math.cos(math.pi / 3 * i):.1f},{cy + r * math.sin(math.pi / 3 * i):.1f}" for i in range(6))


HEX_SYMBOL = '<symbol id="comb" viewBox="0 0 120 72">' + "".join(
    f'<polygon points="{hexpts(x, y, 10)}" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linejoin="round"/>'
    for x, y in [(74, 14), (91, 24), (108, 14), (91, 44), (108, 34), (108, 54)]) + "</symbol>"


def legal_pages() -> None:
    for slug, title in LEGAL:
        src = (ROOT / "content" / f"{slug}.md").read_text()
        src = re.sub(r"<!--.*?-->", "", src, flags=re.S)  # drop drafting notes
        src = fill(src)
        body = markdown.markdown(src, extensions=["tables", "sane_lists"])
        body = re.sub(r'href="([a-z-]+)\.md"', r'href="\1.html"', body)
        body = mark_blanks(body)
        out = page(f"{title} · BeeZee", f'<article class="legal">{body}</article>',
                   f"BeeZee {title.lower()}.")
        (OUT / f"{slug}.html").write_text(out)


def simple_pages() -> None:
    for name in ("index", "support"):
        src = fill((ROOT / "content" / f"{name}.html").read_text())
        if APP_STORE_URL:
            src = src.replace("<!--APPSTORE-->", f'<a class="store" href="{html.escape(APP_STORE_URL)}"><span><small>Download on the</small>App Store</span></a>')
        else:
            src = src.replace("<!--APPSTORE-->", '<span class="store soon"><span><small>Coming soon to the</small>App Store</span></span>')
        title, desc, body = src.split("\n---\n", 2)
        out = page(title.strip(), mark_blanks(body), desc.strip(), home=(name == "index"))
        (OUT / f"{name}.html").write_text(out)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    legal_pages()
    simple_pages()
    left = sorted({m for f in OUT.glob("*.html") for m in re.findall(r'<mark class="blank">(\[[^<]*\])</mark>', f.read_text())})
    print("Built", len(list(OUT.glob("*.html"))), "pages.")
    if left:
        print("Still to fill in:", *left, sep="\n  ")
