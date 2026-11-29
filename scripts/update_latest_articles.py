#!/usr/bin/env python3
"""Refresh the latest articles block in the organisation profile README.

Reads the GenAI Figure RSS feed, takes the newest items, looks up the
og:image of each article page and rewrites only the part of the README
between the LATEST-ARTICLES markers.

The script fails closed: on any fetch or parse problem, too few items, a
missing og:image, a URL outside the site, or missing markers it exits with
status 1 and leaves the README untouched. It prints "changed" or
"unchanged" and exits 0 otherwise.

Standard library only (Python 3.12).
"""

from __future__ import annotations

import argparse
import html
import os
import re
import sys
import tempfile
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import datetime
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
from pathlib import Path
from typing import Callable
from urllib.parse import urlsplit
from zoneinfo import ZoneInfo

FEED_URL = "https://www.genaifigure.com/rss.xml"
ALLOWED_HOST = "www.genaifigure.com"
START_MARKER = "<!-- LATEST-ARTICLES:START -->"
END_MARKER = "<!-- LATEST-ARTICLES:END -->"
USER_AGENT = "genaifigure-profile-updater"
DEFAULT_COUNT = 6
DEFAULT_TIMEOUT = 20.0
MAX_RESPONSE_BYTES = 5_000_000
DESCRIPTION_LIMIT = 140
COLUMNS = 2
CARD_WIDTH = "50%"
TIMEZONE = ZoneInfo("Europe/Brussels")
MONTHS = (
    "January", "February", "March", "April", "May", "June",
    "July", "August", "September", "October", "November", "December",
)
DEFAULT_README = Path(__file__).resolve().parent.parent / "profile" / "README.md"

Fetch = Callable[[str], bytes]


class UpdateError(Exception):
    """Any condition that must stop the update without touching the README."""


@dataclass(frozen=True)
class Article:
    title: str
    link: str
    published: datetime
    description: str
    image: str = ""


# Network ---------------------------------------------------------------------


