"""Offline tests for scripts/update_latest_articles.py.

Fixtures in tests/fixtures:
- rss.xml: the live feed https://www.genaifigure.com/rss.xml, saved unchanged
  as fetched on 29 November 2026 (20 items).
- article-agent-framework-pypi-compromise-check-and-harden.html: the real
  article page saved the same day, reduced to its <head> (followed by
  </html>) to keep the fixture small. The og:image meta tag is in the head.
- README.sample.md: a small README with the two markers.

The fake fetcher serves the saved feed and the saved page. For the other
articles it serves a synthetic page: the saved head with only the og:image
value replaced by the cover URL for that slug.

Run from the repository root: python3 -m unittest discover -s tests -v
"""

from __future__ import annotations

import contextlib
import email.message
import io
import shutil
import sys
import tempfile
import unittest
import urllib.error
import urllib.request
import urllib.response
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = Path(__file__).resolve().parent / "fixtures"
sys.path.insert(0, str(ROOT / "scripts"))

import update_latest_articles as ula  # noqa: E402

FEED_URL = ula.FEED_URL
SITE = "https://www.genaifigure.com"
REAL_SLUG = "agent-framework-pypi-compromise-check-and-harden"
REAL_LINK = f"{SITE}/articles/{REAL_SLUG}"
# The og:image value as it appears in the saved real page.
REAL_OG_IMAGE = f"{SITE}/media/{REAL_SLUG}/assets/generated-cover.social.png"
REAL_OG_TAG = f'<meta property="og:image" content="{REAL_OG_IMAGE}"/>'

FEED = (FIXTURES / "rss.xml").read_bytes()
REAL_PAGE = (FIXTURES / f"article-{REAL_SLUG}.html").read_bytes()
SAMPLE_README = (FIXTURES / "README.sample.md").read_bytes()

EXPECTED = [  # the six newest feed items, newest first
    ("agent-framework-pypi-compromise-check-and-harden",
     "The Agent Framework PyPI compromise: check your environments and harden installs",
     "29 November 2026",
     "Two unauthorized agent-framework releases on PyPI ran code at every "
     "Python start through a .pth file. How that works, a stdlib script to..."),
    ("inkling-2-mini-measured-on-a-32-gb-laptop",
     "Inkling 2 Mini on a 32 GB laptop, measured",
     "28 November 2026",
     "The vendor says Inkling 2 Mini runs on a 32 GB Apple silicon Mac. I "
     "measured it on an M2 Pro with Ollama: load time, prefill and decode..."),
    ("inkling-2-mini-looped-open-weights-model",
     "Inkling 2 Mini: a looped open-weights model on a 32 GB laptop",
     "27 November 2026",
     "Thinking Machines released Inkling 2 Mini under Apache 2.0: a 26.4B "
     "mixture-of-experts model that runs its middle layers three times per..."),
    ("kinference-vllm-control-plane-kubernetes",
     "Kinference: an open-source control plane for vLLM on Kubernetes",
     "27 November 2026",
     "Kinference puts one policy-driven endpoint in front of your vLLM pods, "
     "routes each request by predicted time to first token and tracks..."),
    ("token-budgets-per-tenant-llm-gateway",
     "Token budgets per tenant: a small gateway in front of a shared model endpoint",
     "26 November 2026",
     "Several teams share one model endpoint. A gateway of about 170 lines of "
     "standard-library Python gives each tenant a token rate and a..."),
    ("how-a-tool-using-agent-works",
     "The agent loop: how a tool-using agent plans, acts and observes",
     "26 November 2026",
     "How a tool-using LLM agent runs, message by message: tool definitions, "
     "argument validation, stop conditions, parallel calls, errors and..."),
]


def cover_url(slug: str) -> str:
    return f"{SITE}/media/{slug}/assets/generated-cover.social.png"


