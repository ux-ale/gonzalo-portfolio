/* gonzalo ausejo — option 2 interactions */
(() => {
  const html = document.documentElement;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* ---------- split text into words for the blur-in ---------- */
  $$('[data-blur]').forEach(el => {
    let i = 0;
    const walk = node => [...node.childNodes].forEach(n => {
      if (n.nodeType === 3) {
        const frag = document.createDocumentFragment();
        n.textContent.split(/(\s+)/).forEach(part => {
          if (!part) return;
          if (/^\s+$/.test(part)) return frag.appendChild(document.createTextNode(part));
          const w = document.createElement('span');
          w.className = 'w'; w.style.setProperty('--i', i++); w.textContent = part;
          frag.appendChild(w);
        });
        n.replaceWith(frag);
      } else if (n.nodeType === 1 && n.tagName !== 'BR') walk(n);
    });
    walk(el);
  });

  /* ---------- page enter / leave ---------- */
  const enter = () => requestAnimationFrame(() => {
    html.classList.add('ready');
    $$('[data-blur="hero"]').forEach((el, k) => setTimeout(() => el.classList.add('in'), 250 + k * 350));
  });
  if (document.readyState === 'complete') enter(); else addEventListener('load', enter);
  setTimeout(() => html.classList.contains('ready') || enter(), 1500);  // don't wait forever on slow images
  addEventListener('pageshow', e => { if (e.persisted) html.classList.remove('leaving'); });
  document.addEventListener('click', e => {
    const a = e.target.closest('a');
    if (!a || e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey || a.target === '_blank') return;
    const url = new URL(a.href, location.href);
    if (url.origin !== location.origin || a.hasAttribute('data-top')) return;
    if (url.pathname === location.pathname && url.hash) return;   // same-page anchor
    e.preventDefault();
    html.classList.add('leaving');
    setTimeout(() => { location.href = url.href; }, reduce ? 0 : 340);
  });

  /* ---------- reveal on scroll ---------- */
  const io = new IntersectionObserver(entries => entries.forEach(en => {
    if (!en.isIntersecting) return;
    en.target.classList.add('in');
    io.unobserve(en.target);
  }), { rootMargin: '0px 0px -10% 0px', threshold: 0.01 });
  $$('[data-blur]:not([data-blur="hero"]), [data-rise], [data-pic]').forEach(el => io.observe(el));
  $$('[data-pic] img').forEach(im => {
    const ok = () => im.classList.add('ok');
    im.complete && im.naturalWidth ? ok() : (im.addEventListener('load', ok, { once: true }), im.addEventListener('error', ok, { once: true }));
  });

  /* ---------- nav: dark text over the light hero, solid bar after ---------- */
  const nav = $('.nav');
  const hero = $('.hero');
  const heroPic = $('.hero-pic');
  const heroCopy = $('.hero-copy');
  const contactBg = $('.contact-bg img');
  const contact = $('.contact');

  /* ---------- marquee: slow drift, stops while hovered ---------- */
  const track = $('.track');
  let mx = 0, mv = -40, hover = false;
  if (track) {
    track.addEventListener('pointerenter', e => { if (e.pointerType === 'mouse') hover = true; });
    track.addEventListener('pointerleave', () => { hover = false; });
  }

  let last = performance.now();
  const frame = now => {
    const dt = Math.min(64, now - last); last = now;
    const y = scrollY;
    if (hero) {
      const h = hero.offsetHeight;
      html.classList.toggle('on-light', y < h - nav.offsetHeight);
      nav.classList.toggle('solid', y >= h - nav.offsetHeight);
      if (!reduce && y < h) {
        heroPic.style.translate = `0 ${y * 0.3}px`;
        heroCopy.style.translate = `0 ${y * 0.12}px`;
      }
    } else {
      nav.classList.toggle('solid', y > 30);
    }
    if (contactBg && !reduce) {
      const r = contact.getBoundingClientRect();
      if (r.bottom > 0 && r.top < innerHeight) {
        const p = (r.top + r.height / 2 - innerHeight / 2) / innerHeight;
        contactBg.style.translate = `0 ${p * -60}px`;
      }
    }
    if (track) {
      const target = hover || reduce ? 0 : -40;
      mv += (target - mv) * Math.min(1, dt / 160);
      mx += mv * dt / 1000;
      const half = track.scrollWidth / 2;
      if (half) track.style.transform = `translate3d(${-(((-mx) % half) + half) % half}px,0,0)`;
    }
    requestAnimationFrame(frame);
  };
  requestAnimationFrame(frame);

  /* ---------- Dubai clock ---------- */
  const clocks = $$('[data-clock]');
  if (clocks.length) {
    const fmt = new Intl.DateTimeFormat('en-GB', { timeZone: 'Asia/Dubai', hour: '2-digit', minute: '2-digit' });
    const tick = () => clocks.forEach(c => { c.textContent = fmt.format(new Date()) + ' GST'; });
    tick(); setInterval(tick, 15000);
  }

  /* ---------- light / dark hero, wiped in as a circle growing from the switch ---------- */
  const modeBtn = $('[data-mode]');
  if (modeBtn) {
    const label = () => modeBtn.setAttribute('aria-label', html.classList.contains('dark') ? 'Switch to light mode' : 'Switch to dark mode');
    label();
    modeBtn.addEventListener('click', () => {
      const toDark = !html.classList.contains('dark');
      const apply = () => {
        html.classList.toggle('dark', toDark);
        try { localStorage.setItem('v2-theme', toDark ? 'dark' : 'light'); } catch (err) { /* private mode */ }
        label();
      };
      if (!document.startViewTransition || reduce) return apply();
      const r = modeBtn.getBoundingClientRect();
      const x = r.left + r.width / 2, y = r.top + r.height / 2;
      const R = Math.hypot(Math.max(x, innerWidth - x), Math.max(y, innerHeight - y));
      html.classList.add('vt');
      const t = document.startViewTransition(apply);
      t.ready.then(() => html.animate(
        { clipPath: [`circle(0px at ${x}px ${y}px)`, `circle(${R}px at ${x}px ${y}px)`] },
        { duration: 1100, easing: 'cubic-bezier(0.76, 0, 0.24, 1)', pseudoElement: '::view-transition-new(root)' }
      )).catch(() => {});
      t.finished.finally(() => html.classList.remove('vt'));
    });
  }

  /* ---------- back to top ---------- */
  $$('[data-top]').forEach(a => a.addEventListener('click', e => { e.preventDefault(); scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' }); }));
})();
