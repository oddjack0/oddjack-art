#!/usr/bin/env python3
"""Build the Odd-jack SEO static site. Rebuild with: python3 build.py"""
import json, os, re, shutil, html, datetime
GC = ('<script data-goatcounter="https://oddjack.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>\n'
      '<script>document.addEventListener("click",function(e){var a=e.target.closest&&e.target.closest("a[href]");'
      'if(!a||!window.goatcounter||!window.goatcounter.count)return;var h=a.href,'
      'd=h.indexOf("ko-fi.com")>-1?"kofi":h.indexOf("redbubble.com")>-1?"redbubble":null;if(!d)return;'
      'var p=location.pathname.replace(/^\\/oddjack-art\\//,"").replace(/^\\/|\\/$/g,"").replace(/\\//g,"-")||"home";'
      'window.goatcounter.count({path:"out-"+d+"-"+p,title:"Outbound "+d+" from "+location.pathname,event:true});});</script>\n')

BASE_URL = "https://oddjack0.github.io/oddjack-art/"
SHOP_URL = "https://ko-fi.com/oddjack/shop"
RB_SHOP = "https://www.redbubble.com/people/Odd-jack/shop"
SRC = os.path.expanduser("~/workspace/kofi-challenge")
OUT = os.path.dirname(os.path.abspath(__file__))
TODAY = "2026-10-02"

# ---------------- data ----------------
def load_manifests():
    items = []  # (num, slug, title, description, kofi_url)
    order = {}
    with open(f"{SRC}/halloween-drop/ig-queue/ORDER.txt") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            m = re.match(r"(\d+)\s+(\S+)\s+\|\s*(.*)", line)
            if m:
                order[m.group(2)] = int(m.group(1))
    m1 = json.load(open(f"{SRC}/halloween-drop/kofi-manifest.json"))
    m3 = json.load(open(f"{SRC}/halloween-drop/kofi-manifest-3.json"))
    u3 = json.load(open(f"{SRC}/halloween-drop/kofi-urls-3.json"))
    # map pin-urls.md design name -> kofi url (drop 2, designs 1-20)
    name2url = {}
    with open(f"{SRC}/halloween-drop/pin-urls.md") as f:
        for line in f:
            m = re.match(r"\d+\.\s+(.+?)\s+—\s+https://www\.pinterest\.com/\S+\s+→\s+(https://ko-fi\.com/s/\S+)", line.strip())
            if m:
                name2url[m.group(1).strip()] = m.group(2).strip()
    title2url = {t.split(" — ")[0]: u for t, u in name2url.items()}
    for entry in m1 + m3:
        slug = entry["slug"]
        num = order.get(slug)
        if not num:
            print(f"WARN: no ORDER number for {slug}, skipping")
            continue
        short = entry["title"].split(" — ")[0]
        if num <= 20:
            url = title2url.get(short)
        else:
            url = u3.get(str(num))
        if not url:
            print(f"WARN: no Ko-fi URL for #{num} {slug}; using shop URL")
            url = SHOP_URL
        items.append({"num": num, "slug": slug, "title": entry["title"],
                      "description": entry["description"], "url": url,
                      "img": f"{slug}.jpg", "price": 2})
    items.sort(key=lambda x: x["num"])
    return items

PACKS = [
    {"slug": "elemental-kitties-wallpaper-pack", "title": "Elemental Kitties Phone Wallpaper Pack",
     "price": 7, "img": "elemental-kitties-wallpapers-cover.jpg",
     "src_img": f"{SRC}/listings/elemental-kitties-wallpapers-cover.jpg",
     "description": "Six original kawaii cat phone wallpapers, each channeling a force of nature: Fire, Water, Earth, Storm, Ice, and Shadow. 6 high-res wallpapers (1152x2048, fits most phones), instant ZIP download. Original art by Odd Jack O.M.T. Personal use only."},
    {"slug": "psychedelic-cat-printable-bundle", "title": "Psychedelic Cat Printable Art Bundle",
     "price": 9, "img": "psychedelic-cat-art-bundle-cover.jpg",
     "src_img": f"{SRC}/listings/psychedelic-cat-art-bundle-cover.jpg",
     "description": "Six mind-bending psychedelic cat prints — swirling colors, cosmic patterns, and trippy kitties ready for your walls. 6 high-res printable art files (1120x2240 JPG). Print at home or any print shop. Original art by Odd Jack O.M.T. Personal use only."},
    {"slug": "spooky-halloween-cats-pack", "title": "Spooky Halloween Cats 6-Pack",
     "price": 7, "img": "spooky-halloween-cats-cover.jpg",
     "src_img": f"{SRC}/listings/spooky-halloween-cats-cover.jpg",
     "description": "Six spooky-cute Halloween kitties: Pumpkin, Ghost, Witch, Vampire, Skeleton, and Candy Corn. Perfect October phone wallpapers or prints. 6 high-res files (1120x2240 JPG), instant ZIP download. Original art by Odd Jack O.M.T. Personal use only."},
    {"slug": "odd-jack-cat-sticker-pack", "title": "Odd-Jack Cat Sticker Pack",
     "price": 5, "img": "odd-jack-sticker-pack-cover.jpg",
     "src_img": f"{SRC}/listings/odd-jack-sticker-pack-cover.jpg",
     "description": "Six kawaii cat sticker designs: Dizzy, Pizza, Astronaut, Cactus, Mushroom, and Taco cats. 6 high-res square designs (1600x1600 JPG) — print on sticker paper at home or upload to any sticker printing service. Original art by Odd Jack O.M.T. Personal use only."},
]

# ---------------- helpers ----------------
def esc(s):
    return html.escape(s, quote=True)

def pfmt(p):
    return f"${p:.2f}"

def meta_desc(text):
    t = re.sub(r"[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F]", "", text)
    t = re.sub(r"\s+", " ", t).strip()
    return t if len(t) <= 155 else t[:152].rsplit(" ", 1)[0] + "…"

CSS = """*{box-sizing:border-box}
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;margin:0;color:#f0edff;background:#0b0b12;line-height:1.6}
h1,h2,h3{font-family:Georgia,"Times New Roman",serif;font-weight:700;letter-spacing:.01em;color:#fff}
a{color:#5ce1ff}
header{position:sticky;top:0;z-index:50;background:rgba(11,11,18,.94);backdrop-filter:blur(8px);-webkit-backdrop-filter:blur(8px);border-bottom:1px solid #23232f;padding:.85rem 1rem}
header .wrap{display:flex;justify-content:space-between;align-items:center;max-width:1120px;margin:0 auto;gap:.8rem;flex-wrap:wrap}
.logo{font-family:Georgia,"Times New Roman",serif;font-size:1.2rem;letter-spacing:4px;font-weight:700;text-decoration:none;background:linear-gradient(90deg,#ff3bd4,#7c5cff);-webkit-background-clip:text;background-clip:text;color:transparent;white-space:nowrap}
nav{display:flex;gap:1.1rem;align-items:center;flex-wrap:wrap}
nav a{color:#b9b4d6;text-decoration:none;font-size:.9rem}
nav a:hover{color:#fff}
.wrap{max-width:1120px;margin:0 auto;padding:0 1.25rem}
.hero{text-align:center;padding:4.5rem 1rem 3.5rem;background:radial-gradient(ellipse 65% 55% at 50% 0%,#1b1030 0%,#0b0b12 72%)}
.hero .kick{font-size:.75rem;letter-spacing:5px;color:#8f89b3;text-transform:uppercase;margin:0 0 .9rem;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
.hero h1{font-size:clamp(2rem,5vw,3.4rem);line-height:1.05;margin:0 0 1rem}
.hero h1 .grad{background:linear-gradient(90deg,#ff3bd4,#ffb13d,#5ce1ff);-webkit-background-clip:text;background-clip:text;color:transparent}
.hero p{color:#a9a4c6;max-width:640px;margin:0 auto 1.4rem}
.btn{display:inline-block;background:#22d3ee;border:1px solid #22d3ee;color:#06222a;font-weight:700;padding:.75rem 1.6rem;border-radius:999px;text-decoration:none;margin:.25rem;box-shadow:0 0 22px rgba(34,211,238,.45);transition:transform .15s ease,box-shadow .15s ease}
.btn:hover{transform:translateY(-2px);box-shadow:0 0 32px rgba(34,211,238,.65);color:#06222a}
.btn.alt{background:transparent;border:1px solid #ff3bd4;color:#ff8ade;box-shadow:0 0 14px rgba(255,59,212,.3)}
.btn.alt:hover{box-shadow:0 0 26px rgba(255,59,212,.55);color:#fff}
.btn.rb{background:#ff3bd4;border-color:#ff3bd4;color:#14060f;box-shadow:0 0 22px rgba(255,59,212,.45)}
.btn.rb:hover{box-shadow:0 0 32px rgba(255,59,212,.65);color:#14060f}
.btn.sm{padding:.5rem 1.1rem;font-size:.85rem}
.btns{display:flex;gap:.6rem;flex-wrap:wrap;margin:1rem 0}
h2{margin-top:2.4rem;font-size:1.65rem}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:1.1rem;margin:1rem 0 2.5rem}
.card{background:#14141d;border:1px solid #262633;border-radius:14px;overflow:hidden;text-decoration:none;color:#f0edff;display:flex;flex-direction:column;transition:transform .2s ease,border-color .2s ease}
a.card:hover{transform:translateY(-4px);border-color:#ff3bd4}
.card img{width:100%;aspect-ratio:1/1;object-fit:cover;display:block;background:#1d1d2b}
.card .t{padding:.7rem .8rem .25rem;font-size:.88rem;font-weight:600}
.card .p{padding:0 .8rem .85rem;color:#ff8ade;font-weight:700;font-size:.85rem}
.product{display:grid;grid-template-columns:1fr;gap:2rem;margin:2rem 0}
@media(min-width:760px){.product{grid-template-columns:minmax(0,5fr) minmax(0,6fr)}}
.product img{width:100%;border-radius:14px;border:1px solid #262633;box-shadow:0 0 44px rgba(124,92,255,.18);background:#1d1d2b}
.product h1{margin-top:0}
.price{font-size:1.7rem;font-weight:800;color:#fff;font-family:Georgia,"Times New Roman",serif}
.price .sub{font-size:.9rem;color:#8f89b3;font-weight:400;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
ul.tick{list-style:none;padding:0}
ul.tick li{padding:.28rem 0;color:#c9c4e4}
ul.tick li::before{content:"✓ ";color:#5ce1ff;font-weight:700}
.crumb{font-size:.85rem;color:#8f89b3}
.crumb a{color:#b9b4d6;text-decoration:none}
.crumb a:hover{color:#fff}
.note{font-size:.9rem;color:#a9a4c6;background:#14141d;border:1px solid #262633;border-radius:10px;padding:.7rem 1rem}
.tags{font-size:.85rem;color:#8f89b3}
.count{font-size:.8rem;color:#ff8ade;font-weight:700}
.missing{font-size:.85rem;color:#ff9d9d}
.cats{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:1.1rem;margin:1.5rem 0}
.catcard{background:linear-gradient(135deg,#1b1030,#0f1c33);border:1px solid #33334d;border-radius:14px;padding:1.4rem;text-decoration:none;color:#f0edff;transition:transform .2s ease,border-color .2s ease}
.catcard:hover{transform:translateY(-4px);border-color:#7c5cff}
.catcard h3{margin:.3rem 0 .4rem;color:#fff;font-size:1.15rem}
.catcard p{color:#a9a4c6;font-size:.92rem;margin:.35rem 0}
.related-guides{margin:2rem 0;background:#14141d;border:1px solid #262633;border-radius:14px;padding:1.2rem 1.4rem}
.related-guides h2{margin-top:0;font-size:1.2rem}
.related-guides ul{margin:.4rem 0;padding-left:1.2rem}
.related-guides li{margin:.3rem 0;color:#c9c4e4}
footer{border-top:1px solid #23232f;margin-top:4rem;padding:2.5rem 1rem 0;font-size:.9rem;background:#0e0e16}
footer .fgrid{display:grid;grid-template-columns:2fr 1fr 1fr 1fr;gap:2rem;max-width:1120px;margin:0 auto}
footer h4{font-size:.78rem;letter-spacing:2px;color:#8f89b3;text-transform:uppercase;margin:0 0 .8rem;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
footer p{color:#a9a4c6}
footer a{color:#c9c4e4;text-decoration:none}
footer a:hover{color:#fff}
footer .fgrid a{display:block;margin-bottom:.55rem;font-size:.9rem}
footer .fcta{display:flex;gap:.6rem;margin-top:1rem;flex-wrap:wrap}
footer .fcta a{display:inline-block;margin-bottom:0}
footer .copy{text-align:center;color:#5c5878;font-size:.8rem;margin:2rem 0 0;padding-bottom:1.5rem}
@media(max-width:700px){footer .fgrid{grid-template-columns:1fr}.grid{grid-template-columns:repeat(auto-fill,minmax(150px,1fr))}}"""

