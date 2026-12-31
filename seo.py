#!/usr/bin/env python3
"""Shared SEO enrichment for Odd-jack hub design pages.

Used by build_daily.py (new daily pages) and enrich_seo.py (retroactive
enrichment of the top-50 current-lane pages, Improvement Option #17,
2026-12-31). Everything here is derived from the page's own existing
title / description / tags / links — no invented specs, formats,
dimensions, ratings, or prices. Prices stated are only the ones already
on the page (Ko-fi single design $2 fixed; Redbubble merch is priced on
Redbubble and no price is stated for it here).
"""
import hashlib, html, json, re

SITE = "https://oddjack0.github.io/oddjack-art"
SIGNS = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo", "Libra",
         "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
LANE_LABEL = {
    "valentine": "Valentine pet deadpan",
    "frog": "Frog & goblincore",
    "astrology": "Astrology & moon cat",
    "other": "Daily drops",
}
OFF_LANE_WORDS = ("pickleball", "halloween", "christmas", "gothmas",
                  "thanksgiving", "turkey", "easter", "st-patrick")


def esc(s):
    return html.escape(str(s), quote=True)


def classify(title, tags, lane_hint=""):
    """Current-lane classification from metadata lane hint, else title/tags."""
    hint = (lane_hint or "").lower()
    if "valentine" in hint:
        return "valentine"
    if "frog" in hint or "goblincore" in hint:
        return "frog"
    if "astrology" in hint or "zodiac" in hint or "moon cat" in hint:
        return "astrology"
    text = (title + " " + " ".join(tags)).lower()
    if any(w in text for w in OFF_LANE_WORDS):
        return "other"
    if "frog" in text:
        return "frog"
    if any(s.lower() in text for s in SIGNS) or "zodiac" in text or \
            "horoscope" in text or "moon cat" in text or "astrology" in text:
        return "astrology"
    if "valentine" in text or "love letter" in text or "dark romance" in text:
        return "valentine"
    return "other"


def _sign_in(title, tags):
    text = title + " " + " ".join(tags)
    for s in SIGNS:
        if re.search(r"\b" + s + r"\b", text, re.I):
            return s
    return None


def longtail_phrase(title, tags, lane):
    """Buyer-intent search phrase derived from this design's own metadata."""
    text = (title + " " + " ".join(tags)).lower()
    if lane == "astrology":
        sign = _sign_in(title, tags)
        if sign:
            return f"Funny {sign} Gift for Astrology & Cat Lovers"
        return "Moon Cat Astrology Gift for Cat Lovers"
    if lane == "frog":
        if any(w in text for w in ("book", "reading", "reader", "library")):
            return "Funny Frog Gift for Book Lovers"
        if any(w in text for w in ("cottagecore", "goblincore", "mushroom")):
            return "Cottagecore Frog Art Gift"
        return "Funny Frog Gift for Cottagecore Lovers"
    if lane == "valentine":
        if any(w in text for w in ("pug", "dachshund", "dog")):
            return "Funny Anti-Valentine Gift for Dog Lovers"
        if any(w in text for w in ("reader", "book club", "dark romance")):
            return "Dark Romance Valentine Gift for Cat & Book Lovers"
        if any(w in text for w in ("gothic", "haunted", "witchy")):
            return "Gothic Valentine Gift for Cat Lovers"
        return "Funny Valentine Gift for Cat Lovers"
    return "Original Art Gift by Odd-jack"


def seo_title(title, tags, lane):
    phrase = longtail_phrase(title, tags, lane)
    full = f"{title} | {phrase} — $2 Download | Odd-jack"
    if len(full) > 118:
        full = f"{title} | {phrase} | Odd-jack"
    return full


def meta_description(description, title, tags, lane):
    base = description.strip()
    if len(base) > 118:
        base = base[:115].rsplit(" ", 1)[0] + "…"
    return f"{base} {longtail_phrase(title, tags, lane)} — $2 download on Ko-fi, merch on Redbubble."


def _subject_phrase(subject):
    """Title-case subject -> sentence-case, keeping zodiac signs proper."""
    words = []
    for w in subject.split():
        words.append(w if w.strip(".,") in SIGNS or w == "I" else w.lower())
    return " ".join(words)


def _variant(slug, n):
    return int(hashlib.md5(slug.encode()).hexdigest(), 16) % n


def _slogan_and_subject(title):
    if ": " in title:
        slogan, subject = title.split(": ", 1)
        return slogan, subject
    return title, title


