#!/usr/bin/env python3
"""Individual product pages."""
import re
from core import *

def _demote_headings(htmlsrc):
    """h2->h3, h1->h3 inside shop copy (page already has h1/h2 structure)."""
    htmlsrc = re.sub(r"<h2(\s[^>]*)?>", r"<h3\1>", htmlsrc or "", flags=re.I)
    htmlsrc = re.sub(r"</h2>", "</h3>", htmlsrc, flags=re.I)
    htmlsrc = re.sub(r"<h1(\s[^>]*)?>", r"<h3\1>", htmlsrc, flags=re.I)
    htmlsrc = re.sub(r"</h1>", "</h3>", htmlsrc, flags=re.I)
    return htmlsrc

def offer_facts_html(p):
    """Show verified contents and file details beside the product offer.

    Facts come from the same structured record that feeds the technical table,
    so the short summary near the CTA cannot drift into unverified claims.
    """
    facts = []
    if p.get("assets"):
        facts.append(("Includes", p["assets"]))
    for item in p.get("technical") or []:
        label, sep, value = str(item).partition(":")
        if not sep:
            continue
        key = label.strip().lower()
        if key == "format":
            facts.append(("Format", value.strip()))
        elif key == "download":
            facts.append(("Download", value.strip()))
    rows = "".join(
        f'<li><strong>{esc(label)}:</strong> {esc(value)}</li>'
        for label, value in facts
    )
    return (f'<ul class="pdp-offer-facts" aria-label="Product contents and file details">{rows}</ul>'
            if rows else "")

def gallery_html(p):
    """The product page gallery: one main frame + one tile per image.

    Markup contract with js/gallery.js, the only thing that moves the picture:
      [data-product-gallery]  the gallery root (on .pdp-media)
      #product-main-image     the big frame, also [data-gallery-main]
      [data-gallery-thumb]    one full-image link per preview
      data-full-image         that image's FULL-size file, never the card crop
      data-srcset/data-sizes  that same image's own responsive pair, when it
                              has one to offer — it travels with src, it is
                              never reused from another image
    With JS enabled the gallery enhances the links into controls; without it,
    each preview remains a working link to its own full-size image.
    """
    im = p["images"]
    slug = p["slug"]
    main = im["main"]
    # The main image has its own reviewed description. A different gallery
    # image must not inherit that visual description unless explicitly set.
    alt_main = p.get("alt") or p["name"]
    # (full file, card crop, full w, full h, alt, card w, card h)
    items = [(main, im.get("card"), im.get("fullW"), im.get("fullH"), alt_main,
              im.get("cardW"), im.get("cardH"))]
    for g in im.get("gallery", []):
        generic_alt = f'{p["name"]} product image {len(items) + 1}'
        items.append((g["file"], g.get("card"), g.get("w"), g.get("h"),
                      g.get("alt") or generic_alt, g.get("cardW"), g.get("cardH")))
    if not items: return "", ""
    first = items[0]
    # Pinterest: the gallery is the artwork, so it is the best thing to pin.
    # Every image carries its own data-pin-media (exact file Pinterest should
    # pull) while the description/URL always point at this product page.
    pin_page = absurl(f"products/{slug}/")
    pin_d = pin_desc(p)
    main_pin_media = asset_abs(slug, first[0])
    # The frame's srcset is image #1's own pair. The module keeps that rule for
    # every image it shows, which is why a srcset can no longer hold the
    # display hostage when a thumbnail is clicked.
    fss, fsz = gal_pair(2, slug, first[1], first[0], first[5], first[2])
    srcset = f' srcset="{esc(fss)}" sizes="{esc(fsz)}"' if fss else ""
    main_fig = f"""<figure class="gal-main">
      <img id="product-main-image" data-gallery-main src="{asset_file(2, slug, first[0])}"{srcset} width="{first[2] or 1200}" height="{first[3] or 800}" alt="{esc(first[4])}" fetchpriority="high" decoding="async" data-pin-description="{esc(pin_d)}" data-pin-url="{esc(pin_page)}" data-pin-media="{esc(main_pin_media)}">
      {f'<a class="pin-btn pin-btn-gal" data-pin-anchor href="{esc(pin_create_url(pin_page, main_pin_media, pin_d))}" target="_blank" rel="noopener" aria-label="Save {esc(p["name"])} on Pinterest"><span aria-hidden="true">📌</span> Save</a>' if PINTEREST_URL else ''}
    </figure>"""
    thumbs = ""
    if len(items) > 1:
        btns = []
        for i, (f, card, w, h, alt, card_w, card_h) in enumerate(items):
            th = card or f
            iss, isz = gal_pair(2, slug, card, f, card_w, w)
            pair = f' data-srcset="{esc(iss)}" data-sizes="{esc(isz)}"' if iss else ""
            active = ' active' if i == 0 else ""
            here = ' aria-current="true"' if i == 0 else ""
            btns.append(
                f'<a class="gal-thumb product-gallery-thumb{active}" href="{esc(asset_file(2, slug, f))}"'
                f' data-gallery-thumb data-full-image="{esc(asset_file(2, slug, f))}"{pair}'
                f' data-alt="{esc(alt)}" data-w="{w or 1200}" data-h="{h or 800}"'
                f' data-pin-media="{esc(asset_abs(slug, f))}"'
                f' aria-label="View product image {i+1}: {esc(alt)}"{here}>'
                f'<img src="{asset_file(2, slug, th)}"'
                f' width="{card_w or 150}" height="{card_h or 100}"'
                f' alt="" loading="lazy" decoding="async"></a>')
        thumbs = f'<div class="gal-thumbs" role="group" aria-label="Product image previews">{"".join(btns)}</div>'
    hint = ('<p class="gallery-hint" data-gallery-hint>Select a preview to open the full image.</p>'
            if len(items) > 1 else
            f'<noscript><p class="gallery-hint"><a href="{esc(asset_file(2, slug, first[0]))}">Open full-size product image</a></p></noscript>')
    return main_fig + thumbs + hint, (first[0] if is_abs(first[0]) else absurl(f"assets/products/{slug}/{first[0]}"))

