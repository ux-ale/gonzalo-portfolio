#!/usr/bin/env python3
"""Option 5 of the site (style modelled on r0das.com: a quiet dark grid portfolio).

    python3 tools/build.py      # builds every option, this one last

Writes 5/index.html (the grid of all the work), 5/about/, 5/contact/ and
5/work/<slug>/index.html, using the same projects (tools/projects.py) and images
as the other options. Styles and scripts: assets/v5/site.css, assets/v5/site.js.
"""
from html import escape as e

import build as B

NAME = "Gonzalo Ausejo"
EMAIL, BEHANCE, YEAR = B.EMAIL, B.BEHANCE, B.YEAR
BASE = "/5"
TAGLINE = "Creative Director & Retoucher in Dubai"
PORTRAIT = "/assets/img/gonzalo-profile.jpg"


# ---------- chrome ----------
def head(title, desc, image, path, active=""):
    def nav(label, href, key):
        on = ' class="on" aria-current="page"' if key == active else ""
        return f'<a href="{href}"{on}>{label}</a>'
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
<meta name="theme-color" content="#1a1a1a">
<link rel="icon" href="/assets/img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,100..900&display=swap">
<link rel="stylesheet" href="/assets/v5/site.css">
</head>
<body>
<header class="top">
  <a class="brand" href="{BASE}/">{NAME.upper()} <span>— {TAGLINE}</span></a>
  <div class="top-r">
    {B.switcher(path)}
    <nav class="links" aria-label="Main">{nav("Work", BASE + "/", "work")}{nav("About", BASE + "/about/", "about")}{nav("Contact", BASE + "/contact/", "contact")}</nav>
  </div>
</header>
"""


def foot():
    return f"""<footer class="foot">
  <span>© {YEAR} {NAME}</span>
  <a href="#" data-top>Back to top ↑</a>
</footer>
<script src="/assets/v5/site.js"></script>
</body>
</html>
"""


# ---------- pages ----------
def home():
    tiles = "".join(f"""
    <a class="tile" href="{BASE}/work/{p['slug']}/">
      <img src="{e(B.thumb(p['cover']['src']))}" alt="{e(p['title'])}" loading="{'eager' if i < 6 else 'lazy'}" decoding="async">
      <span class="tile-t">{e(p['title'])} ⟶</span>
    </a>""" for i, p in enumerate(B.ORDER))
    return head(f"{NAME} — {TAGLINE}",
                "Gonzalo Ausejo is a creative director and retoucher based in Dubai. Campaigns, key visuals and retouching for KFC, McDonald's, PlayStation and Emirates.",
                B.ORDER[0]["cover"]["src"], f"{BASE}/", "work") + f"""
<main class="grid">{tiles}
</main>
""" + foot()


def about():
    clients = "".join(f"<li>{e(c)}</li>" for c in B.CLIENTS)
    rec = "".join(f"<li><b>{e(t.split(',')[0])}</b> {e(', '.join(t.split(',')[1:]).strip())} / {e(y)}</li>"
                  for y, t, _place in B.RECOGNITION)
    services = "".join(f"<li><b>{e(n)}</b> / {e(d)}</li>" for n, d in B.SERVICES)
    return head(f"About — {NAME}", f"About {NAME}, creative director and retoucher based in Dubai.",
                PORTRAIT, f"{BASE}/about/", "about") + f"""
<main class="about">
  <div class="about-text">
    <p>Hello.</p>
    <p>I'm a creative director and retoucher based in Dubai. I make campaigns and key visuals for brands like KFC, McDonald's, PlayStation, Emirates, Burger King and Doritos, from the first idea to the final pixel.</p>
    <p>I specialize in enhancing and transforming images, turning ordinary shots into extraordinary visual stories: compositing, retouching, CGI and digital art for food, gaming and lifestyle brands.</p>
    <p>If you have a picture that needs to be looked at twice, <a href="{BASE}/contact/">say hello</a>.</p>
    <h2>What I do</h2>
    <ul>{services}</ul>
    <h2>Recognition</h2>
    <ul>{rec}</ul>
    <h2>Selected clients</h2>
    <ul class="cols">{clients}</ul>
  </div>
  <div class="about-pic"><img src="{PORTRAIT}" alt="{NAME}" decoding="async"></div>
</main>
""" + foot()


def contact():
    return head(f"Contact — {NAME}", f"Get in touch with {NAME}.", PORTRAIT, f"{BASE}/contact/", "contact") + f"""
<main class="contact">
  <p>Find me on Behance, or email me at <a href="mailto:{EMAIL}"><b>{e(EMAIL)}</b></a></p>
  <div class="contact-links">
    <a class="btn" href="mailto:{EMAIL}">Email</a>
    <a class="btn" href="{BEHANCE}" target="_blank" rel="noopener">Behance ↗</a>
  </div>
  <p class="muted">Based in Dubai, working everywhere. Dubai time <span data-clock></span>.</p>
</main>
""" + foot()


def project(p, nxt):
    texts = [t for t in p["text"] if t] or [f"{p['cat']} for {p['client']}."]
    src_link = p.get("behance") or p.get("source")
    src_name = "Behance" if p.get("behance") else "gonzausejo.com"
    credit = " / ".join([p["client"], p["cat"]] + ([str(p["year"])] if p["year"] else []))
    media = "".join(f'\n    <img src="{e(im["src"])}" alt="{e(p["title"])}" loading="lazy" decoding="async" '
                    f'width="{im["size"][0]}" height="{im["size"][1]}">' for im in p["images"])
    for v in p["vids"]:
        if "ccv.adobe.io" in v and "?" not in v:
            v += "?bgcolor=%231a1a1a&lazyLoading=true&api_key=behance1"
        media += (f'\n    <div class="vid"><iframe src="{e(v)}" loading="lazy" allow="autoplay; fullscreen; picture-in-picture" '
                  f'allowfullscreen title="{e(p["title"])} video"></iframe></div>')
    return head(f"{p['title']} — {NAME}", f"{p['title']} for {p['client']}. {texts[0]}"[:300], p["cover"]["src"],
                f"{BASE}/work/{p['slug']}/", "work") + f"""
<main class="case">
  <div class="case-text">
    <h1>{e(p['title'])}</h1>
    {"".join(f"<p>{e(t)}</p>" for t in texts)}
    <p class="credit">{e(credit)}{f' — <a href="{e(src_link)}" target="_blank" rel="noopener">{src_name} ↗</a>' if src_link else ""}</p>
  </div>
  <div class="case-media">{media}
  </div>
  <a class="next" href="{BASE}/work/{nxt['slug']}/">Next: {e(nxt['title'])} ⟶</a>
</main>
""" + foot()


def main():
    B.write("5/index.html", home())
    B.write("5/about/index.html", about())
    B.write("5/contact/index.html", contact())
    for i, p in enumerate(B.ORDER):
        B.write(f"5/work/{p['slug']}/index.html", project(p, B.ORDER[(i + 1) % len(B.ORDER)]))
    print(f"built option 5: {len(B.ORDER)} projects")


if __name__ == "__main__":
    main()
