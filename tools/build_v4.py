#!/usr/bin/env python3
"""Option 4 of the site (design modelled on the "Vesper" Framer template).

    python3 tools/build.py      # builds every option, this one last

Writes 4/index.html, 4/works/index.html and 4/work/<slug>/index.html, using the
same projects (tools/projects.py) and images as the other options.
Styles and scripts: assets/v4/site.css, assets/v4/site.js.
"""
from html import escape as e

import build as B

NAME = "Gonzalo Ausejo"
EMAIL, BEHANCE, YEAR = B.EMAIL, B.BEHANCE, B.YEAR
BASE = "/4"
# the home hero cycles through these pieces of his work: (slug, image file, focal point)
HERO_SLIDES = [("mccafe-rooster", "01.jpg", "62% 50%"), ("mcdonalds-thank-goodness", "01.jpg", "50% 50%"),
               ("dont-play-and-drive", "01.jpg", "55% 50%"), ("dreams", "01.jpg", "60% 40%"),
               ("colonels-quest", "01.jpg", "48% 30%")]
# the 1-5 picker on the home hero (temporary, so Gonzalo can choose a layout for the name)
NAME_LAYOUTS = [(1, "Stacked, AUSEJO under the A"), (2, "Stacked, AUSEJO on the right"), (3, "Side by side"),
                (4, "Stacked, flush left"), (5, "Split, top and bottom corners")]
HERO_IMG = f"/assets/work/{HERO_SLIDES[0][0]}/{HERO_SLIDES[0][1]}"

# (slug, image file) for "Selected work", laid out big-left + small-right, then one centred
FEATURED = [("colonels-quest", "01.jpg"), ("emirates", "02.jpg"), ("dreams", "02.jpg"),
            ("doritos", "03.jpg"), ("playstation-portal", "02.jpg"), ("mcdonalds-thank-goodness", "01.jpg")]
# an image for each service row, in the order of B.SERVICES
SERVICE_IMGS = ["kfc-pubg-mobile/01.jpg", "colonel-shield/01.jpg", "emirates/03.jpg", "low-poly-fruits/01.jpg"]
FIRST_YEAR = min(p["year"] for p in B.ORDER if p["year"])


def find_img(p, name):
    return next((im for im in p["images"] if im["src"].endswith("/" + name)), p["cover"])


def ratio(im):
    w, h = im["size"]
    return w / h


def meta(p, sep=" · "):
    return sep.join([p["cat"], p["client"]] + ([str(p["year"])] if p["year"] else []))


def sec_head(num, name, right):
    return (f'<div class="sec-head" data-in><span class="num">{num}</span><span>{e(name)}</span>'
            f'<span class="right">{e(right)}</span></div>')


def btn(text, href, cls="", ext=False):
    tgt = ' target="_blank" rel="noopener"' if ext else ""
    return f'<a class="btn {cls}" href="{e(href)}"{tgt}><span>{e(text)}</span><i>→</i></a>'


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
<meta name="theme-color" content="#0d0d0c">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=DM+Mono&display=swap">
<link rel="preload" href="/assets/fonts/SchibstedGrotesk-VariableFont_wght.ttf" as="font" type="font/ttf" crossorigin>
<link rel="stylesheet" href="/assets/v4/site.css">
{"<script>(function(){var m=location.search.match(/[?&]name=([1-5])/),n=m?m[1]:null;try{if(n)localStorage.setItem('v4-name',n);else n=localStorage.getItem('v4-name')}catch(e){}document.documentElement.classList.add('nl-'+(n||'1'))})()</script>" if "is-home" in cls else ""}
</head>
<body>
<header class="nav">
  <div class="nav-l">
    <a class="logo" href="{BASE}/">Gonzalo<i></i></a>
    <span class="mono where"><i class="dot"></i>DUBAI <span data-clock></span></span>
    {B.switcher(path)}
  </div>
  <nav class="nav-c" aria-label="Main">
    <a href="{BASE}/works/">Work</a><a href="{BASE}/#about">About</a><a href="{BASE}/#services">Services</a>
  </nav>
  <a class="pill" href="mailto:{EMAIL}">Contact</a>
