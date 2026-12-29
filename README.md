# Homelab Hours website

The static website of the Homelab Hours YouTube channel. It contains:

- `index.html`: the homepage
- `benchmarks/`: results of local LLM benchmarks
- `privacy.html`: the privacy policy of the channel's private `media-pipeline` tool
- `style.css` and `fonts/`: the channel style, with self-hosted fonts

There is no build step. Open `index.html` in a browser to view the site.

## Checking the site

With Python 3 (standard library only), run from the repository root:

```
python tools/check_links.py
```

The script works offline. It checks that every local `href`, `src` and CSS `url()` target in the HTML and CSS
files exists, with matching letter case. External links are not checked. The exit code is 1 if anything is missing.
