#!/usr/bin/env python3
"""Homepage, products index, bundles, freebies, thank-you page.

The homepage (2026-09-19 layout): hero → before/after proof → Starter Guide
& Masterclass (ebooks, medium 3:4 covers in horizontal book cards) → best
sellers → workflow discovery → bundle ladder → Master Library → free
resources → three guides → email CTA. Community (#proof) and Why (#why) sections
removed; ebooks section placed immediately after results; Pinterest footer
band removed. Section order is pinned by tools/verify.py.

Buyer's path: see it (hero art) → believe it (before/after) → find it
(best sellers + workflow cards) → try it (free) → start it (journey) → go
deeper (bundle ladder → library) → trust it (why) → stay connected (email).

The Find My Brush Kit was removed in full on 2026-09-18 (page, both scripts,
nav entry, homepage links). The post-signup thank-you page — which used to be
built by tools/pages_finder.py because it shared a module, not because it is
finder logic — lives here now and is unchanged in behavior.
"""
from core import *
from pages_christmas import christmas_section

def page_head(depth, eyebrow, title, lead, crumbs_items=None, lead_html=None):
    c = crumbs(depth, crumbs_items) if crumbs_items else ""
    lead = lead_html if lead_html else f'<p class="lead">{lead}</p>' if lead else ""
    return ('<section class="page-head"><div class="wrap">' + c +
            f'<p class="eyebrow">{eyebrow}</p><h1>{title}</h1>{lead}</div></section>')