</header>
"""


def footer():
    return f"""<section class="cta" data-in>
  <h2>Got a shot<br>worth a second look?</h2>
  {btn("Start a project", "mailto:" + EMAIL, "accent")}
</section>
<footer class="foot">
  <div class="foot-top">
    <p>Creative direction, art direction and retouching from Dubai, for brands anywhere.</p>
    <div class="foot-col"><span class="mono">Pages</span><a href="{BASE}/">Home</a><a href="{BASE}/works/">Work</a><a href="{BASE}/#about">About</a><a href="{BASE}/#services">Services</a><a href="mailto:{EMAIL}">Contact</a></div>
    <div class="foot-col"><span class="mono">Elsewhere</span><a href="{BEHANCE}" target="_blank" rel="noopener">Behance</a></div>
    <div class="foot-col"><span class="mono">Contact</span><a href="mailto:{EMAIL}">{e(EMAIL)}</a><span>Dubai <span data-clock></span></span></div>
  </div>
  <div class="foot-name" aria-hidden="true">Ausejo</div>
  <div class="foot-bot mono"><span>© {YEAR} {NAME.upper()}</span><span>Based in Dubai, working everywhere</span><a href="#" data-top>Back to top ↑</a></div>
</footer>
<script src="/assets/v4/site.js"></script>
</body>
</html>
"""


def work_card(p, im, cls=""):
    return f"""<a class="card {cls}" href="{BASE}/work/{p['slug']}/" data-in>
      <div class="card-pic" style="aspect-ratio:{ratio(im):.3f}"><img src="{e(B.thumb(im['src']))}" alt="{e(p['title'])}" loading="lazy" decoding="async"></div>
      <div class="card-cap"><span>{e(p['title'].upper())}</span><span class="mono">{e(meta(p).upper())}</span></div>
    </a>"""


# ---------- pages ----------
def home():
    feats = [(B.BY[s], find_img(B.BY[s], f)) for s, f in FEATURED]
    rows, i = [], 0
    while i < len(feats):
        if len(rows) % 2 == 0 and i + 1 < len(feats):
            rows.append(f'<div class="row-a">{work_card(*feats[i], "big")}{work_card(*feats[i + 1], "small")}</div>')
            i += 2
        else:
            rows.append(f'<div class="row-b">{work_card(*feats[i], "mid")}</div>')
            i += 1
    services = "".join(f"""
      <div class="svc" data-in>
        <span class="num">{k + 1:02d}</span>
        <h3>{e(name)}</h3>
        <div class="svc-pic"><img src="{e(B.thumb('/assets/work/' + SERVICE_IMGS[k]))}" alt="" loading="lazy" decoding="async"></div>
        <p>{e(text)}</p>
      </div>""" for k, (name, text) in enumerate(B.SERVICES))
    stats = [
        (len(B.ORDER), "", "Projects", "Campaigns, key visuals, retouching and personal work, all on this site."),
        (YEAR - FIRST_YEAR, "", "Years of campaigns", f"Making images for brands since {FIRST_YEAR}."),
        (len(B.RECOGNITION), "", "Awards and shortlists", "Dubai Young Lynx Silver, plus Dubai Lynx and New York Festivals shortlists."),
        (len(B.CLIENTS), "+", "Brands", "KFC, McDonald's, PlayStation, Emirates, Burger King, Doritos and more."),
    ]
    numbers = "".join(f"""
      <div class="stat" data-in><span class="big" data-count="{n}" data-suffix="{suf}">{n}{suf}</span><h3>{e(t)}</h3><p>{e(d)}</p></div>"""
                      for n, suf, t, d in stats)
    slides = "".join(
        f'<img src="/assets/work/{s}/{f}" alt="{e(B.BY[s]["title"])}" style="object-position:{pos}" '
        f'data-href="{BASE}/work/{s}/" data-title="{e(B.BY[s]["title"])}"'
        f'{" class=on fetchpriority=high" if k == 0 else " loading=lazy"} decoding="async">'
        for k, (s, f, pos) in enumerate(HERO_SLIDES))
    tags = "".join(f"<span>{t}</span>" for t in ["Creative direction", "Art direction", "Retouching & CGI"])
    return head(f"{NAME} — Creative director & retoucher, Dubai",
                "Gonzalo Ausejo is a creative director and retoucher based in Dubai. Campaigns, key visuals and retouching for KFC, McDonald's, PlayStation and Emirates.",
                HERO_IMG, f"{BASE}/", "is-home") + f"""
