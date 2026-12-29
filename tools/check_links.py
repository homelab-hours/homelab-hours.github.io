#!/usr/bin/env python3
"""Offline check that local href/src/url() targets in HTML and CSS files exist.

Usage: python tools/check_links.py [site_root]
Exit code 1 if any target is missing.
"""
import os
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

CSS_URL = re.compile(r"""url\(\s*(?:"([^"]*)"|'([^']*)'|([^)"'\s]*))\s*\)""", re.I)
CSS_COMMENT = re.compile(r"/\*.*?\*/", re.S)


def css_links(text):
    text = CSS_COMMENT.sub("", text)
    return ["".join(m.groups(default="")) for m in CSS_URL.finditer(text)]


class LinkParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.in_style = False

    def handle_starttag(self, tag, attrs):
        self.in_style = tag == "style"
        for name, value in attrs:
            if value is None:
                continue
            if name in ("href", "src"):
                self.links.append(value)
            elif name == "style":
                self.links += css_links(value)

    def handle_endtag(self, tag):
        if tag == "style":
            self.in_style = False

    def handle_data(self, data):
        if self.in_style:
            self.links += css_links(data)


def exists_exact(root, target):
    """Case-sensitive existence check (the web server is case-sensitive, Windows is not)."""
    try:
        parts = target.relative_to(root).parts
    except ValueError:
        return False
    path = root
    for part in parts:
        if not path.is_dir() or part not in (p.name for p in path.iterdir()):
            return False
        path = path / part
    if path.is_dir():
        return exists_exact(root, path / "index.html")
    return True


def is_missing(root, source, link):
    url = urlsplit(link.strip())
    if url.scheme or url.netloc or not url.path:
        return False  # external, data:, mailto: or a bare #fragment
    path = unquote(url.path)
    base = root if path.startswith("/") else source.parent
    # normpath, not resolve(): on Windows resolve() silently fixes the letter case
    return not exists_exact(root, Path(os.path.normpath(base / path.lstrip("/"))))


def find_missing(root):
    root = Path(root).resolve()
    missing = []
    for source in sorted(root.rglob("*")):
        suffix = source.suffix.lower()
        if suffix not in (".html", ".css") or ".git" in source.relative_to(root).parts:
            continue
        text = source.read_text(encoding="utf-8")
        if suffix == ".css":
            links = css_links(text)
        else:
            parser = LinkParser()
            parser.feed(text)
            parser.close()
            links = parser.links
        missing += [(source.relative_to(root).as_posix(), link)
                    for link in links if is_missing(root, source, link)]
    return missing


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    missing = find_missing(root)
    for source, link in missing:
        print(f"{source}: missing {link}")
    print(f"Missing local links: {len(missing)}")
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