def synthetic_page(slug: str, og_tag: str | None = None) -> bytes:
    """The saved head with only the og:image tag replaced."""
    page = REAL_PAGE.decode("utf-8")
    assert page.count(REAL_OG_TAG) == 1
    if og_tag is None:
        og_tag = f'<meta property="og:image" content="{cover_url(slug)}"/>'
    return page.replace(REAL_OG_TAG, og_tag).encode("utf-8")


class FakeFetch:
    """Offline stand-in for the network: fetch(url) -> bytes."""

    def __init__(self, feed: bytes = FEED, pages: dict[str, bytes] | None = None,
                 fail: set[str] | None = None):
        self.feed = feed
        self.pages = {REAL_LINK: REAL_PAGE, **(pages or {})}
        self.fail = fail or set()
        self.requested: list[str] = []

    def __call__(self, url: str) -> bytes:
        self.requested.append(url)
        if url in self.fail:
            raise OSError(f"simulated network failure for {url}")
        if url == FEED_URL:
            return self.feed
        if url in self.pages:
            return self.pages[url]
        prefix = f"{SITE}/articles/"
        if url.startswith(prefix):
            return synthetic_page(url[len(prefix):])
        raise OSError(f"unexpected URL {url}")


def edit_feed(change) -> bytes:
    """Parse the fixture feed, let change(channel) edit it, serialise again."""
    root = ET.fromstring(FEED)
    change(root.find("channel"))
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def block_of(text: str) -> str:
    start = text.index(ula.START_MARKER) + len(ula.START_MARKER)
    return text[start:text.index(ula.END_MARKER)]


def parse_grid(block: str) -> list[list[dict | None]]:
    """Read the rendered table back with the XML parser (it is well formed).

    Returns one list per <tr>; each cell is a card dict, or None for an
    empty filler cell.
    """
    body = block.strip().replace("<br>", "<br/>")
    body = body.replace('"></a>', '"/></a>')  # close the img tag for XML
    table = ET.fromstring(body)
    rows = []
    for tr in table.findall("tr"):
        cells = []
        for td in tr.findall("td"):
            links = td.findall("a")
            if not links:
                self_check = (td.get("width"), td.text, len(td))
                assert self_check == ("50%", None, 0), self_check
                cells.append(None)
                continue
            img_link, title_link = links
            img = img_link.find("img")
            lines = "".join(td.itertext()).split("\n")
            cells.append({
                "width": td.get("width"),
                "valign": td.get("valign"),
                "children": [child.tag for child in td],
                "img_href": img_link.get("href"),
                "img_src": img.get("src"),
                "img_width": img.get("width"),
                "img_alt": img.get("alt"),
                "title_href": title_link.get("href"),
                "title": title_link.find("b").text,
                "lines": [line for line in lines if line],
            })
        rows.append(cells)
    return rows


def parse_cards(block: str) -> list[dict]:
    return [cell for row in parse_grid(block) for cell in row if cell]


class UpdateTestCase(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="latest-articles-test-"))
        self.addCleanup(shutil.rmtree, self.tmp)
        self.readme = self.tmp / "README.md"
        self.readme.write_bytes(SAMPLE_README)

    def run_update(self, fetch=None, count=6, readme=None):
        return ula.update_readme(readme or self.readme, fetch or FakeFetch(),
                                 feed_url=FEED_URL, count=count)

    def assert_fails_closed(self, fetch=None, count=6, readme_bytes=None,
                            message=None):
        if readme_bytes is not None:
            self.readme.write_bytes(readme_bytes)
        before = self.readme.read_bytes()
        stat_before = self.readme.stat()
        with self.assertRaises(ula.UpdateError) as caught:
            self.run_update(fetch, count)
        self.assertEqual(self.readme.read_bytes(), before)
        self.assertEqual(self.readme.stat().st_ino, stat_before.st_ino)
        self.assertEqual(self.readme.stat().st_mtime_ns, stat_before.st_mtime_ns)
        self.assertEqual(sorted(p.name for p in self.tmp.iterdir()), ["README.md"])
        if message:
            self.assertIn(message, str(caught.exception))
        return caught.exception