# ─────────────────────────── HOME ───────────────────────────
def build_home():
    byslug = BY_SLUG

    # ── Hero artwork: ONE large finished portrait, not a wall of covers ──
    hero_p = byslug.get("portrait-skin-brushes-procreate")
    hero_art = ""
    if hero_p:
        im = hero_p["images"]
        hw, hh = im.get("fullW") or 1400, im.get("fullH") or 1766
        hero_art = (
            f'<div class="hero-showcase hero-showcase--single" data-parallax="10">'
            f'<a class="hero-card h1 hero-card--link" href="products/{hero_p["slug"]}/" '
            f'style="--hero-ar:{hw}/{hh}">'
            f'<img src="{asset_file(0, hero_p["slug"], im.get("main", ""))}" width="{hw}" height="{hh}" '
            f'alt="{esc(hero_p["name"])} product cover illustration" '
            f'loading="eager" fetchpriority="high" decoding="async">'
            f'<span class="hero-cap">Explore the {esc(hero_p["name"])}<b>View the kit →</b></span>'
            f'</a></div>')

    # ── Christmas collection (special section, 2026-11-10 brief) ───────
    xmas_html = christmas_section(byslug, 0)

    # ── Popular: the three proven $5 Payhip best-sellers + Portrait Mastery ─
    popular = [byslug[s] for s in (
        "portrait-skin-brushes-procreate",
        "essential-line-art-sketch-kit",
        "organic-watercolor-80-brushes",
        "portrait-mastery-kit-46-brushes",
    ) if s in byslug]

    # ── Free row: the Starter Guide leads, then the three $0 kits ───────
    starter = byslug.get("procreate-starter-guide-free-ebook")
    freebies = [p for p in PRODUCTS if p["free"] and not p.get("comingSoon") and p["category"] != "Guides & eBooks"]
    free_row = ([starter] if starter else []) + freebies

    bundle_ladder_section = bundle_ladder(
        0, section_cls="section", eyebrow="Bundles & libraries",
        title="Want More Than One Kit?",
        lead_rest="choose the collection that fits how you create. Every rung below says "
                  "exactly what it adds and who it is for — a bigger library is not "
                  "automatically the better buy, the right rung is.")

    # ── Before / After: the visual proof ──
    skin = byslug.get("portrait-skin-brushes-procreate")
    portrait_bundle = byslug.get("ultimate-portrait-mastery-bundle")
    skin_cta = ""
    bundle_cta = ""
    if skin:
        skin_cta = (
            f'<a class="btn btn-gold" href="products/{skin["slug"]}/" {buy_attrs(skin, "before-after")}>'
            f'Explore the skin brush kit <span class="btn-arr">·</span> {esc(skin["priceText"])}</a>'
        )
    if portrait_bundle:
        bundle_cta = (
            f'<a class="btn btn-line" href="products/{portrait_bundle["slug"]}/">'
            f'Or take the full portrait bundle →</a>'
        )
    before_after = f"""<section class="section ba-section" id="results" aria-labelledby="results-title">
    <div class="wrap">
      <div class="sec-head">
        <div><p class="eyebrow">Portrait workflow</p><h2 id="results-title">From broad shapes to finer detail</h2></div>
        <a class="text-link" href="products/portrait-mastery-kit-46-brushes/">See the portrait kit →</a>
      </div>
      <p class="sec-note muted">See how a portrait builds from a flat value block-in to textured skin, pores, freckles and hair strands. Drag the divider to compare the base stage and finished detail.</p>
      <figure class="ba-figure">
        <div class="ba-stage" data-ba>
          <img class="ba-img ba-after" src="assets/img/ba-after.webp" width="1200" height="800" alt="Finished portrait: detailed skin texture, hair strands and final rendering" loading="lazy" decoding="async">
          <div class="ba-clip">
            <img class="ba-img ba-before" src="assets/img/ba-before.webp" width="1200" height="800" alt="Unfinished portrait: flat base colour with no skin texture or detail" loading="lazy" decoding="async">
          </div>
          <span class="ba-tag ba-tag-b">Before · flat base</span>
          <span class="ba-tag ba-tag-a">After · textured finish</span>
          <div class="ba-divider" role="slider" tabindex="0" aria-label="Reveal the finished portrait" aria-valuemin="0" aria-valuemax="100" aria-valuenow="50" aria-valuetext="50% finished">
            <span class="ba-grip" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M9 6 4 12l5 6M15 6l5 6-5 6"/></svg></span>
          </div>
          <div class="ba-sweep" aria-hidden="true"></div>
        </div>
        <figcaption class="ba-cap"><span>Drag anywhere on the image, or focus the handle and use ← →.</span><span>Step-by-step portrait progression: flat base values → skin texture, pores, freckles and hair detail.</span></figcaption>
      </figure>
      <ol class="ba-steps" aria-label="What the tools add, in paint order">
        <li>Skin texture</li><li>Pores</li><li>Freckles</li><li>Hair</li><li>Final polish</li>
      </ol>
      <div class="ba-cta">{skin_cta}{bundle_cta}</div>
    </div>
  </section>
"""

    # ── Starter Guide & Masterclass (ebooks) — immediately after results ──
    # Two horizontal book-feature cards: medium 3:4 cover left (framed, never
    # cropped — both covers carry baked-in titles to the edge), pitch + price
    # + CTAs right. Cover flags and step labels state facts from products.json
    # only. No interior preview images on the index page (covers only).
    ebooks_section = ""
    master_p = byslug.get("procreate-portrait-masterclass-ebook")
    # starter already fetched above; reuse
    if starter and master_p:
        # Starter card
        s_im = starter.get("images") or {}
        s_card = s_im.get("card") or s_im.get("main") or ""
        s_u = f"products/{starter['slug']}/"
        # Masterclass card
        m_im = master_p.get("images") or {}
        m_card = m_im.get("card") or m_im.get("main") or ""
        m_u = f"products/{master_p['slug']}/"
        ebooks_section = f"""<section class="section" id="ebooks" aria-labelledby="ebooks-title">
  <div class="wrap">
    <div class="sec-head">
      <div><p class="eyebrow">Learn the craft</p><h2 id="ebooks-title">Starter Guide &amp; Masterclass</h2></div>
    </div>
    <p class="sec-note muted">Structured portrait learning for Procreate artists. Start free with the essentials, or step into the full 15-chapter masterclass.</p>
    <div class="ebooks-grid">
      <article class="ebook-card edu-start">
        <a class="ebook-cover" href="{s_u}" aria-label="{esc(starter['name'])}">
          <span class="ebook-frame"><img src="{asset_file(0, starter['slug'], s_card)}"{img_srcset(0, starter['slug'], s_im, "(min-width: 1200px) 566px, (min-width: 640px) calc((100vw - 68px) / 2), calc(100vw - 42px)")} width="{s_im.get('cardW') or 750}" height="{s_im.get('cardH') or 1000}" alt="{esc(starter['name'])}" loading="lazy" decoding="async"></span>
          <span class="ebook-flag flag-free">Free</span>
        </a>
        <div class="ebook-body">
          <p class="edu-level">Step 1 · Beginner · Free</p>
          <h3><a href="{s_u}">{esc(starter['name'])}</a></h3>
          <p class="edu-desc muted">{esc(starter.get('short') or "Start your first believable portrait this week — a free visual guide from blank canvas to structured head study.")}</p>
          <div class="ebook-foot">
            <p class="edu-meta">PDF eBook · free download</p>
            <span class="price price-free">Free</span>
            <a class="btn btn-gold btn-sm" href="{esc(starter['payhipUrl'])}" target="_blank" rel="noopener" {buy_attrs(starter, "ebooks")}>Get Free ↗</a>
            <a class="text-link" href="{s_u}">View guide →</a>
          </div>
          {next_step_link(starter, 0, "home_guide")}
        </div>
      </article>
      <article class="ebook-card edu-deep">
        <a class="ebook-cover" href="{m_u}" aria-label="{esc(master_p['name'])}">
          <span class="ebook-frame"><img src="{asset_file(0, master_p['slug'], m_card)}"{img_srcset(0, master_p['slug'], m_im, "(min-width: 1200px) 566px, (min-width: 640px) calc((100vw - 68px) / 2), calc(100vw - 42px)")} width="{m_im.get('cardW') or 750}" height="{m_im.get('cardH') or 1000}" alt="{esc(master_p['name'])}" loading="lazy" decoding="async"></span>
          <span class="ebook-flag flag-gold">15 chapters</span>
        </a>
        <div class="ebook-body">
          <p class="edu-level">Step 2 · 15 chapters · 107 pages</p>
          <h3><a href="{m_u}">{esc(master_p['name'])}</a></h3>
          <p class="edu-desc muted">{esc(master_p.get('short') or "From blank canvas to believable portrait — a repeatable workflow you can reuse on every portrait after.")}</p>
          <div class="ebook-foot">
            <p class="edu-meta">PDF eBook · 15 chapters</p>
            <span class="price">{esc(master_p['priceText'])}</span>
            <a class="btn btn-line btn-sm" href="{m_u}">View Masterclass</a>
          </div>
        </div>
      </article>
    </div>
  </div>
</section>
"""

    # ── Articles: pinned editorial order (product-adjacent guides first) ─
    _img_articles = [a for a in load_articles() if a.get("image")]
    _by_aslug = {a.get("slug"): a for a in _img_articles}
    _pinned = ("best-procreate-brushes-for-beginners",
               "best-procreate-brushes-for-line-art",
               "best-procreate-brushes-for-anime",
               "how-to-create-realistic-skin-in-procreate",
               "procreate-brush-settings-explained",
               "procreate-sweater-knit-pattern-tutorial")
    articles = [_by_aslug[s] for s in _pinned if s in _by_aslug]
    for a in _img_articles:  # safety net if a pinned slug ever gets renamed
        if len(articles) >= 6:
            break
        if a not in articles:
            articles.append(a)
    articles = articles[:6]
    def art_card(a, depth):
        ss = img_srcset(depth, a.get("_pslug", ""), a.get("_im") or {}, "(min-width: 1100px) 370px, (min-width: 700px) 45vw, 92vw")
        return f"""<a class="art-card" href="{rel(depth, 'blog/' + a['slug'] + '/')}">
      <img class="art-img" src="{a['image'] if is_abs(a['image']) else rel(depth, a['image'])}"{ss} width="{a.get('imgW',750)}" height="{a.get('imgH',500)}" alt="{esc(a['title'])}" loading="lazy" decoding="async">
      <div class="art-body"><span class="art-cat">{esc(a['category'])}</span>
      <h3>{esc(a['title'])}</h3>
      <p class="muted">{esc(a['description'])}</p>
      <span class="text-link">Read the guide →</span></div></a>"""
    art_cards = "".join(art_card(a, 0) for a in articles)

    home_faqs = [
        ("Which brush kit should a portrait beginner start with?",
         "The Portrait Mastery Kit ($8, 46 brushes + 4 paper textures) groups sketch, blending, hair, texture and finishing tools into one portrait workflow. For focused skin details, start with Portrait Skin Brushes for Procreate ($5, 19 pore, freckle and blending brushes). You can also practise first with the free Starter Guide PDF and 100 Free Fine Liner Brushes."),
        ("Should I start with a $5 specialist pack or a larger bundle?",
         "If you want to solve one specific step today—such as skin texture ($5), line art ($5, 43 brushes) or organic watercolor ($5, 80 brushes)—start with a $5 specialist pack. If you want multiple workflows together, compare the Ultimate Portrait Mastery Bundle ($15, 4 kits / 252+ assets) or the complete 2,000+ Master Library ($19)."),
        ("Do you have a free Procreate canvas size and print DPI calculator?",
         "Yes. Use our free Procreate Canvas Size & Layer Calculator to convert print inches, cm or mm into exact pixel dimensions at 300 DPI, or open the Greeting Card & Print Bleed Calculator for 5×7 and A2 holiday card dimensions with bleed."),
        ("What do I need to use DigiKitPro brush packs?",
         "Procreate brush packs (.brushset) require the Procreate app on an iPad. An Apple Pencil is recommended for pressure and tilt response. Each product page lists its exact file format, ZIP size and 4-step iPad installation instructions."),
        ("How do downloads, technical support and refunds work?",
         "Payhip handles secure checkout and digital delivery. Because digital files cannot be returned, all sales are final once downloaded—and if you ever run into a technical problem with a download or a file that will not import into Procreate, contact us and we will resolve it."),
    ]
    html_out = head(
        "DigiKitPro | Procreate Brushes for iPad Artists",
        "Explore Procreate portrait, skin and illustration brush packs for iPad artists, plus free guides and resources for learning at your own pace.",
        SITE_URL + "/", 0, schemas=schema_org_home() + schema_faq(home_faqs), ctx=page_ctx("home"),
        preload="assets/products/portrait-skin-brushes-procreate/portrait-skin-brushes-procreate.webp")
    html_out += header(0, active="index.html")
    html_out += f"""
<main id="main">
  <!-- HERO: short and commercial — one value proposition, two CTAs, ONE finished artwork -->
  <section class="hero">
    <div class="wrap hero-grid">
      <div class="hero-copy">
        <p class="eyebrow">Workflow-focused Procreate brush kits · From $5 · 4 Free Downloads</p>
        <h1>Paint Realistic Skin, Clean Line Art &amp; Textures in <em>Procreate</em></h1>
        <p class="hero-sub">Focused $5–$10 Procreate brush packs organized by workflow — 19 skin texture brushes, 43 line-art &amp; sketch tools, 80 organic watercolor brushes and 4 festive Christmas sets, plus 4 free starter downloads and free iPad canvas calculators.</p>
        <div class="hero-ctas">
          <a class="btn btn-gold btn-lg" href="products.html">Shop All Brushes</a>
          <a class="btn btn-line btn-lg" href="freebies.html">Try Free Brushes</a>
          <a class="btn btn-line btn-lg" href="products/portrait-skin-brushes-procreate/" data-dkp-event="homepage_product_detail_click" data-dkp-product-id="portrait-skin-brushes-procreate" data-dkp-surface="hero">Explore the $5 Skin Brush Kit</a>
        </div>
        <p class="hero-meta">✓ Procreate on iPad &nbsp;·&nbsp; ✓ Digital delivery via Payhip &nbsp;·&nbsp; ✓ Technical file issues resolved (<a href="refunds.html">policy</a>)</p>
        <div class="trend-pills-wrap" style="margin-top:1.25rem">
          <p class="trend-label">Jump straight to your workflow or free tool</p>
          <div class="trend-pills">
            <a class="trend-pill" href="products/essential-line-art-sketch-kit/">Line Art &amp; Sketch ($5)</a>
            <a class="trend-pill" href="products/organic-watercolor-80-brushes/">80 Watercolor Brushes ($5)</a>
            <a class="trend-pill" href="season/christmas/">Christmas Brushes ($5–$8)</a>
            <a class="trend-pill" href="bundles.html">Compare Bundles</a>
            <a class="trend-pill" href="tools/canvas-calculator/">Canvas Size Calculator</a>
            <a class="trend-pill" href="tools/card-print-calculator/">Card Print Bleed Calculator</a>
          </div>
        </div>
      </div>
      {hero_art}
    </div>
  </section>

  <!-- CHRISTMAS COLLECTION: special festive showcase, right after the hero -->
  {xmas_html}

  <!-- FEATURED PAID KITS: show the core offer first -->
  <section class="section" id="popular" aria-labelledby="pop-title">
    <div class="wrap">
      <div class="sec-head">
        <div><p class="eyebrow">Featured $5–$8 Procreate kits</p><h2 id="pop-title">Start With a Focused Brush Kit</h2></div>
        <a class="text-link" href="products.html">Browse all {len(PRODUCTS)} products →</a>
      </div>
      <p class="sec-note muted">Explore focused single-workflow Procreate sets: 19 skin texture &amp; pore brushes ($5), 43 line-art &amp; sketch brushes ($5), 80 organic watercolor brushes ($5) and the 46-brush Portrait Mastery Kit ($8).</p>
      {product_grid(popular, 0, classes="grid cards cards-4", dual_buy=True)}
    </div>
  </section>

  <!-- Illustrative portrait workflow, labelled honestly -->
  {before_after}

  <!-- SHOP BY WORKFLOW -->
  {craft_grid(0)}

  <!-- PROCREATE BUNDLES -->
  {bundle_ladder_section}

  <!-- MASTER LIBRARY FEATURE -->
  {flagship_band(0, bridge=True, ladder_href="#bundles", home=True)}

  <!-- FREE PROCREATE RESOURCES -->
  <section class="section" id="free" aria-labelledby="free-title">
    <div class="wrap">
      <div class="sec-head">
        <div><p class="eyebrow">Completely free</p><h2 id="free-title">Try DigiKitPro Before You Buy</h2></div>
        <a class="text-link" href="freebies.html">All freebies →</a>
      </div>
      <p class="sec-note muted">Practise with a free portrait guide, brushes and colour palettes. Each is useful on its own, whether or not you choose a paid kit later.</p>
      {product_grid(free_row, 0, free_direct=True, classes="grid cards cards-4")}
      <div class="sec-head" style="margin-top:2.5rem">
        <div><p class="eyebrow">Free interactive web utilities</p><h3>Free Procreate Canvas &amp; Print Calculators</h3></div>
        <a class="text-link" href="tools/">All free tools →</a>
      </div>
      <div class="grid arts-grid">
        <article class="card"><div class="card-body">
          <div class="card-top"><span class="card-cat">Free Web Utility</span><span class="badge badge-free">Free Tool</span></div>
          <h3 class="card-title"><a href="tools/canvas-calculator/">Procreate Canvas Size &amp; Layer Calculator</a></h3>
          <p class="card-short">Convert inches, cm or mm into exact Procreate pixel dimensions at 300 DPI, preview aspect ratio and estimate uncompressed layer memory.</p>
          <div class="card-foot"><span class="price price-free">Free</span><div class="card-actions"><a class="btn btn-gold btn-sm" href="tools/canvas-calculator/">Open Calculator →</a></div></div>
        </div></article>
        <article class="card"><div class="card-body">
          <div class="card-top"><span class="card-cat">Free Web Utility</span><span class="badge badge-free">Free Tool</span></div>
          <h3 class="card-title"><a href="tools/card-print-calculator/">Procreate Greeting Card &amp; Print Bleed Calculator</a></h3>
          <p class="card-short">Calculate exact 300 DPI Procreate canvas pixels with 0.125 in or 3 mm print bleed and safe lettering margins for 5×7, A2, A6 and KDP prints.</p>
          <div class="card-foot"><span class="price price-free">Free</span><div class="card-actions"><a class="btn btn-gold btn-sm" href="tools/card-print-calculator/">Open Calculator →</a></div></div>
        </div></article>
      </div>
    </div>
  </section>

  <!-- FREE GUIDE AND OPTIONAL MASTERCLASS -->
  {ebooks_section}

  <!-- LEARN PROCREATE: six guides -->
  <section class="section" id="articles" aria-labelledby="articles-title">
    <div class="wrap">
      <div class="sec-head">
        <div><p class="eyebrow">The blog</p><h2 id="articles-title">Learn Procreate. Create Better.</h2></div>
        <a class="text-link" href="blog.html">All {len(_img_articles)} articles →</a>
      </div>
      <div class="grid arts-grid">{art_cards}</div>
    </div>
  </section>

  <section class="section section-alt" id="home-faq" aria-labelledby="home-faq-title">
    <div class="wrap narrow">
      <div class="sec-head"><div><p class="eyebrow">Before you choose</p><h2 id="home-faq-title">A few useful answers</h2></div></div>
      <details class="faq-item"><summary>Which brush kit should a portrait beginner start with?</summary><div class="faq-body"><p>The <a href="products/portrait-mastery-kit-46-brushes/">Portrait Mastery Kit ($8)</a> groups 46 sketch, blending, hair, texture and finishing tools into one portrait workflow. For focused skin details, start with <a href="products/portrait-skin-brushes-procreate/">Portrait Skin Brushes ($5, 19 brushes)</a>. You can also practise first with the <a href="products/procreate-starter-guide-free-ebook/">free Starter Guide</a> and <a href="products/free-fine-liner-brushes-100/">100 Free Fine Liner Brushes</a>.</p></div></details>
      <details class="faq-item"><summary>Should I start with a $5 specialist pack or a larger bundle?</summary><div class="faq-body"><p>If you want to solve one specific step today—such as <a href="products/portrait-skin-brushes-procreate/">skin texture ($5)</a>, <a href="products/essential-line-art-sketch-kit/">line art ($5, 43 brushes)</a> or <a href="products/organic-watercolor-80-brushes/">organic watercolor ($5, 80 brushes)</a>—start with a $5 specialist pack. If you want multiple kits together, compare the <a href="products/ultimate-portrait-mastery-bundle/">Ultimate Portrait Mastery Bundle ($15, 252+ assets)</a> or the <a href="products/master-library-2000-brushes/">2,000+ Master Library ($19)</a>.</p></div></details>
      <details class="faq-item"><summary>Do you have a free Procreate canvas size and print DPI calculator?</summary><div class="faq-body"><p>Yes. Open the free <a href="tools/canvas-calculator/">Procreate Canvas Size &amp; Layer Calculator</a> to convert inches, cm or mm into exact pixel dimensions at 300 DPI, or use the <a href="tools/card-print-calculator/">Greeting Card &amp; Print Bleed Calculator</a> for 5×7 and A2 card dimensions with bleed.</p></div></details>
      <details class="faq-item"><summary>What do I need to use DigiKitPro brush packs?</summary><div class="faq-body"><p>Procreate brush packs (<code>.brushset</code>) require the Procreate app on an iPad. An Apple Pencil is recommended for pressure and tilt response. Check each product page for its exact file format, ZIP size and <a href="blog/how-to-install-procreate-brushes/">4-step installation guide</a>.</p></div></details>
      <details class="faq-item"><summary>How do downloads, technical support and refunds work?</summary><div class="faq-body"><p>Payhip handles secure checkout and digital delivery. Because digital files cannot be returned, all sales are final once downloaded—and if you ever run into a technical problem with a download or a file that will not import into Procreate, <a href="contact.html">contact us</a> and we will resolve it. See the <a href="refunds.html">refund &amp; support policy</a>.</p></div></details>
    </div>
  </section>

  {newsletter(0)}

</main>
"""
    html_out += footer(0)
    write("index.html", html_out)

