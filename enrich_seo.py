#!/usr/bin/env python3
"""Retroactive SEO enrichment of the top-50 current-lane hub pages.

Improvement Option #17 (2026-12-31): "Hub SEO consolidation: enrich top
50, demote off-lane." Selection: most recent current-lane daily design
pages first (Valentine pet deadpan / frog & goblincore / astrology &
moon cat), skipping off-lane pages (pickleball, Halloween, Christmas…).
On 2026-12-31 that is Dec 13–31 minus 7 pickleball pages = exactly 50
(12 Valentine, 19 frog, 19 astrology); no bundle pages needed.

Per page: long-tail <title>/og:title, rewritten meta description,
Product+FAQPage+BreadcrumbList JSON-LD (replacing the old bare Product
block), and a visible About/Details/Questions/internal-links section.
Idempotent: the section lives between seo-enrichment markers and is
replaced wholesale on re-run; title/schema rewrites are deterministic.

Also demotes Halloween from the site nav (identical nav on 575 pages;
replaced with the $16 Bundles link) — homepage hero untouched, no page
deleted or hidden. Writes seo-enriched.json (read by regen-sitemap.py
for priority) and prints a summary. Run regen-sitemap.py afterwards.
"""
import glob, html, json, os, re, sys
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import seo

REPO = os.path.dirname(os.path.abspath(__file__))
DES = "/home/hatch/workspace/redbubble/designs/daily"
TOP_N = 50
TODAY = date.today().isoformat()


def slugify(title):
    s = re.sub(r"['\u2019]", "", title.lower())
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def load_metadata():
    """slug -> metadata.json dict, for every daily design on disk."""
    out = {}
    for f in glob.glob(os.path.join(DES, "*", "[123]", "metadata.json")):
        m = json.load(open(f))
        day = f.split(os.sep)[-3]
        out[f"{day}-{slugify(m['title'])}"] = m
    return out


def parse_page(slug):
    path = os.path.join(REPO, "daily", slug, "index.html")
    t = open(path).read()
    h1 = re.search(r"<h1>(.*?)</h1>", t, re.S).group(1)
    kofi = re.search(r'href="(https://ko-fi\.com/s/[^"]+)"', t)
    rb = re.search(r'href="(https://www\.redbubble\.com/shop/ap/[^"]+)"', t)
    img = re.search(r'property="og:image" content="([^"]+)"', t)
    tags = re.search(r'<p class="tags">Tags: (.*?)</p>', t, re.S)
    return {
        "path": path, "html": t,
        "title": html.unescape(h1),
        "kofi": kofi.group(1) if kofi else None,
        "rb": rb.group(1) if rb else None,
        "img_url": img.group(1) if img else "",
        "tags": [x.strip() for x in html.unescape(tags.group(1)).split(",")] if tags else [],
    }


def select(meta):
    slugs = sorted((os.path.basename(os.path.dirname(p))
                    for p in glob.glob(os.path.join(REPO, "daily", "20*", "index.html"))),
                   reverse=True)
    chosen, skipped_offlane = [], 0
    for slug in slugs:
        if len(chosen) >= TOP_N:
            break
        m = meta.get(slug, {})
        page = parse_page(slug)
        lane = seo.classify(page["title"], page["tags"], m.get("lane", ""))
        if lane == "other":
            skipped_offlane += 1
            continue
        chosen.append((slug, lane, page, m))
    return chosen, skipped_offlane


