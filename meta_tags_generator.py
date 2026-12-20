#!/usr/bin/env python3
"""
meta_tags_generator.py - SEO Meta Tags Generator for Title, Description,
Open Graph and Twitter Card Tags.

Generate ready-to-paste HTML <head> tags from simple inputs:
an SEO title tag, a meta description, a canonical link, an optional
robots meta tag, Open Graph tags (og:title, og:description, og:url,
og:image, og:type, og:site_name, og:locale) and Twitter Card tags
(twitter:card, twitter:title, twitter:description, twitter:image,
twitter:site).

Length checks warn when the title is outside the recommended
30-60 characters or the description is outside 70-160 characters.
All values are HTML-escaped, so quotes and ampersands in your copy
never break the markup.

Stdlib only. No third-party dependencies.

Examples:
    python3 meta_tags_generator.py --title "Best Social Media Marketing in Malta" \\
        --description "Grow your Malta business with social media marketing, content and SEO services from SMM Ahsan. Get a free demo today." \\
        --url "https://smmahsan.com/" --image "https://smmahsan.com/og.jpg" \\
        --site-name "SMM Ahsan" --twitter "@smmahsan"

    python3 meta_tags_generator.py --json examples/sample.json
    python3 meta_tags_generator.py --json examples/sample.json --output head.html
"""

import argparse
import html
import json
import sys

TITLE_MIN = 30
TITLE_MAX = 60
DESCRIPTION_MIN = 70
DESCRIPTION_MAX = 160

# Keys accepted in a JSON config file (snake_case, mirroring the flags).
CONFIG_KEYS = {
    "title",
    "description",
    "url",
    "image",
    "site_name",
    "twitter",
    "type",
    "locale",
    "robots",
}


def length_warnings(title, description):
    """Return a list of human-readable length warnings.

    Title should be 30-60 characters and description 70-160 characters
    for good search-result display. Empty values produce no warning
    here (missing required values are handled by the caller).
    """
    warnings = []
    if title:
        n = len(title)
        if n < TITLE_MIN:
            warnings.append(
                f"Warning: title is {n} characters (recommended "
                f"{TITLE_MIN}-{TITLE_MAX}); it may look thin in search results."
            )
        elif n > TITLE_MAX:
            warnings.append(
                f"Warning: title is {n} characters (recommended "
                f"{TITLE_MIN}-{TITLE_MAX}); it may be truncated in search results."
            )
    if description:
        n = len(description)
        if n < DESCRIPTION_MIN:
            warnings.append(
                f"Warning: description is {n} characters (recommended "
                f"{DESCRIPTION_MIN}-{DESCRIPTION_MAX}); add more detail to earn the click."
            )
        elif n > DESCRIPTION_MAX:
            warnings.append(
                f"Warning: description is {n} characters (recommended "
                f"{DESCRIPTION_MIN}-{DESCRIPTION_MAX}); it may be truncated in search results."
            )
    return warnings


def _esc(value):
    """HTML-escape a value for safe use inside an attribute or text node."""
    return html.escape(str(value), quote=True)


def _meta(attr, key, value):
    return f'<meta {attr}="{key}" content="{_esc(value)}">'


def normalize_twitter_handle(handle):
    """Return the handle with a leading @, or '' for empty input."""
    handle = (handle or "").strip()
    if not handle:
        return ""
    return handle if handle.startswith("@") else "@" + handle


def generate_tags(title, description="", url="", image="", site_name="",
                  twitter="", og_type="website", locale="en_US",
                  robots=""):
    """Build the HTML head tags block as a string.

    Only tags with a value are emitted, except the title tag and
    twitter:card, which are always present. ``og_type`` defaults to
    "website" (use "article" for blog posts) and ``locale`` to
    "en_US" (for example "en_GB" or "mt_MT").
    """
    if not title or not str(title).strip():
        raise ValueError("title is required and must not be empty")

    lines = [f"<title>{_esc(title)}</title>"]

    if description:
        lines.append(_meta("name", "description", description))
    if robots:
        lines.append(_meta("name", "robots", robots))
    if url:
        lines.append(f'<link rel="canonical" href="{_esc(url)}">')

    # Open Graph
    lines.append(_meta("property", "og:title", title))
    if description:
        lines.append(_meta("property", "og:description", description))
    lines.append(_meta("property", "og:type", og_type or "website"))
    if url:
        lines.append(_meta("property", "og:url", url))
    if image:
        lines.append(_meta("property", "og:image", image))
    if site_name:
        lines.append(_meta("property", "og:site_name", site_name))
    if locale:
        lines.append(_meta("property", "og:locale", locale))

    # Twitter Card (summary_large_image when an image is given)
    card = "summary_large_image" if image else "summary"
    lines.append(_meta("name", "twitter:card", card))
    handle = normalize_twitter_handle(twitter)
    if handle:
        lines.append(_meta("name", "twitter:site", handle))
    lines.append(_meta("name", "twitter:title", title))
    if description:
        lines.append(_meta("name", "twitter:description", description))
    if image:
        lines.append(_meta("name", "twitter:image", image))

    return "\n".join(lines) + "\n"


