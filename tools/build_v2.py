#!/usr/bin/env python3
"""Option 2 of the site (design modelled on the mael-blanc Framer template).

    python3 tools/build.py      # builds option 1 and then this one

Writes 2/index.html, 2/works/index.html and 2/work/<slug>/index.html, using the
same projects (tools/projects.py) and images as option 1.
Styles and scripts: assets/v2/site.css, assets/v2/site.js.
"""
import os
from html import escape as e

import build as B

NAME = "Gonzalo Ausejo"
EMAIL, BEHANCE, YEAR = B.EMAIL, B.BEHANCE, B.YEAR
PORTRAIT = "/assets/img/gonzalo-profile.jpg"
PORTRAIT_DARK = "/assets/img/gonzalo-profile-dark.jpg"  # used when the home page is switched to dark
BASE = "/2"

HERO_TAGS = ["Creative direction", "Art direction", "Retouching", "CGI"]
# (slug, image file) for the home page's featured work, laid out full / pair / full
FEATURED = [("colonels-quest", "01.jpg"), ("emirates", "02.jpg"), ("doritos", "03.jpg"), ("dreams", "02.jpg")]
STRIP = ["kfc-pubg-mobile", "low-poly-fruits", "eyewa", "lan-flower", "mcwings", "puck", "hude-hearts",
         "mcdonalds-portraits", "playstation-social", "kfc-twister", "bcp-credito", "dont-text-and-drive"]
CONTACT_BG = "/assets/work/dont-play-and-drive/02.jpg"


# ---------- helpers ----------
def ratio(im):
    w, h = im["size"]
    return w / h


def wide_image(p):
    """Widest image of a project, for full-width slots."""
    return max(p["images"], key=ratio)


def tall_image(p):
    """Image closest to a 4:5 portrait, for the narrow slots."""
    return min(p["images"], key=lambda im: abs(ratio(im) - 0.8))


def img(src, alt="", cls="", aspect=None, eager=False, pos=None):
    st = []
    if aspect:
        st.append(f"aspect-ratio:{aspect}")
    style = f' style="{";".join(st)}"' if st else ""
    ipos = f' style="object-position:{pos}"' if pos else ""
    return (f'<div class="pic {cls}" data-pic{style}><img src="{e(src)}" alt="{e(alt)}"'
            f' loading="{"eager" if eager else "lazy"}" decoding="async"{ipos}></div>')


def roll(text):
    return f'<span class="roll" data-text="{e(text)}"><span>{e(text)}</span></span>'


def lead_of(p):
    t = p["text"][0] if p["text"] else ""
    return t


def year_txt(p):
    return str(p["year"]) if p["year"] else "—"


def switcher(path):
    return B.switcher(path)


# light / dark switch for the home page's hero; the choice is remembered on this device
THEME_JS = "<script>try{if(localStorage.getItem('v2-theme')==='dark')document.documentElement.classList.add('dark')}catch(e){}</script>"
MODE_BTN = '<button class="mode" type="button" data-mode aria-label="Switch to dark mode" title="Light / dark"><i></i></button>'


# ---------- chrome ----------
def head(title, desc, image, path, cls=""):
    links = [("Home", f"{BASE}/"), ("Work", f"{BASE}/works/"), ("About", f"{BASE}/#about"), ("Contact", f"{BASE}/#contact")]
    nav = "".join(f'<a href="{h}">{roll(t)}</a>' for t, h in links)
    home = "is-home" in cls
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
<meta name="theme-color" content="#1a1917">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap">
<link rel="stylesheet" href="/assets/v2/site.css">
{THEME_JS if home else ""}
</head>
<body>
<header class="nav">
  <a class="brand" href="{BASE}/">{roll(NAME)}</a>
  {switcher(path)}
  <nav class="links" aria-label="Main">{nav}{MODE_BTN if home else ""}</nav>
</header>
"""


def footer():
    return f"""<footer class="foot">
  <div class="foot-cols">
    <div><h4>Sitemap</h4><a href="{BASE}/">{roll("Home")}</a><a href="{BASE}/works/">{roll("Work")}</a><a href="{BASE}/#about">{roll("About")}</a><a href="{BASE}/#contact">{roll("Contact")}</a></div>
    <div><h4>Socials</h4><a href="{BEHANCE}" target="_blank" rel="noopener">{roll("Behance")}</a></div>
    <div><h4>Contact</h4><a href="mailto:{EMAIL}">{roll(EMAIL)}</a></div>
    <div class="foot-time"><h4>Local time</h4><p>Dubai, UAE<br><span data-clock></span></p></div>
  </div>
  <div class="foot-bot">
    <div class="foot-name" data-rise>{NAME.upper()}</div>
    <a class="top" href="#" data-top>Back to top ↑</a>
  </div>
  <p class="foot-legal">© {YEAR} {NAME}</p>
