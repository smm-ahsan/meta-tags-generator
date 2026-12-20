# SEO Meta Tags Generator — Title Tag, Meta Description, Open Graph & Twitter Card HTML Generator in Python

A free, dependency-free Python command-line tool that generates complete,
ready-to-paste HTML `<head>` meta tags for SEO and social sharing: an SEO
**title tag**, a **meta description**, a **canonical link**, an optional
**robots meta tag**, full **Open Graph tags** (`og:title`, `og:description`,
`og:url`, `og:image`, `og:type`, `og:site_name`, `og:locale`) for Facebook,
LinkedIn and WhatsApp link previews, and **Twitter Card tags**
(`twitter:card`, `twitter:title`, `twitter:description`, `twitter:image`,
`twitter:site`) for X/Twitter link previews.

Built-in **title length and meta description length checks** warn you when
your title falls outside the recommended 30–60 characters or your description
falls outside 70–160 characters, so your pages avoid truncation in Google
search results. Every value is HTML-escaped, so quotes and ampersands in your
copy never break the markup.

## Features

- **Complete SEO head tags in one command** — title tag, meta description,
  canonical URL, robots meta, Open Graph and Twitter Card tags
- **Length checks with warnings** — title outside 30–60 characters or
  description outside 70–160 characters prints a clear warning to stderr
  (your generated HTML on stdout stays clean and pipe-friendly)
- **HTML escaping** — `&`, `<`, `>`, `"` and `'` in titles and descriptions
  are escaped automatically
- **Two input modes** — direct command-line flags, or a reusable JSON config
  file with `--json` (flags override config values, handy for per-page tweaks)
- **Smart Twitter Card type** — `summary_large_image` when an image is given,
  `summary` when it is not; the `@` is added to your handle if you omit it
- **Optional output file** — write tags straight to a file with `--output`
- **Zero dependencies** — Python 3 standard library only (`argparse`, `html`,
  `json`); nothing to pip install
- **Tested** — 20 `unittest` tests covering tag generation, escaping, length
  warnings, JSON config and the CLI

## Install

Requires Python 3.8 or newer. Clone the repository and run the script —
there is nothing to install:

```bash
git clone https://github.com/smm-ahsan/meta-tags-generator.git
cd meta-tags-generator
python3 meta_tags_generator.py --help
```

## Usage

### Option 1: Direct flags

```bash
python3 meta_tags_generator.py \
  --title "Best Social Media Marketing Services in Malta" \
  --description "Grow your Malta business with social media marketing, content creation and SEO services from SMM Ahsan. Get a free demo today." \
  --url "https://smmahsan.com/" \
  --image "https://smmahsan.com/og-image.jpg" \
  --site-name "SMM Ahsan" \
  --twitter "@smmahsan" \
  --type website \
  --locale en_GB \
  --robots "index, follow"
```

Real output:

```html
<title>Best Social Media Marketing Services in Malta</title>
<meta name="description" content="Grow your Malta business with social media marketing, content creation and SEO services from SMM Ahsan. Get a free demo today.">
<meta name="robots" content="index, follow">
<link rel="canonical" href="https://smmahsan.com/">
<meta property="og:title" content="Best Social Media Marketing Services in Malta">
<meta property="og:description" content="Grow your Malta business with social media marketing, content creation and SEO services from SMM Ahsan. Get a free demo today.">
<meta property="og:type" content="website">
<meta property="og:url" content="https://smmahsan.com/">
<meta property="og:image" content="https://smmahsan.com/og-image.jpg">
<meta property="og:site_name" content="SMM Ahsan">
<meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:site" content="@smmahsan">
<meta name="twitter:title" content="Best Social Media Marketing Services in Malta">
<meta name="twitter:description" content="Grow your Malta business with social media marketing, content creation and SEO services from SMM Ahsan. Get a free demo today.">
<meta name="twitter:image" content="https://smmahsan.com/og-image.jpg">
```

Paste that block inside the `<head>` of your page and your SEO title, meta
description, canonical URL, Open Graph preview and Twitter Card preview are
all set.

### Option 2: JSON config file

Keep one JSON file per page and regenerate tags whenever copy changes.
A ready-made example lives in [`examples/sample.json`](examples/sample.json):

```json
{
  "title": "Best Social Media Marketing Services in Malta",
  "description": "Grow your Malta business with social media marketing, content creation and SEO services from SMM Ahsan. Get a free demo today.",
  "url": "https://smmahsan.com/",
  "image": "https://smmahsan.com/og-image.jpg",
  "site_name": "SMM Ahsan",
  "twitter": "@smmahsan",
  "type": "website",
  "locale": "en_GB",
  "robots": "index, follow"
}
```

```bash
python3 meta_tags_generator.py --json examples/sample.json
```

This prints exactly the same 16 tags as the flags example above. Any direct
flag overrides the matching JSON value, for example
`--json examples/sample.json --type article` for a blog post.

### Write to a file

```bash
python3 meta_tags_generator.py --json examples/sample.json --output head.html
# Wrote 16 tags to head.html
```

### Length warnings

Too-short or too-long copy triggers warnings on stderr while the tags still
generate normally:

```bash
$ python3 meta_tags_generator.py --title "Tiny" --description "Too short."
Warning: title is 4 characters (recommended 30-60); it may look thin in search results.
Warning: description is 10 characters (recommended 70-160); add more detail to earn the click.
<title>Tiny</title>
<meta name="description" content="Too short.">
...
```

## Options

| Flag | Description |
| --- | --- |
| `--title` | SEO page title, recommended 30–60 characters (required, or set in JSON) |
| `--description` | Meta description, recommended 70–160 characters |
| `--url` | Canonical page URL, also used for `og:url` |
| `--image` | Social share image URL for `og:image` and `twitter:image` |
| `--site-name` | Website name for `og:site_name` |
| `--twitter` | Twitter/X handle for `twitter:site`, with or without `@` |
| `--type` | Open Graph type, e.g. `website` or `article` (default `website`) |
| `--locale` | Open Graph locale, e.g. `en_US`, `en_GB`, `mt_MT` (default `en_US`) |
| `--robots` | Robots meta content, e.g. `index, follow` or `noindex, nofollow` |
| `--json FILE` | Read inputs from a JSON config file; flags override file values |
| `--output FILE` | Write generated tags to a file instead of stdout |
| `-h`, `--help` | Show help and examples |

Only tags with a value are emitted, so a minimal run with just `--title`
produces a clean, valid block with no empty meta tags.

## Why meta tags matter for SEO

Your title tag and meta description are what searchers see in Google results —
the right length and wording directly affect click-through rate. Open Graph
and Twitter Card tags control how your page looks when shared on Facebook,
LinkedIn, WhatsApp and X, which drives social traffic back to the page. A
canonical link tells search engines which URL version to index, preventing
duplicate-content dilution. This generator produces all of them consistently,
with length checks, in a single command.

## Run the tests

```bash
python3 -m unittest -v
# Ran 20 tests in 0.007s
# OK
```

## License

MIT License — Copyright (c) 2026 SMM Ahsan. See [LICENSE](LICENSE).

Built by [SMM Ahsan](https://smmahsan.com) — social media marketing, content
and SEO services for businesses in Malta and beyond.
