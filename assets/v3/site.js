/* gonzalo ausejo — option 3 interactions */
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));

  /* fade images in once loaded */
  $$('.tile > img, .gallery img').forEach(im => {
    const ok = () => im.classList.add('ok');
    im.complete && im.naturalWidth ? ok() : (im.addEventListener('load', ok, { once: true }), im.addEventListener('error', ok, { once: true }));
  });

  /* ---------- timecode (time on the page, 25 fps) and Dubai clock ---------- */
  const tc = $('[data-tc]');
  const t0 = performance.now();
  const pad = n => String(n).padStart(2, '0');
  const tick = () => {
    if (tc) {
      const f = Math.floor((performance.now() - t0) / 40);
      tc.textContent = `${pad(Math.floor(f / 90000))}:${pad(Math.floor(f / 1500) % 60)}:${pad(Math.floor(f / 25) % 60)}:${pad(f % 25)}`;
    }
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
  const clocks = $$('[data-clock]');
  if (clocks.length) {
    const fmt = new Intl.DateTimeFormat('en-GB', { timeZone: 'Asia/Dubai', hour: '2-digit', minute: '2-digit' });
    const set = () => clocks.forEach(c => { c.textContent = fmt.format(new Date()) + ' GST'; });
    set(); setInterval(set, 15000);
  }
  $$('[data-top]').forEach(a => a.addEventListener('click', ev => { ev.preventDefault(); scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' }); }));

  const nav = $('.nav');
  const zoom = $('[data-zoom]');

  /* ---------- project pages: slow parallax on the cover ---------- */
  if (!zoom) {
    const cover = $('.case-hero > img');
    const onScroll = () => {
      const y = scrollY;
      nav.classList.toggle('solid', y > innerHeight * 0.85);
      if (cover && !reduce && y < innerHeight) cover.style.transform = `translate3d(0,${y * 0.25}px,0)`;
    };
    addEventListener('scroll', onScroll, { passive: true });
    onScroll();
    return;
  }

  /* ---------- home: the hero photo zooms out into the centre tile of the grid ---------- */
  const stage = $('.stage', zoom);
  const grid = $('[data-grid]', zoom);
  const heroTile = $('.hero-tile', grid);
  const heroImg = $('img', heroTile);
  const copy = $('[data-hero-copy]');
  const hint = $('[data-hint]');
  const ZOOM_END = 0.8;      // share of the pinned scroll spent zooming; the rest holds the full grid

  let S0 = 5, th = 1, H = 1, span = 1;
  const measure = () => {
    H = stage.clientHeight;
    const cols = parseInt(getComputedStyle(grid).gridTemplateColumns.split(' ').length, 10) || 5;
    const gap = parseFloat(getComputedStyle(grid).columnGap) || 0;
    const tw = (innerWidth - gap * (cols - 1)) / cols;
    th = (H - gap * 2) / 3;
    S0 = Math.max(innerWidth / tw, H / th) * 1.002;   // big enough for the centre tile to cover the screen
    span = zoom.offsetHeight - H;
  };

  const ease = t => 1 - Math.pow(1 - t, 1.6);
  let lastY = -1;
  const render = () => {
    const y = scrollY;
    if (y === lastY) return;
    lastY = y;
    const raw = reduce ? 1 : clamp((y - zoom.offsetTop) / span);
    const t = clamp(raw / ZOOM_END);
    const s = Math.exp(Math.log(S0) * (1 - ease(t)));   // even zoom speed: interpolate in log space
    grid.style.transform = `scale(${s})`;
    // keep the photo filling the whole screen until its tile is small enough to show as a tile
    heroImg.style.height = Math.min(th, H / s) + 'px';
    grid.style.setProperty('--cap', clamp((t - 0.7) / 0.3));
    const fade = clamp(1 - raw / 0.18);
    copy.style.opacity = fade;
    copy.style.transform = `translate3d(0,${(1 - fade) * -30}px,0)`;
    if (hint) hint.style.opacity = fade;
    nav.classList.toggle('solid', t >= 1);
  };
  const resize = () => { measure(); lastY = -1; render(); };
  addEventListener('resize', resize);
  addEventListener('scroll', () => requestAnimationFrame(render), { passive: true });
  resize();

  /* "Work" jumps to where the zoom has finished and the whole grid is on screen */
  const toWork = smooth => scrollTo({ top: zoom.offsetTop + span * ZOOM_END + 2, behavior: smooth && !reduce ? 'smooth' : 'auto' });
  $$('a[href$="#work"]').forEach(a => a.addEventListener('click', ev => { ev.preventDefault(); history.replaceState(null, '', '#work'); toWork(true); }));
  if (location.hash === '#work') addEventListener('load', () => toWork(false));
})();