# ───────────────────── THANK-YOU PAGE (post-signup delivery) ─────────────
# Moved here from tools/pages_finder.py on 2026-09-18 when the Brush Finder
# was removed: this page is the free-download delivery page for every email
# capture on the site (the newsletter's `_next`), not finder logic. Its two
# jobs, in this order: DELIVER the promised free files, then make ONE
# starter offer and show the flagship. Never more than one ask per level.

def _compat(p):
    """Compatibility statement, derived from the product's own requirement
    text so we never claim support that is not in the data."""
    hay = " ".join((p.get("requirements") or []) + (p.get("technical") or [])
                   + [p.get("category", ""), p.get("short", "")]).lower()
    if "goodnotes" in hay or "notability" in hay:
        return "GoodNotes, Notability & compatible PDF note apps"
    if "canva" in hay:
        return "Canva (editable templates)"
    if "procreate" in hay or "ipad" in hay:
        return "Procreate on iPad (Procreate 5 or newer)"
    if p.get("category") in ("Other", "Guides & eBooks"):
        return "See the requirements on the product page"
    return "Procreate on iPad"


def build_thanks():
    """Useful follow-up page, not a claim that a Payhip download completed.

    All choices work without JS. With a valid ?lead=slug the matching section
    is shown first and the other suggestions are hidden; unknown input is never
    interpolated into a selector or page HTML. Payhip does not automatically
    redirect here in the current configuration.
    """
    depth = 0
    journeys = [BY_SLUG[slug] for slug in FREE_JOURNEYS if slug in BY_SLUG and BY_SLUG[slug].get("free")]
    sections = "\n".join(free_next_step(p, depth, delivery=True) for p in journeys)
    starter_slugs = [
        "portrait-skin-brushes-procreate",
        "essential-line-art-sketch-kit",
        "organic-watercolor-80-brushes",
        "christmas-sweater-knit-pattern-brushes",
    ]
    starter_kits = [BY_SLUG[s] for s in starter_slugs if s in BY_SLUG]
    starter_grid = product_grid(starter_kits, depth)
    html_out = head(
        "Your Free Resource & Next Steps | DigiKitPro",
        "Practice ideas for your free Procreate resource and optional companion brushes.",
        SITE_URL + "/thank-you.html", depth,
        schemas=schema_breadcrumb([("Home", "/"), ("Free resource next steps", "/thank-you.html")]),
        ctx=page_ctx("thankyou"),
        robots="noindex, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1")
    html_out += header(depth)
    html_out += f"""
<main id="main">
  <section class="page-head thanks-head"><div class="wrap">
    <p class="eyebrow">Your free resources</p>
    <h1>Make your next practice session count</h1>
    <p class="lead">Choose a resource below for a simple exercise and a relevant, optional paid companion. If you have not downloaded it yet, the free Payhip link is here too.</p>
    <p class="muted">No purchase is required. Payhip handles downloads and may ask for delivery details.</p>
  </div></section>
  <div class="wrap journey-list">{sections}</div>
  <section class="section section-alt" aria-labelledby="thanks-starters-title">
    <div class="wrap">
      <div class="sec-head">
        <div>
          <p class="eyebrow">Optional $5 specialist packs</p>
          <h2 id="thanks-starters-title">Popular $5 Kits to Explore When You Are Ready</h2>
          <p class="muted">Focused single-workflow Procreate packs for portrait skin, line art, organic watercolor and holiday patterns.</p>
        </div>
        <a class="text-link" href="products.html">Browse all kits →</a>
      </div>
      {starter_grid}
    </div>
  </section>
  <section class="section"><div class="wrap narrow">
    <h2>Keep learning &amp; exploring</h2>
    <p><a href="freebies.html">See all free resources →</a></p>
    <p><a href="tools/canvas-calculator/">Procreate Canvas Size &amp; Layer Calculator (Free Tool) →</a></p>
    <p><a href="tools/card-print-calculator/">Procreate Greeting Card &amp; Print Bleed Calculator (Free Tool) →</a></p>
    <p><a href="blog/how-to-install-procreate-brushes/">How to install Procreate brushes →</a></p>
    <p><a href="blog/how-to-create-realistic-skin-in-procreate/">How to paint realistic skin in Procreate →</a></p>
    <p><a href="blog/procreate-portrait-workflow/">The portrait workflow →</a></p>
  </div></section>
</main>
"""
    html_out += footer(depth)
    html_out = html_out.replace("</body>", """<script>
(function(){
  try {
    var lead = new URLSearchParams(location.search).get('lead');
    if (!lead) return;
    var cards = Array.prototype.slice.call(document.querySelectorAll('[data-journey]'));
    var match = cards.filter(function(card){ return card.getAttribute('data-journey') === lead; })[0];
    if (!match) return;
    cards.forEach(function(card){ card.hidden = card !== match; });
  } catch (e) { /* All suggestions remain visible without JS. */ }
})();
</script>
</body>""", 1)
    write("thank-you.html", html_out)