def head(title, desc, path, img=None, extra=""):
    url = BASE_URL + path
    img_tag = f'\n<meta property="og:image" content="{esc(BASE_URL + "images/" + img)}">' if img else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{esc(url)}">
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{esc(url)}">{img_tag}
<style>{CSS}</style>
{extra}{GC}</head>
<body>
<header><div class="wrap"><a class="logo" href="{BASE_URL}">ODD-JACK ART</a><nav><a href="{BASE_URL}halloween/">Halloween</a><a href="{BASE_URL}cat-wallpapers/">Wallpapers</a><a href="{BASE_URL}printable-wall-art/">Prints</a><a href="{BASE_URL}niches/">Niches</a><a href="{BASE_URL}daily/">Daily Drops</a><a href="{RB_SHOP}" rel="noopener">Redbubble</a><a href="{SHOP_URL}" rel="noopener">Ko-fi Shop</a></nav></div></header>
"""

FOOTER = f"""<footer><div class="wrap"><div class="fgrid">
<div><h4>Odd-jack Art</h4>
<p>Cute kawaii cats, elemental kitties, psychedelic art &amp; spooky Halloween drops by Odd Jack O.M.T. Instant-download phone wallpapers, printable wall art &amp; sticker packs.</p>
<div class="fcta"><a class="btn sm" href="{SHOP_URL}" rel="noopener">Ko-fi Shop</a><a class="btn alt sm" href="{RB_SHOP}" rel="noopener">Redbubble</a></div></div>
<div><h4>Shop</h4>
<a href="{SHOP_URL}" rel="noopener">All designs on Ko-fi</a>
<a href="{RB_SHOP}" rel="noopener">Merch on Redbubble</a>
<a href="{BASE_URL}bundles/">$16 Bundle Packs</a>
<a href="{BASE_URL}calendars/">2027 Wall Calendars</a></div>
<div><h4>Explore</h4>
<a href="{BASE_URL}niches/">Shop by Niche</a>
<a href="{BASE_URL}daily/">Daily Drops</a>
<a href="{BASE_URL}morbid-quotes/">Morbid Quotes</a>
<a href="{BASE_URL}sitemap.xml">Sitemap</a></div>
<div><h4>More from Odd-jack</h4>
<a href="https://oddjack0.github.io/printpaw-studio/" rel="noopener">PrintPaw Studio — Printables</a>
<a href="https://oddjack0.github.io/tinytools-lab/" rel="noopener">TinyTools Lab — Free Tools</a>
<a href="https://oddjack0.github.io/happypup-guide/" rel="noopener">HappyPup Guide — Dog Care</a>
<a href="https://oddjack0.github.io/promptpantry/" rel="noopener">PromptPantry — AI Prompts</a>
<a href="https://oddjack0.github.io/templateforge/" rel="noopener">TemplateForge — Templates</a></div>
</div><p class="copy">© 2026 Odd-jack. All art is original. Personal use only.</p></div></footer>
</body>
</html>"""

def card(item, page_dir):
    return (f'<a class="card" href="{BASE_URL}{page_dir}">'
            f'<img src="{BASE_URL}images/{item["img"]}" alt="{esc(item["title"])} digital download" loading="lazy">'
            f'<div class="t">{esc(item["title"])}</div><div class="p">{pfmt(item["price"])}</div></a>')

def jsonld(name, desc, img, price, kofi_url):
    data = {"@context": "https://schema.org", "@type": "Product", "name": name,
            "image": BASE_URL + "images/" + img, "description": meta_desc(desc),
            "brand": {"@type": "Brand", "name": "Odd-jack"},
            "offers": {"@type": "Offer", "priceCurrency": "USD", "price": str(price),
                       "availability": "https://schema.org/InStock", "url": kofi_url}}
    return '<script type="application/ld+json">\n' + json.dumps(data, indent=2) + "\n</script>"

# ---------------- pages ----------------
def product_page(item):
    pdir = f"designs/{item['num']:02d}-{item['slug']}/"
    img_url = BASE_URL + "images/" + item["img"]
    others = [x for x in ITEMS if x["num"] != item["num"]]
    rel = [others[(item["num"] - 1 + i) % len(others)] for i in (1, 2, 3, 4)]
    rel_html = "".join(card(r, f"designs/{r['num']:02d}-{r['slug']}/") for r in rel)
    body = f"""<main class="wrap">
<p class="crumb"><a href="{BASE_URL}">Home</a> › <a href="{BASE_URL}halloween/">Halloween Cat Art</a> › {esc(item['title'])}</p>
<div class="product">
<div><img src="{img_url}" alt="{esc(item['title'])} digital download"></div>
<div>
<h1>{esc(item['title'])}</h1>
<p class="price">{pfmt(item['price'])} <span class="sub">USD · fixed price</span></p>
{dual_cta(item["url"], RB_SHOP, kofi_live=True, rb_live=False)}
<ul class="tick"><li>Instant $2 download on Ko-fi</li><li>Perfect as a phone wallpaper or printable wall art</li><li>Original art by Odd Jack O.M.T.</li><li>Also on Redbubble as tees, hoodies & stickers</li><li>Personal use only</li></ul>
<p>{esc(item['description'])}</p>
</div>
</div>
<h2>You may also like</h2>
<div class="grid">{rel_html}</div>
</main>"""
    ld = jsonld(item["title"], item["description"], item["img"], item["price"], item["url"])
    return head(f"{item['title']} — Odd-jack Art", meta_desc(item["description"]), pdir, item["img"], ld) + body + FOOTER

def pack_page(p):
    pdir = f"packs/{p['slug']}/"
    body = f"""<main class="wrap">
<p class="crumb"><a href="{BASE_URL}">Home</a> › {esc(p['title'])}</p>
<div class="product">
<div><img src="{BASE_URL}images/{p['img']}" alt="{esc(p['title'])} digital download"></div>
<div>
<h1>{esc(p['title'])}</h1>
<p class="price">{pfmt(p['price'])} <span class="sub">USD · instant download</span></p>
<p><a class="btn" href="{SHOP_URL}" rel="noopener">Buy on Ko-fi</a></p>
<ul class="tick"><li>Instant ZIP download</li><li>Original art by Odd Jack O.M.T.</li><li>Personal use only</li></ul>
<p>{esc(p['description'])}</p>
</div>
</div>
<h2>More Halloween cat art</h2>
<div class="grid">{"".join(card(r, f"designs/{r['num']:02d}-{r['slug']}/") for r in ITEMS[:8])}</div>
</main>"""
    ld = jsonld(p["title"], p["description"], p["img"], p["price"], SHOP_URL)
    return head(f"{p['title']} — Odd-jack Art", meta_desc(p["description"]), pdir, p["img"], ld) + body + FOOTER

def homepage():
    featured = [ITEMS[i - 1] for i in (2, 27, 25, 21, 70, 50, 45, 61)]
    feat = "".join(card(r, f"designs/{r['num']:02d}-{r['slug']}/") for r in featured)
    body = f"""<div class="hero"><div class="wrap">
