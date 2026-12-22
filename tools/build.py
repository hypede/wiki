#!/usr/bin/env python3
"""Собрать вики wiki.hypede.xyz: src/{en,ru}/*.md → *.html и ru/*.html.

Нужны пакеты markdown и pillow (pip install markdown pillow). Запуск из корня репозитория:
    python3 tools/build.py
"""

import hashlib
import html
import json
import re
from pathlib import Path

import markdown
from PIL import Image
from markdown.extensions.toc import slugify_unicode

ROOT = Path(__file__).resolve().parents[1]
# Страница: значок в меню (контуры Material Symbols).
PAGES = {
    "index": "M10 20v-6h4v6h5v-8h3L12 3 2 12h3v8z",
    "launcher": "M4 8h4V4H4v4zm6 12h4v-4h-4v4zm-6 0h4v-4H4v4zm0-6h4v-4H4v4zm6 0h4v-4h-4v4zm6-10v4h4V4h-4zm-6 4h4V4h-4v4zm6 6h4v-4h-4v4zm0 6h4v-4h-4v4z",
    "keys": "M20 5H4a2 2 0 0 0-2 2v10a2 2 0 0 0 2 2h16a2 2 0 0 0 2-2V7a2 2 0 0 0-2-2zm-9 3h2v2h-2V8zm0 3h2v2h-2v-2zM8 8h2v2H8V8zm0 3h2v2H8v-2zm-1 2H5v-2h2v2zm0-3H5V8h2v2zm9 7H8v-2h8v2zm0-4h-2v-2h2v2zm0-3h-2V8h2v2zm3 3h-2v-2h2v2zm0-3h-2V8h2v2z",
    "windows": "M3 5H1v16c0 1.1.9 2 2 2h16v-2H3V5zm18-4H7a2 2 0 0 0-2 2v14c0 1.1.9 2 2 2h14a2 2 0 0 0 2-2V3a2 2 0 0 0-2-2zm0 16H7V3h14v14z",
    "desktop": "M21 2H3a2 2 0 0 0-2 2v12c0 1.1.9 2 2 2h7v2H8v2h8v-2h-2v-2h7a2 2 0 0 0 2-2V4a2 2 0 0 0-2-2zm0 14H3V4h18v12z",
    "modes": "M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20zm0 18a8 8 0 1 1 0-16 8 8 0 0 1 0 16zm3-8a3 3 0 1 1-6 0 3 3 0 0 1 6 0z",
    "themes": "M12 3a9 9 0 0 0 0 18c.83 0 1.5-.67 1.5-1.5 0-.39-.15-.74-.39-1.01a1.5 1.5 0 0 1 1.12-2.49H16a5 5 0 0 0 5-5c0-4.42-4.03-8-9-8zm-5.5 9a1.5 1.5 0 1 1 0-3 1.5 1.5 0 0 1 0 3zm3-4a1.5 1.5 0 1 1 0-3 1.5 1.5 0 0 1 0 3zm5 0a1.5 1.5 0 1 1 0-3 1.5 1.5 0 0 1 0 3zm3 4a1.5 1.5 0 1 1 0-3 1.5 1.5 0 0 1 0 3z",
    "assistant": "M12 2l2.2 6.3 6.3 2.2-6.3 2.2L12 19l-2.2-6.3-6.3-2.2 6.3-2.2zM19 15l1 2.6 2.6 1-2.6 1L19 22l-1-2.4-2.6-1 2.6-1z",
    "settings": "M19.14 12.94c.04-.3.06-.61.06-.94 0-.32-.02-.64-.07-.94l2.03-1.58a.49.49 0 0 0 .12-.61l-1.92-3.32a.49.49 0 0 0-.59-.22l-2.39.96c-.5-.38-1.03-.7-1.62-.94l-.36-2.54a.48.48 0 0 0-.48-.41h-3.84a.47.47 0 0 0-.47.41l-.36 2.54c-.59.24-1.13.57-1.62.94l-2.39-.96a.47.47 0 0 0-.59.22L2.74 8.87a.47.47 0 0 0 .12.61l2.03 1.58c-.05.3-.09.63-.09.94s.02.64.07.94l-2.03 1.58a.49.49 0 0 0-.12.61l1.92 3.32c.12.22.37.29.59.22l2.39-.96c.5.38 1.03.7 1.62.94l.36 2.54c.05.24.24.41.48.41h3.84c.24 0 .44-.17.47-.41l.36-2.54c.59-.24 1.13-.56 1.62-.94l2.39.96c.22.08.47 0 .59-.22l1.92-3.32a.47.47 0 0 0-.12-.61l-2.01-1.58zM12 15.6a3.6 3.6 0 1 1 0-7.2 3.6 3.6 0 0 1 0 7.2z",
    "troubleshooting": "M22.7 19l-9.1-9.1c.9-2.3.4-5-1.5-6.9-2-2-5-2.4-7.4-1.3L9 6 6 9 1.6 4.7C.4 7.1.9 10.1 2.9 12.1c1.9 1.9 4.6 2.4 6.9 1.5l9.1 9.1c.4.4 1 .4 1.4 0l2.3-2.3c.5-.4.5-1.1.1-1.4z",
    "developers": "M9.4 16.6L4.8 12l4.6-4.6L8 6l-6 6 6 6 1.4-1.4zm5.2 0l4.6-4.6-4.6-4.6L16 6l6 6-6 6-1.4-1.4z",
}
LANGS = {
    "en": {"out": ROOT, "site": "https://hypede.xyz/", "other": "ru/", "other_name": "Русский",
           "search": "Search the wiki", "contents": "On this page", "wiki": "Wiki", "menu": "Pages",
           "edit": "Edit this page", "ask": "Questions? Ask in", "nothing": "Nothing found",
           "shown": "Showing results for “{}”", "prev": "Previous page", "next": "Next page"},
    "ru": {"out": ROOT / "ru", "site": "https://hypede.xyz/ru/", "other": "../", "other_name": "English",
           "search": "Поиск по вики", "contents": "На этой странице", "wiki": "Вики", "menu": "Страницы",
           "edit": "Исправить страницу", "ask": "Вопросы? Спросите в", "nothing": "Ничего не найдено",
           "shown": "Показаны результаты для «{}»", "prev": "Предыдущая страница", "next": "Следующая страница"},
}
TEMPLATE = """<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title} — HypeDE {wiki}</title>
<meta name="description" content="{description}">
<meta name="theme-color" media="(prefers-color-scheme: light)" content="#e3eefb">
<meta name="theme-color" media="(prefers-color-scheme: dark)" content="#0c1015">
<link rel="icon" href="{assets}img/logo.svg" type="image/svg+xml">
<link rel="alternate" hreflang="{other_lang}" href="{other}{page}.html">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Roboto+Flex:opsz,wdth,wght@8..144,75..125,400..800&family=JetBrains+Mono:wght@500&display=swap">
<link rel="stylesheet" href="{assets}wiki.css?v={v_wiki_css}">
<script>document.documentElement.classList.add('js')</script>
<script type="module" src="{assets}wiki.js?v={v_wiki_js}"></script>
</head>
<body data-nothing="{nothing}" data-shown="{shown}">
<header class="top">
  <button class="menu" type="button" aria-expanded="false" aria-controls="pages" aria-label="{menu}">{menu_icon}</button>
  <a class="brand" href="{site}"><img src="{assets}img/logo.svg" alt="" width="32" height="32">HypeDE <span>{wiki}</span></a>
  <div class="search">
    {search_icon}
    <input id="search" type="search" placeholder="{search}" aria-label="{search}" autocomplete="off" role="combobox"
           aria-expanded="false" aria-controls="results" aria-autocomplete="list">
    <kbd aria-hidden="true">/</kbd>
    <div class="results" id="results" role="listbox" aria-label="{search}" hidden></div>
  </div>
  <a class="lang" href="{other}{page}.html" hreflang="{other_lang}" lang="{other_lang}">{other_name}</a>
</header>
<div class="layout">
  <nav class="pages" id="pages" aria-label="{menu}">{nav}</nav>
  <main>
{body}
    <nav class="pager" aria-label="{menu}">{pager}</nav>
    <p class="edit"><a href="https://github.com/hypede/wiki/edit/main/src/{lang}/{page}.md">{edit}</a> · {ask} <a href="https://t.me/hypede_dev">Telegram</a> / <a href="https://discord.gg/6NPVcJZvu">Discord</a></p>
  </main>
  <aside class="contents" aria-label="{contents}"><span>{contents}</span>{toc}</aside>
</div>
</body>
</html>
"""


