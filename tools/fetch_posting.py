#!/usr/bin/env python3
"""Fetch a job posting URL as clean text for the /apply workflow.

Tool-agnostic replacement for the step-0 fetch step: any agent can run this to
get a posting's content without relying on a WebFetch builtin. Retries with a
browser User-Agent when the default is rejected (403 / login wall), mirroring
the escalation in 09-web-research.md.

Usage:
    python tools/fetch_posting.py <URL> [--out documents/postings/<name>.md]

With --out, the body is saved to disk (one line = one paragraph) so a later
step can read it back. Prints the text to stdout when --out is omitted.
"""

import argparse
import re
import sys
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

DEFAULT_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/125.0 Safari/537.36"
)
PLAIN_UA = "python-urllib/3 (jobscout-ai fetch_posting)"


class TextExtractor(HTMLParser):
    """Crude HTML->text: keep visible text, turn </p>/</li>/<br>/</h> into breaks."""

    def __init__(self):
        super().__init__()
        self.parts = []
        self.skip = 0  # depth of <script>/<style> nesting to ignore

    def handle_starttag(self, tag, attrs):
        if tag in ("script", "style"):
            self.skip += 1
        if tag in ("p", "li", "br", "tr", "h1", "h2", "h3", "h4", "div"):
            self.parts.append("\n")

    def handle_endtag(self, tag):
        if tag in ("script", "style") and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.parts.append(data)

    def text(self):
        lines = [re.sub(r"\s+", " ", ln).strip() for ln in "".join(self.parts).split("\n")]
        return "\n".join(ln for ln in lines if ln)


def fetch(url: str, timeout: int = 30) -> str:
    attempts = [
        {"User-Agent": PLAIN_UA, "Accept": "text/html"},
        {"User-Agent": DEFAULT_UA, "Accept": "text/html,application/xhtml+xml"},
    ]
    last_err = None
    for headers in attempts:
        req = urllib.request.Request(url, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                raw = resp.read()
                content_type = resp.headers.get("Content-Type", "")
        except Exception as e:  # noqa: BLE001 - surface any transport/HTTP error
            last_err = e
            continue
        if resp.status != 200:
            last_err = RuntimeError(f"HTTP {resp.status}")
            continue
        if "pdf" in content_type:
            raise RuntimeError("URL points to a PDF; convert to text first (e.g. pdftotext).")
        try:
            body = raw.decode("utf-8")
        except UnicodeDecodeError:
            body = raw.decode("latin-1")
        parser = TextExtractor()
        parser.feed(body)
        extracted = parser.text()
        # A login wall or JS shell yields almost no visible text; try the browser
        # UA before giving up, but if even that is thin, prefer an honest error.
        if extracted.strip():
            return extracted
        last_err = RuntimeError("looks like a JS shell / login wall (no visible text)")
    raise RuntimeError(f"Could not fetch posting: {last_err}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("url")
    ap.add_argument("--out", help="write the body (one line per paragraph) to this file")
    args = ap.parse_args()

    text = fetch(args.url)
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        print(f"Wrote {len(text)} chars to {out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