class RenderTests(UpdateTestCase):
    def test_fixture_page_holds_the_real_og_image(self):
        self.assertIn(REAL_OG_TAG.encode(), REAL_PAGE)
        self.assertEqual(ula.find_og_image(REAL_PAGE, REAL_LINK), REAL_OG_IMAGE)

    def test_grid_has_six_cards_in_date_order(self):
        fetch = FakeFetch()
        self.assertTrue(self.run_update(fetch))
        block = block_of(self.readme.read_text("utf-8"))
        grid = parse_grid(block)
        self.assertEqual([len(row) for row in grid], [2, 2, 2])
        self.assertTrue(all(cell for row in grid for cell in row))
        cards = parse_cards(block)
        self.assertEqual(len(cards), 6)
        for card, (slug, title, date, description) in zip(cards, EXPECTED):
            with self.subTest(slug=slug):
                link = f"{SITE}/articles/{slug}"
                self.assertEqual(card["width"], "50%")
                self.assertEqual(card["valign"], "top")
                self.assertEqual(card["children"], ["a", "br", "a", "br", "br"])
                self.assertEqual(card["img_href"], link)
                self.assertEqual(card["title_href"], link)
                self.assertEqual(card["img_src"], cover_url(slug))
                self.assertEqual(card["img_width"], "100%")
                self.assertEqual(card["img_alt"], f"Cover image: {title}")
                self.assertEqual(card["title"], title)
                self.assertEqual(card["lines"], [title, date, description])
                self.assertLessEqual(len(description), ula.DESCRIPTION_LIMIT)
        # The first card's image comes from the real saved page, not a synthetic one.
        self.assertEqual(cards[0]["img_src"], REAL_OG_IMAGE)
        self.assertEqual(
            fetch.requested,
            [FEED_URL] + [f"{SITE}/articles/{slug}" for slug, *_ in EXPECTED],
        )

    def test_block_layout(self):
        self.run_update()
        block = block_of(self.readme.read_text("utf-8"))
        self.assertTrue(block.startswith('\n\n<table>\n<tr>\n<td width="50%" valign="top">\n'))
        self.assertTrue(block.endswith("\n</td>\n</tr>\n</table>\n\n"))
        self.assertNotIn("\n\n", block.strip("\n"))  # no blank line inside the table
        self.assertEqual(block.count("<tr>"), 3)
        self.assertNotIn("style=", block)
        self.assertNotIn("class=", block)
        self.assertNotIn("\u2014", block)  # em dash
        first_card = block.split("<tr>\n")[1].split("</td>\n")[0] + "</td>\n"
        self.assertEqual(first_card, (
            '<td width="50%" valign="top">\n'
            f'<a href="{REAL_LINK}"><img src="{REAL_OG_IMAGE}" width="100%" '
            f'alt="Cover image: {EXPECTED[0][1]}"></a>\n'
            "<br>\n"
            f'<a href="{REAL_LINK}"><b>{EXPECTED[0][1]}</b></a>\n'
            "<br>\n"
            "29 November 2026\n"
            "<br>\n"
            f"{EXPECTED[0][3]}\n"
            "</td>\n"
        ))

    def test_odd_count_gets_an_empty_last_cell(self):
        for count, shape in ((5, [2, 2, 1]), (1, [1])):
            with self.subTest(count=count):
                self.readme.write_bytes(SAMPLE_README)
                self.run_update(count=count)
                block = block_of(self.readme.read_text("utf-8"))
                grid = parse_grid(block)
                self.assertEqual([len(row) for row in grid], [2] * len(shape))
                self.assertEqual([sum(1 for c in row if c) for row in grid], shape)
                self.assertIsNone(grid[-1][1])
                self.assertTrue(block.endswith('\n</td>\n<td width="50%"></td>\n</tr>\n</table>\n\n'))
                self.assertEqual([c["title"] for c in parse_cards(block)],
                                 [e[1] for e in EXPECTED[:count]])

    def test_sorts_by_pub_date_not_feed_order(self):
        self.run_update()
        expected = self.readme.read_bytes()
        self.readme.write_bytes(SAMPLE_README)

        def reverse(channel):
            items = channel.findall("item")
            for item in items:
                channel.remove(item)
            channel.extend(reversed(items))

        self.assertTrue(self.run_update(FakeFetch(feed=edit_feed(reverse))))
        self.assertEqual(self.readme.read_bytes(), expected)

    def test_count_argument(self):
        self.run_update(count=2)
        grid = parse_grid(block_of(self.readme.read_text("utf-8")))
        self.assertEqual([[c["title"] for c in row] for row in grid],
                         [[EXPECTED[0][1], EXPECTED[1][1]]])

    def test_content_outside_markers_is_unchanged(self):
        self.run_update()
        after = self.readme.read_bytes()
        start = SAMPLE_README.index(ula.START_MARKER.encode()) + len(ula.START_MARKER)
        end = SAMPLE_README.index(ula.END_MARKER.encode())
        tail = len(SAMPLE_README) - end
        self.assertEqual(after[:start], SAMPLE_README[:start])
        self.assertEqual(after[-tail:], SAMPLE_README[end:])

    def test_crlf_readme_keeps_its_line_endings(self):
        crlf = SAMPLE_README.replace(b"\n", b"\r\n")
        self.readme.write_bytes(crlf)
        self.run_update()
        after = self.readme.read_bytes()
        self.assertNotIn(b"\n", after.replace(b"\r\n", b""))
        self.assertTrue(after.startswith(crlf[:crlf.index(ula.START_MARKER.encode())]))

    def test_second_run_is_unchanged_and_does_not_rewrite(self):
        self.assertTrue(self.run_update())
        first = self.readme.read_bytes()
        stat_first = self.readme.stat()
        self.assertFalse(self.run_update())
        self.assertEqual(self.readme.read_bytes(), first)
        self.assertEqual(self.readme.stat().st_ino, stat_first.st_ino)
        self.assertEqual(self.readme.stat().st_mtime_ns, stat_first.st_mtime_ns)

    def test_html_escaping(self):
        raw_title = "Tags <b> & \"double\" 'single' quotes"
        raw_description = "Uses AI & ML with <script>x</script>. Second sentence."

        def change(channel):
            item = channel.find("item")
            item.find("title").text = raw_title
            item.find("description").text = raw_description

        self.run_update(FakeFetch(feed=edit_feed(change)))
        block = block_of(self.readme.read_text("utf-8"))
        escaped = "Tags &lt;b&gt; &amp; &quot;double&quot; &#x27;single&#x27; quotes"
        self.assertIn(f'alt="Cover image: {escaped}"', block)
        self.assertIn(f"<b>{escaped}</b>", block)
        self.assertIn("\nUses AI &amp; ML with &lt;script&gt;x&lt;/script&gt;. "
                      "Second sentence.\n", block)
        self.assertNotIn("<b> &", block)
        self.assertNotIn("<script>", block)
        card = parse_cards(block)[0]
        self.assertEqual(card["title"], raw_title)
        self.assertEqual(card["img_alt"], f"Cover image: {raw_title}")

    def test_feed_text_is_decoded_only_once(self):
        # In the XML, "&amp;lt;tag&amp;gt;" is the literal text "&lt;tag&gt;".
        # It must show as that text, so it is written as "&amp;lt;tag&amp;gt;".
        old_title = b"<title>Inkling 2 Mini on a 32 GB laptop, measured</title>"
        old_description = b"runs on a 32 GB Apple silicon Mac."
        self.assertEqual(FEED.count(old_title), 1)
        self.assertEqual(FEED.count(old_description), 1)
        feed = FEED.replace(
            old_title, b"<title>Literal &amp;lt;tag&amp;gt; and AT&amp;amp;T</title>"
        ).replace(old_description, b"runs on &amp;quot;32 GB&amp;quot; Macs.")

        self.run_update(FakeFetch(feed=feed))
        block = block_of(self.readme.read_text("utf-8"))
        shown = "Literal &amp;lt;tag&amp;gt; and AT&amp;amp;T"
        self.assertIn(f"<b>{shown}</b>", block)
        self.assertIn(f'alt="Cover image: {shown}"', block)
        self.assertIn("runs on &amp;quot;32 GB&amp;quot; Macs.", block)
        self.assertNotIn("&lt;tag&gt;<", block)
        card = parse_cards(block)[1]
        self.assertEqual(card["title"], "Literal &lt;tag&gt; and AT&amp;T")


