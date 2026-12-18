# nosko.sk URL shortener

Short links like `https://go.nosko.sk/scholar`, hosted free on GitHub Pages.
No server to maintain. Links live in `links.json`; every push rebuilds the site.

## Why a subdomain?

www.nosko.sk runs on Google Sites, which can't do redirects, so the shortener
lives on its own subdomain (`go.nosko.sk`) and doesn't touch the main site.
To use a different name (e.g. `s.nosko.sk`), change `DOMAIN` in `build.py`
and use the same name in the DNS record and the Pages custom domain.

## Setup (already done for go.nosko.sk)

1. Repo → Settings → Pages → Build and deployment → Source: **GitHub Actions**.
2. DNS at Forpsi: CNAME `go` → `<your-github-user>.github.io`.
3. Repo → Settings → Pages → Custom domain → `go.nosko.sk` → Save, then tick **Enforce HTTPS**.

## Adding links

```bash
python3 shorten.py https://example.com/a/very/long/url            # random slug, e.g. /k3x9a
python3 shorten.py https://example.com/a/very/long/url my-slug    # chosen slug
git add links.json && git commit -m "Add link" && git push
```

Or edit `links.json` by hand (`"slug": "https://target"`), even in the GitHub web
editor from your phone. The link is live about a minute after the commit.

Slugs may contain letters, digits, `-` and `_`. To remove a link, delete its line.

To preview locally: `python3 build.py && python3 -m http.server -d site 8000`.

## Good to know

- Redirects are client-side (instant meta refresh + JavaScript), not HTTP 301s.
  Fine for people and most apps; search engines are told not to index them.
- No click statistics. If you want them later, a hosted option (Cloudflare Worker + KV,
  or YOURLS on a small server) is needed; that requires moving DNS or running a server.
- Everything in a public repo is public, so don't shorten private links.