# ─────────────────────────── PRODUCTS INDEX ───────────────────────────
def build_products():
    counts = {}
    for p in PRODUCTS: counts[p["category"]] = counts.get(p["category"], 0) + 1
    # Owner decision (2026-09-13): planners, journals, templates and the travel
    # guide stay mixed into the single catalog. No separate filter, no separate
    # page, no note calling them out. The __procreate / __lifestyle filters are
    # still supported by js/main.js and cards still carry data-line, so adding
    # the chips back later is a one-line change here - nothing is hard to undo.
    featured_count = sum(1 for p in PRODUCTS if p.get("featured") or p.get("badge"))
    n_flagship = sum(1 for p in PRODUCTS if tier_of(p) == "flagship")
    chips = f'<button class="chip active" type="button" data-filter="all">All ({len(PRODUCTS)})</button>'
    chips += f'<button class="chip" type="button" data-filter="__featured">Featured ({featured_count})</button>'
    chips += f'<button class="chip" type="button" data-filter="__under10">Under $10 ({sum(1 for p in PRODUCTS if not p["free"] and p.get("price", 0) < 10)})</button>'
    chips += f'<button class="chip" type="button" data-filter="__starter">Starter Kits ({sum(1 for p in PRODUCTS if tier_of(p) == "entry")})</button>'
    chips += f'<button class="chip" type="button" data-filter="__bundles">Bundles ({sum(1 for p in PRODUCTS if tier_of(p) == "bundle")})</button>'
    if n_flagship:
        chips += f'<button class="chip chip-gold" type="button" data-filter="__flagship">Complete Libraries ({n_flagship})</button>'
    chips += f'<button class="chip chip-free" type="button" data-filter="__free">Free ({sum(1 for p in PRODUCTS if p["free"])})</button>'
    for c in CATEGORIES:
        if counts.get(c):
            chips += f'<button class="chip" type="button" data-filter="{esc(c)}" id="{ "cat-"+c.replace(" ","%20") }">{esc(c)} ({counts[c]})</button>'

    # VALUE LADDER ORDER. Was: free first, then "featured", then alphabetical —
    # which put 28 identically-priced $5 packs in one undifferentiated wall and
    # buried the flagship. Now: free (Level 1) → flagship (Level 4) → bundles
    # (Level 3) → specialist packs (Level 2) → education (Level 5) → everything
    # else, each group ordered by editorial priority then price. Same products,
    # nothing hidden, nothing removed — just an order that answers "what first?".
    _tier_rank = {t: i for i, t in enumerate(TIER_ORDER)}
    _group_rank = {"entry": 0, "bundle": 1, "flagship": 2, "education": 3, "free": 4}
    ordered = sorted(PRODUCTS, key=lambda p: (
        4 if p.get("free") else _group_rank.get(tier_of(p), 9),
        -(disc(p["slug"]).get("priority") or 0),
        -(p.get("featured") or 0),
        p.get("price") or 0,
        p["name"]))
    html_out = head("All Procreate Brushes & Digital Art Tools | DigiKitPro",
        f"Browse the complete DigiKitPro catalog: {len(PRODUCTS)} Procreate brush kits, bundles, palettes and digital resources, filter by category.",
        SITE_URL + "/products.html", 0, ctx=page_ctx("catalog"),
        schemas=schema_breadcrumb([("Home","/"),("Products","/products.html")]) + schema_itemlist(PRODUCTS))
    html_out += header(0, active="products.html")
    html_out += f"""
<main id="main">
  {page_head(0, "The complete catalog", "Every Brush. Every Kit. One Store.", 
    f"Explore all {len(PRODUCTS)} digital products: Procreate brushes, learning resources and other creative tools. Featured specialist kits appear first; free resources remain available throughout the catalog.",
    [("Products","products.html")])}
  {trust_band(0)}
  <section class="section">
    <div class="wrap">
      <p class="catalog-cta">Browse every kit — <a href="products.html">filter by category to find your workflow →</a></p>
      {trend_topics()}
      <div class="filter-bar" role="toolbar" aria-label="Filter products by category">{chips}</div>
      {product_grid(ordered, 0, eager_first=4)}
      <p class="muted empty-note" data-empty-note hidden>No products match this filter yet, try another category.</p>
    </div>
  </section>
  {newsletter(0)}
</main>
"""
    html_out += footer(0)
    write("products.html", html_out)

