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

import json

import markdown

import i18n

# ---- Fill these in -------------------------------------------------------
SETTINGS = {
    "[SUPPORT EMAIL]": "support@getbeezee.app",
    "[OWNER LEGAL NAME]": "",  # e.g. "TD Solve LLC"
    '[OWNER LEGAL NAME, e.g. "TD Solve LLC"]': "",  # same value as above
    "[POSTAL ADDRESS]": "",
    "[DATE]": "",  # effective date, e.g. "December 13, 2026"
}
APP_ID = "6844780230"
# No country in the link, so Apple opens each visitor's own App Store.
APP_PT = "128515233"  # App Store Connect provider token, for campaign links
# Campaign link: App Store Connect > Analytics > Campaigns counts downloads per "ct" name.
APP_STORE_URL = f"https://apps.apple.com/app/id{APP_ID}?pt={APP_PT}&ct=website&mt=8"  # empty: the page says "Coming soon"
# --------------------------------------------------------------------------

# Apple's official "Download on the App Store" badge, in each page's language
# (Apple doesn't allow a homemade one). Files from
# https://toolbox.marketingtools.apple.com/api/badges/download-on-the-app-store/black/<locale>
BADGE_LOCALE = {"en": "en-us", "es": "es-es", "fr": "fr-fr", "hi": "hi-in", "ja": "ja-jp",
                "ko": "ko-kr", "ru": "ru-ru", "zh-Hans": "zh-cn", "zh-Hant": "zh-tw"}


ANDROID_NOTE = "Android version coming soon. iPhone and Android will work together."


def badge(code: str) -> str:
    local = f"badges/app-store-{BADGE_LOCALE[code]}.svg"
    if (OUT / local).exists():
        # each language's badge has its own width; keep its shape
        w, h = (float(x) for x in re.search(r'<svg[^>]*\bwidth="([\d.]+)"[^>]*\bheight="([\d.]+)"', (OUT / local).read_text()).groups())
        src, width = local, round(w / h * 54)
    else:
        src, width = f"https://toolbox.marketingtools.apple.com/api/badges/download-on-the-app-store/black/{BADGE_LOCALE[code]}", 162
    return f'<img src="{src}" alt="Download on the App Store" width="{width}" height="54">'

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


MAIL_SUBJECT = "BeeZee support"


def tag_mail(page_html: str) -> str:
    # Every support email starts with a BeeZee subject, so it's easy to spot in the inbox.
    email = re.escape(SETTINGS["[SUPPORT EMAIL]"] or "[SUPPORT EMAIL]")
    subject = MAIL_SUBJECT.replace(" ", "%20")
    return re.sub(rf'href="mailto:({email})"', rf'href="mailto:\1?subject={subject}"', page_html)


def mark_blanks(page_html: str) -> str:
    # Highlight any [BRACKETED] blank left, but not markdown link text.
    return re.sub(r"\[([A-Z0-9][^\]<>]{0,120})\]", r'<mark class="blank">[\1]</mark>', page_html)


def href(name: str, suffix: str) -> str:
    """The page's file in a language: index -> es.html, support -> support-es.html."""
    if not suffix:
        return f"{name}.html"
    return f"{suffix}.html" if name == "index" else f"{name}-{suffix}.html"


def switcher(name: str, code: str) -> str:
    items = "".join(
        f'<a href="./{href(name, suf)}" hreflang="{hl}" lang="{hl}" data-lang="{c}"{" aria-current=\"true\"" if c == code else ""}>{label}</a>'
        for c, suf, label, hl in i18n.LANGS)
    here = next(label for c, _, label, _ in i18n.LANGS if c == code)
    return f'<details class="lang"><summary aria-label="Language"><svg><use href="#i-globe"/></svg><span>{here}</span></summary><div class="lang-menu">{items}</div></details>' + REMEMBER


REMEMBER = """<script>document.addEventListener('click',function(e){var a=e.target.closest&&e.target.closest('.lang-menu a');if(a)try{localStorage.setItem('bz-lang',a.getAttribute('data-lang'))}catch(_){}});</script>"""