def look_inside_masterclass(p):
    """'Look Inside the Masterclass' — real interiors when present, honest placeholders otherwise.

    The section is rendered for the Masterclass ebook only. If the owner has dropped
    interior exports into assets/products/procreate-portrait-masterclass-ebook/ (look-*.png/jpg/webp
    or 0.png … 4.png from the supplied set), those files render as a premium slider
    (swipe, dots, thumbs, arrow keys) with accurate alt text. Otherwise 4 labelled
    placeholders remain — never generated fakes.

    The slider is server-rendered as a stack of full-width slides, so every interior
    page stays readable and indexable with JS off; js/main.js adds `.is-js`, which is
    what turns the stack into one-page-at-a-time. Same progressive-enhancement rule
    the motion system follows.
    """
    if p.get("slug") != "procreate-portrait-masterclass-ebook":
        return ""
    # ── discover real interiors on disk (build-time) ─────────────────────
    import os as _os
    asset_dir = _os.path.join(ROOT, "assets/products/procreate-portrait-masterclass-ebook")
    # Known supplied set — alt text is verbatim from the page so Pinterest/SEO stays honest
    known = {
        "look-contents.png": ("Contents — Your Complete Path to Master Portrait Art — 15 chapters (The Professional Workflow → Troubleshooting) — pp.04–103", "Contents — 15 chapters, one system — pp.04–103"),
        "look-contents.jpg": ("Contents — Your Complete Path to Master Portrait Art — 15 chapters (The Professional Workflow → Troubleshooting) — pp.04–103", "Contents — 15 chapters, one system — pp.04–103"),
        "look-contents.webp": ("Contents — Your Complete Path to Master Portrait Art — 15 chapters (The Professional Workflow → Troubleshooting) — pp.04–103", "Contents — 15 chapters, one system — pp.04–103"),
        "look-ch05-value.png": ("Chapter 05 Value Structure & Light Design — Light Is Design. Values Are Your Plan. — How light affects form + 6-step Building a Value Structure", "Ch 05 — Value Structure & Light Design — Light Is Design"),
        "look-ch05-value.jpg": ("Chapter 05 Value Structure & Light Design — Light Is Design. Values Are Your Plan. — How light affects form + 6-step Building a Value Structure", "Ch 05 — Value Structure & Light Design — Light Is Design"),
        "look-ch07-skin.png": ("Chapter 07 Skin Texture & Imperfection — Details, Depth & Believability — 6-Stage Detail Process + Colour Harmony + Layer Stack", "Ch 07 — Skin Texture & Imperfection — Details, Depth"),
        "look-ch07-skin.jpg": ("Chapter 07 Skin Texture & Imperfection — Details, Depth & Believability — 6-Stage Detail Process + Colour Harmony + Layer Stack", "Ch 07 — Skin Texture & Imperfection — Details, Depth"),
        "look-ch08-features.png": ("Chapter 08 Eyes, Nose & Lips — Features Are Structure, Not Stickers — Eyes/Nose/Lips 4-step builds + Features in Three Passes", "Ch 08 — Eyes, Nose & Lips — Features Are Structure"),
        "look-ch08-features.jpg": ("Chapter 08 Eyes, Nose & Lips — Features Are Structure, Not Stickers — Eyes/Nose/Lips 4-step builds + Features in Three Passes", "Ch 08 — Eyes, Nose & Lips — Features Are Structure"),
        "look-ch08-practice.png": ("Chapter 08 Expression Practice — Draw Each Eye — Neutral/Focused/Thoughtful/Happy/Tired + Light Change + Transition practice fields", "Ch 08 Practice — Draw Each Eye — expression studies"),
        "look-ch08-practice.jpg": ("Chapter 08 Expression Practice — Draw Each Eye — Neutral/Focused/Thoughtful/Happy/Tired + Light Change + Transition practice fields", "Ch 08 Practice — Draw Each Eye — expression studies"),
        "0.png": ("Contents — Your Complete Path to Master Portrait Art — 15 chapters (The Professional Workflow → Troubleshooting) — pp.04–103", "Contents — 15 chapters, one system"),
        "0.jpg": ("Contents — Your Complete Path to Master Portrait Art — 15 chapters (The Professional Workflow → Troubleshooting) — pp.04–103", "Contents — 15 chapters, one system"),
        "0.webp": ("Contents — Your Complete Path to Master Portrait Art — 15 chapters (The Professional Workflow → Troubleshooting) — pp.04–103", "Contents — 15 chapters, one system"),
        "1.png": ("Chapter 05 Value Structure & Light Design — Light Is Design. Values Are Your Plan. — How light affects form + 6-step Building a Value Structure", "Ch 05 — Value Structure & Light Design"),
        "1.jpg": ("Chapter 05 Value Structure & Light Design — Light Is Design. Values Are Your Plan. — How light affects form + 6-step Building a Value Structure", "Ch 05 — Value Structure & Light Design"),
        "1.webp": ("Chapter 05 Value Structure & Light Design — Light Is Design. Values Are Your Plan. — How light affects form + 6-step Building a Value Structure", "Ch 05 — Value Structure & Light Design"),
        "2.png": ("Chapter 07 Skin Texture & Imperfection — Details, Depth & Believability — 6-Stage Detail Process + Colour Harmony + Layer Stack", "Ch 07 — Skin Texture & Imperfection"),
        "2.jpg": ("Chapter 07 Skin Texture & Imperfection — Details, Depth & Believability — 6-Stage Detail Process + Colour Harmony + Layer Stack", "Ch 07 — Skin Texture & Imperfection"),
        "2.webp": ("Chapter 07 Skin Texture & Imperfection — Details, Depth & Believability — 6-Stage Detail Process + Colour Harmony + Layer Stack", "Ch 07 — Skin Texture & Imperfection"),
        "3.png": ("Chapter 08 Eyes, Nose & Lips — Features Are Structure, Not Stickers — Eyes/Nose/Lips 4-step builds + Features in Three Passes", "Ch 08 — Eyes, Nose & Lips"),
        "3.jpg": ("Chapter 08 Eyes, Nose & Lips — Features Are Structure, Not Stickers — Eyes/Nose/Lips 4-step builds + Features in Three Passes", "Ch 08 — Eyes, Nose & Lips"),
        "3.webp": ("Chapter 08 Eyes, Nose & Lips — Features Are Structure, Not Stickers — Eyes/Nose/Lips 4-step builds + Features in Three Passes", "Ch 08 — Eyes, Nose & Lips"),
        "4.png": ("Chapter 08 Expression Practice — Draw Each Eye — Neutral/Focused/Thoughtful/Happy/Tired + Light Change + Transition practice fields", "Ch 08 Practice — Draw Each Eye"),
        "4.jpg": ("Chapter 08 Expression Practice — Draw Each Eye — Neutral/Focused/Thoughtful/Happy/Tired + Light Change + Transition practice fields", "Ch 08 Practice — Draw Each Eye"),
        "4.webp": ("Chapter 08 Expression Practice — Draw Each Eye — Neutral/Focused/Thoughtful/Happy/Tired + Light Change + Transition practice fields", "Ch 08 Practice — Draw Each Eye"),
        "contents.png": ("Contents — Your Complete Path to Master Portrait Art — 15 chapters", "Contents — 15 chapters"),
        "contents.jpg": ("Contents — Your Complete Path to Master Portrait Art — 15 chapters", "Contents — 15 chapters"),
        "ch05-value.png": ("Chapter 05 Value Structure & Light Design — Light Is Design. Values Are Your Plan.", "Ch 05 — Value Structure"),
        "ch05-value.jpg": ("Chapter 05 Value Structure & Light Design — Light Is Design. Values Are Your Plan.", "Ch 05 — Value Structure"),
        "ch07-skin.png": ("Chapter 07 Skin Texture & Imperfection — Details, Depth & Believability", "Ch 07 — Skin Texture"),
        "ch07-skin.jpg": ("Chapter 07 Skin Texture & Imperfection — Details, Depth & Believability", "Ch 07 — Skin Texture"),
        "ch08-features.png": ("Chapter 08 Eyes, Nose & Lips — Features Are Structure", "Ch 08 — Features"),
        "ch08-features.jpg": ("Chapter 08 Eyes, Nose & Lips — Features Are Structure", "Ch 08 — Features"),
        "ch08-practice.png": ("Chapter 08 Expression Practice — Draw Each Eye", "Ch 08 Practice"),
        "ch08-practice.jpg": ("Chapter 08 Expression Practice — Draw Each Eye", "Ch 08 Practice"),
    }
    real = []
    if _os.path.isdir(asset_dir):
        for fname in sorted(_os.listdir(asset_dir)):
            low = fname.lower()
            if not low.endswith((".png", ".jpg", ".jpeg", ".webp")):
                continue
            # Exclude the product cover images themselves
            if low.startswith("procreate-portrait-masterclass-ebook"):
                continue
            if fname in known or low.startswith("look-") or fname in ("0.png","1.png","2.png","3.png","4.png","contents.png"):
                # Only accept files that look like interior pages (avoid random uploads)
                alt, cap = known.get(fname, (f"Masterclass interior — {fname}", fname))
                real.append((fname, alt, cap))
    # Sort to stable order: contents → ch05 → ch07 → ch08 features → ch08 practice
    order = {"look-contents.png":0,"look-contents.jpg":0,"look-contents.webp":0,"0.png":0,"0.jpg":0,"0.webp":0,"contents.png":0,"contents.jpg":0,"look-ch05-value.png":1,"look-ch05-value.jpg":1,"1.png":1,"1.jpg":1,"1.webp":1,"ch05-value.png":1,"ch05-value.jpg":1,"look-ch07-skin.png":2,"look-ch07-skin.jpg":2,"2.png":2,"2.jpg":2,"2.webp":2,"ch07-skin.png":2,"ch07-skin.jpg":2,"look-ch08-features.png":3,"look-ch08-features.jpg":3,"3.png":3,"3.jpg":3,"3.webp":3,"ch08-features.png":3,"ch08-features.jpg":3,"look-ch08-practice.png":4,"look-ch08-practice.jpg":4,"4.png":4,"4.jpg":4,"4.webp":4,"ch08-practice.png":4,"ch08-practice.jpg":4}
    real.sort(key=lambda x: order.get(x[0], 99))
    if real:
        # Render real interiors — premium slider, pinnable, honest alt text from the page.
        n = len(real)
        slides = ""
        dots = ""
        thumbs = ""
        for i, (fname, alt, cap) in enumerate(real):
            on = i == 0
            sid = f"look-slide-{i + 1}"
            active = " is-active" if on else ""
            tab = "" if on else ' tabindex="-1"'
            sel = "true" if on else "false"
            img = (f'<img src="{asset_file(2, p["slug"], fname)}" alt="{esc(alt)}" loading="lazy" decoding="async"'
                   f' data-pin-description="{esc(pin_desc(p))}" data-pin-url="{esc(pin_page_url(p))}"'
                   f' data-pin-media="{esc(asset_abs(p["slug"], fname))}">')
            slides += (f'<figure class="look-slide{active}" id="{sid}" data-look-slide="{i}" role="group"'
                       f' aria-roledescription="slide" aria-label="{i + 1} of {n}">{img}'
                       f'<figcaption>{esc(cap)}</figcaption></figure>')
            dots += (f'<button class="look-dot{active}" type="button" data-look-dot="{i}" role="tab"'
                     f' aria-selected="{sel}" aria-controls="{sid}" aria-label="Interior page {i + 1}"{tab}></button>')
            thumbs += (f'<button class="look-thumb{active}" type="button" data-look-thumb="{i}"'
                       f' aria-controls="{sid}" aria-label="Show interior page {i + 1}">'
                       f'<img src="{asset_file(2, p["slug"], fname)}" alt="" loading="lazy" decoding="async"></button>')
        chev_l = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M15 5l-7 7 7 7"/></svg>'
        chev_r = '<svg viewBox="0 0 24 24" aria-hidden="true" focusable="false"><path d="M9 5l7 7-7 7"/></svg>'
        slider = f'''<div class="look-slider" data-look-slider>
        <div class="look-viewport">
          <div class="look-track" data-look-track>{slides}</div>
          <div class="look-nav">
            <button class="look-nav-btn" type="button" data-look-prev aria-label="Previous interior page" disabled>{chev_l}</button>
            <button class="look-nav-btn" type="button" data-look-next aria-label="Next interior page">{chev_r}</button>
          </div>
        </div>
        <div class="look-bar">
          <p class="look-count" aria-live="polite"><b data-look-current>1</b> / {n} <span>interior pages</span></p>
          <div class="look-dots" role="tablist" aria-label="Choose an interior page">{dots}</div>
        </div>
        <div class="look-thumbs">{thumbs}</div>
      </div>'''
        note = "A complete portrait workflow in 107 pages and 15 chapters — educational PDF eBook, not a brush pack. Real interior spreads from the PDF (above)."
        return f"""<section class="psec look-inside" id="look-inside" aria-labelledby="p-look">
      <h2 id="p-look">Look Inside the Masterclass</h2>
      <p class="muted">{note}</p>
      {slider}
      <p class="muted look-note"><b>No brush installation is required.</b> The Masterclass teaches with Procreate's built-in brushes; DigiKitPro kits are optional accelerators. <a href="../../blog/how-to-install-procreate-brushes/">How to install brush kits →</a></p>
    </section>"""
    # ── fallback: honest placeholders ───────────────────────────────────
    placeholders = "".join(
        f'<figure class="look-card look-ph" aria-label="Look inside page {i}"><div class="look-ph-box"><span>Interior page {i} — real image coming soon</span></div><figcaption>Page {i}: authentic spread will appear here</figcaption></figure>'
        for i in (1, 2, 3, 4))
    return f"""<section class="psec look-inside" id="look-inside" aria-labelledby="p-look">
      <h2 id="p-look">Look Inside the Masterclass</h2>
      <p class="muted">A complete portrait workflow in 107 pages and 15 chapters — educational PDF eBook, not a brush pack. These 4 interior spreads are placeholders for the real page images you will supply; we do not generate fake screenshots.</p>
      <div class="look-grid">{placeholders}</div>
      <p class="muted look-note"><b>No brush installation is required.</b> The Masterclass teaches with Procreate's built-in brushes; DigiKitPro kits are optional accelerators. <a href="../../blog/how-to-install-procreate-brushes/">How to install brush kits →</a></p>
    </section>"""