</footer>
<script src="/assets/v2/site.js"></script>
</body>
</html>
"""


def work_item(p, im, cls, aspect, href_title=True):
    return f"""
    <a class="work {cls}" href="{BASE}/work/{p['slug']}/">
      <div class="work-pic">{img(B.thumb(im['src']) if cls != 'w-full' else im['src'], p['title'], aspect=aspect)}<span class="pill">View case study →</span></div>
      <div class="work-cap"><span>{e(p['title'])}</span><span class="muted">{e(year_txt(p) if p['year'] else p['cat'])}</span></div>
    </a>"""


def work_groups(items):
    """items: list of (project, image or None). Layout repeats: full / pair."""
    out, i, n = [], 0, 0
    while i < len(items):
        if n % 2 == 0:
            p, im = items[i]
            out.append(f'<div class="row-full">{work_item(p, im or wide_image(p), "w-full", "16 / 8")}</div>')
            i += 1
        else:
            pair = items[i:i + 2]
            if len(pair) == 2:
                (p1, a), (p2, b) = pair
                out.append(f'<div class="row-pair">{work_item(p1, a or tall_image(p1), "w-big", "4 / 5")}{work_item(p2, b or tall_image(p2), "w-small", "4 / 5")}</div>')
                i += 2
            else:
                p, im = pair[0]
                out.append(f'<div class="row-full">{work_item(p, im or wide_image(p), "w-full", "16 / 8")}</div>')
                i += 1
        n += 1
    return "\n".join(out)


# ---------- home ----------
def home():
    feats = [(B.BY[s], next(im for im in B.BY[s]["images"] if im["src"].endswith("/" + f))) for s, f in FEATURED]
    tags = "".join(f"<span>{e(t)}</span>" for t in HERO_TAGS)
    services = "".join(f"""
      <div class="svc" data-rise><span class="n">{i:02d}</span><span class="t">{e(t)}</span><span class="d">{e(d)}</span></div>"""
                       for i, (t, d) in enumerate(B.SERVICES, 1))
    strip = "".join(
        f'<a href="{BASE}/work/{s}/" style="--r:{max(0.75, min(1.35, ratio(B.BY[s]["cover"]))):.3f}"><img src="{B.thumb(B.BY[s]["cover"]["src"])}" alt="{e(B.BY[s]["title"])}" loading="eager" draggable="false"></a>'
        for s in STRIP)
    clients = " · ".join(e(c) for c in B.CLIENTS)
    return head(f"{NAME} — Creative director & retoucher, Dubai",
                "Gonzalo Ausejo, creative director and retoucher based in Dubai. Campaigns, key visuals and retouching.",
                PORTRAIT, f"{BASE}/", "is-home") + f"""
<main>
  <section class="hero">
    <div class="hero-frame">
      <div class="hero-pic">
        <img class="ph-light" src="{PORTRAIT}" alt="Gonzalo Ausejo" fetchpriority="high">
        <img class="ph-dark" src="{PORTRAIT_DARK}" alt="Gonzalo Ausejo">
      </div>
      <div class="hero-copy">
        <h1 data-blur="hero">Gonzalo<br>Ausejo</h1>
        <p class="hero-sub" data-blur="hero">Creative director and retoucher based in Dubai. Campaigns, key visuals and retouching.</p>
      </div>
    </div>
    <div class="hero-tags">{tags}</div>
  </section>

  <section class="intro" id="about">
    <div class="intro-copy">
      <h2 data-blur>Ordinary shots,<br>extraordinary stories</h2>
      <p data-blur>I specialize in enhancing and transforming images, turning ordinary shots into extraordinary visual stories.</p>
      <p data-blur>Campaigns and key visuals for KFC, McDonald's, PlayStation and Emirates, from the first idea to the final pixel.</p>
      <span class="dots" data-rise>• • •</span>
    </div>
  </section>

  <section class="block">
    <div class="sec-head"><span>Featured work</span><a href="{BASE}/works/">{roll("See all work →")}</a></div>
    <div class="works">{work_groups(feats)}
    </div>
  </section>

  <section class="block services">
    <div class="sec-head"><span>Services</span><span class="muted">({len(B.SERVICES):02d})</span></div>
    <div class="svc-lead"><h3 data-blur>From the first idea to the final pixel: concept, art direction and craft.</h3></div>
    <div class="svc-list">{services}
    </div>
  </section>

  <div class="marquee" aria-label="More work"><div class="track">{strip}{strip}</div></div>

  <section class="block words">
    <div class="sec-head"><span>Recognition</span><span class="muted">({len(B.RECOGNITION):02d})</span></div>
    <blockquote data-blur>Silver at Dubai Young Lynx, and shortlisted at Dubai Lynx and New York Festivals.</blockquote>
    <p class="cite" data-rise>Print &amp; Crafting, 2016 — 2019</p>
    <p class="clients" data-rise><span class="muted">Selected clients</span> {clients}</p>
  </section>

  <section class="contact" id="contact">
    <div class="contact-bg"><img src="{CONTACT_BG}" alt="" loading="lazy"></div>
    <div class="contact-in">
      <h2 data-blur>Let's work<br>together.</h2>
      <p data-rise>A campaign, a key visual or a single retouch.<br>Send a few lines and let's talk.</p>
      <div class="btns" data-rise><a class="btn solid" href="mailto:{EMAIL}">Email Gonzalo <i>→</i></a><a class="btn line" href="{BEHANCE}" target="_blank" rel="noopener">Behance ↗</a></div>
    </div>
  </section>
