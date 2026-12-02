#!/usr/bin/env python3
"""Offline regression checks for the product SEO review snapshot (54 products).

Run after tools/build.py and tools/export_product_seo.py. These assertions do
not inspect delivered archives, verify licenses, contact Payhip, measure field
performance or establish Google indexing/rankings.
"""
from __future__ import annotations

import csv
import json
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import merchant_feed  # noqa: E402
from seo_engine import should_fill  # noqa: E402
from export_product_seo import make_csv  # noqa: E402


def site_copy(value):
    """Mirror core.write()'s public-copy em-dash normalization for expectations."""
    return re.sub(r"—|&mdash;|&#0*8212;|&#x0*2014;", "–", value or "", flags=re.I)


class ProductPage(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.main_alt = None
        self.thumb_alts = []
        self.hrefs = []
        self.offer_fact_text = []
        self._offer_depth = 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "ul" and "pdp-offer-facts" in a.get("class", "").split():
            self._offer_depth = 1
        elif self._offer_depth:
            self._offer_depth += 1
        if tag == "img" and a.get("id") == "product-main-image":
            self.main_alt = a.get("alt")
        if tag == "a":
            if "data-gallery-thumb" in a:
                self.thumb_alts.append(a.get("data-alt"))
            if a.get("href"):
                self.hrefs.append(a["href"])

    def handle_endtag(self, tag):
        if self._offer_depth:
            if tag == "ul" and self._offer_depth == 1:
                self._offer_depth = 0
            else:
                self._offer_depth = max(0, self._offer_depth - 1)

    def handle_data(self, data):
        if self._offer_depth and data.strip():
            self.offer_fact_text.append(data.strip())


def load_csv(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main():
    products = json.loads((ROOT / "data/products.json").read_text(encoding="utf-8"))
    baseline = load_csv(ROOT / "docs/PRODUCT-BASELINE-AUDIT-2026-10-29.csv")
    records = {r["slug"]: r for r in baseline}
    sheet_path = ROOT / "docs/PRODUCT-SEO-REWRITE-2026-10-29.csv"
    expected_sheet, expected_count = make_csv()
    failures = []
    checks = 0

    def check(ok, message):
        nonlocal checks
        checks += 1
        if not ok:
            failures.append(message)

    # Catalog expanded on 2026-11-10 with three Christmas SKUs; their rows were
    # added to the dated snapshots. The sweater listing artwork was later
    # replaced with owner-supplied originals (see
    # docs/IMAGE-UPDATE-2026-11-10-christmas-sweater.md).
    # The 2026-10-29 baseline also predates product-gallery backfills for
    # master-library-2000-brushes, procreate-palettes-bundle-50 and
    # master-vault-1000-brushes. Their current_alt/gallery_images fields are
    # now explicitly re-pinned to data/products.json; all product identity,
    # price, checkout, content and primary-cover comparisons remain enforced.
    check(len(products) == 54 == len(records) == expected_count, "Snapshot must cover 54 unique products")
    check(sheet_path.is_file() and sheet_path.read_text(encoding="utf-8") == expected_sheet,
          "Product SEO CSV missing or stale")
    for field in ("pdpH1", "seoTitle", "seoDesc", "short", "alt"):
        values = [p.get(field, "").strip() for p in products]
        check(all(values) and len(set(values)) == len(values), f"Missing or duplicate {field}")

    by_slug = {p["slug"]: p for p in products}
    for p in products:
        slug, old = p["slug"], records.get(p["slug"], {})
        for field, before in (("id", "id"), ("name", "current_name"), ("payhipUrl", "payhip_url"),
                              ("priceText", "price_text")):
            check(str(p.get(field, "")) == old.get(before, ""), f"{slug}: {field} differs from baseline")
        check(str(bool(p.get("free"))).lower() == old.get("is_free", "").lower(), f"{slug}: free flag changed")
        check(f"assets/products/{slug}/{p['images']['main']}" == old.get("main_image"), f"{slug}: cover changed")
        original_gallery = json.loads(old.get("gallery_images", "[]"))
        check(p["images"].get("gallery", []) == original_gallery, f"{slug}: gallery records changed")
        check(not should_fill(p, "seoTitle") and not should_fill(p, "seoDesc"), f"{slug}: SEO sync overwrite risk")
        check(len(re.findall(r"<p>", p.get("descriptionHtml", ""))) >= 3, f"{slug}: incomplete description")
        check(len(p.get("features", [])) >= 2 and len(p.get("included", [])) >= 1, f"{slug}: missing product details")
        links = re.findall(r'href="../../products/([^/]+)/"', p.get("descriptionHtml", ""))
        check(bool(links) and all(x in by_slug and x != slug for x in links), f"{slug}: no valid contextual product link")
        check(all(x in by_slug and x != slug for x in p.get("related", [])), f"{slug}: invalid related item")
        page = ROOT / "products" / slug / "index.html"
        check(page.is_file(), f"{slug}: built page missing")
        if page.is_file():
            parsed = ProductPage()
            markup = page.read_text(encoding="utf-8")
            parsed.feed(markup)
            check(not re.search(r"instant (?:digital )?(?:download|delivery)|download instantly|lifetime access|keep forever|save 80%", markup, re.I),
                  f"{slug}: unverified delivery or savings promise reintroduced")
            check(parsed.main_alt == site_copy(p.get("alt")), f"{slug}: main image alt not rendered")
            check(p["payhipUrl"] in parsed.hrefs, f"{slug}: direct checkout link missing")
            fact_text = site_copy(" ".join(parsed.offer_fact_text)).lower()
            expected_facts = [p.get("assets", "")]
            expected_facts.extend(
                value.strip()
                for item in p.get("technical") or []
                for label, sep, value in [str(item).partition(":")]
                if sep and label.strip().lower() in {"format", "download"}
            )
            check(all(site_copy(value).lower() in fact_text for value in expected_facts if value),
                  f"{slug}: top offer facts differ from the catalog record")
            facts_pos = markup.find('class="pdp-offer-facts"')
            buy_panel_pos = markup.find('class="buy-panel"')
            buy_caption_pos = markup.find('class="buy-cap"')
            check(buy_panel_pos < facts_pos < buy_caption_pos,
                  f"{slug}: contents and file details must sit beside the primary offer")
            if p["images"].get("gallery"):
                check(len(parsed.thumb_alts) == 1 + len(p["images"]["gallery"]), f"{slug}: gallery count changed")
                for index, gallery in enumerate(p["images"]["gallery"], 2):
                    wanted = site_copy(gallery.get("alt") or f"{p['name']} product image {index}")
                    check(len(parsed.thumb_alts) >= index and parsed.thumb_alts[index - 1] == wanted,
                          f"{slug}: gallery image {index} inherited incorrect cover description")

    # Counts for these two products were confirmed against their Payhip
    # listings on 2026-11-08 (source of truth for delivered contents):
    #   https://payhip.com/b/b70QE (Essential Line Art & Sketch Kit) states
    #     "43 professional brushes + 1 bonus texture brush": 14 PENCIL,
    #     12 LINERS, 7 INK, 6 DETAILERS, 3 SKETCH TOOLS + 1 BONUS TEXTURE.
    #   https://payhip.com/b/2h0iG (Ultimate Portrait Mastery Bundle) states
    #     "252+ professional assets" across 4 kits (43 + 19 + 160 + 30 = 252).
    # The copy must state the confirmed counts; the old "disputed count" ban
    # and mandatory "awaiting confirmation" caveat were retired with them.
    confirmed_counts = {
        "essential-line-art-sketch-kit": ("43", "14", "12", "7", "6", "3", "bonus"),
        "ultimate-portrait-mastery-bundle": ("252+", "43", "19", "160", "30"),
    }
    for slug, needles in confirmed_counts.items():
        text = " ".join(str(by_slug[slug].get(k, "")) for k in
                        ("assets", "short", "descriptionHtml", "included", "features", "technical", "bundleContents"))
        check(not re.search(r"awaiting confirmation|await confirmation|count (?:is )?(?:un)?confirmed|total (?:asset|brush) count unconfirmed|to be confirmed|\btbc\b", text, re.I),
              f"{slug}: stale unconfirmed-count hedge reintroduced")
        for needle in needles:
            check(needle in text, f"{slug}: confirmed count {needle!r} missing (source: Payhip listing)")
    for slug in ("anime-soft-style-studio-kit", "anime-soft-style-brushes-100"):
        check("overlap" in by_slug[slug]["descriptionHtml"].lower(), f"{slug}: no overlap caveat")
    for slug in ("mindfulness-system-planner", "wellness-journal-2026"):
        check("personal use only" in by_slug[slug]["descriptionHtml"].lower(), f"{slug}: personal-use note lost")
    paid_palettes = (ROOT / "products/procreate-palettes-bundle-50/index.html").read_text(encoding="utf-8")
    check("Complete your order on Payhip and save the files to your iPad." in paid_palettes,
          "Paid palette installation describes a free download")

    skin_page = (ROOT / "products/portrait-skin-brushes-procreate/index.html").read_text(encoding="utf-8")
    upgrade = re.search(r'<section class="psec upgrade-panel".*?</section>', skin_page, re.S)
    check(bool(upgrade) and "Ultimate Portrait Mastery Bundle" in upgrade.group(0)
          and 'href="../../products/ultimate-portrait-mastery-bundle/"' in upgrade.group(0)
          and 'href="../../products/master-library-2000-brushes/"' in upgrade.group(0),
          "Portrait Skin presents its documented portrait bundle first and preserves the broader library alternative")

    ns = {"g": "http://base.google.com/ns/1.0"}
    pinterest_rows = load_csv(ROOT / "pinterest-feed.csv")
    paid_products = [p for p in products if not p.get("free")]
    pinterest_categories = merchant_feed.load_pinterest_categories()
    taxonomy_nodes = merchant_feed.load_taxonomy_nodes()
    pinterest_by_id = {row.get("id"): row for row in pinterest_rows}
    check(len(pinterest_rows) == len(paid_products), "Pinterest paid product coverage changed")
    check(len(pinterest_by_id) == len(pinterest_rows), "Pinterest CSV has duplicate or empty item IDs")
    check("google_product_category" in (pinterest_rows[0] if pinterest_rows else {}),
          "Pinterest CSV is missing the google_product_category column")
    check(set(pinterest_by_id) == {p["slug"] for p in paid_products},
          "Pinterest CSV item IDs differ from the paid catalog")
    for product in paid_products:
        row = pinterest_by_id.get(product["slug"], {})
        value = row.get("google_product_category", "").strip()
        expected = pinterest_categories.get(product["slug"])
        check(bool(value), f"{product['slug']}: Pinterest CSV category is missing")
        check(value in taxonomy_nodes, f"{product['slug']}: Pinterest CSV category is not in Google taxonomy")
        check(expected is not None and value == expected["id"],
              f"{product['slug']}: Pinterest CSV category differs from its reviewed mapping")
    check(len({row.get("google_product_category", "") for row in pinterest_rows}) > 1,
          "Pinterest feed uses a blanket category for the whole catalog")
    pin_xml = ET.parse(ROOT / "pinterest-feed.xml")
    pinterest_xml_items = pin_xml.findall("./channel/item")
    pinterest_xml_by_id = {item.findtext("g:id", namespaces=ns): item for item in pinterest_xml_items}
    check(len(pinterest_xml_items) == len(paid_products), "Pinterest XML paid product coverage changed")
    check(set(pinterest_xml_by_id) == {p["slug"] for p in paid_products},
          "Pinterest XML item IDs differ from the paid catalog")
    for product in paid_products:
        item = pinterest_xml_by_id.get(product["slug"])
        value = item.findtext("g:google_product_category", namespaces=ns) if item is not None else None
        expected = pinterest_categories.get(product["slug"])
        check(bool(value), f"{product['slug']}: Pinterest XML category is missing")
        check(value in taxonomy_nodes, f"{product['slug']}: Pinterest XML category is not in Google taxonomy")
        check(expected is not None and value == expected["id"],
              f"{product['slug']}: Pinterest XML category differs from its reviewed mapping")
        check(value == pinterest_by_id.get(product["slug"], {}).get("google_product_category"),
              f"{product['slug']}: Pinterest CSV and XML categories differ")
    merchant = ET.parse(ROOT / "google-merchant-feed.xml")
    merchant_ids = {x.text for x in merchant.findall(".//g:id", ns)}
    check(not any(p["slug"] in merchant_ids for p in products if p.get("free")), "Free download sent to Merchant source")
    check("morocco-7-day-itinerary" not in merchant_ids, "PDF travel guide sent to common Merchant source")

    # Merchant categories must be reviewed per product and verified against the
    # official taxonomy subset: no blanket category, no unlisted node, and no
    # product silently shipped without one. Digital downloads belong under
    # Software > Digital Goods & Currency, not a physical art-supply node.
    reviewed = merchant_feed.load_categories()
    merchant_cats = {}
    for item in merchant.findall(".//item", ns):
        slug = item.findtext("g:id", namespaces=ns)
        value = item.findtext("g:google_product_category", namespaces=ns)
        check(value is not None, f"{slug}: no Google product category")
        merchant_cats[slug] = value
    check(len(set(merchant_cats.values())) > 1, "blanket Google category applied to the whole feed")
    check(len(merchant_cats) == len(merchant_ids), "Merchant category coverage differs from item count")
    for slug, value in merchant_cats.items():
        entry = reviewed.get(slug)
        check(entry is not None, f"{slug}: no reviewed category in data/merchant-categories.json")
        if entry:
            check(value == entry["id"], f"{slug}: feed category {value} != reviewed {entry['id']}")
            check(not entry["path"].startswith("Arts & Entertainment"),
                  f"{slug}: physical arts-and-crafts category used for a digital download")
            check(entry["reason"].strip(), f"{slug}: category has no recorded reason")

    if failures:
        print(f"FAILED: {len(failures)} of {checks} editorial checks")
        for failure in failures[:40]:
            print(" -", failure)
        return 1
    print(f"PASS: {checks} editorial checks across {len(products)} products; files, purchases and rankings not tested")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
