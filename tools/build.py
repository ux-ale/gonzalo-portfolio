#!/usr/bin/env python3
"""Generate the site's HTML pages from tools/projects.py.

    python3 tools/build.py

Writes index.html, works/index.html and work/<slug>/index.html (option 1),
then runs build_v2.py to build_v5.py for options 2-5 under /2/ to /5/.
Images are read from assets/work/<slug>/ in file-name order (01.jpg, 02.jpg, ...);
the first one is the project's cover. Edit the text in projects.py or the
templates below, then run this again. Pure Python, no dependencies.
"""
import os, sys, glob, struct, json
from html import escape as e

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from projects import P, R  # noqa: E402

NAME = "gonzalo ausejo"
EMAIL = "gonzaloausejo@hotmail.com"
BEHANCE = "https://www.behance.net/gonausejo"
YEAR = 2026

# ---------- choices for the home page ----------
HERO = ["dreams/02.jpg", "mcdonalds-thank-goodness/01.jpg", "playstation-portal/02.jpg", "dont-play-and-drive/02.jpg"]
FEATURED = [("colonels-quest", "01.jpg"), ("emirates", "02.jpg"), ("colonel-shield", "02.jpg"), ("doritos", "02.jpg")]
STRIP = ["kfc-pubg-mobile", "eyewa", "mcdelivery-delivered-fast", "lan-flower", "low-poly-fruits", "kfc-twister",
         "mcwings", "puck", "hude-hearts", "mcdonalds-portraits", "playstation-social", "dreams"]
MENU_IMGS = ["dreams/01.jpg", "emirates/03.jpg", "../img/portrait.jpg", "doritos/03.jpg"]
CATS = [("all", "All"), ("Campaign", "Campaigns"), ("Retouching", "Retouching"), ("Personal", "Personal")]

SERVICES = [
    ("Creative Direction", "Campaign ideas from the first insight to launch, across film, print, social and in-store activations."),
    ("Art Direction", "Key visuals and campaign looks for food, gaming and lifestyle brands."),
    ("Retouching & Compositing", "Enhancing and transforming images, turning ordinary shots into extraordinary visual stories."),
    ("CGI & Digital Art", "3D, matte painting and digital illustration, from low-poly fruit to whales in the clouds."),
]
RECOGNITION = [
    ("2019", "Silver, Dubai Young Lynx — Print", "Dubai"),
    ("2016", "Shortlist, Dubai Lynx — Crafting", "Dubai"),
    ("2016", "Shortlist, New York Festivals — Print", "New York"),
]
CLIENTS = ["KFC", "McDonald's", "PlayStation", "Emirates", "Burger King", "Doritos",
           "PUBG Mobile", "SteelSeries", "Eyewa", "Puck", "LAN Airlines", "BCP"]


# ---------- helpers ----------
def jpeg_size(path):
    with open(path, "rb") as f:
        f.read(2)
        while True:
            b = f.read(1)
            while b and b != b"\xff":
                b = f.read(1)
            while b == b"\xff":
                b = f.read(1)
            if not b:
                return 1, 1
            m = b[0]
            ln = struct.unpack(">H", f.read(2))[0]
            if m in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                f.read(1)
                h, w = struct.unpack(">HH", f.read(4))
                return w, h
            f.read(ln - 2)


def images(slug):
    files = sorted(glob.glob(os.path.join(ROOT, "assets", "work", slug, "*.jpg")))
    return [dict(src=f"/assets/work/{slug}/{os.path.basename(f)}", size=jpeg_size(f)) for f in files]


def roll(text):
    return f'<span class="roll"><span data-text="{e(text)}">{e(text)}</span></span>'


THUMB_PX = 1100  # long edge of the small copies used in grids, strip, menu


def thumb(src):
    """Small copy of /assets/work/<slug>/NN.jpg at /assets/work/<slug>/t/NN.jpg.
    Made with macOS `sips` when missing; falls back to the full image elsewhere."""
    if not src.startswith("/assets/"):
        return src
    full = os.path.join(ROOT, src.lstrip("/"))
    d, name = os.path.split(full)
    small = os.path.join(d, "t", name)
    if not os.path.exists(small) or os.path.getmtime(small) < os.path.getmtime(full):
        os.makedirs(os.path.dirname(small), exist_ok=True)
        rc = os.system(f'sips -s format jpeg -s formatOptions 68 -Z {THUMB_PX} "{full}" --out "{small}" >/dev/null 2>&1')
        if rc != 0 or not os.path.exists(small):
            return src
    return "/" + os.path.relpath(small, ROOT).replace(os.sep, "/")