<main>
  <section class="hero">
    <div class="hero-pic slides" data-slides>{slides}</div>
    <div class="hero-tags">{tags}</div>
    <div class="hero-lead">
      <p>Campaigns, key visuals and retouching for brands that want to be looked at twice.</p>
      <a class="now mono" href="{BASE}/work/{HERO_SLIDES[0][0]}/" data-now><span data-now-n>01 / {len(HERO_SLIDES):02d}</span><span data-now-t>{e(B.BY[HERO_SLIDES[0][0]]['title'])}</span><i><b></b></i></a>
    </div>
    <div class="nl-pick" role="group" aria-label="Name layout"><span class="mono">Name layout</span>{"".join(f'<button type="button" data-nl="{k}" title="{t}">{k}</button>' for k, t in NAME_LAYOUTS)}</div>
    <h1 class="hero-name name" aria-label="{NAME}"><span class="l1"><span>Gonzalo</span></span><span class="l2"><span>Ausejo</span></span></h1>
  </section>

  <section class="sec about" id="about">
    {sec_head("01", "About", "Who is behind it")}
    <p class="statement" data-in>I specialize in enhancing and transforming images, turning ordinary shots into extraordinary visual stories.</p>
    <div class="about-grid">
      <div class="about-text" data-in>
        <p>I'm Gonzalo Ausejo, a creative director and retoucher based in Dubai. I make campaigns and key visuals for KFC, McDonald's, PlayStation, Emirates and other brands that live on shelves, screens and billboards.</p>
        {btn("See all work", BASE + "/works/", "ghost")}
      </div>
      <div class="about-text" data-in>
        <p>Every project starts with an idea and ends with a picture that holds up close: composited, retouched and finished by hand, from the first sketch to the final pixel.</p>
      </div>
    </div>
  </section>

  <section class="sec work">
    {sec_head("02", "Selected work", f"{FIRST_YEAR} to {YEAR}")}
    {"".join(rows)}
    <div class="center" data-in>{btn("All work", BASE + "/works/", "ghost")}</div>
  </section>

  <section class="sec services" id="services">
    {sec_head("03", "Services", "What I do")}
    <p class="statement" data-in>One desk, four crafts: the idea, the image, the retouch and the 3D, from the first sketch to launch day.</p>
    <div class="svc-list">{services}
    </div>
  </section>

  <section class="sec numbers">
    {sec_head("04", "Numbers", f"Since {FIRST_YEAR}")}
    <div class="stats">{numbers}
    </div>
  </section>
</main>
""" + footer()


def works():
    cards = "".join(work_card(p, p["cover"]) for p in B.ORDER)
    return head(f"Work — {NAME}", f"Selected work by {NAME}: campaigns, key visuals, retouching and CGI.",
                B.ORDER[0]["cover"]["src"], f"{BASE}/works/") + f"""