class _SameHostHttpsRedirect(urllib.request.HTTPRedirectHandler):
    """Follow a redirect only when it stays on https and on the same host."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        old = urlsplit(req.full_url)
        new = urlsplit(newurl)
        if new.scheme != "https" or new.hostname != old.hostname:
            raise UpdateError(f"refused redirect from {req.full_url} to {newurl}")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def build_opener(*handlers: urllib.request.BaseHandler) -> urllib.request.OpenerDirector:
    """An opener whose redirects stay on https and on the same host.

    Extra handlers are for tests (an offline https handler)."""
    return urllib.request.build_opener(_SameHostHttpsRedirect, *handlers)


def make_http_fetch(timeout: float = DEFAULT_TIMEOUT,
                    opener: urllib.request.OpenerDirector | None = None,
                    max_bytes: int = MAX_RESPONSE_BYTES) -> Fetch:
    """Return a fetch(url) -> bytes function that does a plain https GET."""
    opener = opener or build_opener()

    def fetch(url: str) -> bytes:
        if urlsplit(url).scheme != "https":
            raise UpdateError(f"refusing to fetch a non-https URL: {url}")
        request = urllib.request.Request(
            url, headers={"User-Agent": USER_AGENT}, method="GET"
        )
        try:
            with opener.open(request, timeout=timeout) as response:
                if response.status != 200:
                    raise UpdateError(f"HTTP {response.status} for {url}")
                body = response.read(max_bytes + 1)
        except UpdateError:
            raise
        except Exception as exc:  # URLError, HTTPError, TLS, timeout
            raise UpdateError(f"fetch failed for {url}: {exc}") from exc
        if len(body) > max_bytes:
            raise UpdateError(f"response larger than {max_bytes} bytes: {url}")
        return body

    return fetch


def _fetch(fetch: Fetch, url: str) -> bytes:
    try:
        return fetch(url)
    except UpdateError:
        raise
    except Exception as exc:  # network, TLS, timeout, HTTP errors
        raise UpdateError(f"fetch failed for {url}: {exc}") from exc


# Validation ------------------------------------------------------------------

_UNSAFE_URL_CHARS = re.compile(r"[\s\"'<>\\`\x00-\x1f\x7f]")


def check_site_url(url: str, what: str) -> str:
    """Accept only https URLs on the site host, with no credentials or port."""
    if not url or _UNSAFE_URL_CHARS.search(url):
        raise UpdateError(f"{what} has an empty or unsafe URL: {url!r}")
    parts = urlsplit(url)
    if parts.scheme != "https" or parts.netloc != ALLOWED_HOST:
        raise UpdateError(f"{what} is not an https URL on {ALLOWED_HOST}: {url!r}")
    return url


# Feed ------------------------------------------------------------------------


def _clean_text(value: str | None) -> str:
    """Collapse whitespace. ElementTree has already decoded the XML entities
    once; decoding again would turn a literal "&lt;" in a title into "<"."""
    return " ".join((value or "").split())


def parse_feed(data: bytes) -> list[Article]:
    """Parse RSS 2.0 items. Every item needs title, link, pubDate and description."""
    if b"<!DOCTYPE" in data.upper() or b"<!ENTITY" in data.upper():
        raise UpdateError("feed contains a DOCTYPE or ENTITY declaration, refusing to parse it")
    try:
        root = ET.fromstring(data)
    except ET.ParseError as exc:
        raise UpdateError(f"feed is not valid XML: {exc}") from exc
    if root.tag != "rss":
        raise UpdateError(f"feed root element is <{root.tag}>, expected <rss>")

    articles = []
    for index, item in enumerate(root.iterfind("./channel/item"), start=1):
        title = _clean_text(item.findtext("title"))
        link = (item.findtext("link") or "").strip()
        pub_date = (item.findtext("pubDate") or "").strip()
        description = _clean_text(item.findtext("description"))
        if not (title and link and pub_date and description):
            raise UpdateError(f"feed item {index} misses title, link, pubDate or description")
        check_site_url(link, f"feed item {index} link")
        try:
            published = parsedate_to_datetime(pub_date)
        except (TypeError, ValueError) as exc:
            raise UpdateError(f"feed item {index} has a bad pubDate {pub_date!r}") from exc
        if published.tzinfo is None:
            raise UpdateError(f"feed item {index} pubDate has no time zone: {pub_date!r}")
        articles.append(Article(title, link, published, description))
    return articles


def newest(articles: list[Article], count: int) -> list[Article]:
    """The count newest articles by pubDate, newest first."""
    if count < 1:
        raise UpdateError("count must be at least 1")
    ordered = sorted(articles, key=lambda article: article.published, reverse=True)
    if len(ordered) < count:
        raise UpdateError(f"feed has {len(ordered)} items, {count} needed")
    return ordered[:count]


# Article page ----------------------------------------------------------------


class _OgImageParser(HTMLParser):
    """Collect the first og:image meta content inside <head>."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.image: str | None = None
        self._head_done = False

    def handle_starttag(self, tag, attrs):
        if tag == "body":
            self._head_done = True
        if self._head_done or self.image is not None or tag != "meta":
            return
        values = {name.lower(): (value or "") for name, value in attrs}
        if values.get("property", "").strip().lower() == "og:image":
            self.image = values.get("content", "").strip()

    handle_startendtag = handle_starttag

    def handle_endtag(self, tag):
        if tag == "head":
            self._head_done = True


def find_og_image(page: bytes, url: str) -> str:
    parser = _OgImageParser()
    try:
        parser.feed(page.decode("utf-8", errors="replace"))
        parser.close()
    except Exception as exc:
        raise UpdateError(f"could not parse article page {url}: {exc}") from exc
    if not parser.image:
        raise UpdateError(f"no og:image in article page {url}")
    return check_site_url(parser.image, f"og:image of {url}")


# Rendering -------------------------------------------------------------------


def format_date(moment: datetime) -> str:
    local = moment.astimezone(TIMEZONE)
    return f"{local.day} {MONTHS[local.month - 1]} {local.year}"


def truncate(text: str, limit: int = DESCRIPTION_LIMIT) -> str:
    """Text cut at a word boundary to at most limit characters, ending in '...'."""
    text = " ".join(text.split())
    if len(text) <= limit:
        return text
    head = text[: limit - 3]
    if text[limit - 3] != " ":
        space = head.rfind(" ")
        if space > 0:
            head = head[:space]
    return head.rstrip(" ,;:.-") + "..."