def media(src, size=None, cls="", ratio=None, alt="", eager=False, reveal=True):
    r = ratio or (f"{size[0]} / {size[1]}" if size else None)
    style = f' style="aspect-ratio:{r}"' if r else ""
    load = "eager" if eager else "lazy"
    rv = " data-reveal" if reveal else ""
    return (f'<div class="media {cls}"{rv}{style}>'
            f'<img src="{e(src)}" alt="{e(alt)}" loading="{load}" decoding="async"></div>')


def clamp_ratio(size, lo=0.72, hi=1.5):
    r = size[0] / size[1]
    r = max(lo, min(hi, r))
    return f"{r:.3f}"


# projects whose cover should not be their first image
COVERS = {"colonel-shield": "02.jpg"}

ALL = P + R
for p in ALL:
    imgs = images(p["slug"])
    want = COVERS.get(p["slug"])
    if want:
        imgs.sort(key=lambda im: not im["src"].endswith("/" + want))
    p["images"] = imgs
    p["cover"] = imgs[0]
BY = {p["slug"]: p for p in ALL}

feat_slugs = [s for s, _ in FEATURED]
rest = [p for p in ALL if p["slug"] not in feat_slugs]
rest.sort(key=lambda p: -(p["year"] or 2023))
ORDER = [BY[s] for s in feat_slugs] + rest


def yr(p):
    return str(p["year"]) if p["year"] else p["cat"]


# ---------- shared chrome ----------
OPTIONS = ["", "/2", "/3", "/4", "/5"]  # where each design lives; the switcher shows them as 1-5


def switcher(path):
    """The numbered dots in the top bar that jump between the designs.
    Keeps you on the same page where the other design has it."""
    cur = next(i for i in range(len(OPTIONS) - 1, -1, -1) if path.startswith(OPTIONS[i] + "/"))
    rel = path[len(OPTIONS[cur]):]
    if rel == "/404.html":
        rel = "/"
    out = []
    for i, base in enumerate(OPTIONS):
        r = rel
        if base == "/3" and r == "/works/":
            r = "/#work"  # option 3 shows all the work on its home page
        if base == "/5" and r == "/works/":
            r = "/"  # option 5's home page is the grid of all the work
        if base != "/5" and r in ("/about/", "/contact/"):
            r = "/"  # only option 5 has separate about and contact pages
        if i == cur:
            out.append(f'<a class="on" href="{e(path)}" aria-current="page" title="Option {i + 1}"><span>{i + 1}</span></a>')
        else:
            out.append(f'<a href="{e(base + r)}" title="Option {i + 1}"><span>{i + 1}</span></a>')
    return f'<nav class="opt" aria-label="Design options">{"".join(out)}</nav>'


def head(title, desc, image, path):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="https://gonzaloausejo.com{e(image)}">
<meta property="og:url" content="https://gonzaloausejo.com{e(path)}">
<meta name="theme-color" content="#0e0e0d">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://api.fontshare.com" crossorigin>
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://api.fontshare.com/v2/css?f[]=switzer@300,400,500,700&display=swap">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Geist+Mono:wght@400;500&display=swap">
<link rel="stylesheet" href="/assets/css/site.css">
</head>
<body>
<div class="veil" aria-hidden="true"></div>
<header class="nav">
  <a class="label brand" href="/">{NAME}®</a>
  <span class="label clock"><b>Dubai</b><span data-clock></span>{switcher(path)}</span>
  <span class="label avail"><i class="dot"></i>Available for projects</span>
  <button class="label menu-btn" aria-expanded="false" aria-controls="menu"><span class="t">Menu</span><i class="plus"></i></button>
