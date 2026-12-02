#!/usr/bin/env python3
"""Guard the storefront's customer-facing copy against em dashes and underscores.

Run after ``tools/build.py``. The build normalizes em-dash punctuation in
public HTML, feeds, sitemaps, and search data. This check covers generated
pages, accessible and social metadata, and the copy fields used by search.
Machine values such as URLs, selectors, analytics event names, and filenames
are intentionally excluded from the underscore check.
"""
from __future__ import annotations

import json
import re
import sys
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {
    ".git", "tools", "data", "content", "docs", "scraped", "shots",
    "uploads", ".cache", "__pycache__", ".github", "node_modules",
}
EM_DASH = re.compile(r"—|&mdash;|&#0*8212;|&#x0*2014;", re.I)
COPY_ATTRS = {
    "alt", "title", "placeholder", "value", "aria-label",
    "aria-description", "aria-roledescription", "data-alt",
    "data-pin-description", "data-description", "data-label",
    "data-placeholder", "data-caption",
}
SOCIAL_META = {
    "description", "og:title", "og:description", "og:site_name",
    "og:image:alt", "twitter:title", "twitter:description",
}
JSON_COPY_KEYS = {
    "name", "description", "headline", "text", "alternateName",
    "caption", "keywords", "disambiguatingDescription",
}


def json_copy_values(value, path="$", key=""):
    if isinstance(value, dict):
        for child_key, child in value.items():
            child_path = f"{path}.{child_key}"
            if child_key in JSON_COPY_KEYS and isinstance(child, str):
                yield child_path, child
            else:
                yield from json_copy_values(child, child_path, child_key)
    elif isinstance(value, list):
        for index, child in enumerate(value):
            yield from json_copy_values(child, f"{path}[{index}]", key)


class CustomerCopyParser(HTMLParser):
    """Collect user-readable text and copy-bearing attributes, not code values."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.values: list[tuple[str, str]] = []
        self._skip_raw_text = 0

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag in {"script", "style"}:
            self._skip_raw_text += 1
        values = dict(attrs)
        for name, value in attrs:
            if value is None:
                continue
            name = name.lower()
            if name in COPY_ATTRS:
                self.values.append((f"{tag}[{name}]", value))
            elif tag == "meta" and name == "content":
                key = (values.get("name") or values.get("property") or "").lower()
                if key in SOCIAL_META:
                    self.values.append((f"meta[{key}]", value))

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style"} and self._skip_raw_text:
            self._skip_raw_text -= 1

    def handle_data(self, data: str) -> None:
        if not self._skip_raw_text and data:
            self.values.append(("text", data))


def public_html_files() -> list[Path]:
    return [
        path for path in ROOT.rglob("*.html")
        if not any(part in SKIP_DIRS for part in path.relative_to(ROOT).parts)
        and not path.name.lower().startswith(("google", "yandex"))
    ]


def main() -> int:
    html_files = public_html_files()
    em_dash_hits: list[str] = []
    underscore_hits: list[str] = []

    for path in html_files:
        source = path.read_text(encoding="utf-8", errors="replace")
        relative = path.relative_to(ROOT).as_posix()
        if EM_DASH.search(source):
            em_dash_hits.append(relative)
        parser = CustomerCopyParser()
        parser.feed(source)
        for field, value in parser.values:
            if "—" in value:
                em_dash_hits.append(f"{relative} ({field})")
            if "_" in value:
                underscore_hits.append(f"{relative} ({field})")
        schema_blocks = re.finditer(
            r'<script\b(?=[^>]*\btype=["\']application/ld\+json["\'])[^>]*>(.*?)</script\s*>',
            source, re.I | re.S,
        )
        for block in schema_blocks:
            try:
                schema = json.loads(block.group(1))
            except ValueError:
                continue  # structured-data validity is covered by qa_seo.py
            for field, value in json_copy_values(schema):
                if EM_DASH.search(value):
                    em_dash_hits.append(f"{relative} ({field})")
                if "_" in value:
                    underscore_hits.append(f"{relative} ({field})")

    # Feeds and XML sitemaps expose titles and descriptions to other storefront
    # surfaces. The build normalizes these outputs as well as HTML.
    for pattern in ("*.xml", "*.csv"):
        for path in ROOT.glob(pattern):
            if EM_DASH.search(path.read_text(encoding="utf-8", errors="replace")):
                em_dash_hits.append(path.relative_to(ROOT).as_posix())

    # Search titles and snippets are rendered into the search page by JavaScript,
    # so check only the visitor-facing fields and ignore URLs and keyword data.
    search_path = ROOT / "js" / "search-index.js"
    search_error = ""
    try:
        source = search_path.read_text(encoding="utf-8")
        payload = source.split("=", 1)[1].strip().removesuffix(";")
        index = json.loads(payload)
        for collection in ("products", "articles"):
            for row in index.get(collection, []):
                for key in ("t", "s", "d"):
                    value = str(row.get(key) or "")
                    label = f"js/search-index.js ({collection}.{key}: {row.get('t', '')})"
                    if EM_DASH.search(value):
                        em_dash_hits.append(label)
                    if "_" in value:
                        underscore_hits.append(label)
    except (OSError, ValueError, IndexError) as exc:
        search_error = f"Could not inspect generated search copy: {exc}"

    # CSS and JavaScript are public assets. Check em-dash characters there too,
    # including text injected at runtime by interactive controls.
    asset_hits: list[str] = []
    for pattern in ("css/**/*.css", "js/**/*.js"):
        for path in ROOT.glob(pattern):
            if EM_DASH.search(path.read_text(encoding="utf-8", errors="replace")):
                asset_hits.append(path.relative_to(ROOT).as_posix())

    if em_dash_hits or underscore_hits or asset_hits or search_error:
        print("Customer copy punctuation check failed.")
        if em_dash_hits:
            print("  Em dash found in:")
            for item in sorted(set(em_dash_hits))[:30]:
                print(f"    {item}")
        if underscore_hits:
            print("  Underscore found in customer-facing text or metadata:")
            for item in sorted(set(underscore_hits))[:30]:
                print(f"    {item}")
        if asset_hits:
            print("  Em dash found in public CSS or JavaScript:")
            for item in sorted(set(asset_hits)):
                print(f"    {item}")
        if search_error:
            print(f"  {search_error}")
        return 1

    print(
        f"Customer copy clean: {len(html_files)} HTML pages, public feeds, "
        "search snippets, and CSS/JavaScript checked; no em dashes or "
        "customer-facing underscores."
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
