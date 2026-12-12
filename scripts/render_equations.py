"""Generate self-contained SVG and accessible MathML for GitHub Pages."""

import html
import json
import re
from pathlib import Path

from check_site import read_posts
from playwright.sync_api import sync_playwright


def equations(markdown: str) -> dict[str, str]:
    """Map Kramdown's HTML delimiters to TeX, including inline math in raw tables."""
    result = {}
    for match in re.finditer(r"\$\$(.*?)\$\$|\\\((.*?)\\\)", markdown, re.DOTALL):
        source = match[1] if match[1] is not None else match[2]
        opening, closing = (r"\[", r"\]") if source.startswith("\n") else (r"\(", r"\)")
        tex = source.strip()
        result[opening + html.escape(tex, quote=False) + closing] = tex
    return result


def render(root: Path, *, renderer_url: str, integrity: str) -> None:
    catalogue = {}
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chrome")
        page = browser.new_page()
        page.set_content(f"""
            <script>window.MathJax = {{
              startup: {{typeset: false}}, svg: {{fontCache: 'global'}}
            }}</script>
            <script crossorigin="anonymous" integrity="{integrity}" src="{renderer_url}"></script>
        """)
        page.evaluate("async () => { await MathJax.startup.promise }")
        renderer = (root / "scripts/render_equations.js").read_text()
        for post in read_posts(root).values():
            formulas = equations(post["body"])
            if formulas:
                catalogue[post["permalink"]] = page.evaluate(renderer, formulas)
        browser.close()
    output = root / "_data/equations.json"
    output.write_text(json.dumps(catalogue, ensure_ascii=False, indent=2) + "\n")


if __name__ == "__main__":
    render(
        Path(__file__).resolve().parents[1],
        renderer_url="https://cdn.jsdelivr.net/npm/mathjax@3.2.2/es5/tex-svg.js",
        integrity="sha384-KKWa9jJ1MZvssLeOoXG6FiOAZfAgmzsIIfw8BXwI9+kYm0lPCbC6yTQPBC00F1/L",
    )