</header>
<nav class="menu" id="menu" aria-label="Menu">
  <div class="menu-media">{''.join(f'<img src="{thumb('/assets/work/' + m)}" alt=""{" class=on" if i == 0 else ""} loading="lazy">' for i, m in enumerate(MENU_IMGS))}</div>
  <div class="menu-panel">
    <ul class="menu-list">
      <li><a href="/"><span class="num">(01)</span><span>Home</span><span class="arr">→</span></a></li>
      <li><a href="/works/"><span class="num">(02)</span><span>Works</span><span class="arr">→</span></a></li>
      <li><a href="/#about-me"><span class="num">(03)</span><span>About</span><span class="arr">→</span></a></li>
      <li><a href="/#contact"><span class="num">(04)</span><span>Contact</span><span class="arr">→</span></a></li>
    </ul>
    <div class="menu-foot label">
      <a href="mailto:{EMAIL}">{EMAIL}</a>
      <div class="grp"><a href="{BEHANCE}" target="_blank" rel="noopener">Behance</a></div>
      <span>Dubai <span data-clock="short"></span></span>
    </div>
  </div>
</nav>
<div class="cursor label" aria-hidden="true">View</div>
"""


def footer():
    return f"""<footer class="foot">
  <div class="foot-grid">
    <div><span class="label brand">{NAME}®</span><a>Creative director &amp; retoucher</a><a>Dubai, UAE</a></div>
    <div><span class="label muted">Pages</span><a href="/">Home</a><a href="/works/">Works</a><a href="/#about-me">About</a><a href="/#contact">Contact</a></div>
    <div><span class="label muted">Social</span><a href="{BEHANCE}" target="_blank" rel="noopener">Behance</a></div>
    <div><span class="label muted">Contact</span><a href="mailto:{EMAIL}">{EMAIL}</a></div>
    <div><span class="label muted">Local time</span><a>Dubai <span data-clock="short"></span></a></div>
  </div>
  <div class="foot-name" aria-hidden="true">{NAME}</div>
  <div class="foot-bot label muted"><span>© {YEAR} {NAME}</span><a href="#" data-top>Back to top ↑</a></div>
</footer>
<script src="/assets/js/gl.js"></script>
<script src="/assets/js/site.js"></script>
</body>
</html>
"""


# ---------- home ----------
def home():
    hero_imgs = "".join(f'<img src="/assets/work/{h}" alt=""{" class=on" if i == 0 else ""}>' for i, h in enumerate(HERO))
    feats = []
    for slug, f in FEATURED:
        p = BY[slug]
        src = f"/assets/work/{slug}/{f}"
        feats.append(f"""
  <section class="feature">
    <div class="feature-bg" style="background-image:url('{thumb(src)}')"></div>
    <a class="feature-card" href="/work/{slug}/" data-zoom data-cursor="View">{media(src, alt=p['title'])}</a>
    <div class="feature-row"><span class="title">{e(p['title'])}</span><span class="label">{e(yr(p))}</span></div>
  </section>""")
    strip_items = "".join(
        f'<a href="/work/{s}/" data-zoom data-cursor="View">{media(thumb(BY[s]["cover"]["src"]), alt=BY[s]["title"], reveal=False, eager=True)}</a>'
        for s in STRIP)
    services = "".join(f"""
    <div class="acc-item">
      <button class="acc-head" aria-expanded="false"><span class="num">({i:02d})</span><span>{e(t)}</span><i class="plus"></i></button>
      <div class="acc-body"><div><p>{e(d)}</p></div></div>
    </div>""" for i, (t, d) in enumerate(SERVICES, 1))
    rec = "".join(f"<div><span>{a}</span><span>{e(b)}</span><span>{e(c)}</span></div>" for a, b, c in RECOGNITION)
    clients = "".join(f'<span class="label">{e(c)}</span>' for c in CLIENTS)
    return head(f"{NAME} — Creative director & retoucher, Dubai",
                "Portfolio of Gonzalo Ausejo, creative director and retoucher based in Dubai. Campaigns for KFC, McDonald's, PlayStation, Emirates and more.",
                "/assets/work/" + HERO[0], "/") + f"""