def icon(path):
    return f'<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path d="{path}"/></svg>'


MENU_ICON = icon("M3 18h18v-2H3v2zm0-5h18v-2H3v2zm0-7v2h18V6H3z")
SEARCH_ICON = icon("M15.5 14h-.79l-.28-.27A6.47 6.47 0 0 0 16 9.5 6.5 6.5 0 1 0 9.5 16c1.61 0 3.09-.59 4.23-1.57l.27.28v.79l5 4.99L20.49 19l-4.99-5zm-6 0a4.5 4.5 0 1 1 0-9 4.5 4.5 0 0 1 0 9z")


# Версия файла по содержимому: без неё браузер может взять новую страницу и
# старый CSS из кэша (GitHub Pages разрешает кэшировать на 10 минут).
def version(name):
    return hashlib.sha256((ROOT / "assets" / name).read_bytes()).hexdigest()[:10]


VERSIONS = {f"v_{n.replace('.', '_')}": version(n) for n in ("wiki.css", "wiki.js")}


def read(path):
    text = path.read_text(encoding="utf-8")
    meta = {}
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if m:
        for line in m.group(1).splitlines():
            k, _, v = line.partition(":")
            meta[k.strip()] = v.strip()
        text = text[m.end():]
    return meta, text


# Снимки: img/имя.webp из Markdown, для русской вики — img/имя-ru.webp, если он есть.
def pictures(body, lang, assets):
    def tag(m):
        name, attrs = m.group(2), (m.group(1) + m.group(3)).strip()
        own = f"{name}-{lang}"
        name = own if (ROOT / "assets/img" / f"{own}.webp").exists() else name
        width, height = Image.open(ROOT / "assets/img" / f"{name}.webp").size
        return (f'<img {attrs} src="{assets}img/{name}.webp?v={version(f"img/{name}.webp")}" '
                f'width="{width}" height="{height}">')
    body = re.sub(r'<img ([^>]*?)src="img/([\w-]+)\.webp"([^>]*?) ?/?>', tag, body)
    return re.sub(r"<p>(<img [^>]*>)</p>", r'<figure class="shot">\1</figure>', body)


