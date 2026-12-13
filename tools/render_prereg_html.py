"""Render a Space README.md (with YAML front matter) to a self-contained index.html.

`main(src, out)` is the original one-off entry point; `main_text` is used by tools/build_results.py for the
final Space pages (README -> index.html, REPORT.md -> REPORT.html, with .md links rewritten to .html)."""
import html
import re
import sys
from pathlib import Path

from markdown_it import MarkdownIt

CSS = """
:root{color-scheme:light dark;--bg:#fff;--fg:#1b1f24;--muted:#57606a;--line:#d0d7de;--accent:#2457c5;--code:#f3f5f7;--box:#f6f8fa}
@media (prefers-color-scheme:dark){:root{--bg:#0f1318;--fg:#e6e9ee;--muted:#9aa4b0;--line:#2d343c;--accent:#7aa2f7;--code:#1a2028;--box:#151b22}}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
main{max-width:860px;margin:0 auto;padding:24px 16px 64px;overflow-wrap:break-word}
h1{font-size:1.7rem;line-height:1.25;margin:0 0 .6em}
h2{font-size:1.3rem;margin:1.8em 0 .5em;padding-bottom:.25em;border-bottom:1px solid var(--line)}
h3{font-size:1.1rem;margin:1.4em 0 .4em}
p,ul,ol,blockquote,.tw{margin:.7em 0}
li{margin:.25em 0}
a{color:var(--accent)}
code{font:.88em ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;background:var(--code);padding:.1em .35em;border-radius:4px;overflow-wrap:anywhere}
pre{background:var(--code);padding:12px;border-radius:6px;overflow-x:auto;max-width:100%}
pre code{background:none;padding:0}
blockquote{border-left:4px solid var(--accent);background:var(--box);padding:.5em 1em;margin-left:0;margin-right:0}
blockquote p{margin:.3em 0}
.tw{overflow-x:auto;max-width:100%}
table{border-collapse:collapse;width:100%;font-size:.95rem}
th,td{border:1px solid var(--line);padding:6px 10px;text-align:left;vertical-align:top}
th{background:var(--box)}
td:first-child,th:first-child{min-width:7em}
img{max-width:100%;height:auto}
.badge{display:inline-block;padding:.2em .8em;border-radius:999px;font-weight:700;letter-spacing:.02em;border:2px solid var(--line);background:var(--box)}
.badge-verified{border-color:#1a7f37;color:#1a7f37}
.badge-falsified{border-color:#cf222e;color:#cf222e}
.badge-inconclusive{border-color:#9a6700;color:#9a6700}
.badge-pending{border-color:var(--muted);color:var(--muted)}
.smoke-banner{border:2px solid #cf222e;background:var(--box);padding:.6em 1em;border-radius:6px;margin:1em 0}
.found{border-left:4px solid var(--accent);background:var(--box);padding:.2em 1em;border-radius:0 6px 6px 0;margin:1em 0}
.found p{margin:.5em 0}
details.prereg{border:1px solid var(--line);background:var(--box);border-radius:8px;padding:.2em 1em;margin:1em 0}
details.prereg>summary{cursor:pointer;font-weight:700;padding:.5em 0;color:var(--accent)}
details.prereg[open]>summary{border-bottom:1px solid var(--line);margin-bottom:.6em}
picture{display:block}
@media (max-width:600px){main{padding:16px 12px 48px}h1{font-size:1.4rem}table{font-size:.88rem}th,td{padding:5px 6px}}
"""


def main(src: Path, out: Path) -> None:
    main_text(src.read_text(encoding="utf-8"), out)


def main_text(text: str, out: Path, rewrite_md_links: bool = False) -> None:
    text = text.replace("\r\n", "\n")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    front, body = m.group(1), text[m.end():]
    title = re.search(r"^title:\s*(.+)$", front, re.M).group(1).strip()
    md = MarkdownIt("commonmark", {"html": True}).enable("table")
    rendered = md.render(body)
    rendered = re.sub(r"<table>", '<div class="tw"><table>', rendered)
    rendered = rendered.replace("</table>", "</table></div>")
    if rewrite_md_links:
        rendered = re.sub(r'href="([^"#:]+)\.md"', r'href="\1.html"', rendered)
    out.parent.mkdir(parents=True, exist_ok=True)
    doc = (
        '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f"<title>{html.escape(title)}</title>\n<style>{CSS}</style>\n</head>\n<body>\n<main>\n"
        f"{rendered}</main>\n</body>\n</html>\n"
    )
    out.write_text(doc, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