<main>
  <section class="hero">
    <div class="hero-stage">{hero_imgs}</div>
    <div class="hero-shade"></div>
    <div class="hero-ui">
      <div class="hero-meta label fade-in"><span>Creative director</span><span>Based in Dubai</span><span>Portfolio {YEAR}</span><a href="#about">Scroll ↓</a></div>
      <h1 class="hero-name fade-in" style="--d:.1s">{NAME}</h1>
      <div class="hero-count label fade-in" style="--d:.2s"><span class="n">01 / {len(HERO):02d}</span><span class="hero-bar"><i></i></span></div>
    </div>
  </section>

  <section class="about" id="about">
    <div>
      <span class="label muted">(About)</span>
      <div class="idx"><span class="big">02</span><span class="label">Creative director, Dubai</span></div>
    </div>
    <div class="about-copy">
      <p class="h-m" data-words>I specialize in enhancing and transforming images,<br>turning ordinary shots into extraordinary visual stories.</p>
      <a class="label link-u" href="#about-me">{roll("More about me →")}</a>
    </div>
  </section>

  <div class="stack">{''.join(feats)}
  </div>

  <a class="all-works" href="/works/"><span class="h-m">See all works<sup>({len(ALL)})</sup></span><span class="arr">→</span></a>

  <div class="strip-wrap"><div class="strip-tilt"><div class="strip">{strip_items}{strip_items}</div></div></div>

  <section class="services">
    <span class="label muted">(Services)</span>
    <div class="acc">{services}
    </div>
  </section>

  <section class="bio" id="about-me">
    {media("/assets/img/portrait.jpg", ratio="4 / 5", alt="Gonzalo Ausejo")}
    <div class="bio-copy">
      <span class="label muted">(About)</span>
      <p class="h-m" data-words>I'm Gonzalo Ausejo, a creative director and retoucher based in Dubai.</p>
      <div class="rows label" data-up>{rec}</div>
      <a class="label link-u" href="{BEHANCE}" target="_blank" rel="noopener">{roll("Behance ↗")}</a>
    </div>
  </section>

  <section class="clients">
    <span class="label muted">(Selected clients)</span>
    <div class="client-grid">{clients}</div>
  </section>

  <section class="contact" id="contact">
    <span class="label muted">(Contact)</span>
    <h2 class="h-l"><a href="mailto:{EMAIL}">{roll("Let's work together")}</a></h2>
    <a class="mail" href="mailto:{EMAIL}">{EMAIL}</a>
  </section>
</main>
""" + footer()


# ---------- works ----------
def works():
    cols = []
    rows = []
    for p in ORDER:
        c = p["cover"]
        cols.append(f"""
      <a class="card" href="/work/{p['slug']}/" data-cat="{p['cat']}" data-zoom data-cursor="View">
        {media(thumb(c['src']), ratio=clamp_ratio(c['size']), alt=p['title'])}
        <div class="card-meta"><span>{e(p['title'])}</span><span class="yr">{e(yr(p))}</span></div>
        <div class="label">{e(p['client'])}</div>
      </a>""")
        rows.append(f"""
    <a href="/work/{p['slug']}/" data-cat="{p['cat']}" data-img="{thumb(c['src'])}"><span class="h-m">{e(p['title'])}</span><span>{e(p['client'])}</span><span>{e(p['cat'])}</span><span>{e(str(p['year'] or '—'))}</span></a>""")
    counts = {k: (len(ALL) if k == "all" else sum(p["cat"] == k for p in ALL)) for k, _ in CATS}
    tabs = "".join(f'<button class="label{" on" if k == "all" else ""}" data-filter="{k}">{lbl}<sup>{counts[k]}</sup></button>' for k, lbl in CATS)
    return head(f"Works — {NAME}", "Selected campaigns, retouching and personal projects by Gonzalo Ausejo.",
                ORDER[0]["cover"]["src"], "/works/") + f"""
<main>
  <section class="page-head"><h1 class="h-xl" data-up>Works<sup>({len(ALL)})</sup></h1></section>
  <div class="bar">
    <div class="tabs">{tabs}</div>
    <div class="tabs"><button class="label on" data-view="grid">Grid</button><button class="label" data-view="list">List</button></div>
  </div>
  <div class="grid"><div class="col">{''.join(cols)}</div><div class="col"></div></div>
  <div class="list">{''.join(rows)}
  </div>
  <div class="peek" aria-hidden="true"><img alt=""></div>