</main>
""" + footer()


# ---------- works ----------
def works():
    years = [p["year"] for p in B.ALL if p["year"]]
    items = [(p, None) for p in B.ORDER]
    return head(f"Work — {NAME}", "Selected campaigns, retouching and personal projects by Gonzalo Ausejo.",
                B.ORDER[0]["cover"]["src"], f"{BASE}/works/") + f"""
<main>
  <section class="page-head">
    <h1 data-blur>Selected work</h1>
    <div class="page-sub"><p data-blur>Campaigns, key visuals, retouching and personal work.</p><span class="muted" data-rise>({min(years)} — {max(years)})</span></div>
  </section>
  <section class="block">
    <div class="works">{work_groups(items)}
    </div>
  </section>
</main>
""" + footer()


# ---------- project ----------
def gallery(p, cover_src):
    ims = [im for im in p["images"] if im["src"] != cover_src]
    out, i = [], 0
    while i < len(ims):
        im = ims[i]
        if ratio(im) >= 1.25:
            out.append(f'<div class="g-full">{img(im["src"], p["title"], aspect=f"{ratio(im):.3f}")}</div>')
            i += 1
        elif i + 1 < len(ims) and ratio(ims[i + 1]) < 1.25:
            a = f"{max(0.66, min(1.2, ratio(im))):.3f}"
            out.append(f'<div class="g-pair">{img(im["src"], p["title"], aspect=a)}{img(ims[i + 1]["src"], p["title"], aspect=a)}</div>')
            i += 2
        else:
            out.append(f'<div class="g-solo">{img(im["src"], p["title"], aspect=f"{ratio(im):.3f}")}</div>')
            i += 1
    for v in p["vids"]:
        if "ccv.adobe.io" in v and "?" not in v:
            v += "?bgcolor=%23191919&lazyLoading=true&api_key=behance1"
        out.append(f'<div class="g-full vid" data-rise><iframe src="{e(v)}" loading="lazy" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen title="{e(p["title"])} video"></iframe></div>')
    return "\n    ".join(out)


def project(p, nxt):
    texts = p["text"] or [""]
    lead, body = texts[0], texts[1:] or []
    cover = wide_image(p) if ratio(wide_image(p)) >= 1.3 else p["cover"]
    src_link = p.get("behance") or p.get("source")
    src_name = "Behance" if p.get("behance") else "gonzausejo.com"
    rows = [("Client", e(p["client"])), ("Year", e(year_txt(p))), ("Discipline", e(p["cat"])),
            ("Source", f'<a href="{e(src_link)}" target="_blank" rel="noopener">{src_name} ↗</a>')]
    table = "".join(f"<div><span>{k}</span><span>{v}</span></div>" for k, v in rows)
    bodies = "".join(f"<p>{e(t)}</p>" for t in body)
    return head(f"{p['title']} — {NAME}", f"{p['title']} for {p['client']}. {lead}"[:300], cover["src"],
                f"{BASE}/work/{p['slug']}/") + f"""
<main>
  <section class="p-head">
    <div class="crumbs" data-rise><a href="{BASE}/works/">{roll("← Work")}</a><span class="muted">/</span><span>{e(p['title'])}</span></div>
    <h1 data-blur>{e(p['title'])}</h1>
    <p class="p-lead" data-blur>{e(lead)}</p>
  </section>
  <div class="p-cover">{img(cover['src'], p['title'], eager=True)}</div>
  <section class="p-info">
    <div class="p-side">
      <div class="p-table" data-rise>{table}</div>
      <a class="btn solid wide" href="mailto:{EMAIL}" data-rise>Discuss a project <i>→</i></a>
    </div>
    <div class="p-text" data-rise>{bodies}</div>
  </section>
  <section class="gallery">
    {gallery(p, cover['src'])}
  </section>
  <a class="next" href="{BASE}/work/{nxt['slug']}/">
    <div class="sec-head"><span>Next project</span><span class="muted">{roll("View case study →")}</span></div>
    <h2>{e(nxt['title'])}</h2>
    <p class="muted">{e(nxt['client'])} · {e(nxt['cat'])}</p>
  </a>
</main>
""" + footer()


def main():
    B.write("2/index.html", home())
    B.write("2/works/index.html", works())
    for i, p in enumerate(B.ORDER):
        B.write(f"2/work/{p['slug']}/index.html", project(p, B.ORDER[(i + 1) % len(B.ORDER)]))
    print(f"built option 2: {len(B.ORDER)} projects")


if __name__ == "__main__":
    main()