<p class="kick">Instant-download art shop</p>
<h1>Halloween Cat Art &amp; <span class="grad">Kawaii Cat Wallpapers</span></h1>
<p>Adorable spooky kitties as instant-download phone wallpapers, printable wall art &amp; stickers. Every design just $2 — download on Ko-fi or grab it as merch on Redbubble.</p>
<p><a class="btn" href="{SHOP_URL}" rel="noopener">Shop all designs on Ko-fi — $2 each</a> <a class="btn alt" href="{BASE_URL}halloween/">Browse Halloween cats</a></p>
</div></div>
<main class="wrap">
<h2>Featured Halloween kitties</h2>
<div class="grid">{feat}</div>
<h2>Shop by category</h2>
<div class="cats">
<a class="catcard" href="{BASE_URL}halloween/"><h3>🎃 Halloween Cat Art</h3><p>70 spooky-cute designs: ghosts, witches, pumpkins &amp; haunted everything.</p></a>
<a class="catcard" href="{BASE_URL}cat-wallpapers/"><h3>📱 Cat Wallpapers</h3><p>Vertical phone wallpapers starring kawaii kitties.</p></a>
<a class="catcard" href="{BASE_URL}printable-wall-art/"><h3>🖼️ Printable Wall Art</h3><p>High-res cat art ready to print, frame &amp; hang.</p></a>
<a class="catcard" href="{BASE_URL}sticker-art/"><h3>✨ Sticker Art</h3><p>Kawaii cat designs made for sticker printing.</p></a>
<a class="catcard" href="{BASE_URL}morbid-quotes/"><h3>💀 Morbid Funny Quotes</h3><p>62 deadpan quotes for dark-humor lovers — $2 downloads, tees &amp; stickers.</p></a>
<a class="catcard" href="{BASE_URL}bundles/"><h3>🎁 $16 Bundle Packs</h3><p>Ten designs per bundle, one flat price — save on Ko-fi.</p></a>
</div>
<h2>New: shop by niche</h2>
<div class="cats">
{niche_home_cards_html()}
<a class="catcard" href="{BASE_URL}niches/"><h3>🧭 All 12 collections</h3><p>Browse every niche — Halloween cats, apparel niches &amp; digital products.</p></a>
<a class="catcard" href="{BASE_URL}daily/"><h3>📅 Daily Drops</h3><p>Three fresh designs a day — cute animals, Halloween chaos &amp; seasonal kitties, on Redbubble &amp; Ko-fi.</p></a>
</div>
<h2>About Odd-jack</h2>
<p>Odd art by Odd Jack O.M.T. — cute kawaii cats, elemental kitties, psychedelic art &amp; spooky Halloween drops. Every design is an instant digital download: buy once on Ko-fi and use it as your phone wallpaper, print it for your walls, or turn it into stickers. New designs drop weekly.</p>
<h2>All 70 Halloween designs</h2>
<div class="grid">{"".join(card(r, f"designs/{r['num']:02d}-{r['slug']}/") for r in ITEMS)}</div>
<h2>💀 New: Morbid Funny Quotes</h2>
<div class="grid">{"".join(morbid_card(r) for r in MORBID_ITEMS[:8])}</div>
<p><a class="btn" href="{BASE_URL}morbid-quotes/">Browse all 62 morbid quotes</a></p>
</main>"""
    desc = "165+ Odd-jack art designs as $2 instant downloads — Halloween cat art, kawaii cat wallpapers, morbid funny quotes & sticker packs. Download on Ko-fi or shop merch on Redbubble."
    return head("Halloween Cat Art & Kawaii Cat Wallpapers — Odd-jack Art", desc, "", ITEMS[0]["img"]) + body + FOOTER

def category_page(path, h1, title, desc, intro_paras, items):
    grid = "".join(card(r, f"designs/{r['num']:02d}-{r['slug']}/") for r in items)
    intro = "".join(f"<p>{p}</p>" for p in intro_paras)
    body = f"""<main class="wrap">
