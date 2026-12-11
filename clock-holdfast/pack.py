"""Build the portable, offline simulator from the public static sources."""
import base64
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def sri(source):
    digest = hashlib.sha256(source.encode("utf8")).digest()
    return "'sha256-" + base64.b64encode(digest).decode("ascii") + "'"


def build():
    html, css, data, ui = [(ROOT / f).read_text(encoding="utf8")
                           for f in ["index.html", "style.css", "research/research.js", "ui.js"]]
    html = html.replace('<link rel="stylesheet" href="style.css">', f'<style>{css}</style>')
    html = html.replace('<script src="research/research.js"></script>', f'<script>{data}</script>')
    html = html.replace('<script src="ui.js"></script>', f'<script>{ui}</script>')
    html = html.replace("script-src 'self'", f"script-src {sri(data)} {sri(ui)}")
    html = html.replace("style-src 'self'", f"style-src {sri(css)}")
    html = html.replace('href="README.md"', 'href="https://github.com/Ericnotme/weijia-open-studio/tree/main/clock-holdfast"')
    return html


if __name__ == "__main__":
    with Path("Clock-Holdfast.html").open("x", encoding="utf8", newline="\n") as f:
        f.write(build())
