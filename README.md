# gonzalo-portfolio

Portfolio of Gonzalo Ausejo, live at **https://gonzaloausejo.com** (GitHub Pages, served from `main`).
Anything pushed to `main` goes live within a minute or two.

## Structure

| Path | What it is |
|---|---|
| `index.html` | Home page (option 1) |
| `works/index.html` | All works (filters, grid / list) |
| `work/<slug>/index.html` | One page per project |
| `assets/css/site.css` | All styles |
| `assets/js/site.js` | Menu, clock, reveals, marquee, filters, lightbox, page transitions |
| `assets/js/gl.js` | WebGL image effects (dissolve reveal, hero cross-fade, scroll RGB split) |
| `assets/work/<slug>/` | Project images; `01.jpg` is the cover unless overridden in `tools/build.py` |
| `tools/projects.py` | Project text: titles, clients, categories, years, descriptions, videos |
| `tools/build.py` | Generates every option 1 page from `projects.py` and the images, then runs `build_v2.py` to `build_v5.py` |
| `2/…` | Option 2 of the design (home, works, project pages), at gonzaloausejo.com/2/ |
| `tools/build_v2.py` | Generates the option 2 pages; its home-page choices are at the top |
| `assets/v2/` | Option 2 styles and scripts |
| `assets/img/gonzalo-profile.jpg` | Portrait used in option 2's hero |
| `3/…` | Option 3 (home with the zoom-out grid, project pages), at gonzaloausejo.com/3/ |
| `tools/build_v3.py` | Generates the option 3 pages; the grid order is at the top |
| `assets/v3/` | Option 3 styles and scripts |
| `assets/img/on-set.jpg` | Film-set photo that option 3 opens on |
| `4/…` | Option 4 (dark editorial home with the giant GONZALO / AUSEJO name, project pages), at gonzaloausejo.com/4/ |
| `tools/build_v4.py` | Generates the option 4 pages; the selected-work picks are at the top |
| `assets/v4/` | Option 4 styles and scripts |
| `assets/fonts/` | Schibsted Grotesk (option 4's font) and its licence |
| `5/…` | Option 5 (dark square grid of all the work, about, contact, project pages), at gonzaloausejo.com/5/ |
| `tools/build_v5.py` | Generates the option 5 pages |
| `assets/v5/` | Option 5 styles and scripts |
| `CNAME` | Custom domain. Don't delete it. |

## Five design options

The site has five designs built from the same projects and images. The small **1 / 2 / 3 / 4 / 5** dots in
the top bar switch between them and keep you on the same page. Option 1 lives at `/`, option 2 at
`/2/`, option 3 at `/3/`, option 4 at `/4/`, option 5 at `/5/`.

## Editing

The HTML pages are **generated**. To change text, add a project, or change the home page:

1. Edit `tools/projects.py` (project content) or the settings/templates at the top of `tools/build.py`
   (hero slides, featured projects, services, clients, menu…).
2. For a new project, put its images in `assets/work/<slug>/` as `01.jpg`, `02.jpg`, … (max ~2000px, JPEG).
3. Run `python3 tools/build.py` (plain Python 3, no installs). It rebuilds all five options.
4. Commit and push to `main`.

Small fixes to CSS/JS can be made directly in `assets/`.

## Preview locally

```bash
python3 -m http.server 8123
```

Then open http://localhost:8123.

Both of us push straight to `main`: always `git pull --rebase` before you start editing.