<main>
  <section class="page-head">
    {sec_head("", "All work", f"{len(B.ORDER)} projects · {FIRST_YEAR} to {YEAR}")}
    <h1 class="page-title"><span class="l1"><span>All</span></span><span class="l2"><span>work</span></span></h1>
  </section>
  <section class="sec grid-works">{cards}
  </section>
</main>
""" + footer()


def gallery(p, cover_src):
    ims = [im for im in p["images"] if im["src"] != cover_src]
    out, i = [], 0
    while i < len(ims):
        im = ims[i]
        if ratio(im) < 1.2 and i + 1 < len(ims) and ratio(ims[i + 1]) < 1.2:
            out.append(f'<div class="g-pair" data-in><img src="{e(im["src"])}" alt="{e(p["title"])}" loading="lazy" decoding="async">'
                       f'<img src="{e(ims[i + 1]["src"])}" alt="{e(p["title"])}" loading="lazy" decoding="async"></div>')
            i += 2
        else:
            cls = "g-one narrow" if ratio(im) < 1.2 else "g-one"
            out.append(f'<div class="{cls}" data-in><img src="{e(im["src"])}" alt="{e(p["title"])}" loading="lazy" decoding="async" style="aspect-ratio:{ratio(im):.3f}"></div>')
            i += 1
    for v in p["vids"]:
        if "ccv.adobe.io" in v and "?" not in v:
            v += "?bgcolor=%230d0d0c&lazyLoading=true&api_key=behance1"
        out.append(f'<div class="g-one vid" data-in><iframe src="{e(v)}" loading="lazy" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen title="{e(p["title"])} video"></iframe></div>')
    return "\n    ".join(out)


def project(p, nxt):
    wide = max(p["images"], key=ratio)
    cover = wide if ratio(wide) >= 1.3 else p["cover"]
    texts = p["text"] or [""]
    src_link = p.get("behance") or p.get("source")
    src_name = "Behance" if p.get("behance") else "gonzausejo.com"
    rows = [("Client", e(p["client"])), ("Discipline", e(p["cat"])), ("Year", e(str(p["year"]) if p["year"] else "—")),
            ("Source", f'<a href="{e(src_link)}" target="_blank" rel="noopener">{src_name} ↗</a>')]
    table = "".join(f'<div><span class="mono">{k}</span><span>{v}</span></div>' for k, v in rows)
    return head(f"{p['title']} — {NAME}", f"{p['title']} for {p['client']}. {texts[0]}"[:300], cover["src"],
                f"{BASE}/work/{p['slug']}/") + f"""
<main>
  <section class="hero case-hero">
    <div class="hero-pic"><img src="{e(cover['src'])}" alt="{e(p['title'])}" fetchpriority="high"></div>
    <div class="hero-tags"><a href="{BASE}/works/">← All work</a><span>{e(p['cat'])}</span><span>{e(p['client'])}</span></div>
    <h1 class="hero-name case-name"><span class="l1"><span>{e(p['title'])}</span></span></h1>
  </section>
  <section class="sec case-info">
    <div class="case-table" data-in>{table}</div>
    <div class="case-text" data-in>{"".join(f"<p>{e(t)}</p>" for t in texts)}
      {btn("Discuss a project", "mailto:" + EMAIL, "accent")}
    </div>
  </section>
  <section class="gallery">
    {gallery(p, cover['src'])}
  </section>
  <a class="next" href="{BASE}/work/{nxt['slug']}/" data-in>
    <span class="mono">Next project →</span>
    <span class="next-title">{e(nxt['title'])}</span>
    <span class="mono muted">{e(meta(nxt).upper())}</span>
  </a>
</main>
""" + footer()


def main():
    B.write("4/index.html", home())
    B.write("4/works/index.html", works())
    for i, p in enumerate(B.ORDER):
        B.write(f"4/work/{p['slug']}/index.html", project(p, B.ORDER[(i + 1) % len(B.ORDER)]))
    print(f"built option 4: {len(B.ORDER)} projects")


if __name__ == "__main__":
    main()
