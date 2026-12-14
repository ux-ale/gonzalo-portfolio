/* gonzalo ausejo — option 4 interactions */
(() => {
  const html = document.documentElement;
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  /* start the hero animations once the first frame is ready */
  requestAnimationFrame(() => requestAnimationFrame(() => html.classList.add('ready')));

  /* home: 1-5 picker for the name layout; the choice is remembered, and ?name=3 in the link picks one */
  const pick = $('.nl-pick');
  if (pick) {
    const name = $('.hero-name.name');
    const btns = $$('[data-nl]', pick);
    const cur = () => (html.className.match(/\bnl-([1-5])\b/) || [0, '1'])[1];
    const mark = () => btns.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.nl === cur())));
    mark();
    btns.forEach(b => b.addEventListener('click', () => {
      const n = b.dataset.nl;
      if (n === cur()) return;
      html.className = html.className.replace(/\bnl-[1-5]\b/, 'nl-' + n);
      try { localStorage.setItem('v4-name', n); } catch (e) {}
      mark();
      if (!reduce) { name.classList.add('re'); void name.offsetWidth; name.classList.toggle('re', false); }
    }));
  }

  /* home hero: crossfade through pieces of his work */
  const slides = $$('[data-slides] img');
  const now = $('[data-now]');
  if (slides.length > 1 && now) {
    const SLIDE = 5000;
    const bar = $('b', now), num = $('[data-now-n]', now), title = $('[data-now-t]', now);
    html.style.setProperty('--slide', SLIDE + 'ms');
    let i = 0;
    const runBar = () => { bar.classList.toggle('run', false); void bar.offsetWidth; bar.classList.toggle('run', true); };
    const show = k => {
      slides[i].classList.toggle('on', false);
      i = k;
      const im = slides[i];
      im.classList.toggle('on', true);
      now.href = im.dataset.href;
      num.textContent = String(i + 1).padStart(2, '0') + ' / ' + String(slides.length).padStart(2, '0');
      title.textContent = im.dataset.title;
      runBar();
    };
    slides.slice(1).forEach(im => { im.loading = 'eager'; });
    if (!reduce) {
      const next = () => show((i + 1) % slides.length);
      setTimeout(runBar, 60);
      let timer = setInterval(next, SLIDE);
      document.addEventListener('visibilitychange', () => {
        clearInterval(timer);
        if (!document.hidden) { runBar(); timer = setInterval(next, SLIDE); }
      });
    }
  }

  /* images fade in as they arrive */
  $$('.card-pic img').forEach(im => {
    const ok = () => im.classList.add('ok');
    im.complete && im.naturalWidth ? ok() : (im.addEventListener('load', ok, { once: true }), im.addEventListener('error', ok, { once: true }));
  });

  /* count the numbers up when they come into view */
  const countUp = el => {
    const end = +el.dataset.count, suf = el.dataset.suffix || '';
    if (reduce) { el.textContent = end + suf; return; }
    const t0 = performance.now(), dur = 1600;
    const step = now => {
      const t = Math.min(1, (now - t0) / dur);
      el.textContent = Math.round(end * (1 - Math.pow(1 - t, 3))) + suf;
      if (t < 1) requestAnimationFrame(step);
    };
    el.textContent = '0' + suf;
    requestAnimationFrame(step);
  };

  /* fade sections up as they scroll in */
  const io = new IntersectionObserver(entries => entries.forEach(en => {
    if (!en.isIntersecting) return;
    en.target.classList.add('in');
    $$('[data-count]', en.target).forEach(countUp);
    io.unobserve(en.target);
  }), { rootMargin: '0px 0px -8% 0px', threshold: 0.01 });
  $$('[data-in]').forEach(el => io.observe(el));

  /* nav gets a solid bar once past the hero; the hero photo drifts slower than the page */
  const nav = $('.nav');
  const hero = $('.hero');
  const heroImg = $('.hero-pic');
  const onScroll = () => {
    const y = scrollY;
    nav.classList.toggle('solid', hero ? y > hero.offsetHeight - 80 : y > 40);
    if (heroImg && !reduce && y < innerHeight * 1.2) heroImg.style.translate = `0 ${y * 0.28}px`;
  };
  addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  /* Dubai time */
  const clocks = $$('[data-clock]');
  if (clocks.length) {
    const fmt = new Intl.DateTimeFormat('en-GB', { timeZone: 'Asia/Dubai', hour: '2-digit', minute: '2-digit' });
    const set = () => clocks.forEach(c => { c.textContent = fmt.format(new Date()); });
    set(); setInterval(set, 15000);
  }

  $$('[data-top]').forEach(a => a.addEventListener('click', ev => { ev.preventDefault(); scrollTo({ top: 0, behavior: reduce ? 'auto' : 'smooth' }); }));
})();