def _esc(value: str) -> str:
    return html.escape(value, quote=True)


def _card(article: Article) -> list[str]:
    link = _esc(article.link)
    return [
        f'<td width="{CARD_WIDTH}" valign="top">',
        f'<a href="{link}"><img src="{_esc(article.image)}" width="100%"'
        f' alt="{_esc("Cover image: " + article.title)}"></a>',
        "<br>",
        f'<a href="{link}"><b>{_esc(article.title)}</b></a>',
        "<br>",
        _esc(format_date(article.published)),
        "<br>",
        _esc(truncate(article.description)),
        "</td>",
    ]


def render_block(articles: list[Article], newline: str = "\n") -> str:
    """Content placed between the markers, including the surrounding blank lines.

    A grid of cards, COLUMNS per row; an odd last row gets an empty cell.
    """
    lines = ["", "", "<table>"]
    for row_start in range(0, len(articles), COLUMNS):
        row = articles[row_start:row_start + COLUMNS]
        lines.append("<tr>")
        for article in row:
            lines += _card(article)
        lines += [f'<td width="{CARD_WIDTH}"></td>'] * (COLUMNS - len(row))
        lines.append("</tr>")
    lines += ["</table>", "", ""]
    return newline.join(lines)


# README ----------------------------------------------------------------------


def marker_span(text: str) -> tuple[int, int]:
    """Start and end offsets of the content between the two markers."""
    if text.count(START_MARKER) != 1 or text.count(END_MARKER) != 1:
        raise UpdateError(
            f"README must contain the markers {START_MARKER} and {END_MARKER}"
            " exactly once each"
        )
    start = text.index(START_MARKER) + len(START_MARKER)
    end = text.index(END_MARKER)
    if end < start:
        raise UpdateError("README end marker comes before the start marker")
    return start, end


def _write_atomic(path: Path, data: bytes) -> None:
    fd, tmp_name = tempfile.mkstemp(prefix=".latest-articles-", dir=path.parent)
    tmp = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.chmod(tmp, path.stat().st_mode & 0o7777)
        os.replace(tmp, path)
    except BaseException:
        if tmp.exists():
            tmp.unlink()  # our own temporary file, never the README
        raise


def collect(fetch: Fetch, feed_url: str, count: int) -> list[Article]:
    """Fetch the feed and the article pages; return articles with images."""
    articles = newest(parse_feed(_fetch(fetch, feed_url)), count)
    return [
        Article(a.title, a.link, a.published, a.description,
                find_og_image(_fetch(fetch, a.link), a.link))
        for a in articles
    ]


def update_readme(readme: Path, fetch: Fetch, feed_url: str = FEED_URL,
                  count: int = DEFAULT_COUNT) -> bool:
    """Rewrite the block in readme. Returns True when the file changed."""
    try:
        original = readme.read_bytes()
        text = original.decode("utf-8")
    except (OSError, UnicodeDecodeError) as exc:
        raise UpdateError(f"cannot read {readme}: {exc}") from exc
    start, end = marker_span(text)  # check markers before any network call

    newline = "\r\n" if "\r\n" in text else "\n"
    block = render_block(collect(fetch, feed_url, count), newline)
    updated = (text[:start] + block + text[end:]).encode("utf-8")
    if updated == original:
        return False
    _write_atomic(readme, updated)
    return True


# Command line ----------------------------------------------------------------


def main(argv: list[str] | None = None, fetch: Fetch | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Refresh the latest articles block in the profile README."
    )
    parser.add_argument("--feed-url", default=FEED_URL, help="RSS feed URL (https)")
    parser.add_argument("--count", type=int, default=DEFAULT_COUNT,
                        help="number of articles (default %(default)s)")
    parser.add_argument("--readme", type=Path, default=DEFAULT_README,
                        help="README to update (default profile/README.md)")
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT,
                        help="per-request timeout in seconds (default %(default)s)")
    args = parser.parse_args(argv)

    try:
        changed = update_readme(
            args.readme,
            fetch or make_http_fetch(args.timeout),
            feed_url=args.feed_url,
            count=args.count,
        )
    except UpdateError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print("changed" if changed else "unchanged")
    return 0


if __name__ == "__main__":
    sys.exit(main())