def enrich_one(slug, lane, page, m, related):
    d = {
        "slug": slug, "title": page["title"], "lane": lane,
        "description": m.get("description", ""),
        "tags": m.get("tags") or page["tags"],
        "kofi": page["kofi"], "rb": page["rb"], "img_url": page["img_url"],
        "page_url": f"{seo.SITE}/daily/{slug}/",
        "date": slug[:10],
    }
    if not d["description"]:
        desc = re.search(r'<p>([^<]{40,})</p>\s*<p class="tags">', page["html"])
        d["description"] = html.unescape(desc.group(1)) if desc else page["title"]
    t = page["html"]
    new_title = seo.esc(seo.seo_title(d["title"], d["tags"], lane))
    t = re.sub(r"<title>.*?</title>", f"<title>{new_title}</title>", t, count=1, flags=re.S)
    t = re.sub(r'(<meta property="og:title" content=")[^"]*(")',
               lambda mm: mm.group(1) + new_title + mm.group(2), t, count=1)
    new_desc = seo.esc(seo.meta_description(d["description"], d["title"], d["tags"], lane))
    t = re.sub(r'(<meta name="description" content=")[^"]*(")',
               lambda mm: mm.group(1) + new_desc + mm.group(2), t, count=1)
    t = re.sub(r'(<meta property="og:description" content=")[^"]*(")',
               lambda mm: mm.group(1) + new_desc + mm.group(2), t, count=1)
    # Replace the old bare Product JSON-LD (first ld+json block) with the @graph.
    t, n = re.subn(r'<script type="application/ld\+json">.*?</script>',
                   lambda mm: seo.jsonld(d), t, count=1, flags=re.S)
    assert n == 1, f"no JSON-LD replaced on {slug}"
    section = seo.enrichment_html(d, related)
    if "<!-- seo-enrichment:start -->" in t:
        t = re.sub(r"<!-- seo-enrichment:start -->.*?<!-- seo-enrichment:end -->",
                   lambda mm: section, t, count=1, flags=re.S)
    else:
        assert "<h2>More daily drops</h2>" in t, slug
        t = t.replace("<h2>More daily drops</h2>",
                      section + "\n<h2>More daily drops</h2>", 1)
    with open(page["path"], "w") as f:
        f.write(t)
    return d


def demote_nav():
    """Halloween out of the nav, $16 Bundles in. Nav-only; hero untouched."""
    old = f'<a href="{seo.SITE}/halloween/">Halloween</a>'
    new = f'<a href="{seo.SITE}/bundles/">Bundles</a>'
    changed = 0
    for path in glob.glob(os.path.join(REPO, "**", "index.html"), recursive=True):
        t = open(path, errors="ignore").read()
        m = re.search(r"<nav>.*?</nav>", t, re.S)
        if not m or old not in m.group(0):
            continue
        nav = m.group(0).replace(old, new, 1)
        with open(path, "w") as f:
            f.write(t[:m.start()] + nav + t[m.end():])
        changed += 1
    return changed


def main():
    meta = load_metadata()
    chosen, skipped = select(meta)
    assert len(chosen) == TOP_N, len(chosen)
    by_lane = {}
    for slug, lane, _p, _m in chosen:
        by_lane.setdefault(lane, []).append(slug)
    titles = {slug: page["title"] for slug, _l, page, _m in chosen}
    manifest = []
    for slug, lane, page, m in chosen:
        siblings = [s for s in by_lane[lane] if s != slug]
        i = by_lane[lane].index(slug)
        related = [{"slug": siblings[(i + k) % len(siblings)],
                    "title": titles[siblings[(i + k) % len(siblings)]]}
                   for k in range(4)]
        d = enrich_one(slug, lane, page, m, related)
        manifest.append({"slug": slug, "url": d["page_url"], "lane": lane,
                         "title": d["title"], "enriched": TODAY})
    manifest.sort(key=lambda r: r["slug"], reverse=True)
    with open(os.path.join(REPO, "seo-enriched.json"), "w") as f:
        json.dump({"generated": TODAY,
                   "selection": "Most recent current-lane daily design pages "
                                "(Valentine/frog/astrology), off-lane skipped; "
                                "top 50. See enrich_seo.py.",
                   "pages": manifest}, f, indent=2)
        f.write("\n")
    nav_changed = demote_nav()
    from collections import Counter
    print("enriched", len(manifest), dict(Counter(r["lane"] for r in manifest)))
    print("off-lane pages skipped during selection:", skipped)
    print("date range:", manifest[-1]["slug"][:10], "to", manifest[0]["slug"][:10])
    print("nav demoted (Halloween -> Bundles) on", nav_changed, "pages")


if __name__ == "__main__":
    main()
