#!/usr/bin/env python3
"""Build the static short-link site from links.json into ./site.

Each short link becomes site/<slug>/index.html, a tiny page that redirects
instantly (meta refresh + JavaScript). GitHub Pages serves it over HTTPS.
"""
import html
import json
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).parent
OUT = ROOT / "site"
DOMAIN = "go.nosko.sk"          # change here if you pick another subdomain
HOME_URL = "https://www.nosko.sk"
SLUG_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_-]{0,63}$")
RESERVED = {"404", "robots.txt", "cname", "assets"}

REDIRECT = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Redirecting…</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<meta name="referrer" content="origin">
<link rel="canonical" href="{url}">
<meta http-equiv="refresh" content="0; url={url}">
<script>location.replace({url_js});</script>
</head>
<body style="font-family:system-ui,sans-serif;padding:2rem">
<p>Redirecting to <a href="{url}">{url_text}</a>…</p>
</body>
</html>
"""

NOT_FOUND = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Link not found</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex">
<style>
body{{font-family:system-ui,sans-serif;max-width:32rem;margin:15vh auto;padding:0 1.5rem;color:#222}}
a{{color:#0b57d0}}
</style>
</head>
<body>
<h1>Link not found</h1>
<p>This short link doesn't exist (or no longer does).</p>
<p><a href="{home}">Go to nosko.sk →</a></p>
</body>
</html>
"""


def load_links():
    data = json.loads((ROOT / "links.json").read_text(encoding="utf-8"))
    links = {}
    for slug, value in data.items():
        if slug.startswith("_"):          # allow "_comment" keys
            continue
        url = value["url"] if isinstance(value, dict) else value
        if not SLUG_RE.match(slug) or slug.lower() in RESERVED:
            sys.exit(f"Invalid or reserved slug: {slug!r}")
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            sys.exit(f"Slug {slug!r}: URL must start with http:// or https:// ({url!r})")
        links[slug] = url
    lowered = [s.lower() for s in links]
    dupes = {s for s in lowered if lowered.count(s) > 1}
    if dupes:
        # GitHub Pages is case-sensitive but some filesystems are not; avoid ambiguity.
        sys.exit(f"Slugs that differ only by case: {sorted(dupes)}")
    return links


def main():
    links = load_links()
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()

    for slug, url in links.items():
        d = OUT / slug
        d.mkdir()
        (d / "index.html").write_text(
            REDIRECT.format(
                url=html.escape(url, quote=True),
                url_text=html.escape(url),
                # json.dumps + escaping "</" keeps the URL safe inside <script>
                url_js=json.dumps(url).replace("</", "<\\/"),
            ),
            encoding="utf-8",
        )

    # Root of the short domain and the 404 page both lead people to the main site.
    (OUT / "index.html").write_text(
        REDIRECT.format(
            url=HOME_URL, url_text=HOME_URL, url_js=json.dumps(HOME_URL)
        ),
        encoding="utf-8",
    )
    (OUT / "404.html").write_text(NOT_FOUND.format(home=HOME_URL), encoding="utf-8")
    (OUT / "CNAME").write_text(DOMAIN + "\n", encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    (OUT / "robots.txt").write_text("User-agent: *\nDisallow: /\n", encoding="utf-8")

    print(f"Built {len(links)} short link(s) for https://{DOMAIN}/")


if __name__ == "__main__":
    main()
