#!/usr/bin/env python3
"""Option 3 of the site (design modelled on the halflight Framer template).

    python3 tools/build.py      # builds options 1 and 2, then this one

Writes 3/index.html and 3/work/<slug>/index.html, using the same projects
(tools/projects.py) and images as the other options.
The home page opens on one photo filling the screen; scrolling zooms out to
show it is the centre tile of a grid of the work.
Styles and scripts: assets/v3/site.css, assets/v3/site.js.
"""
from html import escape as e

import build as B

NAME = "Gonzalo Ausejo"
EMAIL, BEHANCE, YEAR = B.EMAIL, B.BEHANCE, B.YEAR
BASE = "/3"
HERO_IMG = "/assets/img/on-set.jpg"

# The 5 x 3 grid the hero zooms out to. None is the centre tile (the hero photo).
STAGE = ["emirates", "colonel-shield", "doritos", "kfc-pubg-mobile", "dreams",
         "playstation-portal", "colonels-quest", None, "mcdonalds-thank-goodness", "eyewa",
         "dont-play-and-drive", "burger-king", "mcwings", "puck", "lan-flower"]
OUTER = {0, 4, 5, 9, 10, 14}  # the outside columns; on phones the grid is 3 x 3 and these move below


def ratio(im):
    w, h = im["size"]
    return w / h


def meta(p):
    bits = [p["client"], p["cat"]] + ([str(p["year"])] if p["year"] else [])
    return " · ".join(bits)


def tile(p, cls="", eager=False):
    return f"""<a class="tile {cls}" href="{BASE}/work/{p['slug']}/">
      <img src="{e(B.thumb(p['cover']['src']))}" alt="{e(p['title'])}" loading="{'eager' if eager else 'lazy'}" decoding="async">
      <span class="cap"><span>{e(p['title'])}</span><span>{e(p['client'].upper())}</span></span>
    </a>"""


# ---------- chrome ----------
def head(title, desc, image, path, cls=""):
    return f"""<!DOCTYPE html>
<html lang="en" class="{cls}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="https://gonzaloausejo.com{e(image)}">
<meta property="og:url" content="https://gonzaloausejo.com{e(path)}">
<meta name="theme-color" content="#0b0b0d">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;500;600&family=Space+Mono&display=swap">
<link rel="stylesheet" href="/assets/v3/site.css">
</head>
<body>
<div class="fx" aria-hidden="true"><i class="scan"></i><i class="fringe"></i><i class="grain"></i></div>
<header class="nav">
  <a class="brand" href="{BASE}/"><i class="rec"></i>GONZALO AUSEJO</a>
  {B.switcher(path)}
  <span class="tc" data-tc>00:00:00:00</span>
  <nav class="links" aria-label="Main">
    <a href="{BASE}/#work">Work</a>
    <a href="{BEHANCE}" target="_blank" rel="noopener">Behance</a>
    <a class="btn" href="mailto:{EMAIL}">Contact</a>
  </nav>
</header>
"""


def footer():
    return f"""<footer class="foot">
  <span>© {YEAR} {NAME.upper()}</span>
  <span>DUBAI <span data-clock></span></span>
  <a href="#" data-top>BACK TO TOP ↑</a>
</footer>
<script src="/assets/v3/site.js"></script>
</body>
</html>
"""


# ---------- pages ----------
def home():
    by = B.BY
    stage = []
    for i, slug in enumerate(STAGE):
        if slug is None:
            stage.append(f"""<div class="tile hero-tile">
      <img src="{HERO_IMG}" alt="Gonzalo Ausejo directing on set" loading="eager" fetchpriority="high" decoding="async">
      <span class="cap"><span>On set</span><span>{NAME.upper()}</span></span>
    </div>""")
        else:
            stage.append(tile(by[slug], "outer" if i in OUTER else "", eager=True))
    used = {s for s in STAGE if s}
    outer_again = [tile(by[STAGE[i]], "m-only") for i in sorted(OUTER)]
    rest = [tile(p) for p in B.ORDER if p["slug"] not in used]
    contact = f"""<div class="tile contact-tile">
      <span class="label">Contact</span>
      <p>Let's make<br>something.</p>
      <span class="contact-links"><a href="mailto:{EMAIL}">EMAIL →</a><a href="{BEHANCE}" target="_blank" rel="noopener">BEHANCE ↗</a></span>
    </div>"""
    return head(f"{NAME} — Creative director & retoucher, Dubai",
                "Gonzalo Ausejo is a creative director and retoucher based in Dubai. Campaigns, key visuals and retouching for KFC, McDonald's, PlayStation and Emirates.",
                HERO_IMG, f"{BASE}/", "is-home") + f"""
<main>
  <section class="zoom" data-zoom>
    <div class="stage">
      <div class="grid" data-grid>
    {"".join(stage)}
      </div>
      <div class="hero-copy" data-hero-copy>
        <span class="label"><i class="rec"></i>NOW SHOWING</span>
        <h1>Gonzalo Ausejo</h1>
        <p class="label">CREATIVE DIRECTOR · RETOUCHER · DUBAI · CAMPAIGNS, KEY VISUALS, CGI</p>
      </div>
      <div class="scroll-hint label" data-hint>SCROLL</div>
    </div>
  </section>
  <section class="more grid" id="work">
    {"".join(outer_again)}
    {"".join(rest)}
    {contact}
  </section>
</main>
""" + footer()


