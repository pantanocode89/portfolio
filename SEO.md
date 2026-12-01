# Search metadata and languages

The existing English URLs remain in place. Serbian and German versions use
`-sr.html` and `-de.html` beside the existing files. The layout, sections,
projects, contact details and media are retained. The existing language
controls are now links styled like the original buttons.

Each language has complete static content, a self-canonical URL and reciprocal
EN/SR/DE/x-default alternates. A saved browser preference does not override an
explicit language URL. English remains the general international version;
there are no duplicate country landing pages or unreviewed Chinese translations.

Titles describe the actual services or project; metadata and social previews
match. Existing legal copy is reused without substantive edits. No analytics,
tracking, invented business locations or meta-keywords have been added.

## Updating content

Edit the existing root English HTML and `home-i18n.js`, `script.js` or
`legal-i18n.js` translations. Metadata lives in `scripts/build-seo.py`.
Do not hand-edit `*-sr.html` or `*-de.html`.

With Python (lxml) and Node.js installed, run:

```sh
python scripts/build-seo.py
python scripts/check-seo.py
```

Use `--node /path/to/node` if Node.js is not on PATH. Commit the generated HTML
and sitemap alongside the source changes; hosting needs no new build service.

After deployment, verify live language links and submit the existing
`https://torlacsolutions.com/sitemap.xml` in Google Search Console. Crawling and
the titles Google chooses remain outside the site's direct control.

## Home page and demo translations

Home page and TorlacWorks texts live in `site-copy.js` (elements use `data-t`).
`scripts/build-seo.py` fills them in, links each demo in the page language and
swaps `*-demo-<lang>.webp` screenshots.

Demo sites live in `demos/<name>/`: `index.html` (Serbian), `index-en.html`,
`index-de.html`. GroupOrder's source is `index-de.html`. After changing a demo's
source file, update `scripts/demo-i18n/<name>.json` and run:

```sh
python scripts/demo-i18n/build.py <name>
python scripts/demo-i18n/build.py --list <name>   # numbered texts the JSON refers to
```