</main>
""" + footer()


# ---------- project ----------
def gallery(p):
    items = [("img", im) for im in p["images"][1:]] + [("vid", v) for v in p["vids"]]
    out, i, wide_toggle = [], 0, True
    while i < len(items):
        kind, it = items[i]
        if kind == "vid":
            if "ccv.adobe.io" in it and "?" not in it:
                it += "?bgcolor=%23191919&lazyLoading=true&api_key=behance1"  # Behance's public embed key
            out.append(f'<div class="g-center vid" data-up><iframe src="{e(it)}" loading="lazy" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen title="{e(p["title"])} video"></iframe></div>')
            i += 1
            continue
        w, h = it["size"]
        portrait = h > w * 1.05
        nxt = items[i + 1] if i + 1 < len(items) else None
        if portrait and nxt and nxt[0] == "img":
            out.append(media(it["src"], it["size"], "g-l", alt=p["title"]) .replace('class="media', 'data-cursor="Zoom" class="media', 1))
            out.append(media(nxt[1]["src"], nxt[1]["size"], "g-r", alt=p["title"]).replace('class="media', 'data-cursor="Zoom" class="media', 1))
            i += 2
            continue
        cls = "g-full" if (not portrait and wide_toggle) else "g-center"
        if portrait:
            cls = "g-center"
        wide_toggle = not wide_toggle if not portrait else wide_toggle
        m = media(it["src"], it["size"], cls, alt=p["title"]).replace('class="media', 'data-cursor="Zoom" class="media', 1)
        if portrait:
            m = m.replace('style="', 'style="width:min(50%, 640px);', 1)
        out.append(m)
        i += 1
    return "\n    ".join(out)


def project(p, nxt):
    texts = p["text"]
    lead, body = texts[0], texts[1:]
    src_link = p.get("behance") or p.get("source")
    src_name = "Behance" if p.get("behance") else "gonzausejo.com"
    table = [("Client", p["client"]), ("Discipline", p["cat"])]
    if p["year"]:
        table.append(("Year", str(p["year"])))
    trs = "".join(f"<div><span>{k}</span><span>{e(v)}</span></div>" for k, v in table)
    trs += f'<div><span>Source</span><a href="{e(src_link)}" target="_blank" rel="noopener">{src_name} ↗</a></div>'
    bodies = "".join(f'<p class="body">{e(t)}</p>' for t in body)
    cover = p["cover"]
    return head(f"{p['title']} — {NAME}", f"{p['title']} for {p['client']}. {lead}"[:300], cover["src"], f"/work/{p['slug']}/") + f"""
<main>
  <section class="p-head">
    <span class="label" data-up>{e(p['cat'])} &nbsp;/&nbsp; {e(yr(p) if p['year'] else p['client'])}</span>
    <div class="row">
      <h1 class="h-xl" data-up>{e(p['title'])}</h1>
      <a class="label" href="#info" data-up>Scroll down ↓</a>
    </div>
  </section>
  <div class="p-cover"><img src="{cover['src']}" alt="{e(p['title'])}"></div>
  <section class="p-info" id="info">
    <div class="p-table label">{trs}</div>
    <div class="p-text">
      <span class="label muted">(Info)</span>
      <p class="h-m" data-words>{e(lead)}</p>
      {bodies}
    </div>
  </section>
  <section class="gallery">
    {gallery(p)}
  </section>
  <a class="next" href="/work/{nxt['slug']}/" data-zoom data-cursor="View">
    <div class="next-txt"><span class="label muted">Next project</span><div class="h-xl">{roll(nxt['title'])}</div></div>
    {media(thumb(nxt['cover']['src']), alt=nxt['title'])}
  </a>
  <div class="lightbox" aria-hidden="true"><span class="label">Close ×</span><img alt=""></div>
</main>
""" + footer()


def write(rel, html):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)


if __name__ == "__main__":
    write("index.html", home())
    write("works/index.html", works())
    for i, p in enumerate(ORDER):
        write(f"work/{p['slug']}/index.html", project(p, ORDER[(i + 1) % len(ORDER)]))
    write("404.html", head(f"Not found — {NAME}", "Page not found.", "/assets/work/" + HERO[0], "/404.html") + f"""
<main><section class="page-head" style="border:0;min-height:80vh"><h1 class="h-xl">Lost<sup>(404)</sup></h1>
<p class="h-m" style="margin-top:24px"><a href="/">{roll("Back to the homepage →")}</a></p></section></main>
""" + footer())
    print(f"built {len(ORDER)} projects")
    import build_v2, build_v3, build_v4, build_v5
    build_v2.main()
    build_v3.main()
    build_v4.main()
    build_v5.main()
