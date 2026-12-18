#!/usr/bin/env python3
"""Add a short link to links.json.

Usage:
    python3 shorten.py https://example.com/very/long/url          # random slug
    python3 shorten.py https://example.com/very/long/url my-slug  # chosen slug

Then commit and push; GitHub builds and publishes the site.
"""
import json
import secrets
import string
import sys
from pathlib import Path

from build import DOMAIN, RESERVED, SLUG_RE

FILE = Path(__file__).parent / "links.json"
ALPHABET = string.ascii_lowercase + string.digits


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    url = sys.argv[1]
    if not url.startswith(("http://", "https://")):
        sys.exit("URL must start with http:// or https://")

    links = json.loads(FILE.read_text(encoding="utf-8"))
    taken = {k.lower() for k in links}

    if len(sys.argv) == 3:
        slug = sys.argv[2]
        if not SLUG_RE.match(slug) or slug.lower() in RESERVED:
            sys.exit("Slug may use letters, digits, '-' and '_' only (and not be reserved).")
        if slug.lower() in taken:
            sys.exit(f"Slug '{slug}' already exists.")
    else:
        slug = "".join(secrets.choice(ALPHABET) for _ in range(5))
        while slug in taken:
            slug = "".join(secrets.choice(ALPHABET) for _ in range(5))

    links[slug] = url
    FILE.write_text(json.dumps(links, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"https://{DOMAIN}/{slug}  ->  {url}")
    print("Now: git add links.json && git commit -m 'Add link' && git push")


if __name__ == "__main__":
    main()
