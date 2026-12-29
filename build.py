"""Builds the three HTML pages from the Markdown files in policy/. Needs only Python 3."""

from html import escape
from pathlib import Path

ROOT = Path(__file__).parent

# Language, folder of the page, name shown in the language links, label of those links.
PAGES = [
    ("en-US", "", "English", "Language"),
    ("pt-BR", "pt-BR", "Português", "Idioma"),
    ("es", "es", "Español", "Idioma"),
]

STYLE = """
:root { color-scheme: light dark; --background: #fff; --text: #0e1330; --secondary: #565c7a; --link: #2438d6; --line: #e2e5f0; }
@media (prefers-color-scheme: dark) {
  :root { --background: #0d1020; --text: #edeffa; --secondary: #a3a9c6; --link: #a5afff; --line: #232945; }
}
body { margin: 0; background: var(--background); color: var(--text); font: 1.0625rem/1.6 system-ui, sans-serif; }
nav, main { max-width: 42rem; margin: 0 auto; padding: 0 1.25rem; }
nav { display: flex; flex-wrap: wrap; gap: 0 1.5rem; padding-top: .75rem; }
nav a { padding: .75rem 0; color: var(--link); }
nav a[aria-current] { color: var(--text); font-weight: 650; text-decoration: none; }
main { padding-bottom: 4rem; }
h1 { margin: 1.5rem 0 .5rem; font-size: 1.875rem; line-height: 1.2; text-wrap: balance; }
h2 { margin: 2rem 0 .25rem; font-size: 1.1875rem; line-height: 1.35; }
p { margin: 0 0 .75rem; }
h1 + p { color: var(--secondary); padding-bottom: 1rem; border-bottom: 1px solid var(--line); }
"""


def body(markdown):
    """The policy uses only titles and paragraphs. Anything else stops the build."""
    blocks = []
    for block in markdown.strip().split("\n\n"):
        if block.startswith("# "):
            blocks.append(f"<h1>{escape(block[2:])}</h1>")
        elif block.startswith("## "):
            blocks.append(f"<h2>{escape(block[3:])}</h2>")
        elif block[0] in "#-*|`>" or "\n" in block:
            raise ValueError(f"Not a title or a paragraph: {block!r}")
        else:
            blocks.append(f"<p>{escape(block)}</p>")
    return "\n".join(blocks)


for language, folder, _, label in PAGES:
    markdown = (ROOT / "policy" / f"{language}.md").read_text(encoding="utf-8")
    title = markdown.split("\n", 1)[0].removeprefix("# ")
    up = "../" if folder else "./"
    links, alternates = [], []
    for other, other_folder, name, _ in PAGES:
        href = up + (f"{other_folder}/" if other_folder else "")
        current = ' aria-current="page"' if other == language else ""
        links.append(f'<a href="{href}" lang="{other}"{current}>{name}</a>')
        alternates.append(f'<link rel="alternate" hreflang="{other}" href="{href}">')
    page = f"""<!DOCTYPE html>
<html lang="{language}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
{chr(10).join(alternates)}
<style>{STYLE}</style>
</head>
<body>
<nav aria-label="{label}">
{chr(10).join(links)}
</nav>
<main>
{body(markdown)}
</main>
</body>
</html>
"""
    target = ROOT / folder / "index.html"
    target.parent.mkdir(exist_ok=True)
    target.write_text(page, encoding="utf-8")