def _lane_sentence(lane, title, tags):
    text = (title + " " + " ".join(tags)).lower()
    if lane == "valentine":
        if any(w in text for w in ("dark romance", "gothic", "haunted")):
            return ("It sits in Odd-jack's dark-romance Valentine run: "
                    "affection, but delivered with a glare and zero small talk.")
        return ("It sits in Odd-jack's anti-Valentine run, for people who "
                "would rather be honest about February than sentimental about it.")
    if lane == "frog":
        if any(w in text for w in ("book", "reading", "reader", "library")):
            return ("It is part of the bookish-frog corner of the shop, where "
                    "the pond runs on chapters, tea, and being left alone.")
        if any(w in text for w in ("pond", "swamp", "lily", "reeds")):
            return ("It comes from the swamp-register frog series: mossy, "
                    "unbothered, and quietly judging everyone from the lily pad.")
        return ("It is part of Odd-jack's frog and goblincore line — small "
                "pond creature, large opinions, cottagecore setting.")
    if lane == "astrology":
        sign = _sign_in(title, tags)
        if sign:
            return (f"It belongs to the {sign} run of the astrology cat series, "
                    f"where each sign gets the cat it deserves.")
        return ("It belongs to the moon-cat astrology series, where the "
                "stars are consulted and then ignored by a cat.")
    return "It is one of Odd-jack's daily-drop originals."


def unique_copy(d):
    """Two paragraphs built from this page's slogan, subject, tags, lane."""
    title, tags, lane = d["title"], d["tags"], d["lane"]
    slogan, subject = _slogan_and_subject(title)
    top = tags[:3]
    tag_phrase = ", ".join(top[:-1]) + f" or {top[-1]}" if len(top) > 1 else (top[0] if top else "original art")
    v = _variant(d["slug"], 3)
    if v == 0:
        p1 = (f"“{slogan}” is the whole pitch, and {_subject_phrase(subject)} "
              f"is how it lands. {_lane_sentence(lane, title, tags)}")
    elif v == 1:
        p1 = (f"{subject[0].upper() + _subject_phrase(subject)[1:]} carries the joke here — “{slogan}” — with the "
              f"deadpan doing most of the work. {_lane_sentence(lane, title, tags)}")
    else:
        p1 = (f"Odd-jack drew {_subject_phrase(subject)} around one line: "
              f"“{slogan}.” {_lane_sentence(lane, title, tags)}")
    channels = []
    if d.get("kofi"):
        channels.append("the $2 fixed-price digital download on Ko-fi")
    if d.get("rb"):
        channels.append("merch (tees, hoodies and stickers) on Redbubble")
    channel_phrase = " and ".join(channels) if channels else "the Odd-jack shops"
    if v == 0:
        p2 = (f"If you found this page searching for {tag_phrase}, this is the "
              f"design those searches point at. Get it as {channel_phrase} — "
              f"same original artwork either way, priced on the page you land on.")
    elif v == 1:
        p2 = (f"It was tagged for people looking up {tag_phrase}, and it works "
              f"as a gift for exactly that person. It is available as "
              f"{channel_phrase}.")
    else:
        p2 = (f"Searchers after {tag_phrase} are the audience this one was made "
              f"for. Pick it up as {channel_phrase}; the artwork is identical, "
              f"only the format changes.")
    return [p1, p2]


def faq_items(d):
    title, tags, lane = d["title"], d["tags"], d["lane"]
    slogan, subject = _slogan_and_subject(title)
    first_sentence = d["description"].strip().split(". ")[0].rstrip(".") + "."
    items = [
        (f"What is “{title}”?",
         f"Original artwork by Odd Jack O.M.T. {first_sentence} "
         f"It is part of the {LANE_LABEL[lane]} collection on the Odd-jack hub."),
    ]
    if d.get("kofi"):
        items.append((
            f"How much is the “{slogan}” design?",
            "The digital download is $2.00 USD, fixed price, on Ko-fi. "
            "Merch versions on Redbubble are priced on Redbubble itself."))
        items.append((
            "Where can I buy it?",
            "Two ways: instant digital download on Ko-fi for $2, or printed "
            "merch — tees, hoodies and stickers — on Redbubble. Both links "
            "are at the top of this page."))
    elif d.get("rb"):
        items.append((
            "Where can I buy it?",
            "Printed merch — tees, hoodies and stickers — is on Redbubble, "
            "priced there. The link is at the top of this page."))
    audience = longtail_phrase(title, tags, lane)
    items.append((
        "Who is it a good gift for?",
        f"The {audience[0].lower() + audience[1:]} crowd, first of all — it was "
        f"tagged for searches like {', '.join(tags[:3])}. If that description "
        f"fits someone you know, {_subject_phrase(subject)} will do the rest."))
    items.append((
        "Is the artwork original, and how can I use it?",
        "Yes — every Odd-jack design is original art by Odd Jack O.M.T. "
        "Downloads are for personal use."))
    return items


