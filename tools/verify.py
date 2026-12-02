#!/usr/bin/env python3
"""
DigiKitPro — post-build verification suite.

Run after a successful `python3 tools/build.py`:

    python3 tools/verify.py

Expects all static checks to pass.
(89 -> 93 on 2026-09-20: + 4 from the product image gallery repair — every
product page ships js/gallery.js with [data-product-gallery], #product-main-image
and a data-full-image per tile; a tile can never hand the frame the -card crop;
no frame keeps a srcset that belongs to another image (that override is what made
the thumbnails look dead) and js/main.js holds no gallery code any more; the CSS
carries the active-tile ring, the prev/next pair, the modal viewer with its scroll
lock and the sideways-scrolling tiles on a phone. Page design itself: untouched.)
(173 -> 182 image:loc on 2026-11-09: + 9 from the six-SKU Merchant image backfill —
procreate-palettes-bundle-50, master-vault-1000-brushes and master-library-2000-brushes
gained the three gallery mockups their other 38 products already ship. Gallery machinery
and checks untouched.)
(182 -> 191 image:loc on 2026-11-10: + 9 from the sanctioned Christmas catalog addition —
christmas-sweater-knit-pattern-brushes, christmas-tree-stamp-brushes and
christmas-stamp-brushes-hand-drawn each ship main + 2 gallery full-size images.
The sitemap-images <url> pin (51 -> 54) and the card-rung crop-cost pins were re-pinned
in the same change; the rung crop-cost check moves to 54 covers, 53 of which
are expected under the 5% crop bar (all three Christmas covers moved from 750x946/4:5
to 750x500 / 750x499 on the 3:2 rung the same day on owner-supplied listing photos,
so the bar sits at "53 of 54 under 5%" with headroom to spare).)
(191 -> 195 image:loc on 2026-11-10: + 4 when the owner supplied the original Payhip
listing photos for christmas-stamp-brushes-hand-drawn — main + 6 gallery full-size
images at the originals' native 3:2 aspect (real rung, no crop), replacing the
AI-placeholder cover and 2 gallery mocks.)
(195 -> 197 image:loc later on 2026-11-10, on top of the hand-drawn swap: + 2 when the
owner-supplied Payhip listing artwork replaced the AI placeholder mocks for
christmas-sweater-knit-pattern-brushes — main + 4 gallery full-size images. The knit
cover goes 750x946/4:5 -> 750x499/3:2, still under the 5% crop bar, so the rung
crop-cost counts are unchanged; the sitemap-images pin was re-pinned and the
catalog-identity check learned the sweater's sanctioned image-set update, pinned
literally alongside the hand-drawn gallery extension. docs/IMAGE-UPDATE-2026-11-10-christmas-sweater.md.)
(93 -> 94 on 2026-09-20, merged on top of the above: + 1 from the product-card
frame pass — the cards' shared .card-media frame moves 1:1 -> 4:3 (check 81
re-pinned from `aspect-ratio:1/1` to `aspect-ratio:4/3`) and a new check asserts
the 4:3 geometry leaves exactly 40/51 covers at >=85% fill, and that no .badge
sits inside any .card-media anywhere on the built site. Both halves are computed
against the real 51-product cardW/cardH ratios in data/products.json, not a
hard-coded expectation.)
(94 -> 96 on 2026-09-20, same day, same block: the storefront then read as
"product images are tiny" because the artwork did not reach the frame's edges, so
.card-media goes full bleed. Check 81 is re-pinned from `object-fit:contain` in
one 4:3 frame to `object-fit:cover` in a 7-rung ladder (16:9, 3:2, 4:3, 1:1, 4:5,
3:4, 2:3) whose frame a cover takes from its own cardW/cardH, with 4:3 kept as the
fallback; + 1 checks every rung the builder can name has its frame rule at that
exact ratio; the 82b fill assertion becomes a crop-cost assertion (mean 0.4% of
the artwork, 49/51 covers under 5%, worst 15.6%) because a fixed 4:3 cover frame
would have cost 13.5% mean and 57.8% worst; + 1 checks each built card carries the
rung its own cover picked and that no badge moved back into the frame. All three
are computed from data/products.json + the built HTML, never from a hard-coded
expectation.)
(88 -> 89 on 2026-09-20: + 1 from the ebooks cover-first pass — the Starter
Guide & Masterclass covers must fill 85–90% of their dock, the paid one
fullest, on a full-wrap grid whose two-up engages at 1200px; check 86 was
re-pinned from 1080px to 1200px in the same pass.)
(Retired 90 -> 88 on 2026-09-20: the public /seo-audit/ HTML was removed,
taking its two sitemap-presence checks with it. docs/seo-audit/ stays as
internal markdown; nothing else about the suite changed.)
(57 baseline + 5 from the 2026-09-14 homepage IA rework: section order,
ladder completeness x2, no fake-strikethrough pricing + 8 from the
2026-09-16 buyer-guides buildout: pages built, sitemap coverage x2, slug
integrity, no lifestyle leakage, comparison-table completeness, cross-link
mesh, footer links + 10 from the 2026-09-17 partner portal: page built,
canonical, sitemap coverage, share-kit slug integrity, live prices + Payhip
checkout links, site-wide footer link, no dead application CTA while the
sign-up variable is unset, no unpublished commission rate, the variable
reaching BOTH build workflows, and the CTA flipping when it is set + 2 from
the 2026-09-17 card-media uncrop: product cards must frame the artwork whole
inside one uniform 4:3 frame, and the mat behind it must not be painted over.
The three 2026-09-17 finder-combo checks were replaced on 2026-09-18 when
the Find My Brush Kit was removed in full: the page and both scripts must be
gone, no generated page may reference them, and the hero must retain its
catalog and free-resource routes (Shop All Brushes / Try Free Brushes). A
tracked direct product path was added alongside those routes in the current pass.
The two
homepage-IA checks were re-pinned on 2026-09-19 to the proof-first order —
results → ebooks → popular → craft → bundles → master-library → free → articles → newsletter — a re-pin of the same two checks, so the count is unchanged.
And re-pinned again on 2026-11-10 to insert `christmas` ahead of `popular`
(owner brief: special Christmas section with festive colours, ornaments and inline SVG characters).
(2026-11-11: the owner then asked to swap the two $5 kits in the catalog order — priority 89 ↔ 86 in discovery's catalog between anime-soft-style-studio-kit and essential-line-art-sketch-kit — sanctioned inside this check.)
+ 2 from the 2026-09-19 ebooks CTA uncrop: the Starter Guide & Masterclass
pills must never be clipped by their card's overflow:hidden, and they must
keep a full measure on a 320px phone + 2 from that day's no-clip second pass:
the card itself must crop nothing (overflow:visible at an auto height, covers
stay contain, and the cover mat and the gold bar round their own corners
instead of leaning on the clip) and the two-up grid must engage only from
1080px, one full-width card below it + 1 from the 2026-09-19 best-sellers
re-square: the #popular finish (shell, hairline, pedestal shadow, body,
price) may not re-dock .card-media — no #popular rule may put an
aspect-ratio, padding, height, fit or transform on the media or its img —
so the homepage's lead row shares the one square that 81–82 pin for every
other product card.)

Lives in tools/ so it cannot be lost when a session closes. Fails the
process (exit 1) on the first-summary of any failure; never edits
data/products.json or data/discovery.json.
"""
from __future__ import annotations

import hashlib
import importlib
import json
import os
import re
import subprocess
import sys
from html.parser import HTMLParser
from pathlib import Path
from html import escape as html_escape
from urllib.parse import urlparse
import xml.etree.ElementTree as ET
from merchant_description import select_description
from merchant_feed import FEED_HOLDS

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

HOST = "https://digikitpro.shop"
EXPECTED = 116

CHECKS: list[tuple[str, bool, str]] = []


def check(name: str, ok: bool, detail: str = "") -> None:
    CHECKS.append((name, bool(ok), detail))
    mark = "PASS" if ok else "FAIL"
    extra = f" — {detail}" if detail else ""
    print(f"  [{mark}] {name}{extra}")


def read(rel: str) -> str:
    return (ROOT / rel).read_text(encoding="utf-8")


def exists(rel: str) -> bool:
    return (ROOT / rel).exists()


