/* gonzalo ausejo — site interactions */
(function () {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const html = document.documentElement;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const GL = window.GA_GL;

  /* ---------- page enter ---------- */
  const zoomIn = sessionStorage.getItem('ga-zoom');
  sessionStorage.removeItem('ga-zoom');
  html.classList.add('is-entering');
  const ready = () => requestAnimationFrame(() => {
    html.classList.remove('is-entering');
    requestAnimationFrame(() => html.classList.add('loaded'));
  });
  (document.fonts ? document.fonts.ready : Promise.resolve()).then(ready);
  setTimeout(ready, 1200);
  addEventListener('pageshow', e => { if (e.persisted) { html.classList.remove('is-leaving', 'menu-open'); } });

  /* ---------- Dubai clock ---------- */
  const clocks = $$('[data-clock]');
  const fmt = (o) => new Intl.DateTimeFormat('en-GB', Object.assign({ timeZone: 'Asia/Dubai', hour: '2-digit', minute: '2-digit', hour12: false }, o));
  const fLong = fmt({ second: '2-digit' }), fShort = fmt({});
  const tickClock = () => { const d = new Date(); clocks.forEach(c => c.textContent = (c.dataset.clock === 'short' ? fShort : fLong).format(d)); };
  tickClock(); setInterval(tickClock, 1000);

  /* ---------- menu ---------- */
  const menuBtn = $('.menu-btn');
  const menuLabel = $('.menu-btn .t');
  const setMenu = open => {
    html.classList.toggle('menu-open', open);
    if (menuLabel) menuLabel.textContent = open ? 'Close' : 'Menu';
    menuBtn && menuBtn.setAttribute('aria-expanded', open);
  };
  menuBtn && menuBtn.addEventListener('click', () => setMenu(!html.classList.contains('menu-open')));
  addEventListener('keydown', e => { if (e.key === 'Escape') { setMenu(false); closeLightbox(); } });
  const menuImgs = $$('.menu-media img');
  $$('.menu-list li').forEach((li, i) => li.addEventListener('mouseenter', () => menuImgs.forEach((im, j) => im.classList.toggle('on', j === i))));
  $$('.menu-list a').forEach(a => a.addEventListener('click', e => {
    const href = a.getAttribute('href');
    if (href.includes('#') && samePage(a)) { e.preventDefault(); setMenu(false); const t = $(href.slice(href.indexOf('#'))); t && setTimeout(() => t.scrollIntoView({ behavior: reduce ? 'auto' : 'smooth' }), 350); }
  }));

  /* ---------- cursor label ---------- */
  const cur = $('.cursor');
  if (cur && matchMedia('(hover: hover)').matches) {
    let x = innerWidth / 2, y = innerHeight / 2, cx = x, cy = y;
    addEventListener('mousemove', e => { x = e.clientX; y = e.clientY; });
    document.addEventListener('mouseover', e => {
      const t = e.target.closest('[data-cursor]');
      if (t) { cur.textContent = t.dataset.cursor; cur.classList.add('on'); } else cur.classList.remove('on');
    });
    const loop = () => { cx += (x - cx) * 0.2; cy += (y - cy) * 0.2; cur.style.left = cx + 'px'; cur.style.top = cy + 'px'; requestAnimationFrame(loop); };
    loop();
  }

  /* ---------- word blur reveal + fade-ups ---------- */
  $$('[data-words]').forEach(el => {
    let i = 0;
    const walk = node => {
      [...node.childNodes].forEach(n => {
        if (n.nodeType === 3) {
          const frag = document.createDocumentFragment();
          n.textContent.split(/(\s+)/).forEach(part => {
            if (!part) return;
            if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(part)); return; }
            const s = document.createElement('span');
            s.className = 'w'; s.textContent = part;
            s.style.transitionDelay = (i++ * 0.035) + 's';
            frag.appendChild(s);
          });
          n.replaceWith(frag);
        } else if (n.nodeType === 1) walk(n);
      });
    };
    walk(el);
  });
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -12% 0px' });
  $$('[data-words], [data-up]').forEach(el => io.observe(el));

  /* ---------- images ---------- */
  GL && GL.watchReveals();
  $$('.p-cover').forEach(el => GL && GL.velocity(el));

  /* ---------- hero ---------- */
  const stage = $('.hero-stage');
  if (stage && GL) {
    const n = $('.hero-count .n'), bar = $('.hero-bar i');
    const total = stage.querySelectorAll('img').length;
    let last = -1;
    GL.slideshow(stage, {
      onChange(i, p) {
        if (i !== last) { last = i; if (n) n.textContent = String(i + 1).padStart(2, '0') + ' / ' + String(total).padStart(2, '0'); }
        if (bar) bar.style.transform = `scaleX(${p})`;
      }
    });
  }
  const hero = $('.hero');
  const heroUI = $('.hero-ui');

  /* ---------- scroll-linked bits ---------- */
  const strip = $('.strip');
  if (strip) strip.querySelectorAll('img').forEach(im => { const ok = () => im.classList.add('ok'); im.complete && im.naturalWidth ? ok() : im.addEventListener('load', ok, { once: true }); });
  const stripWrap = $('.strip-wrap');
  let lastT = performance.now();

  /* works strip: slow constant drift, stops on hover, drag either way */
  const STRIP_SPEED = 40;               // px per second, leftwards (as on the reference)
  let sPos = 0, sVel = -STRIP_SPEED, sHover = false, sDrag = null, sMoved = false;
  if (strip && stripWrap) {
    strip.querySelectorAll('img, a').forEach(el => el.setAttribute('draggable', 'false'));
    strip.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') sHover = true; });
    strip.addEventListener('pointerleave', () => { sHover = false; });
    strip.addEventListener('pointerdown', e => {
      if (e.button !== 0) return;
      sDrag = { x: e.clientX, y: e.clientY, last: e.clientX, t: performance.now(), v: 0, id: e.pointerId, captured: false };
      sMoved = false;
    });
    addEventListener('pointermove', e => {
      if (!sDrag || e.pointerId !== sDrag.id) return;
      const dx = e.clientX - sDrag.last, now = performance.now();
      if (!sMoved && Math.abs(e.clientX - sDrag.x) > 6 && Math.abs(e.clientX - sDrag.x) > Math.abs(e.clientY - sDrag.y)) {
        sMoved = true; html.classList.add('strip-dragging');
        try { strip.setPointerCapture(e.pointerId); sDrag.captured = true; } catch (_) {}
      }
      if (!sMoved) return;
      sPos += dx;
      sDrag.v = 0.8 * (dx / Math.max(1, now - sDrag.t) * 1000) + 0.2 * sDrag.v;
      sDrag.last = e.clientX; sDrag.t = now;
    });
    const endDrag = e => {
      if (!sDrag || (e.pointerId !== undefined && e.pointerId !== sDrag.id)) return;
      if (sMoved) sVel = Math.max(-1600, Math.min(1600, sDrag.v));   // fling, then eases back to the drift
      sDrag = null; html.classList.remove('strip-dragging');
    };
    addEventListener('pointerup', endDrag);
    addEventListener('pointercancel', endDrag);
    // a drag is not a click
    strip.addEventListener('click', e => { if (sMoved) { e.preventDefault(); e.stopImmediatePropagation(); sMoved = false; } }, true);
  }

  const onFrame = now => {
    const dt = Math.min(64, now - lastT); lastT = now;
    if (hero && !reduce) {
      const y = Math.min(scrollY, innerHeight);
      hero.style.setProperty('--hy', y);
      stage.style.translate = `0 ${y * 0.45}px`;
      heroUI.style.translate = `0 ${y * 0.25}px`;
      heroUI.style.opacity = 1 - y / (innerHeight * 0.8);
    }
    if (strip && stripWrap) {
      const r = stripWrap.getBoundingClientRect();
      if (r.bottom > 0 && r.top < innerHeight) {
        if (!sDrag) {
          const target = (sHover || reduce) ? 0 : -STRIP_SPEED;
          sVel += (target - sVel) * Math.min(1, dt / (Math.abs(sVel) > STRIP_SPEED * 1.5 ? 320 : 120));
          sPos += sVel * dt / 1000;
        }
        const half = strip.scrollWidth / 2;
        const x = -((((-sPos) % half) + half) % half);
        strip.style.transform = `translate3d(${x}px, 0, 0)`;  // tilt lives on .strip-tilt so it stays centred
      }
    }
    requestAnimationFrame(onFrame);
  };
  requestAnimationFrame(onFrame);

  /* ---------- accordion ---------- */
  $$('.acc-head').forEach(b => b.addEventListener('click', () => {
    const item = b.closest('.acc-item');
    const open = !item.classList.contains('open');
    $$('.acc-item.open').forEach(i => i.classList.remove('open'));
    item.classList.toggle('open', open);
    b.setAttribute('aria-expanded', open);
  }));

  /* ---------- works: filters, grid / list ---------- */
  const grid = $('.grid');
  if (grid) {
    const cards = $$('.grid .card');
    const rows = $$('.list a');
    const cols = $$('.grid .col');
    const layout = () => {
      const vis = cards.filter(c => !c.classList.contains('hide'));
      vis.forEach((c, i) => cols[innerWidth > 900 ? i % 2 : 0].appendChild(c));
      cards.filter(c => c.classList.contains('hide')).forEach(c => cols[0].appendChild(c));
    };
    $$('[data-filter]').forEach(b => b.addEventListener('click', () => {
      $$('[data-filter]').forEach(x => x.classList.toggle('on', x === b));
      const f = b.dataset.filter;
      [...cards, ...rows].forEach(c => c.classList.toggle('hide', f !== 'all' && c.dataset.cat !== f));
      layout();
      GL && GL.watchReveals();
    }));
    $$('[data-view]').forEach(b => b.addEventListener('click', () => {
      $$('[data-view]').forEach(x => x.classList.toggle('on', x === b));
      html.classList.toggle('view-list', b.dataset.view === 'list');
    }));
    let w = innerWidth; addEventListener('resize', () => { if ((w > 900) !== (innerWidth > 900)) layout(); w = innerWidth; });
    layout();
    const peek = $('.peek'), peekImg = $('.peek img');
    if (peek && matchMedia('(hover: hover)').matches) {
      rows.forEach(r => {
        r.addEventListener('mouseenter', () => { peekImg.src = r.dataset.img; peek.classList.add('on'); });
        r.addEventListener('mouseleave', () => peek.classList.remove('on'));
      });
      addEventListener('mousemove', e => { peek.style.left = e.clientX + 'px'; peek.style.top = e.clientY + 'px'; });
    }
  }

  /* ---------- lightbox ---------- */
  const lb = $('.lightbox');
  function closeLightbox() { lb && lb.classList.remove('on'); }
  if (lb) {
    $$('.gallery .media').forEach(m => m.addEventListener('click', () => { $('img', lb).src = $('img', m).src; lb.classList.add('on'); }));
    lb.addEventListener('click', closeLightbox);
  }

  /* ---------- page transitions ---------- */
  function samePage(a) { return a.pathname.replace(/index\.html$/, '') === location.pathname.replace(/index\.html$/, ''); }
  document.addEventListener('click', e => {
    const a = e.target.closest('a');
    if (!a || e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;
    if (a.target === '_blank' || a.hasAttribute('download') || a.origin !== location.origin) return;
    const href = a.getAttribute('href');
    if (!href || href.startsWith('mailto:') || href.startsWith('#')) return;
    if (samePage(a) && a.hash) return;
    e.preventDefault();
    const img = a.dataset.zoom !== undefined && $('img', a);
    if (img && !reduce) {
      const r = img.getBoundingClientRect();
      const z = document.createElement('div');
      z.className = 'zoomer';
      Object.assign(z.style, { left: r.left + 'px', top: r.top + 'px', width: r.width + 'px', height: r.height + 'px' });
      z.innerHTML = `<img src="${img.currentSrc || img.src}" alt="">`;
      document.body.appendChild(z);
      requestAnimationFrame(() => requestAnimationFrame(() => Object.assign(z.style, { left: 0, top: 0, width: '100vw', height: '100vh' })));
      sessionStorage.setItem('ga-zoom', img.currentSrc || img.src);
      setTimeout(() => { location.href = a.href; }, 900);
    } else {
      html.classList.add('is-leaving');
      setMenu(false);
      setTimeout(() => { location.href = a.href; }, reduce ? 0 : 480);
    }
  });

  // arriving from a zoomed card: shrink the full-screen image into the cover
  const cover = $('.p-cover');
  if (zoomIn && cover && !reduce) {
    html.classList.remove('is-entering');
    const z = document.createElement('div');
    z.className = 'zoomer';
    z.style.transition = 'none';
    Object.assign(z.style, { left: 0, top: 0, width: '100vw', height: '100vh' });
    z.innerHTML = `<img src="${zoomIn}" alt="">`;
    document.body.appendChild(z);
    scrollTo(0, 0);
    requestAnimationFrame(() => requestAnimationFrame(() => {
      const r = cover.getBoundingClientRect();
      z.style.transition = '';
      Object.assign(z.style, { top: r.top + 'px', left: r.left + 'px', width: r.width + 'px', height: r.height + 'px' });
      setTimeout(() => { z.style.transition = 'opacity .5s'; z.style.opacity = 0; setTimeout(() => z.remove(), 500); }, 950);
    }));
  }

  /* ---------- back to top ---------- */
  $$('[data-top]').forEach(b => b.addEventListener('click', e => { e.preventDefault(); scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' }); }));
})();