class FailClosedTests(UpdateTestCase):
    def test_missing_og_image(self):
        slug = EXPECTED[2][0]
        page = synthetic_page(slug, og_tag="")
        self.assertIn(b"twitter:image", page)  # only og:image is accepted
        self.assert_fails_closed(
            FakeFetch(pages={f"{SITE}/articles/{slug}": page}), message="no og:image")

    def test_og_image_after_head_is_ignored(self):
        slug = EXPECTED[2][0]
        page = synthetic_page(slug, og_tag="").replace(
            b"</head>", b"</head><body>" + REAL_OG_TAG.encode())
        self.assert_fails_closed(
            FakeFetch(pages={f"{SITE}/articles/{slug}": page}), message="no og:image")

    def test_foreign_or_unsafe_article_link(self):
        bad_links = [
            "https://evil.example/articles/x",
            "http://www.genaifigure.com/articles/x",
            "https://www.genaifigure.com.evil.example/articles/x",
            "https://user@www.genaifigure.com/articles/x",
            "https://www.genaifigure.com:8443/articles/x",
            'https://www.genaifigure.com/articles/x"onmouseover="y',
            "javascript:alert(1)",
        ]
        for bad in bad_links:
            with self.subTest(link=bad):
                def change(channel, bad=bad):
                    channel.findall("item")[1].find("link").text = bad
                fetch = FakeFetch(feed=edit_feed(change))
                self.assert_fails_closed(fetch, message="link")
                self.assertEqual(fetch.requested, [FEED_URL])

    def test_foreign_og_image(self):
        slug = EXPECTED[3][0]
        for bad in ["https://evil.example/cover.png",
                    "http://www.genaifigure.com/media/x.png",
                    "https://cdn.genaifigure.com/media/x.png",
                    "//evil.example/cover.png",
                    "javascript:alert(1)"]:
            with self.subTest(image=bad):
                page = synthetic_page(
                    slug, og_tag=f'<meta property="og:image" content="{bad}"/>')
                self.assert_fails_closed(
                    FakeFetch(pages={f"{SITE}/articles/{slug}": page}),
                    message="og:image")

    def test_missing_or_broken_markers(self):
        start, end = ula.START_MARKER.encode(), ula.END_MARKER.encode()
        cases = {
            "no end": SAMPLE_README.replace(end, b""),
            "no start": SAMPLE_README.replace(start, b""),
            "none": SAMPLE_README.replace(start, b"").replace(end, b""),
            "reversed": SAMPLE_README.replace(start, b"@@").replace(end, start)
                                     .replace(b"@@", end),
            "twice": SAMPLE_README + start + b"\n" + end + b"\n",
        }
        for name, readme_bytes in cases.items():
            with self.subTest(case=name):
                fetch = FakeFetch()
                self.assert_fails_closed(fetch, readme_bytes=readme_bytes,
                                         message="marker")
                self.assertEqual(fetch.requested, [])  # checked before any fetch

    def test_too_few_items(self):
        def keep_five(channel):
            for item in channel.findall("item")[5:]:
                channel.remove(item)
        self.assert_fails_closed(FakeFetch(feed=edit_feed(keep_five)),
                                 message="5 items, 6 needed")
        self.assert_fails_closed(FakeFetch(), count=21, message="20 items, 21 needed")

    def test_fetch_failure(self):
        self.assert_fails_closed(FakeFetch(fail={FEED_URL}), message="fetch failed")
        self.assert_fails_closed(
            FakeFetch(fail={f"{SITE}/articles/{EXPECTED[5][0]}"}),
            message="fetch failed")

    def test_bad_feed(self):
        cases = {
            "not xml": b"<html><body>maintenance</body></html",
            "not rss": b"<feed></feed>",
            "doctype": b'<?xml version="1.0"?><!DOCTYPE rss [<!ENTITY a "b">]>'
                       + FEED[FEED.index(b"<rss"):],
        }
        for name, feed in cases.items():
            with self.subTest(case=name):
                self.assert_fails_closed(FakeFetch(feed=feed))

    def test_item_with_missing_field_or_bad_date(self):
        def drop_description(channel):
            item = channel.findall("item")[4]
            item.remove(item.find("description"))

        def bad_date(channel):
            channel.findall("item")[4].find("pubDate").text = "yesterday"

        def naive_date(channel):
            channel.findall("item")[4].find("pubDate").text = "Thu, 26 Nov 2026 13:00:00 -0000"

        for change in (drop_description, bad_date, naive_date):
            with self.subTest(case=change.__name__):
                self.assert_fails_closed(FakeFetch(feed=edit_feed(change)))