def leading_spaces(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def yaml_site_urls(rel: str) -> list[tuple[int, int, str]]:
    """(lineno, indent, line) for every SITE_URL: occurrence."""
    out = []
    for i, line in enumerate((ROOT / rel).read_text(encoding="utf-8").splitlines(), 1):
        if re.search(r"^\s*SITE_URL:", line):
            out.append((i, leading_spaces(line), line))
    return out


def yaml_env_indents(rel: str) -> list[int]:
    indents = []
    for line in (ROOT / rel).read_text(encoding="utf-8").splitlines():
        if re.match(r"^\s*env:\s*$", line):
            indents.append(leading_spaces(line))
    return indents


def git_clean(rel: str) -> bool:
    r = subprocess.run(
        ["git", "diff", "--quiet", "--", rel],
        cwd=ROOT, capture_output=True,
    )
    return r.returncode == 0


def git_tracked(rel: str) -> bool:
    r = subprocess.run(
        ["git", "ls-files", "--error-unmatch", rel],
        cwd=ROOT, capture_output=True,
    )
    return r.returncode == 0


class HrefParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.hrefs: list[str] = []
        self.canonicals: list[str] = []
        self.h1 = 0

    def handle_starttag(self, tag, attrs):
        d = dict(attrs)
        if tag == "a" and "href" in d:
            self.hrefs.append(d["href"])
        if tag == "link" and d.get("rel") == "canonical" and "href" in d:
            self.canonicals.append(d["href"])
        if tag == "h1":
            self.h1 += 1


def iter_html() -> list[Path]:
    skip_dirs = {".git", "tools", "data", "content", "docs", "scraped",
                 "shots", "uploads", ".cache", "__pycache__", ".github", "node_modules"}
    out: list[Path] = []
    for p in ROOT.rglob("*.html"):
        if any(part in skip_dirs for part in p.relative_to(ROOT).parts):
            continue
        out.append(p)
    return out


def is_verification_page(p: Path) -> bool:
    name = p.name.lower()
    return name.startswith("google") or name.startswith("yandex")


def resolve_href(page: Path, href: str) -> Path | None:
    raw = href.split("#", 1)[0].split("?", 1)[0].strip()
    if not raw:
        return None  # pure fragment
    if re.match(r"^(https?:|mailto:|javascript:|tel:|//)", raw, re.I):
        return None
    target = (ROOT / raw.lstrip("/") if raw.startswith("/") else page.parent / raw).resolve()
    try:
        target.relative_to(ROOT.resolve())
    except ValueError:
        return target  # outside repo = broken
    if target.is_dir():
        index = target / "index.html"
        return index if index.exists() else target
    return target


def homepage_section_ids(html_text: str) -> list[str]:
    """Ordered ids of the homepage <main> sections — the information
    architecture itself. Cheap string scan (no parser, no new dependency):
    the page is machine-generated, so this is a stable read."""
    body = html_text.split('<main id="main">', 1)[-1].split("</main>", 1)[0]
    return re.findall(r"<section class=\"[^\"]*\" id=\"([a-z0-9-]+)\"", body)


def ladder_state() -> tuple[list[str], list[str]]:
    """(configured ladder slugs from discovery.json, slugs whose page exists)."""
    cfg = json.loads((ROOT / "data" / "discovery.json").read_text(encoding="utf-8"))
    rungs = (cfg.get("bundleLadder") or {}).get("rungs") or []
    want = [r.get("slug") for r in rungs if r.get("slug")]
    return want, [s for s in want if (ROOT / "products" / s / "index.html").is_file()]


DEAD_GOOGLE = re.compile(r"google\.com/ping\?sitemap=", re.I)
DEAD_BING = re.compile(r"bing\.com/ping", re.I)
DEAD_BING2 = re.compile(r"www\.bing\.com/webmaster/ping\.aspx", re.I)

# Fabrication patterns. Tuned to catch fake social proof without tripping
# on honest copy ("all sales are final", "sold through Payhip").
HONESTY = [
    ("testimonial claims", re.compile(r"\btestimonials?\b", re.I)),
    ("review-count claims", re.compile(r"\b\d[\d,]*\s*\+?\s*reviews?\b", re.I)),
    ("star ratings", re.compile(r"[★⭐]{2,}|rated\s+[1-5](?:\.\d)?\s*/\s*5|\b\d\s*out of\s*5\s*stars?\b", re.I)),
    ("customer-count claims", re.compile(r"\b\d[\d,]*\s*\+?\s*(happy\s+)?(customers|artists bought)\b", re.I)),
    ("scarcity / urgency", re.compile(r"\bonly\s+\d+\s+left\b|\blimited[- ]time offer\b|\bselling fast\b|\bact now\b|\bhurry,? (?:offer|ends|limited)\b", re.I)),
]


def source_blob() -> str:
    parts = []
    for rel in (
        ".github/workflows/deploy.yml",
        ".github/workflows/sync-payhip.yml",
        "tools/submit_index.py",
        "tools/pages_misc.py",
        "tools/build.py",
        "tools/core.py",
    ):
        parts.append(read(rel))
    return "\n".join(parts)


def esc_price(t: str) -> str:
    """Price text as it appears in generated HTML (nothing to escape today,
    but a currency symbol or an & must never break an equality check)."""
    return html_escape(str(t), quote=True)


def main() -> int:
    print(f"DigiKitPro verify — {EXPECTED} checks\n")

    # ── 1–12 workflows ────────────────────────────────────────────────
    deploy = read(".github/workflows/deploy.yml")
    sync = read(".github/workflows/sync-payhip.yml")
    deploy_urls = yaml_site_urls(".github/workflows/deploy.yml")
    sync_urls = yaml_site_urls(".github/workflows/sync-payhip.yml")

    check("deploy.yml SITE_URL is https://digikitpro.shop",
          all("https://digikitpro.shop" in line and "github.io" not in line
              for _, _, line in deploy_urls) and len(deploy_urls) >= 1,
          f"{len(deploy_urls)} SITE_URL line(s)")

    check("deploy.yml SITE_URL indented 10 spaces",
          all(ind == 10 for _, ind, _ in deploy_urls),
          ", ".join(str(i) for _, i, _ in deploy_urls) or "none")

    env_indents = yaml_env_indents(".github/workflows/deploy.yml")
    check("deploy.yml env: indented 8 spaces",
          all(i == 8 for i in env_indents) and len(env_indents) >= 1,
          str(env_indents))

    check("deploy.yml permissions contents: write",
          re.search(r"^  contents: write\b", deploy, re.M) is not None)

    ping_at = deploy.find("tools/submit_index.py")
    deploy_pages_at = deploy.find("actions/deploy-pages")
    check("deploy.yml IndexNow step exists", ping_at != -1)
    check("deploy.yml IndexNow runs AFTER deploy-pages",
          ping_at != -1 and deploy_pages_at != -1 and ping_at > deploy_pages_at)

    # continue-on-error must sit on the ping step, not merely somewhere in the file.
    ping_block = deploy[deploy.find("Ping IndexNow"): ping_at] if ping_at != -1 else ""
    check("deploy.yml IndexNow has continue-on-error",
          "continue-on-error: true" in ping_block)

    check("deploy.yml IndexNow gated on INDEXNOW_KEY",
          "vars.INDEXNOW_KEY" in ping_block and "INDEXNOW_KEY" in ping_block)

    check("sync-payhip.yml build SITE_URL is https://digikitpro.shop",
          len(sync_urls) >= 1 and "https://digikitpro.shop" in sync_urls[0][2]
          and "github.io" not in sync_urls[0][2])

    check("sync-payhip.yml build SITE_URL indented 10",
          len(sync_urls) >= 1 and sync_urls[0][1] == 10,
          str(sync_urls[0][1]) if sync_urls else "missing")

    check("sync-payhip.yml queues deploy for changes or pending IndexNow retries",
          "steps.commit.outputs.changed == 'true'" in sync
          and "steps.indexnow.outputs.pending == 'true'" in sync
          and "createWorkflowDispatch" in sync and 'workflow_id: "deploy.yml"' in sync)

    sync_indexnow_calls = [line for line in sync.splitlines() if "python3 tools/submit_index.py" in line]
    check("sync-payhip.yml only checks IndexNow; deploy sends the ping",
          len(sync_indexnow_calls) == 1 and "--check-pending" in sync_indexnow_calls[0])

    # ── 13–17 domain ──────────────────────────────────────────────────
    all_wf_urls = deploy_urls + sync_urls
    check("no github.io in any workflow SITE_URL",
          all("github.io" not in line for _, _, line in all_wf_urls))

    cname = read("CNAME").strip()
    check("CNAME is digikitpro.shop", cname == "digikitpro.shop", cname)
    check("CNAME is tracked by git", git_tracked("CNAME"))

    core_src = read("tools/core.py")
    check("core.py default SITE_URL is https://digikitpro.shop",
          'os.environ.get("SITE_URL", "https://digikitpro.shop")' in core_src)

    robots = read("robots.txt") if exists("robots.txt") else ""
    check("robots.txt has no github.io", "github.io" not in robots)

    # ── 18–31 sitemaps ────────────────────────────────────────────────
    sitemap_lines = [ln.strip() for ln in robots.splitlines() if ln.lower().startswith("sitemap:")]
    check("robots.txt lists sitemap.xml",
          any(ln.endswith("/sitemap.xml") and HOST in ln for ln in sitemap_lines))
    check("robots.txt lists sitemap.txt",
          any(ln.endswith("/sitemap.txt") and HOST in ln for ln in sitemap_lines))
    check("robots.txt lists sitemap-images.xml",
          any(ln.endswith("/sitemap-images.xml") and HOST in ln for ln in sitemap_lines))
    check("robots.txt has exactly 3 Sitemap: lines",
          len(sitemap_lines) == 3, str(len(sitemap_lines)))

    sm_xml = read("sitemap.xml") if exists("sitemap.xml") else ""
    xml_locs = re.findall(r"<loc>([^<]+)</loc>", sm_xml)
    # sitemap.xml also contains image:loc; count only <url> page locs:
    page_locs = re.findall(r"<url>\s*<loc>([^<]+)</loc>", sm_xml)
    if not page_locs:
        # compact form: <url><loc>...</loc>
        page_locs = re.findall(r"<url><loc>([^<]+)</loc>", sm_xml)
    # 99 = 11 static + 10 categories + 2 seasons + 6 buyer guides +
    # 1 partner portal + 51 products + 18 blog articles (after cleanup of 4 orphaned drafts).
    # 2026-11-10: 3 Christmas SKUs added (54 products); the >=99 floor still holds.
    # The check allows >=99 to accommodate SEO tools and future safe additions.
    # The 11 /seo-audit/ URLs were removed on 2026-09-20; the site now sits at 101.
    check("sitemap.xml has 99+ page URLs",
          len(page_locs) >= 99, str(len(page_locs)))
    check("sitemap.xml all locs on digikitpro.shop",
          bool(page_locs) and all(u.startswith(HOST) for u in page_locs)
          and not any("github.io" in u for u in page_locs))

    sm_txt = read("sitemap.txt") if exists("sitemap.txt") else ""
    txt_urls = [ln.strip() for ln in sm_txt.splitlines() if ln.strip()]
    check("sitemap.txt has 99+ URLs", len(txt_urls) >= 99, str(len(txt_urls)))
    check("sitemap.txt all on digikitpro.shop",
          bool(txt_urls) and all(u.startswith(HOST) for u in txt_urls)
          and not any("github.io" in u for u in txt_urls))

    check("sitemap-images.xml exists", exists("sitemap-images.xml"))
    img_xml = read("sitemap-images.xml") if exists("sitemap-images.xml") else ""
    img_urls = re.findall(r"<url>\s*<loc>([^<]+)</loc>", img_xml) or re.findall(
        r"<url><loc>([^<]+)</loc>", img_xml)
    img_locs = re.findall(r"<image:loc>([^<]+)</image:loc>", img_xml)
    # 2026-11-10: 51 -> 54 pages and 182 -> 191 image:loc after the three
    # sanctioned Christmas SKUs were added, then 191 -> 195 the same day when the
    # owner supplied the original Payhip listing photos for
    # christmas-stamp-brushes-hand-drawn (1 main + 6 gallery full-size images,
    # replacing 1 main + 2 AI-placeholder gallery mocks), then 195 -> 197 when the
    # owner supplied the real listing artwork for christmas-sweater-knit-pattern-
    # brushes (1 main + 4 gallery full-size images, replacing 1 main + 2
    # AI-placeholder gallery mocks; see
    # docs/IMAGE-UPDATE-2026-11-10-christmas-sweater.md).
    check("sitemap-images.xml has 54 <url>", len(img_urls) == 54, str(len(img_urls)))
    check("sitemap-images.xml has 197 <image:loc>", len(img_locs) == 197, str(len(img_locs)))
    check("sitemap-images.xml all locs on digikitpro.shop",
          bool(img_urls) and bool(img_locs)
          and all(u.startswith(HOST) for u in img_urls + img_locs)
          and not any("github.io" in u for u in img_urls + img_locs))
    check("sitemap-images.xml has no -card. filenames",
          not any("-card." in u for u in img_locs),
          str(sum(1 for u in img_locs if "-card." in u)))
    check("sitemap-images.xml has no -thumb. filenames",
          not any("-thumb." in u for u in img_locs),
          str(sum(1 for u in img_locs if "-thumb." in u)))

    # ── 32–39 HTML quality ────────────────────────────────────────────
    html_files = iter_html()
    gio = 0
    bad_canon = 0
    broken = 0
    broken_samples: list[str] = []
    missing_payhip = 0
    h1_bad = 0
    for p in html_files:
        text = p.read_text(encoding="utf-8", errors="replace")
        if "github.io" in text:
            gio += 1
        parser = HrefParser()
        try:
            parser.feed(text)
        except Exception:
            continue
        for c in parser.canonicals:
            if not c.startswith(HOST):
                bad_canon += 1
        if is_verification_page(p):
            continue
        if parser.h1 != 1:
            h1_bad += 1
        for href in parser.hrefs:
            target = resolve_href(p, href)
            if target is None:
                continue
            if not target.exists():
                broken += 1
                if len(broken_samples) < 5:
                    broken_samples.append(f"{p.relative_to(ROOT)} -> {href}")

    pdp_dir = ROOT / "products"
    pdp_missing = 0
    if pdp_dir.exists():
        for d in sorted(pdp_dir.iterdir()):
            idx = d / "index.html"
            if not idx.is_file():
                continue
            body = idx.read_text(encoding="utf-8", errors="replace")
            if "payhip.com" not in body:
                pdp_missing += 1

    check("0 github.io refs in generated HTML", gio == 0, str(gio))
    check("0 canonicals not on digikitpro.shop", bad_canon == 0, str(bad_canon))
    check("0 broken internal links", broken == 0,
          f"{broken}" + ("; " + "; ".join(broken_samples) if broken_samples else ""))
    check("0 PDPs missing a Payhip URL", pdp_missing == 0, str(pdp_missing))
    check("faq.html exists", exists("faq.html"))
    check("contact.html exists", exists("contact.html"))
    check("refunds.html exists", exists("refunds.html"))
    check("every content page has exactly one h1", h1_bad == 0, str(h1_bad))

    # ── 40–42 Find My Brush Kit removal (2026-09-18) ──────────────────
    # The finder was removed in full per owner request: the page, both
    # generated scripts and every link to them must be gone. The earlier
    # three checks verified the recommendation engine; these three police
    # the removal so a later edit cannot resurrect a dead link.
    deleted = (not exists("find-my-brushes.html") and not exists("js/finder.js")
               and not exists("js/finder-index.js") and not exists("tools/pages_finder.py"))
    check("finder removed: find-my-brushes.html, js/finder.js, js/finder-index.js gone",
          deleted, "page + both scripts (and the generator module) deleted")
    refs = 0
    ref_samples = []
    for p in html_files:
        t = p.read_text(encoding="utf-8", errors="replace")
        if "find-my-brushes" in t or "js/finder" in t or "DKP_FINDER" in t:
            refs += 1
            if len(ref_samples) < 3:
                ref_samples.append(p.relative_to(ROOT).as_posix())
    check("finder removed: no generated page references the finder",
          refs == 0, "; ".join(ref_samples) or f"{len(html_files)} pages clean")

    # ── 43 information architecture (product-first storefront) ─────────
    home_html = read("index.html")
    # Keep broad browse and free-start options, and surface a direct priced
    # product path without presenting it as a best seller.
    check("hero keeps shop and free entry points plus a tracked $5 kit route",
          'href="products.html">Shop All Brushes' in home_html
          and 'href="freebies.html">Try Free Brushes' in home_html
          and 'href="products/portrait-skin-brushes-procreate/" data-dkp-event="homepage_product_detail_click"' in home_html,
          "catalog, free resources, and a measured route to the $5 skin kit")
    unsupported_home_claims = (
        "hand-tested procreate brush kits",
        "most-chosen $5–$8 procreate kits",
        "our most popular single-workflow procreate sets",
    )
    check("homepage avoids unverified testing and popularity claims",
          not any(claim in home_html.lower() for claim in unsupported_home_claims),
          "editorially featured products are not presented as tested or sales-ranked")

    # ── 44–45 information architecture (result-first storefront) ───────
    # 2026-09-18 exact reorder (owner brief): proof first, discovery before
    # bundles, the portrait journey as the education funnel, community art
    # as an honest placeholder, learning late, email last. Same conversion
    # spine as the live brief: see → believe → find → try → start → deepen
    # → trust → learn → stay.
    # 2026-11-10: owner asked for a special section presenting the Christmas
    # products ("using Christmas colours and ornaments, characters around"), so
    # the IA gains the `christmas` section directly after the hero and before
    # #popular. Everything else keeps its order; the close check is unchanged.
    ids = homepage_section_ids(home_html)
    IA = ["christmas", "popular", "results", "craft", "bundles", "master-library", "free", "ebooks", "articles", "home-faq", "newsletter"]
    check("homepage section order matches the product-first brief",
          ids == IA, ", ".join(ids) or "no sections found")
    # Learning resources and FAQs follow the featured paid kits.
    check("homepage closes: articles → FAQ → free resource CTA",
          ids[-3:] == ["articles", "home-faq", "newsletter"],
          "final section: " + (ids[-1] if ids else "-"))

    products = {p["slug"]: p for p in json.loads((ROOT / "data" / "products.json").read_text(encoding="utf-8"))}
    want, kept = ladder_state()
    check("homepage ladder: every rung renders a card", len(kept) == len(want) and len(kept) >= 3,
          f"{len(kept)}/{len(want)} rung(s) rendered")
    check("homepage ladder: no bundle is missing a price or an asset line",
          all(p.get("priceText") and p.get("assets")
              for p in (products.get(s) or {} for s in kept) if p),
          "every rung needs priceText + assets from products.json")
    check("homepage: no 'was' / strikethrough pricing on the ladder",
          "was:" not in home_html.lower() and "<del>" not in home_html.lower(),
          "ladder prices are live store prices only")

    # ── 47–53 honesty + dead ping endpoints ───────────────────────────
    html_blob = "\n".join(
        p.read_text(encoding="utf-8", errors="replace")
        for p in html_files if not is_verification_page(p)
    )
    # Empty review slots (class "quote-slot") are deliberate placeholders,
    # not social-proof claims, and the owner fill-in instructions live in
    # HTML comments. Strip both so the fabrication guard keeps policing
    # published copy only — a real quote pasted outside a slot still trips it.
    html_blob = re.sub(r"<!--.*?-->", " ", html_blob, flags=re.S)
    html_blob = re.sub(r'<(?:figure|blockquote)\b[^>]*quote-slot[^>]*>.*?</(?:figure|blockquote)>',
                       " ", html_blob, flags=re.S)
    for label, pat in HONESTY:
        hits = pat.findall(html_blob)
        check(f"honesty: no {label}", len(hits) == 0,
              f"{len(hits)} hit(s)" + (f" e.g. {hits[0]!r}" if hits else ""))

    blob = source_blob() + "\n" + html_blob
    check("no google.com/ping?sitemap=", DEAD_GOOGLE.search(blob) is None)
    check("no bing.com/ping",
          DEAD_BING.search(blob) is None and DEAD_BING2.search(blob) is None)

    # ── 50–57 IndexNow script + data hygiene ──────────────────────────
    sub = read("tools/submit_index.py")
    check("submit_index.py uses SHA-256",
          "hashlib.sha256" in sub or "sha256" in sub)
    check("submit_index.py reads/writes data/indexnow-state.json",
          "indexnow-state.json" in sub)
    check("submit_index.py posts only to api.indexnow.org",
          "https://api.indexnow.org/indexnow" in sub
          and "google.com/ping" not in sub
          and "bing.com/ping" not in sub)

    env = os.environ.copy()
    env["INDEXNOW_KEY"] = ""
    r = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "submit_index.py")],
        cwd=ROOT, env=env, capture_output=True, text=True, timeout=30,
    )
    check("submit_index.py returns 0 when INDEXNOW_KEY unset",
          r.returncode == 0, r.stderr.strip() or r.stdout.strip()[:120])
    dormant = "skipping" in (r.stdout + r.stderr).lower() or "dormant" in (r.stdout + r.stderr).lower()
    wrote_new = exists("data/indexnow-state.json") and not git_tracked("data/indexnow-state.json")
    wrote_dirty = exists("data/indexnow-state.json") and not git_clean("data/indexnow-state.json")
    check("submit_index.py does not write state without a key",
          dormant and not wrote_new and not wrote_dirty,
          (r.stdout or "").strip()[:80])

    # Copy may be edited, but catalog identity, prices and Payhip destinations
    # must not change as a side effect of this conversion pass.
    base = subprocess.run(["git", "show", "HEAD:data/products.json"], cwd=ROOT,
                          capture_output=True, text=True)
    reference = json.loads(base.stdout) if base.returncode == 0 else []
    invariant = ("id", "payhipId", "slug", "name", "price", "priceText", "currency", "free", "payhipUrl", "comingSoon")
    def facts(p):
        images = p.get("images") or {}
        files = tuple(images.get(k) for k in ("main", "card", "thumb"))
        files += tuple(g.get("file") for g in images.get("gallery", []))
        return tuple(p.get(k) for k in invariant), files
    before = {p["slug"]: facts(p) for p in reference}
    after = {p["slug"]: facts(p) for p in json.loads(read("data/products.json"))}
    # 2026-11-10: the owner sanctioned three new Christmas SKUs (PR #91).
    # Identity rule, valid both before and after that merge lands on main:
    #   * every record already present in HEAD must be byte-identical (nothing may drift),
    #   * the catalog may gain AT MOST the three sanctioned Christmas slugs,
    #   * and those three must be present with their sanctioned identity facts.
    sanctioned_additions = {
        "christmas-sweater-knit-pattern-brushes",
        "christmas-tree-stamp-brushes",
        "christmas-stamp-brushes-hand-drawn",
    }
    added = set(after) - set(before)
    removed = set(before) - set(after)
    changed = [s for s in before if s in after and before[s][0] != after[s][0]]
    # 2026-11-10: TWO owner-sanctioned image updates, both same-day, both
    # replacing AI placeholder mocks (shipped only because payhip.com was
    # unreachable from the build sandbox) with the real listing artwork:
    #   * christmas-stamp-brushes-hand-drawn (PR #92): the pre-merge record's
    #     image file list may differ exactly by the four new gallery files
    #     -4..-7 APPENDED after the pre-existing main/card/thumb + -2/-3 files.
    #   * christmas-sweater-knit-pattern-brushes (PR #93): the complete file
    #     set is REPLACED and pinned literally — the cover keeps its filename,
    #     the gallery grows from 2 mocks to the 4 real listing images
    #     (docs/IMAGE-UPDATE-2026-11-10-christmas-sweater.md).
    # Identity fields, price, payhipUrl and every other product's file list
    # must stay identical to HEAD.
    gallery_extension_slug = "christmas-stamp-brushes-hand-drawn"
    allowed_extra = tuple(f"{gallery_extension_slug}-{i}.webp" for i in (4, 5, 6, 7))
    sanctioned_image_updates = {
        "christmas-sweater-knit-pattern-brushes": (
            "christmas-sweater-knit-pattern-brushes.webp",       # main
            "christmas-sweater-knit-pattern-brushes-card.webp",  # card
            None,                                               # thumb
            "christmas-sweater-knit-pattern-brushes-2.webp",
            "christmas-sweater-knit-pattern-brushes-3.webp",
            "christmas-sweater-knit-pattern-brushes-4.webp",
            "christmas-sweater-knit-pattern-brushes-5.webp",
        ),
    }
    files_bad = []
    for s in before:
        if s not in after:
            continue
        fb, fa = before[s][1], after[s][1]
        if fb == fa:
            continue
        is_allowed = (
            (s == gallery_extension_slug
             and len(fa) == len(fb) + 4
             and fa[:len(fb)] == fb
             and tuple(fa[len(fb):]) == allowed_extra)
            or (s in sanctioned_image_updates and tuple(fa) == sanctioned_image_updates[s])
        )
        if not is_allowed:
            files_bad.append(s)
    identity_ok = (bool(before) and not removed and not changed and not files_bad
                   and added <= sanctioned_additions
                   and sanctioned_additions <= set(after))
    check("catalog identity, prices and Payhip destinations match HEAD",
          identity_ok,
          f"{len(after)} product records compared; 0 drift in identity fields, "
          f"sanctioned Christmas SKUs present: {len(sanctioned_additions)}/3, "
          f"sanctioned image updates: 2 (hand-drawn extended, knit swapped), "
          f"image-list drift: {files_bad or 'none'}")
    # Permit only the two previously approved rung edits and the reviewed
    # animation notice/CTA, not arbitrary changes to product assignments,
    # filters, routing or discovery structure.
    old_discovery = subprocess.run(["git", "show", "HEAD:data/discovery.json"], cwd=ROOT,
                                   capture_output=True, text=True)
    allowed_rung_copy = {
        "procreate-mega-bundle-650": "A selection of brushes and paper textures across multiple sets.",
        "master-library-2000-brushes": "A broad brush library organized into themed categories.",
    }
    discovery_same = False
    if old_discovery.returncode == 0:
        expected_discovery = json.loads(old_discovery.stdout)
        seen_rungs = set()
        for rung in (expected_discovery.get("bundleLadder") or {}).get("rungs", []):
            if rung.get("slug") in allowed_rung_copy:
                seen_rungs.add(rung["slug"])
                rung["rung"] = allowed_rung_copy[rung["slug"]]
        expected_discovery["animationNotice"] = {
            "title": "Animation & Procreate Dreams",
            "body": ("We do not currently list a Procreate Dreams-specific brush pack. "
                     "Explore the listed Procreate liners, effects and palettes as options "
                     "for artwork used in animation. Check each product's format and "
                     "compatibility with your workflow before buying."),
            "cta": {"label": "Explore free resources", "href": "freebies.html"},
        }
        # 2026-11-10: the same sanctioned Christmas addition appended three
        # catalog entries to data/discovery.json. Everything else in HEAD's
        # discovery structure must be byte-identical; the new entries are pinned
        # literally (tier, craft, level, style, stage, priority) so the pass
        # stays meaningful rather than "anything goes now".
        sanctioned_catalog = {
            "christmas-sweater-knit-pattern-brushes": {"tier": "entry", "line": "procreate",
                "craft": ["illustration", "texture", "lettering"], "improve": ["texture", "color"],
                "level": ["beginner", "intermediate"], "style": ["stylized"], "stage": "pattern",
                "priority": 58},
            "christmas-tree-stamp-brushes": {"tier": "entry", "line": "procreate",
                "craft": ["illustration", "lettering"], "improve": ["color", "texture"],
                "level": ["beginner", "intermediate"], "style": ["stylized"], "stage": "finish",
                "priority": 57},
            "christmas-stamp-brushes-hand-drawn": {"tier": "entry", "line": "procreate",
                "craft": ["illustration", "texture", "lettering"], "improve": ["texture", "color"],
                "level": ["beginner", "intermediate", "advanced"], "style": ["stylized"], "stage": "finish",
                "priority": 57},
        }
        # 2026-11-11: owner instructed to swap the order of the two $5 kits in
        # the store catalog — "swap order of those two products on store …
        # put one in place of the other" (Anime Soft-Style Studio Kit and
        # Essential Line Art & Sketch Kit). The catalog grid order
        # (pages_main.build_products) is keyed on this priority, so the swap is
        # exactly these two values; every other field stays byte-identical.
        sanctioned_priority_swaps = {
            "anime-soft-style-studio-kit": 86,
            "essential-line-art-sketch-kit": 89,
        }
        for slug, value in sanctioned_priority_swaps.items():
            entry = (expected_discovery.get("catalog") or {}).get(slug)
            if entry is not None:
                entry["priority"] = value
        current_discovery = json.loads(read("data/discovery.json"))
        # Post-merge HEAD already contains the three sanctioned entries, so
        # "extra" is the empty set there and the literal pins still apply.
        extra_catalog = set(current_discovery.get("catalog", {})) - set(expected_discovery.get("catalog", {}))
        stripped = json.loads(json.dumps(current_discovery))
        for slug in extra_catalog:
            stripped["catalog"].pop(slug, None)
        new_entries_exact = all(current_discovery["catalog"].get(s) == expected for s, expected in sanctioned_catalog.items())
        discovery_same = (seen_rungs == set(allowed_rung_copy) and
                          extra_catalog <= set(sanctioned_catalog) and
                          stripped == expected_discovery and
                          new_entries_exact)
    check("discovery preserved apart from reviewed rung, animation notice copy and owner-sanctioned anime/line-art priority swap", discovery_same)
    # Look at the build step only — the file header also mentions tools/build.py.
    build_from = deploy.find("Build static site")
    build_to = deploy.find("configure-pages")
    build_step = deploy[build_from:build_to] if build_from != -1 and build_to > build_from else ""
    check("deploy.yml build env includes INDEXNOW_KEY",
          "INDEXNOW_KEY:" in build_step and "vars.INDEXNOW_KEY" in build_step
          and "python3 tools/build.py" in build_step)

    # ── 63–70 buyer guides (tools/pages_guides.py) ──────────────────────
    import pages_guides as pg

    guide_files = [f"guides/{g['slug']}/index.html" for g in pg.GUIDE_DEFS] + ["guides/index.html"]
    check("guides: all 6 guide pages built",
          all(exists(f) for f in guide_files),
          "; ".join(f for f in guide_files if not exists(f)) or "index + 5 guides")

    sm_want = [f"{HOST}/guides/"] + [f"{HOST}/guides/{g['slug']}/" for g in pg.GUIDE_DEFS]
    check("guides: all 6 URLs in sitemap.xml",
          all(u in page_locs for u in sm_want),
          "; ".join(u for u in sm_want if u not in page_locs) or "all present")
    check("guides: all 6 URLs in sitemap.txt",
          all(u in txt_urls for u in sm_want),
          "; ".join(u for u in sm_want if u not in txt_urls) or "all present")

    missing, lifestyle_hits = [], []
    for g in pg.GUIDE_DEFS:
        for grp in g.get("groups", []):
            for slug in grp.get("slugs", []):
                p = products.get(slug)
                if not p:
                    missing.append(f"{g['slug']}:{slug}")
                    continue
                d = pg.disc(slug)  # discovery entry (safe defaults when absent)
                if d.get("line") == "lifestyle" or d.get("stage") in ("planner", "travel", "templates"):
                    lifestyle_hits.append(slug)
    check("guides: every referenced product slug exists in products.json",
          not missing, "; ".join(missing) or f"{sum(len(gr['slugs']) for g in pg.GUIDE_DEFS for gr in g.get('groups', []))} refs")
    check("guides: no lifestyle / planner / template product on any guide grid",
          not lifestyle_hits, "; ".join(lifestyle_hits) or "brush context kept clean")

    comp_html = read("guides/procreate-bundles-compared/index.html") if exists("guides/procreate-bundles-compared/index.html") else ""
    real_bundles = [p for p in products.values() if p.get("category") == "Bundles"]
    check("guides: comparison table lists every real brush bundle",
          bool(real_bundles) and all(f"products/{p['slug']}/" in comp_html for p in real_bundles),
          f"{len(real_bundles)} bundles expected")

    mesh_ok = True
    for g in pg.GUIDE_DEFS:
        f = f"guides/{g['slug']}/index.html"
        if not exists(f):
            mesh_ok = False
            continue
        body = read(f)
        others = [x for x in pg.GUIDE_URLS if g["slug"] not in x]
        if not any(h in body for h in others):
            mesh_ok = False
    check("guides: every guide cross-links to at least one other guide", mesh_ok)

    check("guides: homepage footer links all 5 guides",
          all(f"guides/{g['slug']}/" in home_html for g in pg.GUIDE_DEFS),
          "; ".join(g["slug"] for g in pg.GUIDE_DEFS if f"guides/{g['slug']}/" not in home_html) or "all 5")

    # ── 71–80 partner portal (tools/pages_partner.py → /partner/) ───────
    # The portal is a marketing page, not a dashboard: Payhip's affiliate
    # system holds every tracked link and payout, so these checks police the
    # two things that could quietly rot — share-kit slugs that a Payhip sync
    # renamed, and copy that promises a number the store cannot keep.
    # Pin the variable OFF before importing, exactly as the INDEXNOW_KEY
    # checks do: the page's CTA depends on it, and this suite must be able to
    # verify the published artifact even when a developer's shell exports a
    # value the deployed site does not have.
    os.environ["PARTNER_SIGNUP_URL"] = ""
    import pages_partner as pp

    partner_file = f"{pp.PARTNER_DIR}/index.html"
    partner_html = read(partner_file) if exists(partner_file) else ""
    check("partner: /partner/index.html built", bool(partner_html), partner_file)

    partner_canon = f"{HOST}{pp.PARTNER_URL}"
    check("partner: URL in sitemap.xml and sitemap.txt",
          partner_canon in page_locs and partner_canon in txt_urls,
          f"xml={partner_canon in page_locs} txt={partner_canon in txt_urls}")
    check("partner: canonical is digikitpro.shop/partner/",
          f'<link rel="canonical" href="{partner_canon}">' in partner_html)

    kit_slugs = pp.PARTNER_FREE_SLUGS + pp.PARTNER_PAID_SLUGS
    check("partner: share kit lists 8 real catalog products",
          len(kit_slugs) == len(set(kit_slugs)) == 8
          and all(s in products for s in kit_slugs)
          and all(f"products/{s}/" in partner_html for s in kit_slugs),
          "; ".join(s for s in kit_slugs if s not in products) or "all 8 present")

    missing_payhip = [s for s in kit_slugs
                      if not (products.get(s) or {}).get("payhipUrl")
                      or (products[s]["payhipUrl"] not in partner_html)]
    check("partner: every share-kit entry carries its live price + Payhip URL",
          not missing_payhip
          and all(esc_price(products[s]["priceText"]) in partner_html
                  for s in kit_slugs if not products[s].get("free")),
          "; ".join(missing_payhip) or "prices + checkout links match products.json")

    foot_ok = [p for p in html_files
               if not is_verification_page(p) and 'partner/' in read(str(p.relative_to(ROOT)))]
    check("partner: linked from the footer of every generated page",
          len(foot_ok) == len([p for p in html_files if not is_verification_page(p)]),
          f"{len(foot_ok)} page(s) carry the footer link")

    # With no Payhip sign-up link configured the page must say the program is
    # invite-only and must NOT render an application CTA that leads nowhere.
    check("partner: no dead application CTA while PARTNER_SIGNUP_URL is unset",
          bool(pp.PARTNER_SIGNUP_URL)
          or ("Invite-only" in partner_html and "payhip.com/digikitpro" in partner_html
              and 'data-dkp-event="partner_apply_click"' in partner_html),
          "signup URL set" if pp.PARTNER_SIGNUP_URL else "invite-only copy + Payhip CTA")

    # Never print a commission rate or an earnings figure: it is agreed per
    # partner and paid by Payhip, so a number on this page could only be wrong.
    rate_hits = (re.findall(r"\b\d+(?:\.\d+)?\s*%\s*(?:commission|of (?:each|every) sale)", partner_html, re.I)
                 + re.findall(r"\b(?:commission|earn|paying)\s+(?:of\s+)?\d+(?:\.\d+)?\s*%", partner_html, re.I))
    check("partner: no unpublished commission rate or earnings claim",
          not rate_hits, str(rate_hits[:2]) if rate_hits else "0 rate/earnings figures")

    # The repository variable must reach BOTH builds, or a daily Payhip sync
    # would silently flip the page back to invite-only between deploys.
    sync_build_step = sync[sync.find("Rebuild static site"): sync.find("Commit auto-sync results")]
    check("both workflows pass PARTNER_SIGNUP_URL to tools/build.py",
          "PARTNER_SIGNUP_URL: ${{ vars.PARTNER_SIGNUP_URL }}" in build_step
          and "PARTNER_SIGNUP_URL: ${{ vars.PARTNER_SIGNUP_URL }}" in sync_build_step)

    commit_sync_pos = sync.find("name: Commit auto-sync results")
    deploy_sync_pos = sync.find("name: Queue Pages deployment")
    check("Payhip catalog changes queue a Pages deploy after feed generation",
          "actions: write" in sync
          and "changed=true" in sync and "changed=false" in sync
          and "if: steps.commit.outputs.changed == 'true'" in sync
          and "github.rest.actions.createWorkflowDispatch" in sync
          and 'workflow_id: "deploy.yml"' in sync
          and 0 <= commit_sync_pos < deploy_sync_pos,
          "changed catalog/feed commits dispatch deploy.yml; unchanged runs dispatch only for a pending retry")

    # Exercise both signup states in memory. Verification must not rewrite an
    # analytics-disabled or otherwise configured artifact. Reload core first
    # because pages_partner imports its constants by value.
    import core as _core
    test_signup = "https://payhip.com/affiliates/verify-selftest"
    def render_partner(signup):
        os.environ["PARTNER_SIGNUP_URL"] = signup
        importlib.reload(_core)
        importlib.reload(pp)
        rendered = {}
        pp.write = lambda path, content: rendered.update({path: content})
        pp.build_partner()
        return rendered.get(partner_file, "")
    open_html = render_partner(test_signup)
    closed_html = render_partner("")
    check("partner: PARTNER_SIGNUP_URL switches the page to open applications",
          f'href="{test_signup}"' in open_html and "Apply to join" in open_html
          and "Invite-only" not in open_html
          and "Invite-only" in closed_html and test_signup not in closed_html,
          "application CTA + status copy follow the variable; artifacts remain untouched")

    # ── 81–82 product card framing (see .card-media in css/style.css) ──
    # Two invariants, each learned the hard way. (a) The artwork must FILL its
    # container edge to edge — a frame that letterboxes on the site mat is what
    # read as "the product images are tiny" (docs/PRODUCT-CARDS-4X3-FRAME-2026-09-20.md
    # raised mean fill to 83.9% and left the other 16.1% as mat, gutters and all).
    # (b) The crop that buys that fill may not slice the artwork's own edges:
    # every cover carries its product name, a brand lockup or a feature-icon row
    # baked into the image, and one hard frame ratio over 51 different ones costs
    # 13.5% of the artwork on average and 25-58% for 10 covers
    # (docs/CARD-MEDIA-FRAMING-2026-09-17.md — the Master Library ribbon arriving
    # as "PICK"). The 2026-09-20 fix is a LADDER: each card's frame takes the rung
    # closest to its own cover's ratio, so object-fit:cover is nearly free.
    css_txt = read("css/style.css")
    cm = re.search(r"\.card-media\{([^}]*)\}", css_txt)
    ci = re.search(r"\.card-media img\{([^}]*)\}", css_txt)
    check("product cards fill their media frame edge to edge, rung by rung",
          bool(ci) and "object-fit:cover" in ci.group(1)
          and "object-fit:contain" not in ci.group(1)
          and "transform" not in ci.group(1)
          and bool(cm) and "aspect-ratio:4/3" in cm.group(1)
          and "overflow:hidden" in cm.group(1) and "padding:0" in cm.group(1),
          "full bleed, no inset, no hover zoom to re-crop; 4/3 only as the fallback frame")
    # The ladder itself: every rung core.media_rung() can name must have a frame
    # rule at that exact ratio, or that cover silently renders in the fallback
    # 4:3 and its gutter comes back.
    from core import MEDIA_RUNGS as _RUNGS, media_rung as _media_rung
    RUNG_CSS = dict((n, css) for f, n, css in _RUNGS)
    rung_bad = [n for n, f in RUNG_CSS.items()
                if not (m := re.search(r"\.card-media\.media-%s\{([^}]*)\}" % n, css_txt))
                or "aspect-ratio:%s" % f not in m.group(1)]
    check("every media rung the builder can emit has a frame rule, at the right ratio",
          len(RUNG_CSS) == 7 and not rung_bad,
          "7 rungs: " + ", ".join("%s=%s" % (n, f) for n, f in RUNG_CSS.items()) if not rung_bad
          else "rung rules missing or wrong at: " + ", ".join(rung_bad))
    # background:none is load-bearing: the global `img{background:var(--surface-2)}`
    # paints on the ELEMENT box, so a cover with no recorded sizes (the vector
    # coming-soon placeholder, which keeps the fallback frame) would sit on a flat
    # panel instead of the mat.
    check("card media mat is not painted over by the global img background",
          bool(ci) and "background:none" in ci.group(1),
          ".card-media img must reset the inherited img background")
    # ── 82b what the ladder's crop costs, per cover (2026-09-20) ──
    # A cover of ratio R inside a frame of ratio F keeps min(F,R)/max(F,R) of its
    # area, the same arithmetic object-fit:cover performs. Computed from the real
    # cardW/cardH in data/products.json (54 products as of 2026-11-10, the three
    # Christmas covers included), with each cover in the rung
    # core.media_rung() picks for it: 0.6% of the cover's own box on average
    # (0.4% of its painted content, measured with a content bounding box over the
    # .webp files in tools/card_frame_mock.py's lab), 50 of 51 covers under 5%,
    # worst 15.6% (morocco-7-day-itinerary at 0.563 — the one cover the ladder
    # cannot serve better, it owns the 2:3 rung by itself). For comparison, over
    # the same 51: one 4:3 frame + cover costs 16.1% mean and 57.8% worst, and the
    # rule this pass replaced (one 4:3 frame + contain) cost no artwork at all and
    # 16.1% of the frame as mat, with the 9 portrait covers down at 42-61% fill.
    RUNG_F = dict((n, f) for f, n, css in _RUNGS)
    losses = []
    for _p in products.values():
        _im = _p.get("images") or {}
        _w = _im.get("cardW") or 0; _h = _im.get("cardH") or 0
        if not _w or not _h:
            continue
        _F, _R = RUNG_F[_media_rung(_w, _h)], _w / _h
        losses.append(1 - min(_F, _R) / max(_F, _R))
    mean_loss = sum(losses) / len(losses)
    lt5 = sum(1 for x in losses if x < 0.05)
    check("the rung each cover is framed in costs its artwork almost nothing",
          len(losses) == 54 and mean_loss <= 0.02 and lt5 >= 53 and max(losses) <= 0.17,
          f"mean {100*mean_loss:.1f}% of the cover cropped, {lt5}/{len(losses)} covers under 5%, "
          f"worst {100*max(losses):.1f}% (one 4:3 frame for all of them: "
          f"16.1% mean, 5/51 under 5%, 57.8% worst)")
    # And the built pages must agree with the builder: every card-media element
    # carries the rung its own cover picked, and no badge sits inside the frame
    # (with full bleed there is no mat corner left for one anyway).
    cards_html = "\n".join(read(str(pth.relative_to(ROOT))) for pth in html_files)
    media_els = re.findall(r'<a class="card-media([^"]*)"[^>]*>.*?</a>', cards_html, re.S)
    unframed = sum(1 for m in media_els if "media-" not in m)
    wrong_rung = []
    for _p in products.values():
        _im = _p.get("images") or {}
        _want = "media-" + _media_rung(_im.get("cardW") or 750, _im.get("cardH") or 500)
        if not re.search(r'<a class="card-media %s" href="[^"]*products/%s/' % (_want, re.escape(_p["slug"])),
                         cards_html):
            wrong_rung.append(_p["slug"])
    badge_in_media = sum(1 for m in media_els if 'class="badge' in m)
    card_top_ok = ('<div class="card-top">' in cards_html
                   and re.search(r"\.card-top\{[^}]*display:flex", css_txt) is not None
                   and re.search(r"\.card \.card-top \.badge\{([^}]*)\}", css_txt) is not None
                   and "position:static" in (re.search(r"\.card \.card-top \.badge\{([^}]*)\}", css_txt).group(1)))
    check("every built card frames its own cover, and no badge sits on the artwork",
          bool(media_els) and unframed == 0 and not wrong_rung and badge_in_media == 0 and card_top_ok,
          (f"{len(media_els)} card-media elements, {unframed} without a rung"
           + (f", wrong rung on: {', '.join(wrong_rung[:4])}" if wrong_rung else "")
           + (f", {badge_in_media} badges inside the frame" if badge_in_media else "")
           + ("" if card_top_ok else ", badge row (.card-top) not pinned in the body"))
          if (unframed or wrong_rung or badge_in_media or not card_top_ok)
          else f"{len(media_els)} card-media elements across the built site each carry their own cover's "
               f"rung; {badge_in_media} badges inside a frame (the badge row lives in .card-top)")

    # Full-bleed cards: artwork above the copy rather than a tiny side dock.
    # Keep the CTA wrapping guarantees while pinning the new responsive layout.
    foot_kid = re.search(r"\.ebooks-grid \.ebook-foot>\*\{([^}]*)\}", css_txt)
    foot_btn = re.search(r"\.ebooks-grid \.ebook-foot \.btn\{([^}]*)\}", css_txt)
    foot_link = re.search(r"\.ebooks-grid \.ebook-foot \.text-link\{([^}]*)\}", css_txt)
    check("ebooks CTAs are capped to their row, so no label can outgrow the card",
          bool(foot_kid) and "max-width:100%" in foot_kid.group(1)
          and "min-width:0" in foot_kid.group(1)
          and bool(foot_btn) and "white-space:normal" in foot_btn.group(1)
          and bool(foot_link) and "white-space:normal" in foot_link.group(1)
          and "overflow-wrap:anywhere" in foot_link.group(1),
          "every .ebook-foot child is capped to the row and wraps its label instead")
    narrow = re.search(r"@media\(max-width:479px\)\{(.*?)\n\}", css_txt, re.S)
    nb = narrow.group(1) if narrow else ""
    def css_rule(selector):
        match = re.search(re.escape(selector) + r"\{([^}]*)\}", css_txt)
        return match.group(1) if match else ""

    card_css = css_rule(".ebooks-grid .ebook-card")
    dock_css = css_rule(".ebooks-grid .ebook-cover")
    image_css = css_rule(".ebooks-grid .ebook-frame img")
    check("ebooks CTAs keep a full measure on a 320px phone",
          "flex-direction:column" in card_css
          and ".ebooks-grid .ebook-foot .btn" in nb and "flex:1 1 100%" in nb,
          "cover sits above the full-width copy; primary CTAs stretch below 480px")

    corner = "calc(var(--radius) - 1px)"
    gold_css = css_rule(".ebooks-grid .ebook-card.edu-deep::before")
    check("ebooks preserve the complete cover and never clip copy or CTAs",
          "overflow:visible" in card_css and "height:auto" in card_css
          and "height:auto" in image_css and "aspect-ratio:auto" in image_css
          and f"border-radius:{corner} {corner} 0 0" in dock_css
          and "pointer-events:none" in gold_css,
          "natural image height, rounded cover corners, and unclipped card content")

    base_grid = css_rule("#ebooks .ebooks-grid")
    two_up = [ln for ln in css_txt.splitlines()
              if "#ebooks .ebooks-grid{" in ln and "repeat(2,minmax(0,1fr))" in ln]
    check("ebooks use one column on phones and two from 640px",
          "grid-template-columns:1fr" in base_grid and "max-width" not in base_grid
          and len(two_up) == 1 and two_up[0].startswith("@media(min-width:640px){"),
          "full-wrap grid without narrow thumbnail columns")

    check("ebook covers fill their card width without any inset mat",
          all(rule in dock_css for rule in ("width:100%", "min-width:0", "padding:0", "flex:none"))
          and "width:100%" in css_rule(".ebooks-grid .ebook-frame")
          and "width:100%" in image_css and "--dock-pad" not in css_txt
          and len(re.findall(r"\.ebooks-grid \.ebook-cover\{", css_txt)) == 1,
          "no breakpoint can restore a fixed-width dock or cover padding")

    sizes_hint = re.findall(r'class="ebook-frame"><img [^>]*sizes="([^"]+)"', home_html)
    expected_sizes = "(min-width: 1200px) 566px, (min-width: 640px) calc((100vw - 68px) / 2), calc(100vw - 42px)"
    check("ebook image sizes match full-width responsive covers",
          sizes_hint == [expected_sizes, expected_sizes],
          "sizes include the wrap, grid gap and borders, not the former tiny dock")

    body_css = css_rule(".card-body")
    top_css = css_rule(".card-top")
    check("card body and header rows span the shell, including best sellers",
          all(rule in body_css for rule in ("width:100%", "padding:0", "min-width:0"))
          and "width:100%" in top_css and "flex-wrap:wrap" in top_css
          and "padding:0" in css_rule("#popular .card-body")
          and "padding:0 .75rem" in css_rule(".card-body>.card-title,.card-body>.card-short"),
          "no outer body inset; small reading insets belong only to text")

    craft_css = css_rule(".craft-art")
    craft_img = css_rule(".craft-art img")
    craft_cards = re.findall(r"\.craft-card\{([^}]*)\}", css_txt)
    check("craft artwork is full bleed at every breakpoint without cropping",
          all(rule in craft_css for rule in ("width:100%", "padding:0", "border:0", "border-radius:0"))
          and "width:100%" in craft_img and "height:auto" in craft_img
          and all("padding:" not in rule or "padding:0 0 .9rem" in rule for rule in craft_cards)
          and ".craft-card:hover .craft-art img" not in css_txt,
          "no outer card gutters, square letterbox, nested frame or hover zoom")

    # ── 88 the best-sellers row keeps the shared card frame (2026-09-19) ───
    # #popular is a scoped FINISH — gradient shell, gold hairline, roomier
    # body, gold price — and must never become a second frame. The premium
    # pass had re-docked the row in a 4:3 box with a 1rem/1.1rem inset: nothing
    # was cropped, but the storefront's lead row became the one product grid
    # whose cards did not share the .card-media frame that 81–82 pin — shorter
    # tiles than the free row, and the three portrait covers about a third
    # smaller than the same artwork on any other card. Both halves are pinned:
    # the built homepage still renders #popular as .card-media cards (so the
    # globals reach it at all, rungs included — each of these four covers takes
    # the same rung it would take anywhere else on the site), and every
    # #popular rule that touches the media carries no geometry and no fit — the
    # ladder, the cover and the zero padding all come from the globals. ::after
    # is exempt: an absolutely positioned overlay adds no box of its own.
    # Property names are compared whole, so max-width or line-height can never
    # trip (or hide behind) the width/height guards, and the selector scan is
    # not line-anchored, so a one-line @media block cannot smuggle the dock back
    # in either.
    pop_sec = re.search(r'<section[^>]*id="popular".*?</section>', home_html, re.S)
    # the rung class rides on the same element, so match the class prefix
    pop_cards = len(re.findall(r'class="card-media[ "]', pop_sec.group(0))) if pop_sec else 0
    pop_rules = re.findall(r"(#popular[^{}\n]*\.card-media[^{}\n]*)\{([^}]*)\}", css_txt)
    props = lambda body: {d.split(":", 1)[0].strip() for d in body.split(";") if ":" in d}
    frame_props = {"aspect-ratio", "padding", "padding-top", "padding-right", "padding-bottom",
                   "padding-left", "padding-block", "padding-inline", "height", "min-height",
                   "max-height", "width", "min-width", "max-width", "block-size", "inline-size"}
    fit_props = frame_props | {"object-fit", "object-position", "transform", "scale", "zoom"}
    redocked = [sel.strip() for sel, body in pop_rules if "::" not in sel
                and props(body) & (fit_props if sel.rstrip().endswith("img") else frame_props)]
    check("homepage best-sellers row keeps the shared card frame and its rung",
          bool(pop_sec) and pop_cards >= 1
          and "#popular .card-media{aspect-ratio:4/3" not in css_txt
          and not redocked,
          ("re-docked by: " + ", ".join(redocked)) if redocked
          else f"{pop_cards} #popular cards inherit the global .card-media ladder + cover; "
               "no #popular geometry or fit override")

    # ── 90–93 product image gallery (js/gallery.js, tools/pages_product.py) ──
    # The bug this suite now polices: the big frame kept a srcset generated
    # from image #1, and in the HTML image-selection algorithm a matching
    # srcset candidate ALWAYS wins over `src` — so every thumbnail click
    # updated the attribute while the browser kept painting the first picture,
    # and the tiles looked dead. Hence: srcset, sizes, src, width, height and
    # alt move together, and a srcset may only ever name the image it shows.
    gal_css = read("css/style.css")
    gal_js = read("js/gallery.js")
    site_js = read("js/main.js")
    gal_pages = sorted((ROOT / "products").glob("*/index.html"))
    gal_txt = {p_: p_.read_text(encoding="utf-8") for p_ in gal_pages}

    def _stem(url: str) -> str:
        """assets/.../kit-2-card.webp -> kit-2 : the image a source belongs to."""
        name = url.split("?")[0].split("#")[0].rsplit("/", 1)[-1]
        return re.sub(r"-(card|thumb)(?=\.[a-z0-9]+$)", "", name)

    nohook = [p_.parent.name for p_, t in gal_txt.items()
              if "data-product-gallery" not in t
              or 'id="product-main-image"' not in t
              or "js/gallery.js" not in t]
    check("90 product gallery: every product page ships the module and its hooks",
          bool(gal_pages) and not nohook,
          f"{len(gal_pages)} product pages carry [data-product-gallery] + #product-main-image "
          f"+ the deferred js/gallery.js" if not nohook else f"missing on: {nohook[:5]}")

    bad_tile: list[str] = []
    n_tiles = 0
    for p_, t in gal_txt.items():
        tiles = re.findall(r'<a class="gal-thumb[^"]*"[^>]*>', t)
        n_tiles += len(tiles)
        if len(tiles) != t.count("data-full-image="):
            bad_tile.append(f"{p_.parent.name}: {len(tiles)} links but {t.count('data-full-image=')} full-size references")
        for tile in tiles:
            m = re.search(r'data-full-image="([^"]+)"', tile)
            href = re.search(r' href="([^"]+)"', tile)
            if not m or not href or href.group(1) != m.group(1):
                bad_tile.append(f"{p_.parent.name}: a tile must link to its full-size image")
            elif re.search(r"-(card|thumb)\.[a-z0-9]+$", m.group(1)):
                bad_tile.append(f"{p_.parent.name}: tile hands the frame a crop ({m.group(1)})")
    check("91 gallery tiles link to the full-size file, never the card crop",
          not bad_tile and n_tiles >= 100,
          f"{n_tiles} tiles across the catalogue, each pointing the frame at its own full-size "
          "file; the -card crop stays where it belongs, inside the tile"
          if not bad_tile else f"{bad_tile[:4]}")

    srcset_bad: list[str] = []
    for p_, t in gal_txt.items():
        mm = re.search(r'<img id="product-main-image"[^>]*>', t)
        if not mm:
            continue
        src = re.search(r'src="([^"]+)"', mm.group(0))
        ss = re.search(r'srcset="([^"]+)"', mm.group(0))
        if not src or not ss:
            continue
        cands = [c.strip() for c in ss.group(1).split(",") if c.strip()]
        if len({c.rsplit(" ", 1)[-1] for c in cands}) != len(cands):
            srcset_bad.append(f"{p_.parent.name}: two candidates share one width descriptor")
        if any(_stem(c.split()[0]) != _stem(src.group(1)) for c in cands):
            srcset_bad.append(f"{p_.parent.name}: srcset names another image than the frame shows")
    check("92 a gallery srcset can never override the clicked image",
          not srcset_bad and "data-gal-main" not in site_js and "gal-light" not in site_js
          and 'mainImage.setAttribute("srcset"' in gal_js
          and 'mainImage.removeAttribute("srcset")' in gal_js,
          "every frame's srcset is that image's own pair (no duplicated widths, no foreign file); "
          "js/main.js holds no gallery code any more, and js/gallery.js rewrites "
          "srcset+sizes+src+width+height+alt in one move"
          if not srcset_bad else f"{srcset_bad[:4]}")

    gal_css_need = {
        "the active tile is outlined and marked": ".product-gallery-thumb.active{outline:2px solid currentColor",
        "aria-current is styled, not only set": '.gal-thumb[aria-current="true"]',
        "prev/next sit over the artwork": ".gal-nav{position:absolute",
        "the viewer is a modal, not a link": ".dkp-lb{position:fixed",
        "the page behind cannot scroll": "html.dkp-lb-open",
        "the viewer has a close button": ".dkp-lb-x",
        "the viewer has arrows": ".dkp-lb-nav",
        "tiles stay tappable": ".gal-thumb{min-height:44px",
    }
    missing = [why for why, rule in gal_css_need.items() if rule not in gal_css]
    strip_mobile = re.search(r"@media\(max-width:600px\)\{[\s\S]{0,400}?\.gal-thumbs\{[^}]*overflow-x:auto", gal_css)
    check("93 gallery CSS keeps the active tile, the arrows and the lightbox real",
          not missing and bool(strip_mobile),
          "active outline + aria-current styling, prev/next over the artwork, dark modal viewer "
          "with close button, arrows and a scroll-locked page, sideways-scrolling tiles on a phone "
          "— with the existing frame, grid, type and colours untouched"
          if not missing and strip_mobile else f"missing: {missing + (['tiles do not scroll sideways on a phone'] if not strip_mobile else [])}")

    # The offer is first in source order (and on mobile), followed by images.
    # All quick links must target real sections on the same product page.
    bad_pdp_nav = []
    for p_, t in gal_txt.items():
        nav = re.search(r'<nav class="pdp-quicklinks"[^>]*>(.*?)</nav>', t, re.S)
        links = re.findall(r'href="#([^"]+)"', nav.group(1)) if nav else []
        ids = set(re.findall(r'\bid="([^"]+)"', t))
        positions = [t.find('<div class="pdp-info">'), t.find('<div class="pdp-media"'), t.find('<div class="pdp-assurance">')]
        if (not nav or not links or 'class="pdp-cover-peek" href="#product-images"' not in t or
            "product-images" not in ids or any(link not in ids for link in links) or
            min(positions) < 0 or positions != sorted(positions)):
            bad_pdp_nav.append(p_.parent.name)
    check("product offers precede their galleries and quick links target real sections",
          len(gal_txt) == len(json.loads(read("data/products.json"))) and not bad_pdp_nav,
          f"{len(gal_txt)} product pages checked" if not bad_pdp_nav else f"broken: {bad_pdp_nav[:5]}")

    # ── 94–99 Google Merchant Center source + structured data ──────────
    # Zero-price downloads and digital books are held out of the shared
    # Merchant source; their organic pages and checkout links remain intact.
    # merchant_feed.FEED_HOLDS additionally pauses specific SKUs with an
    # audit reference until a named owner action clears (see that dict).
    # The remaining candidates still need destination-specific policy review.
    merchant_xml = read("google-merchant-feed.xml") if exists("google-merchant-feed.xml") else ""
    merchant_root = None
    try:
        merchant_root = ET.fromstring(merchant_xml) if merchant_xml else None
    except ET.ParseError:
        merchant_root = None
    gns = {"g": "http://base.google.com/ns/1.0"}
    merchant_items = (merchant_root.findall("./channel/item")
                      if merchant_root is not None else [])
    catalog = json.loads(read("data/products.json"))
    merchant_eligible = [p for p in catalog
                         if p.get("category") != "Guides & eBooks"
                         and "ebook" not in p.get("slug", "").lower()
                         and not any("pdf travel guide" in str(t).lower() for t in p.get("technical", []))
                         and not p.get("free") and float(p.get("price") or 0) > 0
                         and not p.get("comingSoon")
                         and p.get("slug") not in FEED_HOLDS]
    merchant_ids = [x.findtext("g:id", namespaces=gns) for x in merchant_items]
    merchant_by_id = {x.findtext("g:id", namespaces=gns): x for x in merchant_items}
    check("94 Google Merchant feed is well-formed RSS/XML with the Google namespace",
          merchant_root is not None and merchant_root.tag == "rss"
          and merchant_root.get("version") == "2.0"
          and bool(merchant_items)
          and merchant_items[0].find("g:id", namespaces=gns) is not None
          and len(merchant_items) == len(merchant_eligible),
          f"{len(merchant_items)} XML items; expected {len(merchant_eligible)} paid non-book candidates")

    expected_merchant_ids = {p["slug"] for p in merchant_eligible}
    check("95 Merchant feed contains paid non-book candidates, not a policy eligibility guarantee",
          set(merchant_ids) == expected_merchant_ids
          and len(merchant_ids) == len(set(merchant_ids))
          and not any(_google_slug for _google_slug in merchant_ids
                      if _google_slug and "ebook" in _google_slug.lower()),
          f"{len(merchant_ids)} stable unique IDs; no book products")

    # A Merchant description can be plain text or a structured AI disclosure.
    merchant_required = ("id", "title", "link", "image_link", "availability",
                         "price", "brand", "condition", "product_type")
    merchant_bad = []
    for p in merchant_eligible:
        row = merchant_by_id.get(p["slug"])
        if row is None:
            merchant_bad.append(f"{p['slug']}: missing")
            continue
        values = {name: row.findtext("g:" + name, namespaces=gns) for name in merchant_required}
        if any(not values[name] for name in merchant_required):
            merchant_bad.append(f"{p['slug']}: missing required feed field")
            continue
        plain_desc = row.find("g:description", namespaces=gns)
        structured_desc = row.find("g:structured_description", namespaces=gns)
        if (plain_desc is None) == (structured_desc is None):
            merchant_bad.append(f"{p['slug']}: expected exactly one description field")
        elif structured_desc is not None:
            ai_kind = structured_desc.findtext("g:digital_source_type", namespaces=gns)
            content = structured_desc.findtext("g:content", namespaces=gns)
            expected_desc = select_description(p)[1]
            if ai_kind != "trained_algorithmic_media" or content != expected_desc:
                merchant_bad.append(f"{p['slug']}: structured description missing or differs from catalog")
        elif plain_desc.text != (p.get("short") or p.get("seoDesc") or p["name"]).strip():
            merchant_bad.append(f"{p['slug']}: plain description differs from catalog")
        if values["link"] != f"{HOST}/products/{p['slug']}/":
            merchant_bad.append(f"{p['slug']}: link is not its DigiKitPro landing page")
        if not values["image_link"].startswith("https://"):
            merchant_bad.append(f"{p['slug']}: image is not an HTTPS URL")
        if values["availability"] != "in_stock" or values["condition"] != "new":
            merchant_bad.append(f"{p['slug']}: incorrect availability/condition")
        if values["price"] != f"{p['price']:.2f} {p.get('currency', 'USD').upper()}":
            merchant_bad.append(f"{p['slug']}: feed price differs from catalog")
    check("96 Merchant feed has complete, matching product fields and first-party links",
          not merchant_bad,
          f"{len(merchant_eligible)} products: prices match, image URLs are HTTPS, and links stay on {HOST}"
          if not merchant_bad else "; ".join(merchant_bad[:5]))

    free_products = [p for p in catalog if p.get("free")]
    free_bad = []
    for p in free_products:
        page = ROOT / "products" / p["slug"] / "index.html"
        if p["slug"] in merchant_by_id or not page.is_file() or p["payhipUrl"] not in page.read_text(encoding="utf-8"):
            free_bad.append(p["slug"])
    check("97 zero-price downloads stay on the site but are held out of the Merchant feed",
          bool(free_products) and not free_bad,
          f"{len(free_products)} free product pages and direct links preserved" if not free_bad else f"incorrect: {free_bad}")

    identifier_bad = []
    for p in merchant_eligible:
        row = merchant_by_id.get(p["slug"])
        if row is None:
            identifier_bad.append(f"{p['slug']}: missing")
            continue
        expected_exists = "yes" if p.get("gtin") or (p.get("mpn") and p.get("brand", "DigiKitPro")) else "no"
        actual_exists = row.findtext("g:identifier_exists", namespaces=gns)
        actual_gtin = row.findtext("g:gtin", namespaces=gns)
        actual_mpn = row.findtext("g:mpn", namespaces=gns)
        if actual_exists != expected_exists:
            identifier_bad.append(f"{p['slug']}: identifier_exists={actual_exists}")
        if actual_gtin != (str(p["gtin"]) if p.get("gtin") else None):
            identifier_bad.append(f"{p['slug']}: fabricated/missing GTIN")
        if actual_mpn != (str(p["mpn"]) if p.get("mpn") else None):
            identifier_bad.append(f"{p['slug']}: fabricated/missing MPN")
    check("98 Merchant feed emits only catalog-assigned identifiers",
          not identifier_bad,
          "missing identifiers are flagged no; no Payhip IDs or slugs are passed off as GTIN/MPN"
          if not identifier_bad else "; ".join(identifier_bad[:5]))

    schema_bad = []
    for p in catalog:
        page = ROOT / "products" / p["slug"] / "index.html"
        if not page.is_file():
            schema_bad.append(f"{p['slug']}: missing product page")
            continue
        page_text = page.read_text(encoding="utf-8")
        nodes = []
        for raw in re.findall(r'<script type="application/ld\+json">([\s\S]*?)</script>', page_text):
            try:
                node = json.loads(raw)
            except json.JSONDecodeError:
                continue
            if isinstance(node, dict) and node.get("@type") == "Product":
                nodes.append(node)
        expected_url = f"{HOST}/products/{p['slug']}/"
        node = nodes[0] if nodes else {}
        offer = node.get("offers") or {}
        ship = offer.get("shippingDetails") or {}
        dtime = ship.get("deliveryTime") or {}
        htime = dtime.get("handlingTime") or {}
        ttime = dtime.get("transitTime") or {}
        qval_zero_day = {"@type": "QuantitativeValue", "minValue": 0, "maxValue": 0, "unitCode": "DAY"}
        if (node.get("sku") != p["slug"] or node.get("url") != expected_url
                or offer.get("url") != expected_url
                or offer.get("itemCondition") != "https://schema.org/NewCondition"
                or offer.get("priceCurrency") != p.get("currency", "USD")
                or ship.get("@type") != "OfferShippingDetails"
                or dtime.get("@type") != "ShippingDeliveryTime"
                or htime != qval_zero_day or ttime != qval_zero_day):
            schema_bad.append(p["slug"])
    check("99 product structured data matches Merchant landing URLs, SKU, condition and currency",
          not schema_bad,
          f"all {len(catalog)} product pages align with their landing pages and catalog data"
          if not schema_bad else f"mismatch: {schema_bad[:5]}")

    # Free-to-paid recommendations must never replace or invent a download.
    journeys = json.loads(read("data/free-journeys.json"))
    freebies_page = read("freebies.html")
    journey_bad = []
    for source, detail in journeys.items():
        free = products.get(source) or {}
        paid = products.get(detail.get("paid")) or {}
        page_path = ROOT / "products" / source / "index.html"
        page = page_path.read_text(encoding="utf-8") if page_path.is_file() else ""
        if not (free.get("free") and free.get("payhipUrl") in page and free.get("payhipUrl") in freebies_page
                and paid and not paid.get("free") and f'data-journey="{source}"' in page
                and f'data-dkp-product-id="{paid.get("slug")}"' in page
                and f'thank-you.html?lead={source}' in page
                and f'data-dkp-source-product-id="{source}"' in freebies_page
                and f'data-dkp-product-id="{paid.get("slug")}"' in freebies_page
                and 'data-dkp-surface="freebies"' in freebies_page):
            journey_bad.append(source)
    check("four free resources keep direct downloads and show matched optional paid companions",
          len(journeys) == 4 and not journey_bad, ", ".join(journey_bad) or "4/4 journeys")

    thanks = read("thank-you.html")
    check("follow-up suggestions do not claim a confirmed signup or download",
          all(f'data-journey="{slug}"' in thanks for slug in journeys)
          and "You are on the list" not in thanks and "Your download is complete" not in thanks,
          "all four optional suggestions are rendered")

    check("sitemap omits build-date lastmod until real change dates exist",
          "<lastmod>" not in sm_xml and "<lastmod>" not in read("sitemap-images.xml"),
          "no fabricated global modification dates")

    duplicate_faq = []
    for p in catalog:
        text = read(f'products/{p["slug"]}/index.html')
        nodes = [json.loads(raw) for raw in re.findall(
            r'<script type="application/ld\+json">([\s\S]*?)</script>', text)]
        if sum(isinstance(n, dict) and n.get("@type") == "FAQPage" for n in nodes) > 1:
            duplicate_faq.append(p["slug"])
    check("product pages have at most one FAQPage schema block",
          not duplicate_faq, ", ".join(duplicate_faq) or f"{len(catalog)} pages checked")

    fingerprints = {name: hashlib.sha256((ROOT / "js" / name).read_bytes()).hexdigest()[:12]
                    for name in ("main.js", "analytics.js", "motion.js", "translate.js")}
    feedback_version = hashlib.sha256((ROOT / "js" / "feedback.js").read_bytes()).hexdigest()[:12]
    stale_scripts = [str(p.relative_to(ROOT)) for p in html_files if not is_verification_page(p)
                     and any(f'js/{name}?v={version}' not in p.read_text(encoding="utf-8")
                             for name, version in fingerprints.items())]
    stale_feedback = [str(p.relative_to(ROOT)) for p in html_files if not is_verification_page(p)
                      and "js/feedback.js" in p.read_text(encoding="utf-8")
                      and f'js/feedback.js?v={feedback_version}' not in p.read_text(encoding="utf-8")]
    check("generated pages reference current cache-versioned site scripts",
          not stale_scripts and not stale_feedback,
          f"{len(html_files)} HTML files checked" if not stale_scripts and not stale_feedback
          else str((stale_scripts + stale_feedback)[:5]))

    check("both build workflows expose the analytics kill switch",
          "DKP_ANALYTICS: ${{ vars.DKP_ANALYTICS || 'true' }}" in deploy
          and "DKP_ANALYTICS: ${{ vars.DKP_ANALYTICS || 'true' }}" in sync,
          "set repository variable DKP_ANALYTICS=false to disable in both builds")

    wrong_preloads = []
    for p in catalog:
        text = read(f'products/{p["slug"]}/index.html')
        preload = re.search(r'<link rel="preload" as="image" href="([^"]+)"', text)
        main_image = re.search(r'<img id="product-main-image"[^>]*?\bsrc="([^"]+)"', text)
        if not (preload and main_image and preload.group(1) == main_image.group(1)):
            wrong_preloads.append(p["slug"])
    check("product preload matches the gallery image URL, including in previews",
          not wrong_preloads, f"{len(catalog)} products checked" if not wrong_preloads else str(wrong_preloads[:5]))

    # Guard selected high-traffic copy against reverting to an unconfigured
    # newsletter or unsupported guarantees about access duration/delivery time.
    trust_pages = ["index.html", "freebies.html", "about.html", "faq.html", "terms.html", "guides/procreate-starter-kits/index.html"]
    trust_pages += [f"products/{slug}/index.html" for slug in journeys]
    trust_pages += [f"products/{slug}/index.html" for slug in (
        "portrait-mastery-kit-46-brushes", "portrait-skin-brushes-procreate", "artista-studio-kit-76-brushes")]
    unverified_promise = re.compile(
        r"instant (?:digital )?(?:download|delivery)|download instantly|delivered instantly|keep forever|lifetime access|\$0, forever", re.I)
    trust_bad = [path for path in trust_pages if unverified_promise.search(read(path))]
    check("selected conversion pages avoid unverified delivery and lifetime guarantees",
          not trust_bad, ", ".join(trust_bad) if trust_bad else f"{len(trust_pages)} selected pages checked")
    check("FAQ and About do not promise unconfigured newsletter drops",
          all("newsletter sends free brush drops" not in read(path).lower() for path in ("about.html", "faq.html")),
          "newsletter service is not configured in the default build")

    passed = sum(1 for _, ok, _ in CHECKS if ok)
    failed = [(n, d) for n, ok, d in CHECKS if not ok]
    n = len(CHECKS)
    print()
    if failed or n != EXPECTED or passed != EXPECTED:
        print(f"FAILED: {passed}/{n} passed (expected {EXPECTED}).")
        for n_, d in failed:
            print(f"  - {n_}" + (f" ({d})" if d else ""))
        if n != EXPECTED:
            print(f"  - check count is {n}, not {EXPECTED}")
        return 1
    print(f"ALL {EXPECTED} CHECKS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