<p class="crumb"><a href="{BASE_URL}">Home</a> › {esc(h1)}</p>
<h1>{esc(h1)}</h1>
{intro}
<div class="grid">{grid}</div>
<p><a class="btn" href="{SHOP_URL}" rel="noopener">Shop all designs on Ko-fi</a></p>
</main>"""
    return head(title, desc, path, items[0]["img"] if items else None) + body + FOOTER

# ---------------- niche expansion ----------------
KOFI_HOME = "https://ko-fi.com/oddjack"
# Direct Redbubble listing URLs, keyed (niche folder, design slug).
# Source: niche-expansion/PUBLISHING-LOG.md (all 40 live as of 2026-09-21).
RB_URLS = {
    ("rb-trades-pride", "lineman"): "https://www.redbubble.com/shop/ap/184064854",
    ("rb-trades-pride", "electrician"): "https://www.redbubble.com/shop/ap/184064934",
    ("rb-trades-pride", "plumber"): "https://www.redbubble.com/shop/ap/184064998",
    ("rb-trades-pride", "welder"): "https://www.redbubble.com/shop/ap/184065063",
    ("rb-trades-pride", "diesel-mechanic"): "https://www.redbubble.com/shop/ap/184065127",
    ("rb-trades-pride", "hvac-cool-under-pressure"): "https://www.redbubble.com/shop/ap/184069606",
    ("rb-trades-pride", "carpenter-measure-twice"): "https://www.redbubble.com/shop/ap/184069660",
    ("rb-trades-pride", "ironworker-sky-high-steel"): "https://www.redbubble.com/shop/ap/184069713",
    ("rb-faith-apparel", "boutique-minimal"): "https://www.redbubble.com/shop/ap/184065156",
    ("rb-faith-apparel", "boutique-reverent"): "https://www.redbubble.com/shop/ap/184065279",
    ("rb-faith-apparel", "heritage-badge"): "https://www.redbubble.com/shop/ap/184065339",
    ("rb-faith-apparel", "streetwear-bold"): "https://www.redbubble.com/shop/ap/184065394",
    ("rb-faith-apparel", "streetwear-varsity"): "https://www.redbubble.com/shop/ap/184065451",
    ("rb-faith-apparel", "amazing-grace-hymn"): "https://www.redbubble.com/shop/ap/184069755",
    ("rb-faith-apparel", "armor-of-god"): "https://www.redbubble.com/shop/ap/184069856",
    ("rb-faith-apparel", "blessed-retro"): "https://www.redbubble.com/shop/ap/184076053",
    ("rb-fishing-humor", "cranky-angler"): "https://www.redbubble.com/shop/ap/184065496",
    ("rb-fishing-humor", "lake-badge"): "https://www.redbubble.com/shop/ap/184065579",
    ("rb-fishing-humor", "night-bite"): "https://www.redbubble.com/shop/ap/184065633",
    ("rb-fishing-humor", "pun-tee"): "https://www.redbubble.com/shop/ap/184065698",
    ("rb-fishing-humor", "retro-dad"): "https://www.redbubble.com/shop/ap/184065734",
    ("rb-fishing-humor", "catch-of-the-day"): "https://www.redbubble.com/shop/ap/184076097",
    ("rb-fishing-humor", "fish-fear-me"): "https://www.redbubble.com/shop/ap/184076145",
    ("rb-fishing-humor", "gone-fishing-be-back-never"): "https://www.redbubble.com/shop/ap/184076227",
    ("rb-bookish-identity", "book-club-era"): "https://www.redbubble.com/shop/ap/184065767",
    ("rb-bookish-identity", "one-more-chapter"): "https://www.redbubble.com/shop/ap/184069353",
    ("rb-bookish-identity", "romantasy-reader"): "https://www.redbubble.com/shop/ap/184069458",
    ("rb-bookish-identity", "spicy-book-club"): "https://www.redbubble.com/shop/ap/184069504",
    ("rb-bookish-identity", "tbr-pile"): "https://www.redbubble.com/shop/ap/184069562",
    ("rb-bookish-identity", "dark-romance-reader"): "https://www.redbubble.com/shop/ap/184076272",
    ("rb-bookish-identity", "emotionally-attached"): "https://www.redbubble.com/shop/ap/184076322",
    ("rb-bookish-identity", "just-one-more-page"): "https://www.redbubble.com/shop/ap/184076360",
    ("rb-america-250", "faith-freedom"): "https://www.redbubble.com/shop/ap/184066344",
    ("rb-america-250", "home-of-brave"): "https://www.redbubble.com/shop/ap/184066429",
    ("rb-america-250", "liberty-bell"): "https://www.redbubble.com/shop/ap/184066582",
    ("rb-america-250", "we-the-people"): "https://www.redbubble.com/shop/ap/184066647",
    ("rb-america-250", "eagle-freedom"): "https://www.redbubble.com/shop/ap/184069346",
    ("rb-america-250", "american-made"): "https://www.redbubble.com/shop/ap/184076479",
    ("rb-america-250", "dont-tread-on-me"): "https://www.redbubble.com/shop/ap/184076533",
    ("rb-america-250", "land-of-the-free"): "https://www.redbubble.com/shop/ap/184076586",
}
EXP_SRC = os.path.expanduser("~/workspace/goals/multiply-income-streams/niche-expansion/designs")
MAX_WEB_PX = 1400  # longest side for web images

NICHES = [
    {"folder": "rb-trades-pride", "slug": "trades-pride", "name": "Blue-Collar Trades Pride",
     "emoji": "🔧", "shop": "redbubble",
     "tagline": "Vintage badge graphics for the trades: diesel techs, welders, electricians, linemen & plumbers.",
     "seo": "Blue-collar trades pride apparel: diesel mechanic, welder, electrician, lineman & plumber badge tees, hoodies & stickers by Odd-jack.",
     "intros": ["Grease under the nails, pride on the chest. This collection turns each trade into a vintage badge graphic — crossed pistons for diesel techs, gear-and-spark emblems for welders, high-voltage attitude for electricians and linemen, and flow-state pride for plumbers.",
                "These designs are live in the Odd-jack Redbubble shop as tees, hoodies, and hard-hat-ready stickers. Browse the full badge set below — tap any design to shop it direct."]},
    {"folder": "rb-faith-apparel", "slug": "faith-apparel", "name": "Christian / Faith Apparel",
     "emoji": "✝️", "shop": "redbubble",
     "tagline": "Bold faith graphics — streetwear, varsity & boutique styles with crosses, sunsets & scripture vibes.",
     "seo": "Christian faith apparel: bold streetwear crosses, varsity faith tees & minimalist boutique designs by Odd-jack.",
     "intros": ["Wear your faith loud or keep it minimal — this collection covers both. Gritty streetwear graphics with glowing crosses and collegiate lettering, plus clean boutique pieces with mountain silhouettes and sunrise olive branches.",
                "These designs are live in the Odd-jack Redbubble shop as tees and hoodies. Browse the styles below and find the one that speaks to your walk."]},
    {"folder": "rb-fishing-humor", "slug": "fishing-humor", "name": "Bass Fishing / Angler Humor",
     "emoji": "🎣", "shop": "redbubble",
     "tagline": "Sarcastic angler humor tees & decals for bass fishermen and their long-suffering families.",
     "seo": "Funny bass fishing shirts & angler humor decals: grumpy bass badges, retro dad fishing tees & pun graphics by Odd-jack.",
     "intros": ["Cranky by nature, born to fish. This collection is for the angler who fishes best before coffee — grumpy bass badges, retro 70s dad-fishing sunsets, night-bite moonlit scenes, and puns that belong on a boat ramp.",
                "These designs are live in the Odd-jack Redbubble shop as tees, hoodies, and stickers. Perfect gifts for the fisherman in your life (or yourself)."]},
    {"folder": "rb-bookish-identity", "slug": "bookish", "name": "Bookish / BookTok Reader Identity",
     "emoji": "📚", "shop": "redbubble",
     "tagline": "Reader-identity tees for the TBR-pile guilty, romantasy girlies & smutty book clubs.",
     "seo": "Bookish reader tees: TBR pile humor, romantasy dragon art & smutty book club shirts for BookTok readers by Odd-jack.",
     "intros": ["One more chapter — that's the whole personality. This collection is reader-identity apparel for BookTok: towering TBR piles, gothic romantasy dragons, 2AM library clocks, and varsity-lettered book club eras.",
                "These designs are live in the Odd-jack Redbubble shop as tees, hoodies, and laptop stickers. Your next book-club uniform is below."]},
    {"folder": "rb-america-250", "slug": "america-250", "name": "America 250th / Patriotic",
     "emoji": "🇺🇸", "shop": "redbubble",
     "tagline": "1776–2026 semiquincentennial badges: eagles, flags & liberty bells in cracked-ink vintage.",
     "seo": "America 250th patriotic apparel: 1776-2026 eagle, flag & liberty bell vintage badges for the semiquincentennial by Odd-jack.",
     "intros": ["250 years of freedom, 1776–2026. This collection marks America's semiquincentennial with cracked-ink heritage badges — bold eagles over worn flags, the Liberty Bell, and WE THE PEOPLE in constitutional lettering.",
                "These designs are live in the Odd-jack Redbubble shop as tees, hoodies, and stickers. Proud statement pieces for the 4th of July, Veterans Day, and year-round patriotism."]},
    {"folder": "kf-planner-bundles", "slug": "planner-bundles", "name": "Printable Planner Bundles",
     "emoji": "🗓️", "shop": "kofi",
     "tagline": "Printable planners: ADHD focus, fitness, wedding, reading journals & creator finance.",
     "seo": "Printable planner bundles: ADHD focus planner, fitness & wellness, wedding planner, reading journal & creator finance by Odd-jack.",
     "intros": ["Print once, use forever. This collection of printable planner bundles is built for real life — ADHD-friendly daily focus spreads with time-blocking and dopamine menus, fitness and wellness logs, a full wedding planning system, a cozy reading journal, and a finance bundle for content creators.",
                "These bundles are headed to the Odd-jack Ko-fi shop as instant-download printable PDFs (US Letter & A4). Preview the covers and sample pages below."]},
    {"folder": "kf-canva-kits", "slug": "canva-kits", "name": "Canva Social-Media Template Kits",
     "emoji": "🎨", "shop": "kofi",
     "tagline": "Plug-and-play social templates: Pinterest growth kits, reel covers, carousels & brand kits.",
     "seo": "Canva social media template kits: Pinterest growth kits, reel covers, quote carousels, story engagement & small-biz brand kits by Odd-jack.",
     "intros": ["Stop designing from a blank page. These social-media template kits give creators scroll-stopping starting points — dark-academia Pinterest pin templates, viral-style reel covers, elegant quote carousels, story engagement stickers, and a full small-biz brand kit with logos, colors, and type.",
                "These kits are headed to the Odd-jack Ko-fi shop as instant downloads. Preview the kit covers and sample templates below."]},
    {"folder": "kf-notion-systems", "slug": "notion-systems", "name": "Notion Productivity Systems",
     "emoji": "🧠", "shop": "kofi",
     "tagline": "Notion dashboards & templates for creators, freelancers, students & goal-getters.",
     "seo": "Notion productivity templates: creator content OS, freelancer finance HQ, habit & goal tracker, project command & student second-brain by Odd-jack.",
     "intros": ["One calm dashboard for everything. These Notion productivity systems turn scattered docs into operating systems — a creator content pipeline, a freelancer money dashboard, a habit and goal tracker, a project command center, and a study dashboard for students.",
                "These systems are headed to the Odd-jack Ko-fi shop as instant-download Notion templates. Preview the dashboard mockups below."]},
]


def cover_for(idir, slug, m):
    """Find the cover image for an item, handling both metadata schemas:
    rb-style dict variants (variants[0]["file"]) and kf-style string variants
    (cover file is <slug>-cover.png)."""
    variants = m.get("variants") or []
    if variants and isinstance(variants[0], dict) and variants[0].get("file"):
        cand = os.path.join(idir, variants[0]["file"])
        if os.path.isfile(cand):
            return cand
    exact = os.path.join(idir, f"{slug}-cover.png")
    if os.path.isfile(exact):
        return exact
    for f in sorted(os.listdir(idir)):
        if f.endswith(("-cover.png", "-cover.jpg")) and os.path.isfile(os.path.join(idir, f)):
            return os.path.join(idir, f)
    return None


def load_expansion():
    items = []
    for n in NICHES:
        ndir = os.path.join(EXP_SRC, n["folder"])
        if not os.path.isdir(ndir):
            print(f"WARN: niche folder missing: {ndir}")
            continue
        for slug in sorted(os.listdir(ndir)):
            idir = os.path.join(ndir, slug)
            mf = os.path.join(idir, "metadata.json")
            if not os.path.isfile(mf):
                continue
            m = json.load(open(mf))
            cover_src = cover_for(idir, slug, m)
            if not cover_src:
                print(f"WARN: cover missing for {slug}")
                continue
            items.append({"niche": n, "slug": slug, "title": m["title"],
                          "description": m["description"], "tags": m.get("tags", []),
                          "price": m.get("price"), "cover_src": cover_src,
                          "format": m.get("format"), "page_count": m.get("page_count"),
                          "template_count": m.get("template_count"),
                          "resolution": m.get("resolution"), "note": m.get("note"),
                          "img": None})
    return items


def web_copy_image(item):
    """Resize master/cover to a web-sane JPEG copy in OUT/images. Masters untouched.
    Transparent artwork is composited onto white (site background is white anyway)."""
    from PIL import Image
    dest_name = f"niche-{item['niche']['slug']}-{item['slug']}-web.jpg"
    dest = os.path.join(OUT, "images", dest_name)
    if os.path.isfile(dest) and os.path.getmtime(dest) >= os.path.getmtime(item["cover_src"]):
        item["img"] = dest_name
        return dest_name
    im = Image.open(item["cover_src"])
    if max(im.size) > MAX_WEB_PX:
        im = im.resize((int(im.width * MAX_WEB_PX / max(im.size)),
                        int(im.height * MAX_WEB_PX / max(im.size))), Image.LANCZOS)
    if im.mode in ("RGBA", "LA"):
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.split()[-1])
        im = bg
    elif im.mode != "RGB":
        im = im.convert("RGB")
    im.save(dest, "JPEG", quality=82, optimize=True)
    item["img"] = dest_name
    return dest_name


def niche_card(item):
    pdir = f"niches/{item['niche']['slug']}/{item['slug']}/"
    if item["price"]:
        price_html = pfmt(item["price"])
    elif RB_URLS.get((item["niche"]["folder"], item["slug"])):
        price_html = "Shop on Redbubble"
    else:
        price_html = "Coming soon"
    return (f'<a class="card" href="{BASE_URL}{pdir}">'
            f'<img src="{BASE_URL}images/{item["img"]}" alt="{esc(item["title"])}" loading="lazy">'
            f'<div class="t">{esc(item["title"])}</div><div class="p">{price_html}</div></a>')


def expansion_product_page(item, all_items):
    n = item["niche"]
    pdir = f"niches/{n['slug']}/{item['slug']}/"
    is_rb = n["shop"] == "redbubble"
    direct = RB_URLS.get((n["folder"], item["slug"])) if is_rb else None
    shop_url = direct or (RB_SHOP if is_rb else KOFI_HOME)
    shop_name = "Redbubble" if is_rb else "Ko-fi"
    if direct:
        btn_label = "View on Redbubble"
    elif is_rb:
        btn_label = "Browse the Redbubble shop"
    else:
        btn_label = "Browse the Ko-fi shop"
    listed = item["price"] is not None or direct is not None
    if item["price"]:
        price_html = (f'<p class="price">{pfmt(item["price"])} <span class="sub">USD · instant download</span></p>')
    elif direct:
        price_html = '<p class="price">Available now</p>'
    else:
        price_html = '<p class="price">Coming soon</p>'
    soon_html = (f'<p class="note">🚧 Coming soon to the shop — this design isn\'t listed yet. Follow the {shop_name} shop so you don\'t miss the drop.</p>'
                 if not listed else "")
    specs = [b for b in (item.get("format"),
                         f"{item['page_count']} pages" if item.get("page_count") else None,
                         f"{item['template_count']} templates" if item.get("template_count") else None,
                         item.get("resolution")) if b]
    specs_html = (f'<p class="note">Includes: {esc(" · ".join(specs))}</p>'
                  if listed and specs else "")
    note_html = (f'<p class="note">{esc(item["note"])}</p>'
                 if listed and item.get("note") else "")
    if is_rb and direct:
        ticks = ["Original apparel-ready graphic by Odd Jack O.M.T.",
                 "Available on tees, hoodies & stickers",
                 "Buy it direct on Redbubble"]
    elif is_rb:
        ticks = ["Original apparel-ready graphic by Odd Jack O.M.T.",
                 "Look for it on tees, hoodies & stickers",
                 "New drops land regularly — follow the shop"]
    elif listed:
        ticks = ["Instant digital download on Ko-fi",
                 "Original art & templates by Odd Jack O.M.T.",
                 "Personal use only"]
    else:
        ticks = ["Instant digital download on release",
                 "Original art & templates by Odd Jack O.M.T.",
                 "New drops land regularly — follow the shop"]
    tick_html = "".join(f"<li>{t}</li>" for t in ticks)
    tags_html = (f'<p class="tags">Tags: {esc(", ".join(item["tags"][:12]))}</p>'
                 if item["tags"] else "")
    same = [x for x in all_items if x["niche"] == n and x is not item][:4]
    rel_html = "".join(niche_card(r) for r in same)
    body = f"""<main class="wrap">
<p class="crumb"><a href="{BASE_URL}">Home</a> › <a href="{BASE_URL}niches/">Shop by Niche</a> › <a href="{BASE_URL}niches/{n['slug']}/">{esc(n['name'])}</a> › {esc(item['title'])}</p>
<div class="product">
<div><img src="{BASE_URL}images/{item['img']}" alt="{esc(item['title'])}"></div>
<div>
<h1>{esc(item['title'])}</h1>
{price_html}
<p><a class="btn" href="{esc(shop_url)}" rel="noopener">{btn_label}</a></p>
{soon_html}
{specs_html}
{note_html}
<ul class="tick">{tick_html}</ul>
<p>{esc(item['description'])}</p>
{tags_html}
</div>
</div>
<h2>More in {esc(n['name'])}</h2>
<div class="grid">{rel_html}</div>
</main>"""
    ld_data = {"@context": "https://schema.org", "@type": "Product", "name": item["title"],
               "image": BASE_URL + "images/" + item["img"],
               "description": meta_desc(item["description"]),
               "brand": {"@type": "Brand", "name": "Odd-jack"}}
    if item["price"]:
        ld_data["offers"] = {"@type": "Offer", "priceCurrency": "USD", "price": str(item["price"]),
                             "availability": "https://schema.org/InStock", "url": shop_url}
    ld = '<script type="application/ld+json">\n' + json.dumps(ld_data, indent=2) + "\n</script>"
    return head(f"{item['title']} — {n['name']} | Odd-jack", meta_desc(item["description"]),
                pdir, item["img"], ld) + body + FOOTER


def niche_landing_page(n, items):
    pdir = f"niches/{n['slug']}/"
    grid = "".join(niche_card(it) for it in items)
    intro = "".join(f"<p>{p}</p>" for p in n["intros"])
    body = f"""<main class="wrap">