def workflow_strip(p):
    """Workflow positioning for key portrait kits: the order you actually paint in.

    Only rendered for the Portrait Mastery Kit and the portrait bundle, where the
    kit list already maps to a workflow (Sketch → Ink → Blend → Hair …). Keeps
    the catalog's useful-but-affordable positioning without inventing brushes.
    """
    workflow = {
        "portrait-mastery-kit-46-brushes": ["Sketch", "Ink", "Blend", "Hair", "Detail", "Texture", "Finish"],
        "ultimate-portrait-mastery-bundle": ["Line", "Skin", "Hair", "Finish"],
        "portrait-skin-brushes-procreate": ["Blend", "Pores", "Freckles", "Texture", "Finish"],
    }.get(p.get("slug"))
    if not workflow:
        return ""
    chips = "".join(f'<span class="wf-step">{esc(s)}</span><span class="wf-arrow" aria-hidden="true">→</span>' for s in workflow[:-1]) + f'<span class="wf-step">{esc(workflow[-1])}</span>'
    return f"""<section class="psec workflow-sec" aria-labelledby="p-workflow">
      <h2 id="p-workflow">Workflow</h2>
      <p class="muted">Organized by how you actually paint — less hunting, more creating.</p>
      <div class="workflow-row">{chips}</div>
    </section>"""


