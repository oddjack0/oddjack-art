#!/usr/bin/env python3
"""Regenerate sitemap.xml by walking all index.html files.

Priority policy (Improvement Option #17, 2026-12-31 — hub SEO
consolidation): depth where the signal is. Enriched current-lane pages
(seo-enriched.json, written by enrich_seo.py / appended by
build_daily.py) get 0.9; off-lane niches (Halloween, Christmas/Gothmas,
pickleball-era, legacy niche/guide sections) are demoted to 0.3–0.5
with monthly changefreq. Nothing is removed — breadth stays, only
priority moves. Idempotent; preserves prior lastmod values, using the
manifest enrichment date for enriched pages.
"""
import json, os, re
import xml.dom.minidom
from datetime import date

BASE = "https://oddjack0.github.io/oddjack-art"
ROOT = os.path.dirname(os.path.abspath(__file__))
TODAY = date.today().isoformat()

# keep old lastmod values where the URL existed
old = {}
if os.path.exists(os.path.join(ROOT, "sitemap.xml")):
    txt = open(os.path.join(ROOT, "sitemap.xml")).read()
    for m in re.finditer(r"<url><loc>([^<]+)</loc><lastmod>([^<]+)</lastmod>", txt):
        old[m.group(1)] = m.group(2)

enriched = {}  # url -> enriched date
manifest_path = os.path.join(ROOT, "seo-enriched.json")
if os.path.exists(manifest_path):
    for row in json.load(open(manifest_path)).get("pages", []):
        enriched[row["url"]] = row.get("enriched", TODAY)

urls = []
for dirpath, _dn, fn in sorted(os.walk(ROOT)):
    if "index.html" not in fn:
        continue
    rel = os.path.relpath(dirpath, ROOT)
    path = "" if rel == "." else rel.replace(os.sep, "/") + "/"
    urls.append(BASE + "/" + path)

OFF_LANE = ("halloween", "christmas", "gothmas", "pickleball")


def priority(url):
    p = url.replace(BASE + "/", "").rstrip("/")
    if not p:
        return "1.0"
    if url in enriched:
        return "0.9"
    if p in ("daily", "bundles"):
        return "0.9"
    if p == "bundles/23-deadpan-valentine-card-10-pack":
        return "0.9"
    if p == "calendars":
        return "0.8"
    # Off-lane demotion: seasonal/pickleball-era and legacy sections.
    if any(w in p for w in OFF_LANE):
        return "0.3"
    if p.startswith(("niches", "guides", "morbid-quotes", "packs",
                     "cat-wallpapers", "printable-wall-art", "sticker-art",
                     "halloween")):
        return "0.5" if "/" not in p else "0.4"
    if p.startswith("bundles/"):
        return "0.6"
    if p.startswith("calendars/"):
        return "0.7"
    if p.startswith("daily/"):
        return "0.6"
    depth = p.count("/") + 1
    return "0.8" if depth == 1 else "0.7"


def changefreq(url):
    return "monthly" if float(priority(url)) <= 0.5 else "weekly"


lines = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for u in urls:
    lm = enriched.get(u) or old.get(u, TODAY)
    lines.append(f"  <url><loc>{u}</loc><lastmod>{lm}</lastmod>"
                 f"<changefreq>{changefreq(u)}</changefreq>"
                 f"<priority>{priority(u)}</priority></url>")
lines.append("</urlset>")
with open(os.path.join(ROOT, "sitemap.xml"), "w") as f:
    f.write("\n".join(lines) + "\n")

# verify: all previously-listed URLs still present
missing = [u for u in old if u not in set(urls)]
print(f"before={len(old)} after={len(urls)} missing={len(missing)} "
      f"enriched@0.9={sum(1 for u in urls if u in enriched)}")
if missing:
    print("MISSING:", missing[:10])
xml.dom.minidom.parse(os.path.join(ROOT, "sitemap.xml"))
print("sitemap.xml is valid XML")