SRC = """<script>(function(){var m=/[?&]src=([a-z0-9-]{1,20})(&|$)/i.exec(location.search);if(!m)return;var ct='web-'+m[1].toLowerCase();document.addEventListener('DOMContentLoaded',function(){document.querySelectorAll('a[href*="apps.apple.com"]').forEach(function(a){a.href=a.href.replace(/ct=[^&]*/,'ct='+ct)})})})();</script>"""

DETECT = """<script>(function(){try{if(localStorage.getItem('bz-lang'))return;var m={es:'es',fr:'fr',hi:'hi',ja:'ja',ko:'ko',ru:'ru'};var ls=navigator.languages||[navigator.language];for(var i=0;i<ls.length;i++){var l=(ls[i]||'').toLowerCase();if(l.indexOf('en')===0)return;if(l.indexOf('zh')===0){location.replace((/hant|tw|hk|mo/.test(l)?'zh-hant.html':'zh-hans.html')+location.search);return;}var b=l.split('-')[0];if(m[b]){location.replace(m[b]+'.html'+location.search);return;}}}catch(e){}})();</script>"""


def page(title: str, body: str, description: str, home: bool = False, code: str = "en", name: str = "", js: str = "") -> str:
    email = SETTINGS["[SUPPORT EMAIL]"] or "[SUPPORT EMAIL]"
    sprite = (ROOT / "content" / "sprite.svg").read_text()
    script = (js + '<script src="site.js" defer></script>') if home else ""
    suffix = next(suf for c, suf, *_ in i18n.LANGS if c == code)
    lang_attr = next(hl for c, _, _, hl in i18n.LANGS if c == code)
    alts = ""
    if name:
        alts = "".join(f'<link rel="alternate" hreflang="{hl}" href="https://getbeezee.app/{href(name, suf)}">' for c, suf, _, hl in i18n.LANGS)
        alts += f'<link rel="alternate" hreflang="x-default" href="https://getbeezee.app/{href(name, "")}">'
    detect = DETECT if (home and code == "en") else ""
    home_href = href("index", suffix)
    support_href = href("support", suffix)
    fs_href = href("family-sharing", suffix)
    return f"""<!DOCTYPE html>
<html lang="{lang_attr}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<meta property="og:title" content="{html.escape(title)}">
<meta property="og:description" content="{html.escape(description)}">
<meta property="og:image" content="https://getbeezee.app/og.png">
<meta name="theme-color" content="#FFC83D">
{f'<meta name="apple-itunes-app" content="app-id={APP_ID}, affiliate-data=pt={APP_PT}&amp;ct=smartbanner">' if APP_STORE_URL else ""}
{detect}{alts}
<link rel="icon" href="bee.svg" type="image/svg+xml">
<link rel="preload" href="fonts/Fredoka.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="style.css">
{APP_MODE if name == "family-sharing" else ""}{SRC if APP_STORE_URL else ""}{script}
</head>
<body class="{'home' if home else 'doc'}">
{sprite.replace('</svg>', HEX_SYMBOL + '</svg>', 1)}
<header class="top">
  <a class="brand" href="{home_href}"><span class="zee logo"><img class="w" src="bee-wings.svg" alt=""><img src="bee-body.svg" alt=""></span>BeeZee</a>
  <nav><a href="{home_href}#how">How it works</a><a href="{home_href}#pricing">Pricing</a><a href="{fs_href}">Family Sharing</a><a href="{support_href}">Help</a>{switcher(name, code) if name else ""}</nav>
</header>
<main>
{body}
</main>
<footer>
  <div class="f-in">
    <a class="brand small" href="{home_href}"><img src="bee.svg" alt="" width="28" height="28">BeeZee</a>
    <p class="f-links"><a href="privacy.html">Privacy</a><a href="terms.html">Terms</a><a href="{fs_href}">Family Sharing</a><a href="{support_href}">Help</a><a href="delete-account.html">Delete account</a></p>
    <p>Questions? <a href="mailto:{html.escape(email)}">{html.escape(email)}</a></p>
    <p class="made">Made with honey for families everywhere.</p>
  </div>
</footer>
</body>
</html>
"""