<p class="crumb"><a href="{BASE_URL}">Home</a> › <a href="{BASE_URL}niches/">Shop by Niche</a> › {esc(n['name'])}</p>
<h1>{n['emoji']} {esc(n['name'])}</h1>
{intro}
<div class="grid">{grid}</div>
<p><a class="btn{' rb' if n['shop'] == 'redbubble' else ''}" href="{RB_SHOP if n['shop'] == 'redbubble' else KOFI_HOME}" rel="noopener">Browse the shop</a> <a class="btn alt" href="{BASE_URL}niches/">All niches</a></p>
</main>"""
    return head(f"{n['name']} — {n['tagline']} | Odd-jack", n["seo"], pdir,
                items[0]["img"] if items else None) + body + FOOTER


def niche_count_line(n):
    items = [i for i in EXP_ITEMS if i["niche"] is n]
    count = len(items)
    listed = sum(1 for i in items
                 if i["price"] or RB_URLS.get((n["folder"], i["slug"])))
    if count and listed == count:
        return f"{count} designs"
    if listed:
        return f"{count} designs · more coming soon"
    return f"{count} designs · coming soon"


def niches_hub_page():
    existing = [
        ("halloween/", "🎃", "Halloween Cats", "70 spooky-cute kitty designs as $2 instant downloads.", "70 designs"),
        ("cat-wallpapers/", "📱", "Wallpapers", "Vertical kawaii cat phone wallpapers.", "70 designs"),
        ("printable-wall-art/", "🖼️", "Prints", "High-res cat art ready to print & frame.", "70 designs"),
        ("sticker-art/", "✨", "Sticker Packs", "Kawaii cat designs made for sticker printing.", "70+ designs"),
    ]
    cards = []
    for n in NICHES:
        count = niche_count_line(n)
        cards.append(f'<a class="catcard" href="{BASE_URL}niches/{n["slug"]}/"><h3>{n["emoji"]} {esc(n["name"])}</h3>'
                     f'<p>{esc(n["tagline"])}</p><p class="count">{count}</p></a>')
    for path, emoji, name, tag, count in existing:
        cards.append(f'<a class="catcard" href="{BASE_URL}{path}"><h3>{emoji} {esc(name)}</h3>'
                     f'<p>{esc(tag)}</p><p class="count">{count}</p></a>')
    body = f"""<div class="hero"><div class="wrap">
<h1>Shop by Niche</h1>
<p>Every Odd-jack collection in one place — spooky Halloween cats, blue-collar pride, faith apparel, angler humor, bookish tees, patriotic badges &amp; digital downloads.</p>
</div></div>
<main class="wrap">
<div class="cats">{"".join(cards)}</div>
</main>"""
    desc = "Shop every Odd-jack collection by niche: Halloween cats, trades pride, faith apparel, fishing humor, bookish tees, America 250th, planners, templates & Notion systems."
    return head("Shop by Niche — All Odd-jack Collections", desc, "niches/",
                EXP_ITEMS[0]["img"] if EXP_ITEMS else None) + body + FOOTER


def niche_home_cards_html():
    cards = []
    for n in NICHES:
        count = niche_count_line(n)
        cards.append(f'<a class="catcard" href="{BASE_URL}niches/{n["slug"]}/"><h3>{n["emoji"]} {esc(n["name"])}</h3>'
                     f'<p>{esc(n["tagline"])}</p><p class="count">{count}</p></a>')
    return "".join(cards)


def build_expansion(pages):
    """Write niche hub, niche landings, and item pages. Appends to pages list.
    Requires EXP_ITEMS loaded and web images copied (done in main())."""
    write("niches/index.html", niches_hub_page()); pages.append(("niches/", "0.9"))
    for n in NICHES:
        items = [i for i in EXP_ITEMS if i["niche"] is n]
        pdir = f"niches/{n['slug']}/"
        write(pdir + "index.html", niche_landing_page(n, items)); pages.append((pdir, "0.8"))
        for it in items:
            ipdir = f"niches/{n['slug']}/{it['slug']}/"
            write(ipdir + "index.html", expansion_product_page(it, EXP_ITEMS))
            pages.append((ipdir, "0.7"))
    print(f"Expansion: {len(EXP_ITEMS)} items across {len(NICHES)} niches")

# ---------------- daily drops ----------------
DAILY_SRC = os.path.expanduser("~/workspace/redbubble/designs/daily")
QUEUE_FILE = os.path.expanduser("~/workspace/goals/multiply-income-streams/crew/state/pipeline-queue.md")
DAILY_PRICE = 2.0  # Ko-fi fixed price for each daily design download (2026-10-02: $2 PWYW retired)

def slugify(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:60]

def load_daily():
    """Parse the pipeline queue for daily designs with their Redbubble/Ko-fi URLs,
    loading title/description/tags/image from each design dir's metadata.json."""
    rows = []
    with open(QUEUE_FILE) as f:
        for line in f:
            line = line.strip()
            if not line.startswith("|") or line.startswith("| Date") or line.startswith("|---"):
                continue
            cols = [c.strip() for c in line.split("|")]
            if len(cols) < 9:
                continue
            date, title, ddir, rb_cell, kofi_cell = cols[1], cols[2], cols[3], cols[4], cols[5]
            if not re.match(r"20\d\d-\d\d-\d\d", date) or not title:
                continue
            rb_m = re.search(r"https://www\.redbubble\.com/shop/ap/\d+", rb_cell)
            kofi_m = re.search(r"https://ko-fi\.com/s/[0-9a-f]+", kofi_cell)
            rows.append({"date": date, "title": title, "dir": ddir,
                         "rb_url": rb_m.group(0) if rb_m else None,
                         "kofi_url": kofi_m.group(0) if kofi_m else None})
    items = []
    for r in rows:
        ddir = os.path.expanduser(r["dir"])
        mf = os.path.join(ddir, "metadata.json")
        if not os.path.isfile(mf):
            print(f"WARN: daily metadata missing: {mf}")
            continue
        m = json.load(open(mf))
        img = None
        cand = m.get("filename")
        if cand and os.path.isfile(os.path.join(ddir, cand)):
            img = os.path.join(ddir, cand)
        else:
            for fn in sorted(os.listdir(ddir)):
                if fn.lower().endswith((".png", ".jpg", ".jpeg", ".webp")):
                    img = os.path.join(ddir, fn)
                    break
        if not img:
            print(f"WARN: daily image missing in {ddir}")
            continue
        slug = slugify(m.get("title") or r["title"])
        items.append({"date": r["date"], "slug": slug,
                      "title": m.get("title") or r["title"],
                      "description": m.get("description", ""),
                      "tags": m.get("tags", []),
                      "rb_url": r["rb_url"], "kofi_url": r["kofi_url"],
                      "cover_src": img, "img": None})
    items.sort(key=lambda x: (x["date"], x["slug"]), reverse=True)
    return items

def web_copy_daily(item):
    """Resize a daily design master to a web-sane JPEG in OUT/images."""
    from PIL import Image
    dest_name = f"daily-{item['date']}-{item['slug']}-web.jpg"
    dest = os.path.join(OUT, "images", dest_name)
    if os.path.isfile(dest) and os.path.getmtime(dest) >= os.path.getmtime(item["cover_src"]):
        item["img"] = dest_name
        return dest_name
    im = Image.open(item["cover_src"])
    if max(im.size) > MAX_WEB_PX:
        im = im.resize((int(im.width * MAX_WEB_PX / max(im.size)),
                        int(im.height * MAX_WEB_PX / max(im.size))), Image.LANCZOS)
    if im.mode in ("RGBA", "LA"):
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.split()[-1])
        im = bg
    elif im.mode != "RGB":
        im = im.convert("RGB")
    im.save(dest, "JPEG", quality=82, optimize=True)
    item["img"] = dest_name
    return dest_name

def daily_dir(item):
    return f"daily/{item['date']}-{item['slug']}/"

def daily_card(item):
    pdir = daily_dir(item)
    return (f'<a class="card" href="{BASE_URL}{pdir}">'
            f'<img src="{BASE_URL}images/{item["img"]}" alt="{esc(item["title"])}" loading="lazy">'
            f'<div class="t">{esc(item["title"])}</div><div class="p">{pfmt(DAILY_PRICE)}</div></a>')

def dual_cta(kofi_url, rb_url, kofi_live=True, rb_live=True):
    """Consistent two-button layout used on every design page:
    'Download on Ko-fi — $2' + 'Merch on Redbubble'. Fallback labels when
    the listing isn't live yet."""
    kl = "Download on Ko-fi — $2" if kofi_live else "Browse the Ko-fi shop"
    rl = "Merch on Redbubble" if rb_live else "Browse the Redbubble shop"
    return (f'<p><a class="btn" href="{esc(kofi_url)}" rel="noopener">{kl}</a> '
            f'<a class="btn alt" href="{esc(rb_url)}" rel="noopener">{rl}</a></p>')


