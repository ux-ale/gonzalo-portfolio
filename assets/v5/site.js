/* gonzalo ausejo — option 5 interactions (kept small, like the reference) */
(() => {
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];

  /* grid images fade in as they arrive */
  $$('.tile img').forEach(im => {
    const ok = () => im.classList.add('ok');
    if (im.complete && im.naturalWidth) ok();
    else { im.addEventListener('load', ok, { once: true }); im.addEventListener('error', ok, { once: true }); }
  });

  /* Dubai time on the contact page */
  const clocks = $$('[data-clock]');
  if (clocks.length) {
    const fmt = new Intl.DateTimeFormat('en-GB', { timeZone: 'Asia/Dubai', hour: '2-digit', minute: '2-digit' });
    const set = () => clocks.forEach(c => { c.textContent = fmt.format(new Date()); });
    set(); setInterval(set, 15000);
  }

  $$('[data-top]').forEach(a => a.addEventListener('click', ev => { ev.preventDefault(); scrollTo({ top: 0, behavior: 'smooth' }); }));
})();