# Opened from the app with ?app=1 (on the child's phone, behind the parent PIN):
# no way to browse anywhere else from there (C2), so every link is removed.
APP_MODE = """<script>if(/[?&]app=1/.test(location.search)){document.documentElement.className+=' in-app';document.addEventListener('DOMContentLoaded',function(){document.querySelectorAll('header.top nav, footer, .app-hide').forEach(function(e){e.remove()});document.querySelectorAll('a').forEach(function(a){a.removeAttribute('href')})})}</script>"""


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
        (OUT / f"{slug}.html").write_text(tag_mail(out))


JS_STRINGS = ["Sound on", "Replay", "{{n}} honey days this week", "1 honey day this week", "Do your tasks to fill a cell",
              "A full comb! Something new grew", "World complete! Fly to the {{world}}", "Welcome to the {{world}}!",
              "Week {{n}} of 4", "World {{n}}"]
NAMES = json.loads((ROOT / "content" / "i18n" / "worldnames.json").read_text())


def simple_pages() -> None:
    missing = {}
    for code, suffix, *_ in i18n.LANGS:
        table = i18n.load(code) if code != "en" else {}
        miss = set()
        for name in ("index", "support", "family-sharing"):
            src = fill((ROOT / "content" / f"{name}.html").read_text())
            if APP_STORE_URL:
                src = src.replace("<!--APPSTORE-->", f'<div class="get-app"><a class="store-badge" href="{html.escape(APP_STORE_URL)}">{badge(code)}</a><p class="android-soon">{ANDROID_NOTE}</p></div>')
            else:
                src = src.replace("<!--APPSTORE-->", '<span class="store soon"><span><small>Coming soon to the</small>App Store</span></span>')
            title, desc, body = src.split("\n---\n", 2)
            tr = lambda x: table.get(x.strip(), x.strip()) if table else x.strip()
            if name == "index":
                js_t = {k: (table.get(k, k) if table else k) for k in JS_STRINGS}
                js = "<script>window.BZ_T=" + json.dumps(js_t, ensure_ascii=False) + ";window.BZ_NAMES=" + json.dumps(NAMES.get(code, NAMES["en"]), ensure_ascii=False) + ";</script>"
            else:
                js = ""
            out = page(tr(title), mark_blanks(body), tr(desc), home=(name == "index"), code=code, name=name, js=js)
            out = i18n.translate(out, table, miss)
            # this language's ad, once it has been rendered
            if code != "en" and (OUT / f"beezee-ad-{code}.mp4").exists():
                out = out.replace('src="beezee-ad.mp4?v=3"', f'src="beezee-ad-{code}.mp4?v=3"').replace('poster="beezee-ad-poster.jpg"', f'poster="beezee-ad-{code}-poster.jpg"')
            # point in-page links at this language's pages
            if suffix:
                out = out.replace('href="index.html', f'href="{href("index", suffix)}').replace('href="support.html"', f'href="{href("support", suffix)}"').replace('href="family-sharing.html"', f'href="{href("family-sharing", suffix)}"')
            (OUT / href(name, suffix)).write_text(tag_mail(out))
        miss = {m for m in miss if m.isascii() and '@' not in m}
        if miss:
            missing[code] = sorted(miss)
    for code, miss in missing.items():
        print(f"Not translated yet ({code}):", *miss[:12], sep="\n  ")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    legal_pages()
    simple_pages()
    left = sorted({m for f in OUT.glob("*.html") for m in re.findall(r'<mark class="blank">(\[[^<]*\])</mark>', f.read_text())})
    print("Built", len(list(OUT.glob("*.html"))), "pages.")
    if left:
        print("Still to fill in:", *left, sep="\n  ")