def daily_product_page(item, all_items):
    pdir = daily_dir(item)
    kofi_url = item["kofi_url"] or SHOP_URL
    rb_url = item["rb_url"] or RB_SHOP
    btns = dual_cta(kofi_url, rb_url, kofi_live=bool(item["kofi_url"]),
                    rb_live=bool(item["rb_url"]))
    if item["kofi_url"] and item["rb_url"]:
        price_html = (f'<p class="price">{pfmt(DAILY_PRICE)} <span class="sub">USD · fixed price</span></p>')
        soon_html = ""
        ticks = ["Instant $2 download on Ko-fi",
                 "Original art by Odd Jack O.M.T.",
                 "Also on Redbubble tees, hoodies & stickers"]
    elif item["kofi_url"]:
        price_html = (f'<p class="price">{pfmt(DAILY_PRICE)} <span class="sub">USD · fixed price</span></p>')
        soon_html = '<p class="note">🚧 Redbubble merch for this design is still being uploaded — check the shop soon.</p>'
        ticks = ["Instant $2 download on Ko-fi",
                 "Original art by Odd Jack O.M.T.",
                 "Personal use only"]
    elif item["rb_url"]:
        price_html = '<p class="price">Available now</p>'
        soon_html = ""
        ticks = ["Original art by Odd Jack O.M.T.",
                 "Available on Redbubble tees, hoodies & stickers",
                 "Ko-fi $2 download coming soon"]
    else:
        price_html = '<p class="price">Coming soon</p>'
        soon_html = '<p class="note">🚧 Coming soon — this design is fresh out of the studio and isn\'t listed yet. Follow the shops so you don\'t miss the drop.</p>'
        ticks = ["Original art by Odd Jack O.M.T.",
                 "New drops land regularly — follow the shops"]
    tags_html = (f'<p class="tags">Tags: {esc(", ".join(item["tags"][:12]))}</p>'
                 if item["tags"] else "")
    same = [x for x in all_items if x is not item][:4]
    rel_html = "".join(daily_card(r) for r in same)
    body = f"""<main class="wrap">
<p class="crumb"><a href="{BASE_URL}">Home</a> › <a href="{BASE_URL}daily/">Daily Drops</a> › {esc(item['title'])}</p>
<div class="product">
<div><img src="{BASE_URL}images/{item['img']}" alt="{esc(item['title'])}"></div>
<div>
<h1>{esc(item['title'])}</h1>
{price_html}
{btns}
{soon_html}
<ul class="tick">{"".join(f"<li>{t}</li>" for t in ticks)}</ul>
<p>{esc(item['description'])}</p>
{tags_html}
</div>
</div>
<h2>More daily drops</h2>
<div class="grid">{rel_html}</div>
</main>"""
    ld_data = {"@context": "https://schema.org", "@type": "Product", "name": item["title"],
               "image": BASE_URL + "images/" + item["img"],
               "description": meta_desc(item["description"]),
               "brand": {"@type": "Brand", "name": "Odd-jack"},
               "offers": {"@type": "Offer", "priceCurrency": "USD", "price": str(DAILY_PRICE),
                          "availability": "https://schema.org/InStock",
                          "url": item["rb_url"] or item["kofi_url"] or RB_SHOP}}
    ld = '<script type="application/ld+json">\n' + json.dumps(ld_data, indent=2) + "\n</script>"
    return head(f"{item['title']} — Daily Drop | Odd-jack", meta_desc(item["description"]),
                pdir, item["img"], ld) + body + FOOTER

def daily_hub_page(items):
    groups = []
    for date in sorted({i["date"] for i in items}, reverse=True):
        cards = "".join(daily_card(i) for i in items if i["date"] == date)
        groups.append(f'<h2>{date}</h2><div class="grid">{cards}</div>')
    body = f"""<div class="hero"><div class="wrap">
<h1>📅 Daily Drops</h1>
<p>Fresh designs from the daily pipeline — cute animals, Halloween chaos &amp; seasonal kitties, three a day. Download any design on Ko-fi for a flat $2, or grab it as merch on Redbubble.</p>
</div></div>
<main class="wrap">
{"".join(groups)}
</main>"""
    desc = "Odd-jack daily design drops: three fresh cute-animal & Halloween designs a day. $2 downloads on Ko-fi, merch on Redbubble."
    return head("Daily Drops — New Odd-jack Designs Every Day", desc, "daily/",
                items[0]["img"] if items else None) + body + FOOTER

def build_daily(pages):
    write("daily/index.html", daily_hub_page(DAILY_ITEMS)); pages.append(("daily/", "0.85"))
    for it in DAILY_ITEMS:
        pdir = daily_dir(it)
        write(pdir + "index.html", daily_product_page(it, DAILY_ITEMS))
        pages.append((pdir, "0.7"))
    print(f"Daily: {len(DAILY_ITEMS)} designs")

# ---------------- morbid quotes ----------------
# 62 morbid-funny-quote designs. Masters:
#   ~/workspace/redbubble/designs/morbid-quotes/{01..31}/quote-NN.png
#   ~/workspace/redbubble/designs/morbid-quotes-batch2/{32..62}/quote-NN.png
# Listing URLs copied from the publishing trackers (Ko-fi "paid" column only;
# free/$0 listings are excluded per the new model):
#   ~/workspace/goals/multiply-income-streams/niche-expansion/morbid-quotes-publishing.md
#   ~/workspace/goals/multiply-income-streams/niche-expansion/morbid-quotes-batch2-publishing.md
MORBID_SRC1 = os.path.expanduser("~/workspace/redbubble/designs/morbid-quotes")
MORBID_SRC2 = os.path.expanduser("~/workspace/redbubble/designs/morbid-quotes-batch2")
MORBID_TRACKERS = [
    os.path.expanduser("~/workspace/goals/multiply-income-streams/niche-expansion/morbid-quotes-publishing.md"),
    os.path.expanduser("~/workspace/goals/multiply-income-streams/niche-expansion/morbid-quotes-batch2-publishing.md"),
]
MORBID_PRICE = 2.0  # flat $2 Ko-fi download under the new model


def load_morbid():
    """Load all 62 morbid quotes: exact quote text from metadata.json, RB/Ko-fi
    listing URLs from the publishing trackers."""
    info = {}  # n -> {"rb": url|None, "kofi": url|None}
    for tf in MORBID_TRACKERS:
        with open(tf) as f:
            for line in f:
                line = line.strip()
                if not line.startswith("|"):
                    continue
                cols = [c.strip() for c in line.split("|")]
                if len(cols) < 7 or not re.match(r"\d+$", cols[1]):
                    continue
                n, status, rb_cell, kofi_cell = int(cols[1]), cols[3], cols[4], cols[5]
                rb_m = re.search(r"https://www\.redbubble\.com/shop/ap/\d+", rb_cell)
                kofi_m = re.search(r"https://ko-fi\.com/s/[0-9a-f]+", kofi_cell)
                info[n] = {"rb": rb_m.group(0) if (status == "live" and rb_m) else None,
                           "kofi": kofi_m.group(0) if kofi_m else None}
    items = []
    for n in range(1, 63):
        src = MORBID_SRC1 if n <= 31 else MORBID_SRC2
        ddir = os.path.join(src, f"{n:02d}")
        mf = os.path.join(ddir, "metadata.json")
        if not os.path.isfile(mf):
            print(f"WARN: morbid metadata missing: {mf}")
            continue
        m = json.load(open(mf))
        img_src = os.path.join(ddir, f"quote-{n:02d}.png")
        if not os.path.isfile(img_src):
            print(f"WARN: morbid image missing: {img_src}")
            continue
        tr = info.get(n, {})
        kofi_url = tr.get("kofi") or SHOP_URL
        items.append({"num": n, "title": m["quote"],
                      "description": m.get("description", ""), "tags": m.get("tags", []),
                      "rb_url": tr.get("rb"), "kofi_url": kofi_url,
                      "kofi_fallback": not tr.get("kofi"),
                      "cover_src": img_src, "img": None, "price": MORBID_PRICE})
    items.sort(key=lambda x: x["num"])
    return items


def web_copy_morbid(item):
    """Resize a morbid quote master to a web-sane JPEG in OUT/images."""
    from PIL import Image
    dest_name = f"morbid-quote-{item['num']:02d}-web.jpg"
    dest = os.path.join(OUT, "images", dest_name)
    if os.path.isfile(dest) and os.path.getmtime(dest) >= os.path.getmtime(item["cover_src"]):
        item["img"] = dest_name
        return dest_name
    im = Image.open(item["cover_src"])
    if max(im.size) > MAX_WEB_PX:
        im = im.resize((int(im.width * MAX_WEB_PX / max(im.size)),
                        int(im.height * MAX_WEB_PX / max(im.size))), Image.LANCZOS)
    if im.mode in ("RGBA", "LA"):
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.split()[-1])
        im = bg
    elif im.mode != "RGB":
        im = im.convert("RGB")
    im.save(dest, "JPEG", quality=82, optimize=True)
    item["img"] = dest_name
    return dest_name


def morbid_dir(item):
    return f"morbid-quotes/{item['num']:02d}-{slugify(item['title'])}/"


def morbid_card(item):
    pdir = morbid_dir(item)
    return (f'<a class="card" href="{BASE_URL}{pdir}">'
            f'<img src="{BASE_URL}images/{item["img"]}" alt="{esc(item["title"])}" loading="lazy">'
            f'<div class="t">{esc(item["title"])}</div><div class="p">{pfmt(item["price"])}</div></a>')


def morbid_product_page(item, all_items):
    pdir = morbid_dir(item)
    kofi_url = item["kofi_url"]
    rb_url = item["rb_url"] or RB_SHOP
    btns = dual_cta(kofi_url, rb_url, kofi_live=not item["kofi_fallback"],
                    rb_live=bool(item["rb_url"]))
    soon_bits = []
    if item["kofi_fallback"]:
        soon_bits.append("🚧 The $2 Ko-fi download for this quote isn't live yet — browse the shop meanwhile.")
    if not item["rb_url"]:
        soon_bits.append("🚧 Redbubble merch for this quote is still being uploaded — check the shop soon.")
    soon_html = "".join(f'<p class="note">{b}</p>' for b in soon_bits)
    price_html = (f'<p class="price">{pfmt(item["price"])} <span class="sub">USD · fixed price</span></p>')
    ticks = ["Instant $2 download on Ko-fi",
             "Deadpan morbid humor by Odd Jack O.M.T.",
             "Also on Redbubble tees, hoodies & stickers",
             "Personal use only"]
    tags_html = (f'<p class="tags">Tags: {esc(", ".join(item["tags"][:12]))}</p>'
                 if item["tags"] else "")
    same = [x for x in all_items if x is not item]
    rel = [same[(item["num"] - 1 + i) % len(same)] for i in (1, 2, 3, 4)]
    rel_html = "".join(morbid_card(r) for r in rel)
    body = f"""<main class="wrap">
<p class="crumb"><a href="{BASE_URL}">Home</a> › <a href="{BASE_URL}morbid-quotes/">Morbid Funny Quotes</a> › {esc(item['title'])}</p>
<div class="product">
<div><img src="{BASE_URL}images/{item['img']}" alt="{esc(item['title'])}"></div>
<div>
<h1>{esc(item['title'])}</h1>
{price_html}
{btns}
{soon_html}
<ul class="tick">{"".join(f"<li>{t}</li>" for t in ticks)}</ul>
<p>{esc(item['description'])}</p>
{tags_html}
</div>
</div>
<h2>More morbid quotes</h2>
<div class="grid">{rel_html}</div>
</main>"""
    ld_data = {"@context": "https://schema.org", "@type": "Product", "name": item["title"],
               "image": BASE_URL + "images/" + item["img"],
               "description": meta_desc(item["description"]),
               "brand": {"@type": "Brand", "name": "Odd-jack"},
               "offers": {"@type": "Offer", "priceCurrency": "USD", "price": str(item["price"]),
                          "availability": "https://schema.org/InStock",
                          "url": item["kofi_url"] if not item["kofi_fallback"] else SHOP_URL}}
    ld = '<script type="application/ld+json">\n' + json.dumps(ld_data, indent=2) + "\n</script>"
    return head(f"{item['title']} — Morbid Funny Quotes | Odd-jack",
                meta_desc(item["description"]), pdir, item["img"], ld) + body + FOOTER


