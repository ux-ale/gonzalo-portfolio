# gonzalo-portfolio

Portfolio of Gonzalo Ausejo, live at **https://gonzaloausejo.com** (GitHub Pages, served from `main`).
Anything pushed to `main` goes live within a minute or two.

## Structure

| Path | What it is |
|---|---|
| `index.html` | Home page |
| `works/index.html` | All works (filters, grid / list) |
| `work/<slug>/index.html` | One page per project |
| `assets/css/site.css` | All styles |
| `assets/js/site.js` | Menu, clock, reveals, marquee, filters, lightbox, page transitions |
| `assets/js/gl.js` | WebGL image effects (dissolve reveal, hero cross-fade, scroll RGB split) |
| `assets/work/<slug>/` | Project images; `01.jpg` is the cover unless overridden in `tools/build.py` |
| `tools/projects.py` | Project text: titles, clients, categories, years, descriptions, videos |
| `tools/build.py` | Generates every HTML page from `projects.py` and the images |
| `CNAME` | Custom domain. Don't delete it. |

## Editing

The HTML pages are **generated**. To change text, add a project, or change the home page:

1. Edit `tools/projects.py` (project content) or the settings/templates at the top of `tools/build.py`
   (hero slides, featured projects, services, clients, menu…).
2. For a new project, put its images in `assets/work/<slug>/` as `01.jpg`, `02.jpg`, … (max ~2000px, JPEG).
3. Run `python3 tools/build.py` (plain Python 3, no installs).
4. Commit and push to `main`.

Small fixes to CSS/JS can be made directly in `assets/`.

## Preview locally

```bash
python3 -m http.server 8123
```

Then open http://localhost:8123.

Both of us push straight to `main`: always `git pull --rebase` before you start editing.