class HelperTests(unittest.TestCase):
    def test_format_date_uses_brussels_time(self):
        late = datetime(2026, 11, 28, 23, 30, tzinfo=timezone.utc)  # 00:30 CET
        self.assertEqual(ula.format_date(late), "29 November 2026")
        summer = datetime(2026, 6, 30, 22, 15, tzinfo=timezone.utc)  # 00:15 CEST
        self.assertEqual(ula.format_date(summer), "1 July 2026")
        self.assertEqual(
            ula.format_date(datetime(2026, 3, 5, 9, 0, tzinfo=timezone.utc)),
            "5 March 2026")

    def test_truncate(self):
        self.assertEqual(ula.DESCRIPTION_LIMIT, 140)
        self.assertEqual(ula.truncate("One. Two."), "One. Two.")
        self.assertEqual(ula.truncate("  a  b\n\tc "), "a b c")
        exact = "y" * 140
        self.assertEqual(ula.truncate(exact), exact)
        long_text = ("word " * 60).strip() + "."
        cut = ula.truncate(long_text)
        self.assertEqual(cut, ("word " * 27).strip() + "...")
        self.assertLessEqual(len(cut), ula.DESCRIPTION_LIMIT)
        # A cut that lands exactly on a space keeps the whole last word.
        self.assertEqual(ula.truncate("ab " * 60), ("ab " * 46).strip() + "...")
        self.assertEqual(ula.truncate("x" * 200), "x" * 137 + "...")
        self.assertEqual(ula.truncate("a, " * 80), ("a, " * 46).rstrip(" ,") + "...")