def jsonld(d):
    """Product + FAQPage + BreadcrumbList @graph. Only on-page facts."""
    offers = []
    if d.get("kofi"):
        offers.append({"@type": "Offer", "priceCurrency": "USD", "price": "2.00",
                       "availability": "https://schema.org/InStock",
                       "url": d["kofi"], "seller": {"@type": "Organization", "name": "Ko-fi"}})
    if d.get("rb"):
        # No price: Redbubble merch pricing lives on Redbubble, not this page.
        offers.append({"@type": "Offer",
                       "availability": "https://schema.org/InStock",
                       "url": d["rb"], "seller": {"@type": "Organization", "name": "Redbubble"}})
    product = {
        "@type": "Product",
        "name": d["title"],
        "image": d["img_url"],
        "description": d["description"],
        "sku": d["slug"],
        "category": LANE_LABEL[d["lane"]],
        "keywords": ", ".join(d["tags"]),
        "brand": {"@type": "Brand", "name": "Odd-jack"},
        "url": d["page_url"],
    }
    if offers:
        product["offers"] = offers if len(offers) > 1 else offers[0]
    faq = {"@type": "FAQPage",
           "mainEntity": [{"@type": "Question", "name": q,
                           "acceptedAnswer": {"@type": "Answer", "text": a}}
                          for q, a in faq_items(d)]}
    crumbs = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Daily Drops", "item": SITE + "/daily/"},
        {"@type": "ListItem", "position": 3, "name": d["title"], "item": d["page_url"]},
    ]}
    graph = {"@context": "https://schema.org", "@graph": [product, faq, crumbs]}
    return ('<script type="application/ld+json">\n'
            + json.dumps(graph, indent=2, ensure_ascii=False) + "\n</script>")


def enrichment_html(d, related):
    """Visible specs / copy / FAQ / internal-links section (idempotent markers)."""
    slogan, _subject = _slogan_and_subject(d["title"])
    specs = [
        ("Design", d["title"]),
        ("Collection", LANE_LABEL[d["lane"]]),
    ]
    if d.get("date"):
        specs.append(("Released", d["date"]))
    specs.append(("Artist", "Odd Jack O.M.T. (original art, personal use)"))
    if d.get("kofi"):
        specs.append(("Digital download",
                      f'<a href="{esc(d["kofi"])}" rel="noopener">$2.00 USD fixed price on Ko-fi</a>'))
    if d.get("rb"):
        specs.append(("Merch",
                      f'<a href="{esc(d["rb"])}" rel="noopener">Tees, hoodies &amp; stickers on Redbubble</a> (priced there)'))
    if d["tags"]:
        specs.append(("Themes", esc(", ".join(d["tags"][:6]))))
    spec_html = "\n".join(f"<li><strong>{esc(k)}:</strong> {v if '<a ' in v else esc(v)}</li>"
                          for k, v in specs)
    copy_html = "\n".join(f"<p>{esc(p)}</p>" for p in unique_copy(d))
    faq_html = "\n".join(f"<h3>{esc(q)}</h3>\n<p>{esc(a)}</p>" for q, a in faq_items(d))
    rel_html = "\n".join(
        f'<li><a href="{SITE}/daily/{esc(r["slug"])}/">{esc(r["title"])}</a></li>'
        for r in related)
    hub_links = [f'<li><a href="{SITE}/daily/">All Odd-jack daily drops</a></li>']
    if d["lane"] == "valentine":
        hub_links.append(
            f'<li><a href="{SITE}/bundles/23-deadpan-valentine-card-10-pack/">'
            f'Deadpan Valentine Printable Card 10-Pack — $16 bundle</a></li>')
    hub_links.append(f'<li><a href="{SITE}/bundles/">$16 design bundle packs (10 designs each)</a></li>')
    hub_links.append(f'<li><a href="{SITE}/calendars/">2027 wall calendars &amp; planners</a></li>')
    return f"""<!-- seo-enrichment:start -->
<section class="seo-enrichment">
<h2>About “{esc(slogan)}”</h2>
{copy_html}
<h2>Details</h2>
<ul class="tick">
{spec_html}
</ul>
<h2>Questions</h2>
{faq_html}
<h2>More {esc(LANE_LABEL[d["lane"]].lower())} designs</h2>
<ul>
{rel_html}
</ul>
<h2>Keep exploring Odd-jack</h2>
<ul>
{chr(10).join(hub_links)}
</ul>
</section>
<!-- seo-enrichment:end -->"""