def gallery(p, cover_src):
    ims = [im for im in p["images"] if im["src"] != cover_src]
    out, i = [], 0
    while i < len(ims):
        im = ims[i]
        if ratio(im) < 1.2 and i + 1 < len(ims) and ratio(ims[i + 1]) < 1.2:
            out.append(f'<div class="g-pair"><img src="{e(im["src"])}" alt="{e(p["title"])}" loading="lazy" decoding="async">'
                       f'<img src="{e(ims[i + 1]["src"])}" alt="{e(p["title"])}" loading="lazy" decoding="async"></div>')
            i += 2
        else:
            out.append(f'<div class="g-one{" narrow" if ratio(im) < 1.2 else ""}"><img src="{e(im["src"])}" alt="{e(p["title"])}" loading="lazy" decoding="async" style="aspect-ratio:{ratio(im):.3f}"></div>')
            i += 1
    for v in p["vids"]:
        if "ccv.adobe.io" in v and "?" not in v:
            v += "?bgcolor=%230b0b0d&lazyLoading=true&api_key=behance1"
        out.append(f'<div class="g-one vid"><iframe src="{e(v)}" loading="lazy" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen title="{e(p["title"])} video"></iframe></div>')
    return "\n    ".join(out)


def project(p, nxt, num):
    wide = max(p["images"], key=ratio)
    cover = wide if ratio(wide) >= 1.3 else p["cover"]
    texts = "".join(f"<p>{e(t)}</p>" for t in p["text"])
    src_link = p.get("behance") or p.get("source")
    src_name = "BEHANCE" if p.get("behance") else "GONZAUSEJO.COM"
    return head(f"{p['title']} — {NAME}", f"{p['title']} for {p['client']}. {(p['text'] or [''])[0]}"[:300],
                cover["src"], f"{BASE}/work/{p['slug']}/") + f"""
<main class="case">
  <section class="case-hero">
    <img src="{e(cover['src'])}" alt="{e(p['title'])}" loading="eager" fetchpriority="high" decoding="async">
    <div class="case-copy">
      <a class="label back" href="{BASE}/#work">← ALL WORK</a>
      <span class="label"><i class="rec"></i>REEL {num:02d} / {len(B.ORDER):02d}</span>
      <h1>{e(p['title'])}</h1>
      <p class="label">{e(meta(p).upper())}</p>
    </div>
  </section>
  <section class="case-info">
    <dl>
      <div><dt>Client</dt><dd>{e(p['client'])}</dd></div>
      <div><dt>Discipline</dt><dd>{e(p['cat'])}</dd></div>
      <div><dt>Year</dt><dd>{e(str(p['year']) if p['year'] else '—')}</dd></div>
      <div><dt>Source</dt><dd><a href="{e(src_link)}" target="_blank" rel="noopener">{src_name} ↗</a></dd></div>
    </dl>
    <div class="case-text">{texts}</div>
  </section>
  <section class="gallery">
    {gallery(p, cover['src'])}
  </section>
  <a class="next" href="{BASE}/work/{nxt['slug']}/">
    <img src="{e(B.thumb(nxt['cover']['src']))}" alt="" loading="lazy" decoding="async">
    <span class="next-copy"><span class="label">NEXT REEL →</span><span class="next-title">{e(nxt['title'])}</span><span class="label">{e(meta(nxt).upper())}</span></span>
  </a>
</main>
""" + footer()


def main():
    B.write("3/index.html", home())
    for i, p in enumerate(B.ORDER):
        B.write(f"3/work/{p['slug']}/index.html", project(p, B.ORDER[(i + 1) % len(B.ORDER)], i + 1))
    print(f"built option 3: {len(B.ORDER)} projects")


if __name__ == "__main__":
    main()