# ─────────────────────────── FREEBIES ───────────────────────────
def build_freebies():
    starter_slugs = [
        "portrait-skin-brushes-procreate",
        "essential-line-art-sketch-kit",
        "organic-watercolor-80-brushes",
        "christmas-sweater-knit-pattern-brushes",
    ]
    starter_kits = [BY_SLUG[s] for s in starter_slugs if s in BY_SLUG]
    starter_grid = product_grid(starter_kits, 0)
    html_out = head("Free Procreate Brushes | DigiKitPro",
        "Explore free Procreate resources: 100 fine liner brushes, 20+ chalk brushes, a 1,200-swatch color vault and a portrait starter guide.",
        SITE_URL + "/freebies.html", 0, ctx=page_ctx("freebies"),
        schemas=schema_breadcrumb([("Home","/"),("Free Brushes","/freebies.html")]))
    html_out += header(0, active="freebies.html")
    html_out += f"""
<main id="main">
  {page_head(0, "Free resources", "Free Procreate Brushes & Assets",
    "Explore free brushes, color palettes and a portrait guide. Each digital resource is available through Payhip.",
    [("Free Brushes","freebies.html")])}
  {freebie_download_row(0)}
  {freebie_gate(0, source="freebies")}
  <section class="section"><div class="wrap narrow">
    <h2>Why we give professional tools away</h2>
    <p>These free resources are here to help you practise, whether you choose a paid product or not. The guide is a PDF, the colour vault contains palettes, and the brush sets import into Procreate. Explore the <a href="products.html">full catalog</a> whenever you need a different tool.</p>
    <p>New here? Start with the <a href="products/free-fine-liner-brushes-100/">100-brush Fine Liner set</a>, then grab the <a href="products/free-color-vault-1200-swatches/">1,200-swatch Color Vault</a> so you never stall on color again.</p>
  </div></section>
  <section class="section section-alt" aria-labelledby="freebies-starters-title">
    <div class="wrap">
      <div class="sec-head">
        <div>
          <p class="eyebrow">Keep exploring · Optional $5 upgrades</p>
          <h2 id="freebies-starters-title">Popular $5 Specialist Kits to Pair With Your Freebies</h2>
          <p class="muted">Once you test the free files on your iPad, explore focused $5 Procreate sets for portrait skin, line art, organic watercolor and holiday patterns.</p>
        </div>
        <a class="text-link" href="products.html">View all 54 kits →</a>
      </div>
      {starter_grid}
    </div>
  </section>
  <section class="section" aria-labelledby="freebies-learn-title">
    <div class="wrap">
      <div class="sec-head">
        <div>
          <p class="eyebrow">Free calculators &amp; step-by-step tutorials</p>
          <h2 id="freebies-learn-title">Practice With Free Tools &amp; Procreate Guides</h2>
        </div>
        <a class="text-link" href="blog.html">All tutorials →</a>
      </div>
      <div class="grid grid-3">
        <article class="card"><div class="card-body">
          <div class="card-top"><span class="card-cat">Free Web Utility</span></div>
          <h3 class="card-title"><a href="tools/canvas-calculator/">Procreate Canvas Size &amp; Layer Calculator</a></h3>
          <p class="card-desc">Convert inches or mm to pixels at 300 DPI and estimate layer memory before creating your canvas.</p>
          <div class="card-foot"><span class="price price-free">Free Tool</span><div class="card-actions"><a class="btn btn-gold btn-sm" href="tools/canvas-calculator/">Open Calculator</a></div></div>
        </div></article>
        <article class="card"><div class="card-body">
          <div class="card-top"><span class="card-cat">Free Web Utility</span></div>
          <h3 class="card-title"><a href="tools/card-print-calculator/">Greeting Card &amp; Print Bleed Calculator</a></h3>
          <p class="card-desc">Calculate exact 300 DPI Procreate dimensions with 0.125 in or 3 mm print bleed and safe lettering zones.</p>
          <div class="card-foot"><span class="price price-free">Free Tool</span><div class="card-actions"><a class="btn btn-gold btn-sm" href="tools/card-print-calculator/">Open Calculator</a></div></div>
        </div></article>
        <article class="card"><div class="card-body">
          <div class="card-top"><span class="card-cat">Step-by-Step Guide</span></div>
          <h3 class="card-title"><a href="blog/how-to-install-procreate-brushes/">How to Install Procreate Brushes (.brushset &amp; ZIP)</a></h3>
          <p class="card-desc">Follow the 4-step iPad Files walkthrough to unzip and import your free .brushset and .swatches downloads.</p>
          <div class="card-foot"><span class="price price-free">Free Guide</span><div class="card-actions"><a class="btn btn-line btn-sm" href="blog/how-to-install-procreate-brushes/">Read Guide</a></div></div>
        </div></article>
      </div>
      {trend_topics()}
    </div>
  </section>
</main>
"""
    html_out += footer(0)
    write("freebies.html", html_out)

