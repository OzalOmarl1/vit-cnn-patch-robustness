"""Fetch the full text of a small, explicit list of arXiv papers for reading
(claim-support checks). Not a crawler: only ids given on the command line.

Usage:
  python scripts/fetch_fulltext.py 2111.10659 2203.08392 ...

Tries https://arxiv.org/html/<id> (native HTML, newer papers) and then
https://ar5iv.labs.arxiv.org/html/<id> (HTML rendering of older papers).
Writes plain text with section headings marked as '## ...' to lit_cache/<id>.txt.
lit_cache/ is git-ignored (copyright: local reading copy only, never released).
"""
from __future__ import annotations

import sys
import time
from html.parser import HTMLParser
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import littools as lt  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "lit_cache"
SKIP_TAGS = {"script", "style", "nav", "header", "footer", "math", "annotation", "svg"}
BLOCK_TAGS = {"p", "div", "section", "li", "tr", "br", "figcaption", "table", "caption"}


class TextExtractor(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.parts: list[str] = []
        self.skip = 0
        self.heading = False

    def handle_starttag(self, tag, attrs):
        if tag in SKIP_TAGS:
            self.skip += 1
            if tag == "math":  # keep a readable placeholder via alttext
                alt = dict(attrs).get("alttext")
                if alt:
                    self.parts.append(f" ${alt}$ ")
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.parts.append("\n\n## ")
            self.heading = True
        elif tag in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in SKIP_TAGS:
            self.skip = max(0, self.skip - 1)
        elif tag in ("h1", "h2", "h3", "h4", "h5", "h6"):
            self.parts.append("\n")
            self.heading = False

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data.replace("\n", " ") if self.heading else data)

    def text(self) -> str:
        raw = "".join(self.parts)
        lines = [" ".join(l.split()) for l in raw.splitlines()]
        out, blank = [], 0
        for l in lines:
            blank = blank + 1 if not l else 0
            if blank <= 1:
                out.append(l)
        return "\n".join(out).strip() + "\n"


def html_to_text(html: str) -> str:
    p = TextExtractor()
    p.feed(html)
    return p.text()


def fetch(arxiv_id: str) -> tuple[str, str]:
    errors = []
    for url in (f"https://arxiv.org/html/{arxiv_id}", f"https://ar5iv.labs.arxiv.org/html/{arxiv_id}"):
        try:
            html = lt.http_get(url, retries=2).decode("utf-8", "replace")
        except lt.NetworkError as err:
            errors.append(str(err)[:100])
            continue
        text = html_to_text(html)
        if len(text) > 5000 and "## " in text:
            return url, text
        errors.append(f"{url}: too short ({len(text)} chars)")
    raise lt.NetworkError("; ".join(errors))


def main() -> None:
    CACHE.mkdir(exist_ok=True)
    for arxiv_id in sys.argv[1:]:
        out = CACHE / f"{arxiv_id}.txt"
        if out.exists():
            print(f"skip {arxiv_id} (cached)")
            continue
        try:
            url, text = fetch(arxiv_id)
        except lt.NetworkError as err:
            print(f"FAIL {arxiv_id}: {err}")
            continue
        out.write_text(f"SOURCE: {url}\nFETCHED_UTC: {time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())}\n\n"
                       + text, encoding="utf-8")
        n_sec = text.count("\n## ")
        print(f"ok   {arxiv_id}: {len(text)} chars, {n_sec} headings, from {url}")
        time.sleep(3)


if __name__ == "__main__":
    main()