def faq_html(p):
    if not p.get("faqs"): return ""
    items = "".join(f"""<details class="faq-item">
      <summary>{esc(f['q'])}</summary>
      <div class="faq-body"><p>{esc(f['a'])}</p></div>
    </details>""" for f in p["faqs"])
    return f"""<section class="psec" aria-labelledby="p-faq"><h2 id="p-faq">FAQ</h2>{items}</section>"""

def li_block(title, items, cls="check"):
    if not items: return ""
    lis = "".join(f"<li>{esc(i)}</li>" for i in items)
    tid = re.sub(r"[^a-z0-9]+", "-", title.lower())
    return f"""<section class="psec" aria-labelledby="p-{tid}"><h2 id="p-{tid}">{esc(title)}</h2><ul class="tick-list {cls}">{lis}</ul></section>"""

_ZIP_PART = re.compile(r"ZIP\s*\(\s*([\d.]+)\s*(MB|GB)\s*\)", re.I)


def collapse_zip_chain(value):
    """Summarise a long "ZIP (109MB) + ZIP (181MB) + ..." download chain.

    The Master Library lists its download as 14 chained ZIP parts, which renders
    as a 201-character unreadable run-on in the spec table. Collapse it to
    "14 ZIP files (2.2 GB total)".

    The total is SUMMED from the sizes actually listed, never estimated: if the
    parts cannot all be parsed, the original string is returned untouched.
    """
    parts = _ZIP_PART.findall(value or "")
    # Only collapse a genuine chain; 1-2 parts are perfectly readable as-is.
    if len(parts) < 3:
        return value
    # Every "+"-joined segment must be a parsed ZIP part, otherwise we would be
    # silently dropping information (e.g. "+ PDF guide") from the spec.
    segments = [s for s in re.split(r"\s*\+\s*", value.strip()) if s]
    if len(segments) != len(parts):
        return value
    total_mb = 0.0
    for size, unit in parts:
        mb = float(size) * (1024.0 if unit.upper() == "GB" else 1.0)
        total_mb += mb
    if total_mb >= 1024:
        total = f"{total_mb / 1024:.1f} GB"
    else:
        total = f"{total_mb:.0f} MB"
    return f"{len(parts)} ZIP files ({total} total)"