def morbid_hub_page(items):
    cards = "".join(morbid_card(i) for i in items)
    body = f"""<div class="hero"><div class="wrap">
<h1>💀 Morbid Funny Quotes</h1>
<p>62 deadpan, sarcastic, slightly unhinged quotes for dark-humor lovers. Every design is a flat $2 instant download on Ko-fi — or grab it as a tee, hoodie, or sticker on Redbubble.</p>
<p><a class="btn" href="{SHOP_URL}" rel="noopener">Shop the Ko-fi store</a> <a class="btn alt" href="{RB_SHOP}" rel="noopener">Odd-jack on Redbubble</a></p>
</div></div>
<main class="wrap">
<h2>All 62 morbid quotes</h2>
<div class="grid">{cards}</div>
<p><a class="btn" href="{SHOP_URL}" rel="noopener">Shop all designs on Ko-fi</a></p>
</main>"""
    desc = "62 morbid funny quote designs: deadpan sarcastic quotes as $2 instant downloads on Ko-fi and Redbubble merch. Dark humor stickers, tees & wall art by Odd-jack."
    return head("Morbid Funny Quotes — 62 Deadpan Designs | Odd-jack", desc, "morbid-quotes/",
                items[0]["img"] if items else None) + body + FOOTER


def build_morbid(pages):
    write("morbid-quotes/index.html", morbid_hub_page(MORBID_ITEMS)); pages.append(("morbid-quotes/", "0.9"))
    for it in MORBID_ITEMS:
        pdir = morbid_dir(it)
        write(pdir + "index.html", morbid_product_page(it, MORBID_ITEMS))
        pages.append((pdir, "0.7"))
    print(f"Morbid: {len(MORBID_ITEMS)} designs "
          f"({sum(1 for i in MORBID_ITEMS if i['rb_url'])} RB live, "
          f"{sum(1 for i in MORBID_ITEMS if i['kofi_fallback'])} Ko-fi fallback)")

# ---------------- $16 bundles ----------------
# Real bundle definitions (Workstream B, 2026-10-02):
#   ~/workspace/goals/multiply-income-streams/niche-expansion/bundles-16usd.md
# Per-bundle format:
#   ## <Bundle title>
#   - **Niche:** X
#   - **ZIP:** `bundles/NN-...-bundle.zip`      (relative to BUNDLE_SRC)
#   - **Cover (1080px):** `bundles/NN-...-cover.jpg`
#   - **Ko-fi URL:** _pending publishing_        (or a real URL once published)
#   **Designs included:**
#   1. <exact design title>
#   ...
#   **Suggested description:**
#   <paragraph>
#   **Suggested tags:** a, b, c
# "## Remainders" / "## Notes" sections are not bundles and are skipped.
BUNDLE_SRC = os.path.expanduser("~/workspace/goals/multiply-income-streams/niche-expansion")
BUNDLES_FILE = os.path.join(BUNDLE_SRC, "bundles-16usd.md")
BUNDLE_PRICE = 16


def _meta_val(s, key):
    m = re.match(r"^-?\s*\*\*" + re.escape(key) + r":\*\*\s*(.*)$", s)
    return m.group(1).strip() if m else None


def _backticked(s):
    m = re.search(r"`([^`]+)`", s)
    return m.group(1) if m else ""


def load_bundles():
    if not os.path.isfile(BUNDLES_FILE):
        print(f"INFO: {BUNDLES_FILE} not present — building bundle placeholder hub only")
        return []
    bundles = []
    cur = None
    state = None
    with open(BUNDLES_FILE) as f:
        for raw in f:
            line = raw.rstrip("\n")
            s = line.strip()
            if s.startswith("## "):
                if cur:
                    bundles.append(cur)
                title = s[3:].strip()
                if title.lower().startswith("remainder") or title.lower() == "notes":
                    cur = None
                    state = None
                    continue
                cur = {"title": title, "niche": "", "zip": "", "cover": "",
                       "kofi": "", "designs": [], "description": "", "tags": []}
                state = None
                continue
            if cur is None:
                continue
            if s == "---":
                state = None
                continue
            v = _meta_val(s, "Niche")
            if v is not None:
                cur["niche"] = v
                continue
            v = _meta_val(s, "ZIP")
            if v is not None:
                cur["zip"] = _backticked(v)
                continue
            v = _meta_val(s, "Cover (1080px)")
            if v is not None:
                cur["cover"] = _backticked(v)
                continue
            v = _meta_val(s, "Ko-fi URL")
            if v is not None:
                m = re.search(r"https://ko-fi\.com/\S+", v)
                cur["kofi"] = m.group(0) if m else ""
                continue
            if s == "**Designs included:**":
                state = "designs"
                continue
            if s == "**Suggested description:**":
                state = "desc"
                continue
            v = _meta_val(s, "Suggested tags")
            if v is not None:
                cur["tags"] = [t.strip() for t in v.split(",") if t.strip()]
                state = None
                continue
            if state == "designs":
                m = re.match(r"^\d+\.\s+(.+)$", s)
                if m:
                    cur["designs"].append(m.group(1).strip())
                elif s:
                    state = None
                continue
            if state == "desc" and s and not s.startswith("**"):
                cur["description"] = (cur["description"] + " " + s).strip()
    if cur:
        bundles.append(cur)
    for b in bundles:
        b["slug"] = os.path.basename(b["zip"]).replace("-bundle.zip", "") if b["zip"] else slugify(b["title"])
    return [b for b in bundles if b["title"] and b["designs"]]


def norm_title(t):
    return re.sub(r"[^a-z0-9]", "", t.lower())


def build_design_index():
    """Normalized design title -> (page_dir, web_img, display_title)."""
    idx = {}

    def add(title, pdir, img):
        t = norm_title(title)
        if t and t not in idx:
            idx[t] = (pdir, img, title)
    for it in MORBID_ITEMS:
        add(it["title"], morbid_dir(it), it["img"])
    for it in ITEMS:
        add(it["title"], f"designs/{it['num']:02d}-{it['slug']}/", it["img"])
    for it in DAILY_ITEMS:
        add(it["title"], daily_dir(it), it["img"])
    return idx


def resolve_bundle_design(ref, design_idx):
    return design_idx.get(norm_title(ref))


def _zip_match(names, title):
    slug = slugify(title)
    for n in names:
        if slug and slug in os.path.basename(n).lower():
            return n
    for n in names:
        if slug[:30] and slug[:30] in os.path.basename(n).lower():
            return n
    return None


def web_copy_bundle_cover(b):
    """Web-sized copy of the bundle cover art."""
    from PIL import Image
    src = os.path.join(BUNDLE_SRC, b["cover"])
    if not os.path.isfile(src):
        print(f"WARN: bundle cover missing: {src}")
        return None
    dest_name = f"bundle-{b['slug']}-cover.jpg"
    dest = os.path.join(OUT, "images", dest_name)
    if os.path.isfile(dest) and os.path.getmtime(dest) >= os.path.getmtime(src):
        return dest_name
    im = Image.open(src)
    if max(im.size) > MAX_WEB_PX:
        im = im.resize((int(im.width * MAX_WEB_PX / max(im.size)),
                        int(im.height * MAX_WEB_PX / max(im.size))), Image.LANCZOS)
    if im.mode in ("RGBA", "LA"):
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.split()[-1])
        im = bg
    elif im.mode != "RGB":
        im = im.convert("RGB")
    im.save(dest, "JPEG", quality=82, optimize=True)
    return dest_name


def web_copy_bundle_thumb(b, i, title, zf, zip_names, zip_mtime):
    """Thumbnail for a bundle design that has no site page: extract its master
    from the bundle ZIP and make a web-sized copy. Returns img name or None."""
    from PIL import Image
    import io
    dest_name = f"bundle-{b['slug']}-{i:02d}-web.jpg"
    dest = os.path.join(OUT, "images", dest_name)
    if os.path.isfile(dest) and os.path.getmtime(dest) >= zip_mtime:
        return dest_name
    entry = _zip_match(zip_names, title)
    if not entry:
        print(f"WARN: no ZIP master for bundle design: {title}")
        return None
    im = Image.open(io.BytesIO(zf.read(entry)))
    if max(im.size) > MAX_WEB_PX:
        im = im.resize((int(im.width * MAX_WEB_PX / max(im.size)),
                        int(im.height * MAX_WEB_PX / max(im.size))), Image.LANCZOS)
    if im.mode in ("RGBA", "LA"):
        bg = Image.new("RGB", im.size, (255, 255, 255))
        bg.paste(im, mask=im.split()[-1])
        im = bg
    elif im.mode != "RGB":
        im = im.convert("RGB")
    im.save(dest, "JPEG", quality=82, optimize=True)
    return dest_name


def bundle_designs_resolved(b, design_idx):
    """Resolve each of the bundle's 10 design titles to site pages; for
    designs with no site page, extract a thumbnail from the bundle ZIP.
    Returns list of (title, page_dir|None, img_name|None)."""
    import zipfile
    zf = None
    zip_names = []
    zip_mtime = 0
    zip_path = os.path.join(BUNDLE_SRC, b["zip"]) if b["zip"] else ""
    if os.path.isfile(zip_path):
        zf = zipfile.ZipFile(zip_path)
        zip_names = [n for n in zf.namelist() if not n.endswith("/")]
        zip_mtime = os.path.getmtime(zip_path)
    out = []
    for i, title in enumerate(b["designs"], 1):
        hit = resolve_bundle_design(title, design_idx)
        if hit:
            out.append((title, hit[0], hit[1]))
        elif zf:
            img = web_copy_bundle_thumb(b, i, title, zf, zip_names, zip_mtime)
            out.append((title, None, img))
        else:
            print(f"WARN: bundle ZIP missing, cannot thumb: {title}")
            out.append((title, None, None))
    if zf:
        zf.close()
    return out