class FakeHttpsHandler(urllib.request.BaseHandler):
    """Answers https (and http) requests from a route table, never the network.

    routes: url -> (status, headers, body). It sits before the real
    HTTPSHandler, so the real redirect and error handling of the opener runs.
    """

    handler_order = 100

    def __init__(self, routes):
        self.routes = routes
        self.requests: list[urllib.request.Request] = []

    def _answer(self, req):
        self.requests.append(req)
        if req.full_url not in self.routes:
            raise urllib.error.URLError(f"offline test: no route for {req.full_url}")
        status, headers, body = self.routes[req.full_url]
        message = email.message.Message()
        for name, value in headers.items():
            message[name] = value
        response = urllib.response.addinfourl(io.BytesIO(body), message,
                                              req.full_url, status)
        response.msg = "test"
        return response

    https_open = _answer
    http_open = _answer


class HttpFetchTests(unittest.TestCase):
    FEED = f"{SITE}/rss.xml"

    def fetch(self, routes, url=None, **kwargs):
        handler = FakeHttpsHandler(routes)
        fetch = ula.make_http_fetch(opener=ula.build_opener(handler), **kwargs)
        self.handler = handler
        return fetch(url or self.FEED)

    def requested(self):
        return [req.full_url for req in self.handler.requests]

    def test_plain_get_with_generic_user_agent(self):
        self.assertEqual(self.fetch({self.FEED: (200, {}, b"<rss/>")}), b"<rss/>")
        request = self.handler.requests[0]
        self.assertEqual(request.get_method(), "GET")
        self.assertEqual(request.get_header("User-agent"), "genaifigure-profile-updater")

    def test_redirect_on_same_host_is_followed(self):
        moved = f"{SITE}/feed/rss.xml"
        for location in (moved, "/feed/rss.xml"):
            with self.subTest(location=location):
                routes = {self.FEED: (302, {"Location": location}, b""),
                          moved: (200, {}, b"moved")}
                self.assertEqual(self.fetch(routes), b"moved")
                self.assertEqual(self.requested(), [self.FEED, moved])

    def test_redirect_to_other_host_or_http_is_refused(self):
        for code, location in ((302, "https://evil.example/rss.xml"),
                               (301, "https://cdn.genaifigure.com/rss.xml"),
                               (308, "http://www.genaifigure.com/rss.xml"),
                               (307, "//evil.example/rss.xml")):
            with self.subTest(location=location):
                routes = {self.FEED: (code, {"Location": location}, b""),
                          location: (200, {}, b"must not be fetched")}
                with self.assertRaises(ula.UpdateError) as caught:
                    self.fetch(routes)
                self.assertIn("refused redirect", str(caught.exception))
                self.assertEqual(self.requested(), [self.FEED])

    def test_response_over_size_cap_is_refused(self):
        self.assertEqual(self.fetch({self.FEED: (200, {}, b"x" * 10)}, max_bytes=10),
                         b"x" * 10)
        with self.assertRaises(ula.UpdateError) as caught:
            self.fetch({self.FEED: (200, {}, b"x" * 11)}, max_bytes=10)
        self.assertIn("larger than 10 bytes", str(caught.exception))
        big = b"x" * (ula.MAX_RESPONSE_BYTES + 1)
        with self.assertRaises(ula.UpdateError) as caught:
            self.fetch({self.FEED: (200, {}, big)})
        self.assertIn(f"larger than {ula.MAX_RESPONSE_BYTES} bytes", str(caught.exception))

    def test_non_200_is_refused(self):
        for status in (204, 203, 404, 500, 503):
            with self.subTest(status=status):
                with self.assertRaises(ula.UpdateError) as caught:
                    self.fetch({self.FEED: (status, {}, b"body")})
                self.assertIn(str(status), str(caught.exception))

    def test_unreachable_host_is_an_update_error(self):
        with self.assertRaises(ula.UpdateError) as caught:
            self.fetch({})
        self.assertIn("fetch failed", str(caught.exception))


class MainTests(UpdateTestCase):
    def call_main(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            code = ula.main(["--readme", str(self.readme), *args], fetch=FakeFetch())
        return code, out.getvalue(), err.getvalue()

    def test_prints_changed_then_unchanged(self):
        self.assertEqual(self.call_main(), (0, "changed\n", ""))
        self.assertEqual(self.call_main(), (0, "unchanged\n", ""))

    def test_error_exits_non_zero(self):
        self.readme.write_bytes(b"no markers here\n")
        code, out, err = self.call_main()
        self.assertEqual((code, out), (1, ""))
        self.assertTrue(err.startswith("error: README must contain"))
        self.assertEqual(self.readme.read_bytes(), b"no markers here\n")

    def test_default_readme_is_profile_readme(self):
        self.assertEqual(ula.DEFAULT_README, ROOT / "profile" / "README.md")

    def test_http_fetch_refuses_plain_http(self):
        with self.assertRaises(ula.UpdateError):
            ula.make_http_fetch()("http://www.genaifigure.com/rss.xml")


if __name__ == "__main__":
    unittest.main()