def tech_block(p):
    """Technical Details as a key/value spec table (colon items become rows)."""
    items = p.get("technical")
    if not items: return ""
    rows = ""
    for i in items:
        k, sep, v = i.partition(":")
        if sep and v.strip():
            v = collapse_zip_chain(v.strip())
            rows += f"<tr><th>{esc(k.strip())}</th><td>{esc(v.strip())}</td></tr>\n"
        else:
            rows += f'<tr><td colspan="2">{esc(i)}</td></tr>\n'
    return ("""<section class="psec" aria-labelledby="p-tech">"""
            """<h2 id="p-tech">Technical Details</h2>"""
            f'<table class="spec-table">{rows}</table></section>')

# ── data hygiene ────────────────────────────────────────────────────────
# Some scraped `requirements` lists have marketing lines mixed in with the
# actual requirements, which rendered on the live product page as requirements
# reading "Bring Your Portraits to Life" and "Instant Download". Filter them
# out here rather than editing data/products.json, because payhip_sync.py
# rewrites that file and any hand fix would be lost on the next sync.
_REQ_NOISE = re.compile(
    r"^(bring your|create artwork|download today|instant download|lifetime access|"
    r"\d+ premium|download today and start|start painting)", re.I)

def clean_requirements(p):
    """Keep only lines that are genuinely a requirement or a compatibility fact."""
    out, seen = [], set()
    for r in (p.get("requirements") or []):
        t = str(r).strip()
        if not t or len(t) > 140:
            continue
        if _REQ_NOISE.match(t):
            continue
        low = t.lower().rstrip(".")
        if low in seen:
            continue
        seen.add(low)
        out.append(t)
    # A product with nothing left still needs to state its platform honestly.
    if not out:
        cat = p.get("category", "")
        out = ["See the technical details below"] if cat in ("Other", "Guides & eBooks") \
              else ["iPad", "Procreate app"]
    return out