# ─────────────────────────── BUNDLES ───────────────────────────
def build_bundles():
    bundles = [p for p in PRODUCTS if p["category"] == "Bundles"]
    order = ["master-library-2000-brushes", "procreate-mega-bundle-650", "master-vault-1000-brushes",
             "ultimate-portrait-mastery-bundle", "brush-palette-bundle-160", "christmas-brushes-bundle"]
    bundles.sort(key=lambda p: order.index(p["slug"]) if p["slug"] in order else 99)
    tiles = ""
    for p in bundles:
        im = p["images"]
        rows = ""
        if p.get("bundleContents"):
            for b in p["bundleContents"]:
                rows += f"<li><span>{esc(b['name'])}</span><span class=\"muted\">{esc(b['count'])}</span></li>"
            rows = f'<ul class="bundle-list">{rows}</ul>'
        if p.get("id") != "G2N8m" and p.get("slug") != "master-library-2000-brushes" and p.get("payhipUrl") != "https://payhip.com/b/G2N8m":
            buy_payhip = f'\n      <a class="text-link" href="{p["payhipUrl"]}" target="_blank" rel="noopener" {buy_attrs(p, "bundles-page")}>Buy on Payhip ↗</a>'
        else:
            buy_payhip = ""
        tiles += f"""<article class="bundle-panel">
  <div class="bundle-media"{pin_attrs(p)}>
    <img src="{asset_file(0, p['slug'], im.get('main',''))}" width="{im.get('fullW') or 1200}" height="{im.get('fullH') or 800}" alt="{esc(p['name'])}" loading="lazy" decoding="async">{pin_button(p)}
  </div>
  <div class="bundle-body">
    <span class="badge">{esc(badge_text(p) or 'Bundle')}</span>
    <h2>{esc(p['name'])}</h2>
    <p class="lead-sm">{esc(p['short'])}</p>
    {rows}
    <div class="bundle-cta">
      <span class="price price-lg">{p['priceText']}</span>
      <a class="btn btn-gold" href="products/{p['slug']}/">View Product</a>{buy_payhip}
    </div>
    {trust_bridge(0)}
  </div>
</article>"""
    html_out = head("Procreate Bundles | DigiKitPro",
        "High-value Procreate bundles: complete brush libraries, portrait workflow bundles and seasonal packs, up to 2,000+ brushes in one download.",
        SITE_URL + "/bundles.html", 0, ctx=page_ctx("bundles"),
        schemas=schema_breadcrumb([("Home","/"),("Bundles","/bundles.html")]))
    html_out += header(0, active="bundles.html")
    html_out += f"""
<main id="main">
  {page_head(0, "Best value", "Procreate Bundles",
    "Compare brush bundles by their contents, workflows and current prices before choosing the right collection.",
    [("Bundles","bundles.html")])}
  <section class="section"><div class="wrap">
    <p style="margin-bottom:1.75rem"><a class="text-link" href="guides/procreate-bundles-compared/">Compare every bundle side by side →</a></p>
  </div><div class="wrap bundle-stack">{tiles}</div></section>
  {newsletter(0)}
</main>
"""
    html_out += footer(0)
    write("bundles.html", html_out)
