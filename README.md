# HypeDE wiki

https://wiki.hypede.xyz — the HypeDE wiki in English and Russian.

Pages are Markdown in `src/en` and `src/ru`. Edit them, then rebuild the HTML:

```
pip install markdown pillow
python3 tools/build.py
```

Each page starts with `title` and `about` (the line under its name in the menu).
Pictures live in `assets/img`; `name-ru.webp` replaces `name.webp` in Russian.

Commit both the Markdown and the generated pages. GitHub Pages serves the
repository root; `CNAME` holds the domain.