def kit_comparison(p, depth):
    """A relevant alternative, not a claim that one product contains another."""
    choices = {
        "portrait-mastery-kit-46-brushes": ("portrait-skin-brushes-procreate", "Want to focus on skin?", "Portrait Mastery covers the wider portrait workflow. The separate Skin Brushes concentrate on pores, freckles, skin details and textured blending."),
        "portrait-skin-brushes-procreate": ("portrait-mastery-kit-46-brushes", "Looking for a wider portrait workflow?", "This pack focuses on skin texture. The separate Portrait Mastery Kit also covers sketch, ink, hair, detail and finishing, with four paper textures."),
        "artista-studio-kit-76-brushes": ("portrait-mastery-kit-46-brushes", "Mostly painting portraits?", "Artista is a broad studio collection. The separate Portrait Mastery Kit is organized specifically around sketching, blending, hair, texture and finishing a portrait."),
        "essential-line-art-sketch-kit": ("master-line-art-vault-300", "Need a larger line-art library?", "Essential Line Art & Sketch Kit is a focused 43-brush set (plus 1 bonus texture). Compare the separate Master Line Art Vault with 300+ fine-line, inking, shading and hatching brushes."),
        "liner-marker-studio-39-brushes": ("master-line-art-vault-300", "Want a larger ink and line-art collection?", "Liner & Marker Studio focuses on 39 marker-style and precision liner brushes. Compare the separate 300+ Master Line Art Vault for sketching, inking, shading and hatching tools."),
        "master-line-art-vault-300": ("essential-line-art-sketch-kit", "Prefer a focused 43-brush sketch & line-art kit?", "Master Line Art Vault lists 300+ brushes in a 211MB download. If you prefer a smaller daily set with 14 pencil, 12 liner, 7 ink, 6 detailer and 3 sketch tools, compare the Essential Line Art & Sketch Kit."),
        "christmas-sweater-knit-pattern-brushes": ("christmas-brushes-bundle", "Want Christmas stamps, florals and washi tapes too?", "This pack focuses on 62 seamless sweater knit pattern brushes. Compare the Christmas Procreate Brushes Bundle for 173 seasonal stamps and brushes plus 44 washi tapes and bonus frames."),
        "christmas-tree-stamp-brushes": ("christmas-brushes-bundle", "Designing complete holiday cards and spreads?", "This pack focuses on 25 Christmas tree stamp silhouettes. Compare the Christmas Procreate Brushes Bundle for 173 festive stamps and brushes, 44 washi tapes, frames and glitter papers."),
        "christmas-stamp-brushes-hand-drawn": ("christmas-brushes-bundle", "Looking for washi tapes, frames and glitter papers too?", "This pack lists 100 hand-drawn Christmas stamps. Compare the Christmas Procreate Brushes Bundle for 173 seasonal stamps and brushes, 44 washi tapes and decorative bonus files."),
        "christmas-brushes-bundle": ("christmas-sweater-knit-pattern-brushes", "Need seamless ugly-sweater knit patterns?", "This bundle covers 173 stamps, brushes and 44 washi tapes. Pair it with the separate 62 Christmas Sweater Knit Pattern Brushes for tiling Nordic and fair-isle jumper fills."),
        "ultimate-portrait-mastery-bundle": ("portrait-mastery-kit-46-brushes", "Comparing our two main portrait options?", "This 4-in-1 bundle combines the 43-brush line-art, 19-brush skin, 160-stamp hairstyle and 30-brush glitter kits (252+ assets across 4 ZIPs). The separate 46-brush Portrait Mastery Kit is a single sketch-to-finish brushset with 4 paper textures."),
        "professional-hair-brushes": ("ultimate-portrait-mastery-bundle", "Painting complete portraits, not just hair?", "This set focuses on hair stamps and textured strand brushes. Compare the Ultimate Portrait Mastery Bundle for 252+ assets across line art, skin texture, 160 hair stamps and glitter effects."),
        "premium-hair-brushes-10": ("hair-hairstyle-stamp-kit", "Looking for full hairstyle stamp silhouettes?", "This compact 10-brush pack focuses on hair effect strokes. Compare the separate 160-stamp Hair & Hairstyle Stamp Kit for blocking in complete hairstyle shapes."),
        "hair-hairstyle-stamp-kit": ("ultimate-portrait-mastery-bundle", "Want skin, line art and glitter with this hair stamp kit?", "The 160-stamp Hair & Hairstyle Stamp Kit is also one of the four kits inside the Ultimate Portrait Mastery Bundle (252+ total assets). Compare the bundle before buying separately."),
        "glitter-brushes-sparkle-shine-30": ("ultimate-portrait-mastery-bundle", "Using sparkle for portrait highlights and makeup?", "This 30-brush glitter set is also included among the four kits in the Ultimate Portrait Mastery Bundle (252+ total assets). Compare the bundle if you also paint portraits."),
        "watercolor-studio-kit-50-brushes": ("organic-watercolor-80-brushes", "Comparing our two watercolor brush packs?", "Watercolor Studio Kit includes 30 watercolor-style brushes, 5 blenders, 15 splash stamps and 3 paper textures. Compare the separate 80 Organic Watercolor Brushes set for wash, detail, liner and blender tools."),
        "organic-watercolor-80-brushes": ("watercolor-studio-kit-50-brushes", "Want splash stamps and paper textures included?", "This pack lists 80 organic watercolor-style wash, detail, liner and blender brushes. Compare the separate Watercolor Studio Kit for 30 pigment brushes, 5 blenders, 15 splash stamps and 3 paper textures."),
        "anime-soft-style-studio-kit": ("anime-soft-style-brushes-100", "Comparing the two anime soft-style listings?", "Both Anime Soft-Style Studio Kit and 100+ Anime Soft-Style Brushes list 100+ brushes and paper textures in a 169MB ZIP and may overlap in contents; compare both pages before buying."),
        "anime-soft-style-brushes-100": ("anime-soft-style-studio-kit", "Comparing the two anime soft-style listings?", "Both 100+ Anime Soft-Style Brushes and Anime Soft-Style Studio Kit list 100+ brushes and paper textures in a 169MB ZIP and may overlap in contents; compare both pages before buying."),
        "female-pose-brushes-figure-drawing": ("male-pose-brushes-figure-drawing", "Drawing male characters and figure poses too?", "This pack provides female figure pose stamps in .brushset format. Pair it with the separate Male Pose Brushes set for male figure proportions and gesture references."),
        "male-pose-brushes-figure-drawing": ("female-pose-brushes-figure-drawing", "Need female figure pose stamps too?", "This pack provides male figure pose stamps in .brushset format. Pair it with the separate Female Pose Brushes set for female figure proportions and pose references."),
        "procreate-palettes-bundle-50": ("brush-palette-bundle-160", "Need pattern brushes along with color palettes?", "This bundle contains 50 color palettes (1,500 swatches in .swatches format, no brushes). Compare the 160 Procreate Brush & Palette Bundle for 160 pattern brushes plus 12 color palettes."),
    }
    choice = choices.get(p.get("slug"))
    if not choice:
        return ""
    other = BY_SLUG.get(choice[0])
    if not other or other.get("comingSoon"):
        return ""
    return f"""<section class="psec kit-choice" aria-labelledby="kit-choice-title">
  <div><p class="eyebrow">Find your fit</p><h2 id="kit-choice-title">{esc(choice[1])}</h2>
    <p>{esc(choice[2])}</p></div>
  <a class="btn btn-line" href="{rel(depth, 'products/' + other['slug'] + '/')}" data-dkp-event="kit_comparison_click" data-dkp-source-product-id="{esc(p['slug'])}" data-dkp-product-id="{esc(other['slug'])}">Explore {esc(other['name'])} · {esc(other['priceText'])} →</a>
</section>"""