# Каждый раздел (h2) — карточка, как в «Настройках» HypeDE.
def cards(body):
    lead, *sections = re.split(r"(?=<h2)", body)
    return f'<div class="lead">\n{lead}</div>\n' + "\n".join(f'<section class="card">\n{s}</section>' for s in sections)


def text_of(markup):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", markup))).strip()


def build(lang, cfg):
    out = cfg["out"]
    out.mkdir(parents=True, exist_ok=True)
    assets = "assets/" if lang == "en" else "../assets/"
    pages = [(name, *read(ROOT / "src" / lang / f"{name}.md")) for name in PAGES]
    index = []
    for at, (name, meta, text) in enumerate(pages):
        md = markdown.Markdown(extensions=["tables", "fenced_code", "toc"],
                               extension_configs={"toc": {"slugify": slugify_unicode, "toc_depth": "2-3"}})
        body = md.convert(text)
        # Кнопка «Копировать» у каждого блока кода, таблицы прокручиваются сами.
        body = body.replace("<pre><code>", '<pre class="code"><code>')
        body = body.replace("<table>", '<div class="table"><table>').replace("</table>", "</table></div>")
        body = pictures(body, lang, assets)
        nav = "".join(
            f'<a href="{n}.html"{" aria-current=page" if n == name else ""}>{icon(PAGES[n])}'
            f'<span>{html.escape(m["title"])}<small>{html.escape(m["about"])}</small></span></a>'
            for n, m, _ in pages)
        pager = "".join(
            f'<a class="{side}" href="{n}.html"><small>{cfg[side]}</small>{html.escape(m["title"])}</a>'
            for side, step in (("prev", -1), ("next", 1)) if 0 <= at + step < len(pages)
            for n, m, _ in [pages[at + step]])
        lead = re.search(r"<p>(.*?)</p>", body.split("<h2", 1)[0], re.S)
        description = text_of(lead.group(1)) if lead else f'{meta["title"]}: {meta["about"]}'
        page_html = TEMPLATE.format(
            lang=lang, title=html.escape(meta["title"]), description=html.escape(description[:160]),
            assets=assets, other_lang="ru" if lang == "en" else "en", page=name, nav=nav, body=cards(body),
            pager=pager, toc=md.toc, menu_icon=MENU_ICON, search_icon=SEARCH_ICON, **cfg, **VERSIONS)
        (out / f"{name}.html").write_text(page_html, encoding="utf-8")
        for section in re.split(r"(?=<h2)", body):
            h = re.search(r'<h[12][^>]*id="([^"]*)"[^>]*>(.*?)</h[12]>', section)
            index.append({"page": f"{name}.html", "title": meta["title"],
                          "section": text_of(h.group(2)) if h else meta["title"],
                          "anchor": h.group(1) if h and h.group(0).startswith("<h2") else "",
                          "text": text_of(section.replace(h.group(0), "") if h else section)[:2000]})
    (out / "search.json").write_text(json.dumps(index, ensure_ascii=False), encoding="utf-8")
    print(f"{lang}: {len(pages)} pages → {out.relative_to(ROOT) or '.'}")


for lang, cfg in LANGS.items():
    build(lang, cfg)