def bundle_page(b, designs):
    pdir = f"bundles/{b['slug']}/"
    kofi_url = b["kofi"] or SHOP_URL
    kofi_placeholder = not b["kofi"]
    cover_img = web_copy_bundle_cover(b)
    live = [(t, pg, img) for (t, pg, img) in designs if img]
    cards = []
    for t, pg, img in live:
        inner = (f'<img src="{BASE_URL}images/{img}" alt="{esc(t)}" loading="lazy">'
                 f'<div class="t">{esc(t)}</div>')
        cards.append(f'<a class="card" href="{BASE_URL}{pg}">{inner}</a>' if pg
                     else f'<div class="card">{inner}</div>')
    missing = [t for (t, pg, img) in designs if not img]
    missing_html = (f'<p class="missing">Artwork coming soon for: {esc(", ".join(missing))}</p>'
                    if missing else "")
    cta_note = ('<p class="tags">🚧 The Ko-fi bundle listing is being published — this links the Ko-fi shop for now.</p>'
                if kofi_placeholder else "")
    tags_html = (f'<p class="tags">Tags: {esc(", ".join(b["tags"][:15]))}</p>'
                 if b["tags"] else "")
    body = f"""<main class="wrap">
<p class="crumb"><a href="{BASE_URL}">Home</a> › <a href="{BASE_URL}bundles/">$16 Bundles</a> › {esc(b['title'])}</p>
<div class="product">
<div><img src="{(BASE_URL + 'images/' + cover_img) if cover_img else ''}" alt="{esc(b['title'])}"></div>
<div>
<h1>{esc(b['title'])}</h1>
<p class="price">{pfmt(BUNDLE_PRICE)} <span class="sub">USD · fixed price</span></p>
<p><a class="btn" href="{esc(kofi_url)}" rel="noopener">Get the bundle on Ko-fi — $16</a></p>
{cta_note}
<ul class="tick"><li>{len(live)} designs, one price — save vs. buying the $2 singles</li><li>Instant ZIP download on Ko-fi</li><li>Full-resolution masters, original art by Odd Jack O.M.T.</li><li>Personal use only</li></ul>
<p>{esc(b['description'])}</p>
{tags_html}
</div>
</div>
<h2>What's inside</h2>
<div class="grid">{"".join(cards)}</div>
{missing_html}
</main>"""
    ld = jsonld(b["title"], b["description"] or b["title"], cover_img or "",
                BUNDLE_PRICE, kofi_url)
    return head(f"{b['title']} — $16 Bundle | Odd-jack",
                meta_desc(b["description"] or b["title"]), pdir, cover_img, ld) + body + FOOTER


def bundles_hub_page(bundles):
    if bundles:
        cards = "".join(
            f'<a class="card" href="{BASE_URL}bundles/{b["slug"]}/">'
            f'<img src="{BASE_URL}images/bundle-{b["slug"]}-cover.jpg" alt="{esc(b["title"])}" loading="lazy">'
            f'<div class="t">{esc(b["title"])}</div>'
            f'<div class="p">{pfmt(BUNDLE_PRICE)} · {len(b["designs"])} designs</div></a>'
            for b in bundles)
        intro = ("<p>Bundle up and save. Each pack groups 10 designs into one $16 instant download "
                 "on Ko-fi — less than the cost of the $2 singles bought separately.</p>")
    else:
        cards = ""
        intro = ("<p>🚧 Our $16 bundle packs are being assembled right now — 10 designs per bundle, "
                 "one flat price. Check back soon.</p>")
    body = f"""<div class="hero"><div class="wrap">
<h1>🎁 $16 Bundle Packs</h1>
<p>Ten designs. One price. Every bundle is a $16 instant download on Ko-fi.</p>
<p><a class="btn" href="{SHOP_URL}" rel="noopener">Browse the Ko-fi shop</a></p>
</div></div>
<main class="wrap">
{intro}
<div class="grid">{cards}</div>
</main>"""
    desc = "Odd-jack $16 bundle packs: 10 designs per bundle as one instant download on Ko-fi. Morbid quotes, Halloween kitties, Halloween animals, Christmas & kawaii bundles."
    return head("$16 Bundle Packs | Odd-jack", desc, "bundles/",
                f"bundle-{bundles[0]['slug']}-cover.jpg" if bundles else None) + body + FOOTER


def build_bundles(pages):
    bundles = load_bundles()
    design_idx = build_design_index()
    write("bundles/index.html", bundles_hub_page(bundles)); pages.append(("bundles/", "0.9"))
    n_thumb = 0
    for b in bundles:
        designs = bundle_designs_resolved(b, design_idx)
        n_thumb += sum(1 for (_, pg, _) in designs if pg is None)
        pdir = f"bundles/{b['slug']}/"
        write(pdir + "index.html", bundle_page(b, designs))
        pages.append((pdir, "0.7"))
    print(f"Bundles: {len(bundles)} bundle pages ({n_thumb} ZIP-extracted thumbnails)")

EXP_ITEMS = []
DAILY_ITEMS = []
MORBID_ITEMS = []
# ---------------- build ----------------
ITEMS = load_manifests()

def write(path, content):
    full = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w") as f:
        f.write(content)

def main():
    global ITEMS, EXP_ITEMS, DAILY_ITEMS, MORBID_ITEMS
    ITEMS = load_manifests()
    EXP_ITEMS = load_expansion()
    DAILY_ITEMS = load_daily()
    MORBID_ITEMS = load_morbid()
    os.makedirs(f"{OUT}/images", exist_ok=True)
    # copy images
    missing = []
    for it in ITEMS:
        src = f"{SRC}/products/{it['img']}"
        if os.path.exists(src):
            shutil.copy2(src, f"{OUT}/images/{it['img']}")
        else:
            missing.append(it['img'])
    for p in PACKS:
        if os.path.exists(p["src_img"]):
            shutil.copy2(p["src_img"], f"{OUT}/images/{p['img']}")
        else:
            missing.append(p["img"])
    if missing:
        print("MISSING IMAGES:", missing)
    for it in EXP_ITEMS:
        web_copy_image(it)
    for it in DAILY_ITEMS:
        web_copy_daily(it)
    for it in MORBID_ITEMS:
        web_copy_morbid(it)

    pages = []  # (path, priority)
    write("index.html", homepage()); pages.append(("", "1.0"))
    for it in ITEMS:
        pdir = f"designs/{it['num']:02d}-{it['slug']}/"
        write(pdir + "index.html", product_page(it)); pages.append((pdir, "0.8"))
    for p in PACKS:
        pdir = f"packs/{p['slug']}/"
        write(pdir + "index.html", pack_page(p)); pages.append((pdir, "0.7"))

    cats = [
        ("halloween/", "70 Halloween Cat Art Designs — Spooky Cute Kitties",
         "70 Halloween Cat Art Designs — Spooky Cute Kitties | Odd-jack",
         "Shop 70 spooky-cute Halloween cat art designs: ghost kitties, witch cats, pumpkin patch art & haunted Halloween wallpapers. $2 instant downloads.",
         ["Looking for the cutest Halloween cat art on the internet? You've found it. This collection packs 70 original spooky-cute kitty designs — from Ghost Ship Kitty sailing haunted seas to Pumpkin Spice Latte Kitty sipping fall's favorite drink.",
          "Every design is a $2 instant download on Ko-fi. Use them as Halloween phone wallpapers, print them as October wall art, or turn them into stickers for your laptop and water bottle. New Halloween drops land weekly, so check back often — or follow the Ko-fi shop to get notified."],
         ITEMS),
        ("cat-wallpapers/", "Kawaii Cat Phone Wallpapers — Cute Cat Backgrounds",
         "Kawaii Cat Phone Wallpapers — Cute Cat Backgrounds | Odd-jack",
         "Cute kawaii cat phone wallpapers: Halloween kitties, elemental cats & more. Vertical high-res backgrounds, $2 instant downloads.",
         ["Give your phone a glow-up with kawaii cat wallpapers. Every Odd-jack design is drawn in tall vertical format made for phone screens — Halloween kitties, elemental cats, and spooky-cute scenes that look sharp on any lock screen.",
          "Each wallpaper is a $2 instant download: buy once, keep forever, swap whenever the mood strikes. Looking for autumn vibes? Start with the Halloween collection below."],
         ITEMS),
        ("printable-wall-art/", "Printable Cat Wall Art — Cute Halloween Prints",
         "Printable Cat Wall Art — Cute Halloween Prints | Odd-jack",
         "Printable cute cat wall art: high-res Halloween kitty prints ready to download, print & frame. $2 instant downloads by Odd-jack.",
         ["Decorate for spooky season (or all year) with printable cat wall art. These high-resolution designs print beautifully at home or at any print shop — frame a single statement piece or build a whole gallery wall of kitties.",
          "Every print is a $2 instant download with personal-use rights. Browse the full Halloween collection below and find your new favorite wall."],
         ITEMS),
        ("sticker-art/", "Cute Cat Sticker Art — Kawaii Sticker Designs",
         "Cute Cat Sticker Art — Kawaii Sticker Designs | Odd-jack",
         "Kawaii cat sticker art: cute Halloween & everyday kitty designs made for sticker printing. $2 instant downloads.",
         ["Stickers make everything better, and these kawaii cat designs were born for it. Download any design and print it on sticker paper at home, or upload it to your favorite sticker printing service for pro-quality vinyl stickers.",
          "Laptops, water bottles, journals, phone cases — stick a spooky-cute kitty on all of it. Start with the dedicated sticker pack or pick any Halloween design below."],
         ITEMS),
    ]
    for path, h1, title, desc, paras, items in cats:
        write(path + "index.html", category_page(path, h1, title, desc, paras, items))
        pages.append((path, "0.9"))

    # niche expansion: hub, niche landings, item pages
    build_expansion(pages)

    # daily drops: hub + item pages
    build_daily(pages)

    # morbid quotes: hub + 62 item pages
    build_morbid(pages)

    # $16 bundles: hub + per-bundle pages from bundles-16usd.md
    build_bundles(pages)

    # sitemap
    sm = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for path, pri in pages:
        sm.append(f"  <url><loc>{esc(BASE_URL + path)}</loc><lastmod>{TODAY}</lastmod>"
                  f"<changefreq>weekly</changefreq><priority>{pri}</priority></url>")
    sm.append("</urlset>")
    write("sitemap.xml", "\n".join(sm))
    write("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE_URL}sitemap.xml\n")

    print(f"Built {len(pages)} pages + sitemap.xml + robots.txt")
    print(f"Images copied: {len(os.listdir(f'{OUT}/images'))}")

if __name__ == "__main__":
    main()