def load_config(path):
    """Load a JSON config file and return a dict of known keys only."""
    with open(path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    if not isinstance(data, dict):
        raise ValueError("JSON config must be an object of key/value pairs")
    unknown = sorted(set(data) - CONFIG_KEYS)
    if unknown:
        raise ValueError(
            "unknown key(s) in JSON config: " + ", ".join(unknown)
            + " (allowed: " + ", ".join(sorted(CONFIG_KEYS)) + ")"
        )
    return {k: v for k, v in data.items() if v not in (None, "")}


def build_parser():
    parser = argparse.ArgumentParser(
        prog="meta_tags_generator.py",
        description=(
            "SEO meta tags generator: build an HTML title tag, meta "
            "description, canonical link, robots meta, Open Graph tags "
            "and Twitter Card tags from simple inputs, with title and "
            "description length checks and warnings."
        ),
        epilog=(
            "Examples:\n"
            "  python3 meta_tags_generator.py --title \"Best Social Media "
            "Marketing in Malta\" --description \"Grow your Malta business "
            "with social media marketing and SEO services.\" "
            "--url https://smmahsan.com/\n"
            "  python3 meta_tags_generator.py --json examples/sample.json\n"
            "  python3 meta_tags_generator.py --json examples/sample.json "
            "--output head.html\n"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--title", help="SEO page title (recommended 30-60 characters)")
    parser.add_argument("--description", default="",
                        help="meta description (recommended 70-160 characters)")
    parser.add_argument("--url", default="",
                        help="canonical page URL, also used for og:url")
    parser.add_argument("--image", default="",
                        help="social share image URL for og:image and twitter:image")
    parser.add_argument("--site-name", default="",
                        help="website name for og:site_name")
    parser.add_argument("--twitter", default="",
                        help="Twitter/X handle for twitter:site, with or without @")
    parser.add_argument("--type", dest="type", default="",
                        help="Open Graph type, e.g. website or article (default: website)")
    parser.add_argument("--locale", default="",
                        help="Open Graph locale, e.g. en_US, en_GB, mt_MT (default: en_US)")
    parser.add_argument("--robots", default="",
                        help='robots meta content, e.g. "index, follow" or "noindex, nofollow"')
    parser.add_argument("--json", dest="json_path", metavar="FILE",
                        help="read inputs from a JSON config file; direct flags override file values")
    parser.add_argument("--output", metavar="FILE",
                        help="write the generated tags to this file instead of stdout")
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)

    values = {}
    if args.json_path:
        try:
            values.update(load_config(args.json_path))
        except (OSError, ValueError, json.JSONDecodeError) as exc:
            parser.error(f"could not read JSON config: {exc}")

    # Direct flags override JSON config values.
    flag_values = {
        "title": args.title,
        "description": args.description,
        "url": args.url,
        "image": args.image,
        "site_name": args.site_name,
        "twitter": args.twitter,
        "type": args.type,
        "locale": args.locale,
        "robots": args.robots,
    }
    for key, value in flag_values.items():
        if value:
            values[key] = value

    title = values.get("title", "")
    if not title:
        parser.error("a title is required: pass --title or set \"title\" in the JSON config")

    description = values.get("description", "")
    for warning in length_warnings(title, description):
        print(warning, file=sys.stderr)

    output = generate_tags(
        title=title,
        description=description,
        url=values.get("url", ""),
        image=values.get("image", ""),
        site_name=values.get("site_name", ""),
        twitter=values.get("twitter", ""),
        og_type=values.get("type", "") or "website",
        locale=values.get("locale", "") or "en_US",
        robots=values.get("robots", ""),
    )

    if args.output:
        with open(args.output, "w", encoding="utf-8") as fh:
            fh.write(output)
        print(f"Wrote {len(output.splitlines())} tags to {args.output}",
              file=sys.stderr)
    else:
        sys.stdout.write(output)
    return 0


if __name__ == "__main__":
    sys.exit(main())
