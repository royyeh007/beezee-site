"""Translation helpers for the website.

English is written straight into content/*.html. Every piece of visible text
(and alt / aria-label text) is looked up, by its English wording, in
content/i18n/<lang>.json. A string missing there stays in English and is
listed when you build, so a changed English sentence is easy to spot.
"""
import json
import pathlib
import re

ROOT = pathlib.Path(__file__).parent
LANGS = [  # code, file suffix, name in its own language, html lang
    ("en", "", "English", "en"),
    ("es", "es", "Español", "es"),
    ("fr", "fr", "Français", "fr"),
    ("hi", "hi", "हिन्दी", "hi"),
    ("ja", "ja", "日本語", "ja"),
    ("ko", "ko", "한국어", "ko"),
    ("ru", "ru", "Русский", "ru"),
    ("zh-Hans", "zh-hans", "简体中文", "zh-Hans"),
    ("zh-Hant", "zh-hant", "繁體中文", "zh-Hant"),
]

SKIP = re.compile(r"<(svg|script|style)\b.*?</\1>", re.S)
TEXT = re.compile(r">([^<>]*[^\s<>][^<>]*)<")
ATTR = re.compile(r'\b(alt|aria-label|title|placeholder)="([^"]*[A-Za-z][^"]*)"')


def _letters(s):
    return re.search(r"[A-Za-z]", s) and not re.fullmatch(r"\s*[\d:.,+]+\s*(min)?\s*", s) and "{{" not in s


def strings(html):
    """The English strings in a page, in order, without repeats."""
    out = []
    masked = SKIP.sub(lambda m: "<x>" * 0 + re.sub(r"[^<>]", " ", m.group(0)), html)
    for m in TEXT.finditer(masked):
        s = m.group(1).strip()
        if s and _letters(s) and s not in out:
            out.append(s)
    for m in ATTR.finditer(html):
        if m.group(2) not in out:
            out.append(m.group(2))
    return out


KEEP = {"BeeZee", "M", "Mia", "Leo", "R", "L", "z", "App Store"} | {label for _, _, label, _ in LANGS}


def translate(html, table, missing):
    if not table:
        return html
    spans = [(m.start(), m.end()) for m in SKIP.finditer(html)]

    def inside(i):
        return any(a <= i < b for a, b in spans)

    def text(m):
        raw = m.group(1)
        s = raw.strip()
        if inside(m.start() + 1) or not s or not _letters(s):
            return m.group(0)
        if s not in table:
            if s not in KEEP:
                missing.add(s)
            return m.group(0)
        lead = raw[: len(raw) - len(raw.lstrip())]
        trail = raw[len(raw.rstrip()):]
        return ">" + lead + table[s] + trail + "<"

    html = TEXT.sub(text, html)

    def attr(m):
        s = m.group(2)
        if s in table:
            return f'{m.group(1)}="{table[s]}"'
        if s not in KEEP:
            missing.add(s)
        return m.group(0)

    return ATTR.sub(attr, html)


def load(code):
    f = ROOT / "content" / "i18n" / f"{code}.json"
    return json.loads(f.read_text()) if f.exists() else {}