def build_product_pages():
    for p in PRODUCTS:
        slug = p["slug"]; depth = 2
        im = p["images"]
        gal, og_img = gallery_html(p)
        cslug = CATEGORY_SLUGS.get(p.get("category"))
        crumb_items = [("Home","/"),("Products","/products.html")]
        visual_crumbs = [("Products","products.html")]
        if p.get("category") == "Other" and "christmas" in slug:
            crumb_items.append(("Christmas", "/season/christmas/"))
            visual_crumbs.append(("Christmas", "season/christmas/"))
        elif p.get("category") == "Other" and "halloween" in slug:
            crumb_items.append(("Halloween", "/season/halloween/"))
            visual_crumbs.append(("Halloween", "season/halloween/"))
        elif cslug:
            crumb_items.append((p["category"], f"/category/{cslug}/"))
            visual_crumbs.append((p["category"], f"category/{cslug}/"))
        elif p.get("category") == "Bundles":
            crumb_items.append(("Bundles", "/bundles.html"))
            visual_crumbs.append(("Bundles", "bundles.html"))
        crumb_items.append((p["name"], f"/products/{slug}/"))
        visual_crumbs.append((p["name"], f"products/{slug}/"))

        schemas = schema_product(p) + schema_breadcrumb(crumb_items)
        schemas += [{"@context":"https://schema.org","@type":"FAQPage","mainEntity":[{"@type":"Question","name":f["q"],"acceptedAnswer":{"@type":"Answer","text":f["a"]}} for f in p.get("faqs",[])]}] if p.get("faqs") else []

        href_cc = f'https://creativecommons.org'
        features = li_block("Why You'll Love It", p.get("features"), cls="gold")
        included = li_block("What's Included", p.get("included"))
        technical = "" if p["slug"] == "master-library-2000-brushes" else tech_block(p)
        requirements = li_block("Requirements", clean_requirements(p), cls="plain")
        whofor = ""
        if p.get("perfectFor"):
            chips = "".join(f'<span class="tag">{esc(t)}</span>' for t in p["perfectFor"])
            whofor = f"""<section class="psec" aria-labelledby="p-for"><h2 id="p-for">Who It's For</h2><div class="tag-row">{chips}</div></section>"""
        desc = _demote_headings(p.get("descriptionHtml", ""))
        if p["slug"] == "procreate-mega-bundle-650" and not desc.strip():
            desc = "<p>650 pro Procreate brushes in one organized mega bundle. Portrait, skin, line art, watercolor and anime — a range of creative styles in a digital bundle.</p>"
        desc_sec = f"""<section class="psec richtext" aria-labelledby="p-about"><h2 id="p-about">About This Product</h2><div class="prose">{desc}</div></section>""" if desc.strip() else ""

        bundle_block = ""
        if p.get("bundleContents"):
            rows = "".join(f'<li><span>{esc(b["name"])}</span><span class="muted">{esc(b["count"])}</span></li>' for b in p["bundleContents"])
            bundle_block = f"""<section class="psec" aria-labelledby="p-bundle"><h2 id="p-bundle">Inside the Bundle</h2><ul class="bundle-list">{rows}</ul></section>"""

        related = [BY_SLUG[r] for r in p.get("related", []) if r in BY_SLUG] or [x for x in PRODUCTS if x["category"] == p["category"] and x["slug"] != slug][:4]
        related = related[:4]
        rel_grid = product_grid(related, depth)

        # related guides (articles that teach with this product)
        try:
            arts = [a for a in load_articles() if slug in (a.get("products") or [])]
        except NameError:
            arts = []
        rel_arts = ""
        if arts:
            links = "".join(f'<a class="text-link" href="../../blog/{a["slug"]}/">{esc(a["title"])}</a>' for a in arts[:4])
            rel_arts = f"""<section class="psec" aria-labelledby="p-guides">
      <div class="sec-head"><div><p class="eyebrow">Learn the technique</p><h2 id="p-guides">Related Guides</h2></div></div>
      <div class="rel-arts">{links}</div>
    </section>"""

        # Share row: the artwork is already on the page, so a visitor can pin it
        # to their own board in one click. Placed after the guides, before the
        # closing CTA, so it never pushes the buy panel down.
        share_row = share_buttons(absurl(f"products/{slug}/"), p["name"],
                                  asset_abs(slug, im.get("main") or im.get("card", "")),
                                  pin_desc(p), heading="Save or share this artwork")

        coming = bool(p.get("comingSoon"))
        # CTA verbs are standardised site-wide: free -> "Get Free",
        # paid -> "Buy Now" (this page IS the detail page, so the button
        # goes straight to Payhip).
        cta_label = "View on Store" if coming else ("Get Free on Payhip" if p["free"] else "Buy on Payhip")
        price_html = '<span class="price price-free">Free</span>' if p["free"] else f'<span class="price price-lg">{p["priceText"]}</span>'
        if coming:
            price_html += '<span class="price-note muted"> · at launch</span>'
        if coming:
            badge = '<span class="badge badge-soon">Coming Soon</span>'
        else:
            _blabel = badge_text(p)
            badge = f'<span class="badge">{esc(_blabel)}</span>' if _blabel and not p["free"] else ('<span class="badge badge-free">Free</span>' if p["free"] else "")
        trust_items = (["Launches soon, right here on Payhip", "Newsletter subscribers get it first", "Procreate on iPad recommended"]
                       if coming else
                       ["Digital delivery via Payhip", "No physical item ships",
                        'Procreate on iPad only — not Photoshop, Clip Studio or Android' if p['category'] not in ('Other', 'Guides & eBooks') else 'See requirements below'])
        trust = "".join(f"<li>{t}</li>" for t in trust_items)
        get_copy = ("Launches soon on our Payhip store. Join the newsletter below and you will be the first to know."
                    if coming else "Continue to the product on Payhip for checkout and digital delivery.")

        # badge chips row (status - assets - category), like the reference design
        status_chip = ('<span class="meta-chip soon">Coming Soon</span>' if coming else
                       ('<span class="meta-chip free">Free</span>' if p["free"] else
                        (f'<span class="meta-chip gold">{esc(badge_text(p))}</span>' if badge_text(p) else "")))
        assets_chip = f'<span class="meta-chip">{esc(p["assets"])}</span>' if p.get("assets") else ""
        cslug = CATEGORY_SLUGS.get(p.get("category"))
        if p.get("category") == "Other" and "christmas" in slug:
            cat_label = "Christmas"
            cat_href = "../../season/christmas/"
        elif p.get("category") == "Other" and "halloween" in slug:
            cat_label = "Halloween"
            cat_href = "../../season/halloween/"
        else:
            cat_label = p["category"]
            cat_href = f"../../category/{cslug}/" if cslug else (f"../../bundles.html" if p.get("category") == "Bundles" else f"../../products.html#cat-{p['category'].replace(' ', '%20')}")
        cat_chip = f'<a class="meta-chip cat" href="{cat_href}">{esc(cat_label)}</a>'
        chips_html = status_chip + assets_chip + cat_chip
        caption = ("Launches soon · Newsletter subscribers get it first · Opens the store in a new tab"
                   if coming else ("Opens the free product on Payhip in a new tab" if p['free'] else "Opens the product on Payhip in a new tab. Review the total and payment options there before paying."))
        cta_label_long = cta_label
        # The trust bridge (checkout + delivery + refund terms, wording taken
        # from refunds.html) replaces the old generic caption line.
        bridge = "" if coming else trust_bridge(depth, free=bool(p.get("free")))
        buy_panel = f"""<div class="buy-panel">
          <div class="buy-top"><span class="buy-label">Price</span>{price_html}</div>
          <a class="btn btn-gold btn-lg" href="{p['payhipUrl']}" target="_blank" rel="noopener" {buy_attrs(p, 'pdp-buy-panel')}>{cta_label_long} <span class="btn-arr">↗</span></a>
          {offer_facts_html(p)}
          <p class="buy-cap">{caption}</p>
          {bridge}
          {next_step_link(p, depth) if p.get("free") else ""}
        </div>"""
        # The licence question ("can I sell what I make?") is a real purchase
        # objection for working artists. Keep the existing terms visible near
        # the offer on desktop and after the gallery on mobile.
        licence = "" if coming else licence_line(p)

        # Link only to sections actually present on this product, so visitors
        # can check the details without searching through a long page.
        quick_links = []
        if included:
            quick_links.append('<a href="#p-what-s-included">What’s included</a>')
        if requirements:
            quick_links.append('<a href="#p-requirements">Requirements</a>')
        if p.get("faqs"):
            quick_links.append('<a href="#p-faq">FAQ</a>')
        quick_nav = (f'<nav class="pdp-quicklinks" aria-label="On this product page">{"".join(quick_links)}</nav>'
                     if quick_links else "")
        cover_file = im.get("card") or im.get("main")
        cover_peek = (f'<a class="pdp-cover-peek" href="#product-images">'
                      f'<span class="pdp-cover-frame"><img src="{esc(asset_file(depth, slug, cover_file))}" '
                      f'width="{im.get("cardW") or im.get("fullW") or 750}" height="{im.get("cardH") or im.get("fullH") or 750}" '
                      f'alt="" loading="lazy" decoding="async"></span><span>View images</span></a>')

        _og_img = asset_abs(slug, im.get("card", "")) if im.get("card", "") else None
        _og_size = (im.get("cardW"), im.get("cardH")) if _og_img else None
        # Preload the same relative URL as the gallery image. An absolute
        # production-domain URL breaks local/branch previews and can fetch the
        # image twice; genuinely remote Payhip assets stay absolute.
        _preload = asset_file(0, slug, im.get("main", "")) if im.get("main", "") else None
        html_out = head(p["seoTitle"], p["seoDesc"], absurl(f"products/{slug}/"), depth,
                        schemas=schemas, og_image=_og_img, og_size=_og_size, page_type="product", preload=_preload,
                        ctx=page_ctx("product", p), gallery=True)
        html_out += header(depth, active="products.html")
        html_out += f"""
<main id="main">
  <div class="wrap">
    {crumbs(depth, visual_crumbs)}
    <article class="pdp">
      <div class="pdp-info">
        <div class="chip-row">{chips_html}</div>
        <div class="pdp-summary"><h1>{esc(p.get('pdpH1') or p['name'])}</h1>{cover_peek}
          <p class="pdp-short">{esc(p['short'])}</p></div>
        {buy_panel}
        {quick_nav}
      </div>
      <div class="pdp-media" id="product-images" data-product-gallery>{gal}</div>
      <div class="pdp-assurance">
        {licence}
        <ul class="pdp-trust">{trust}</ul>
      </div>
    </article>

    {features}
    {reviews_block(p, depth)}
    {free_next_step(p, depth)}
    {kit_comparison(p, depth)}
    {bundle_block}
    {included}
    {desc_sec}
    {look_inside_masterclass(p)}
    {technical}
    {requirements}
    {install_steps(p) if not coming else ""}
    {whofor}
    {workflow_strip(p)}
    {upgrade_panel(p, depth)}
    {faq_html(p)}
    {rel_arts}
    {share_row}

    <section class="psec pdp-cta" aria-labelledby="p-get">
      <div>
        <h2 id="p-get">Get This Product</h2>
        <p class="muted">{get_copy}</p>
        {"" if coming else trust_bridge(depth, free=bool(p.get("free")))}
      </div>
      <a class="btn btn-gold btn-lg" href="{p['payhipUrl']}" target="_blank" rel="noopener" {buy_attrs(p, 'pdp-bottom')}>{cta_label} <span class="btn-arr">↗</span></a>
    </section>

    <section class="psec" aria-labelledby="p-related">
      <div class="sec-head"><div><p class="eyebrow">You may also like</p><h2 id="p-related">Related Products</h2></div></div>
      {rel_grid}
    </section>
  </div>
  {newsletter(depth)}
</main>
"""
        html_out += footer(depth)
        write(f"products/{slug}/index.html", html_out)

# category landing stub pages for breadcrumbs/SEO (products.html handles filtering)
