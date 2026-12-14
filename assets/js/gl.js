/* WebGL image effects:
   - noise dissolve when images scroll into view (from paper colour)
   - noise cross-dissolve for the hero slideshow
   - RGB split / smear driven by scroll speed on project covers
   Everything falls back to plain <img> when WebGL is unavailable. */
(function () {
  const VERT = `
attribute vec2 p;
varying vec2 vUv;
void main(){ vUv = p * 0.5 + 0.5; vUv.y = 1.0 - vUv.y; gl_Position = vec4(p, 0.0, 1.0); }`;

  const FRAG = `
precision mediump float;
varying vec2 vUv;
uniform sampler2D uA;
uniform sampler2D uB;
uniform vec2 uScaleA;
uniform vec2 uScaleB;
uniform float uP;
uniform float uMode;   // 0 = reveal B from paper, 1 = cross-dissolve A -> B, 2 = static B
uniform vec3 uBg;
uniform float uVel;
uniform float uAspect;
uniform float uSeed;
uniform float uZoom;

float hash(vec2 p){ return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p){
  vec2 i = floor(p), f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x), u.y);
}
float fbm(vec2 p){
  float v = 0.0, a = 0.5;
  for (int i = 0; i < 5; i++) { v += a * noise(p); p *= 2.03; a *= 0.5; }
  return v;
}
vec2 cover(vec2 uv, vec2 s, float z){ return (uv - 0.5) * s / z + 0.5; }
vec3 rgb(sampler2D t, vec2 uv, vec2 off){
  return vec3(texture2D(t, uv + off).r, texture2D(t, uv).g, texture2D(t, uv - off).b);
}
void main(){
  vec2 uv = vUv;
  float n = fbm(vec2(uv.x * uAspect, uv.y) * 2.2 + uSeed);
  n = n * 0.85 + 0.15 * noise(uv * 90.0);          // a little grain in the edge
  float e = 0.14;
  float t = mix(-e, 1.0 + e, uP);
  float m = 1.0 - smoothstep(t - e, t + e, n);      // 1 = revealed
  float edge = clamp(m * (1.0 - m) * 4.0, 0.0, 1.0);

  float zoom = uZoom + (1.0 - m) * 0.06;
  vec2 off = vec2(edge * 0.018, 0.0) + vec2(0.0, uVel * 0.045);
  vec2 ub = cover(uv, uScaleB, zoom);
  ub.y += uVel * 0.02;
  vec3 b = rgb(uB, ub, off);
  // soft wash of paper at the edge, like the image is developing
  b = mix(b, uBg, edge * 0.55 * step(uMode, 0.5));

  vec3 from = uBg;
  if (uMode > 0.5 && uMode < 1.5) from = rgb(uA, cover(uv, uScaleA, uZoom + m * 0.04), vec2(edge * 0.02, 0.0));
  vec3 col = uMode > 1.5 ? b : mix(from, b, m);
  gl_FragColor = vec4(col, 1.0);
}`;

  const PAPER = [14 / 255, 14 / 255, 13 / 255];  // page background (--paper)
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;

  function makeGL(canvas) {
    const gl = canvas.getContext('webgl', { antialias: false, premultipliedAlpha: false, alpha: false, preserveDrawingBuffer: false });
    if (!gl) return null;
    const sh = (type, src) => { const s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s; };
    const prog = gl.createProgram();
    gl.attachShader(prog, sh(gl.VERTEX_SHADER, VERT));
    gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, FRAG));
    gl.linkProgram(prog);
    if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) return null;
    gl.useProgram(prog);
    const buf = gl.createBuffer();
    gl.bindBuffer(gl.ARRAY_BUFFER, buf);
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    const loc = gl.getAttribLocation(prog, 'p');
    gl.enableVertexAttribArray(loc);
    gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0);
    const u = {};
    ['uA', 'uB', 'uScaleA', 'uScaleB', 'uP', 'uMode', 'uBg', 'uVel', 'uAspect', 'uSeed', 'uZoom'].forEach(k => u[k] = gl.getUniformLocation(prog, k));
    gl.uniform1i(u.uA, 0);
    gl.uniform1i(u.uB, 1);
    gl.uniform3fv(u.uBg, PAPER);
    gl.uniform1f(u.uSeed, Math.random() * 50);
    gl.uniform1f(u.uZoom, 1);
    return { gl, u, canvas };
  }

  function texture(g, img, unit) {
    const { gl } = g;
    const t = gl.createTexture();
    gl.activeTexture(gl.TEXTURE0 + unit);
    gl.bindTexture(gl.TEXTURE_2D, t);
    gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false);
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, img);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    return t;
  }
  function bind(g, tex, unit) { g.gl.activeTexture(g.gl.TEXTURE0 + unit); g.gl.bindTexture(g.gl.TEXTURE_2D, tex); }

  // object-fit: cover scale for an image inside a box
  function coverScale(img, w, h) {
    const ia = img.naturalWidth / img.naturalHeight, ba = w / h;
    return ba > ia ? [1, ia / ba] : [ba / ia, 1];
  }
  function size(g, el) {
    const dpr = Math.min(devicePixelRatio || 1, 2);
    const r = el.getBoundingClientRect();
    const w = Math.max(1, Math.round(r.width * dpr)), h = Math.max(1, Math.round(r.height * dpr));
    if (g.canvas.width !== w || g.canvas.height !== h) { g.canvas.width = w; g.canvas.height = h; }
    g.gl.viewport(0, 0, w, h);
    g.gl.uniform1f(g.u.uAspect, r.width / r.height);
    return [r.width, r.height];
  }
  const loaded = img => img.complete && img.naturalWidth ? Promise.resolve(img) : new Promise(res => { img.addEventListener('load', () => res(img), { once: true }); img.addEventListener('error', () => res(null), { once: true }); });
  const ease = t => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;

  /* ---------- one-shot dissolve reveal ---------- */
  let glOK = null;
  function canGL() {
    if (glOK === null) { const c = document.createElement('canvas'); glOK = !!(c.getContext('webgl')); }
    return glOK && !reduce;
  }

  async function reveal(box) {
    const img = box.querySelector('img');
    if (!img) return;
    await loaded(img);
    // never leave an image hidden if the GL pass stalls (context limits, background tab…)
    setTimeout(() => { if (!box.classList.contains('shown')) { box.classList.add('fallback', 'shown'); box.querySelector('canvas')?.remove(); } }, 2600);
    if (!canGL() || !img.naturalWidth) { box.classList.add('fallback'); requestAnimationFrame(() => box.classList.add('shown')); return; }
    const canvas = document.createElement('canvas');
    box.appendChild(canvas);
    const g = makeGL(canvas);
    if (!g) { canvas.remove(); box.classList.add('fallback', 'shown'); return; }
    const tex = texture(g, img, 1);
    bind(g, tex, 0);
    g.gl.uniform1f(g.u.uMode, 0);
    const dur = 1700, t0 = performance.now();
    const frame = now => {
      const [w, h] = size(g, box);
      g.gl.uniform2fv(g.u.uScaleB, coverScale(img, w, h));
      const p = Math.min(1, (now - t0) / dur);
      g.gl.uniform1f(g.u.uP, ease(p));
      g.gl.drawArrays(g.gl.TRIANGLE_STRIP, 0, 4);
      if (p < 1) requestAnimationFrame(frame);
      else {
        box.classList.add('shown');
        requestAnimationFrame(() => {
          const ext = g.gl.getExtension('WEBGL_lose_context');
          canvas.remove();
          if (ext) ext.loseContext();
        });
      }
    };
    requestAnimationFrame(frame);
  }

  function watchReveals(root = document) {
    const boxes = [...root.querySelectorAll('.media[data-reveal]:not([data-watched])')];
    const io = new IntersectionObserver(entries => {
      entries.forEach(en => {
        if (!en.isIntersecting) return;
        io.unobserve(en.target);
        reveal(en.target);
      });
    }, { rootMargin: '0px 0px -12% 0px', threshold: 0.01 });
    boxes.forEach(b => { b.dataset.watched = '1'; io.observe(b); });
  }

  /* ---------- hero slideshow ---------- */
  function slideshow(stage, { interval = 5200, onChange } = {}) {
    const imgs = [...stage.querySelectorAll('img')];
    let cur = 0;
    const fallback = () => {
      imgs[0].classList.add('on');
      let t0 = performance.now();
      const tick = now => {
        const p = (now - t0) / interval;
        onChange && onChange(cur, Math.min(1, p));
        if (p >= 1) { imgs[cur].classList.remove('on'); cur = (cur + 1) % imgs.length; imgs[cur].classList.add('on'); t0 = now; }
        requestAnimationFrame(tick);
      };
      requestAnimationFrame(tick);
    };
    if (!canGL()) return fallback();
    const canvas = document.createElement('canvas');
    stage.appendChild(canvas);
    const g = makeGL(canvas);
    if (!g) { canvas.remove(); return fallback(); }
    stage.classList.add('gl');
    Promise.all(imgs.map(loaded)).then(list => {
      const ok = list.filter(Boolean);
      if (!ok.length) return;
      const texs = ok.map(i => texture(g, i, 0));
      let t0 = performance.now(), from = 0, to = 0, trans = -1;
      const TD = 1600;
      const draw = now => {
        const [w, h] = size(g, stage);
        const sinceStart = now - t0;
        if (trans < 0 && sinceStart > interval) { from = cur; to = (cur + 1) % ok.length; trans = now; }
        let p = 1, mode = 2;
        if (trans >= 0) {
          p = Math.min(1, (now - trans) / TD);
          mode = 1;
          if (p >= 1) { cur = to; trans = -1; t0 = now; mode = 2; }
        }
        const a = trans >= 0 ? from : cur, b = trans >= 0 ? to : cur;
        bind(g, texs[a], 0); bind(g, texs[b], 1);
        g.gl.uniform2fv(g.u.uScaleA, coverScale(ok[a], w, h));
        g.gl.uniform2fv(g.u.uScaleB, coverScale(ok[b], w, h));
        g.gl.uniform1f(g.u.uMode, mode);
        g.gl.uniform1f(g.u.uP, ease(p));
        g.gl.drawArrays(g.gl.TRIANGLE_STRIP, 0, 4);
        onChange && onChange(trans >= 0 ? to : cur, trans >= 0 ? 0 : Math.min(1, sinceStart / interval));
        requestAnimationFrame(draw);
      };
      requestAnimationFrame(draw);
    });
  }

  /* ---------- scroll-velocity RGB split on one image ---------- */
  function velocity(box) {
    const img = box.querySelector('img');
    if (!img || !canGL()) return;
    const canvas = document.createElement('canvas');
    box.appendChild(canvas);
    const g = makeGL(canvas);
    if (!g) { canvas.remove(); return; }
    loaded(img).then(ok => {
      if (!ok) { canvas.remove(); return; }
      box.classList.add('gl');
      const tex = texture(g, img, 1);
      bind(g, tex, 0);
      g.gl.uniform1f(g.u.uMode, 2);
      g.gl.uniform1f(g.u.uP, 1);
      let lastY = scrollY, v = 0, visible = true;
      new IntersectionObserver(([en]) => { visible = en.isIntersecting; }).observe(box);
      const draw = () => {
        const dy = scrollY - lastY; lastY = scrollY;
        v += (Math.max(-60, Math.min(60, dy)) / 60 - v) * 0.12;
        if (visible) {
          const [w, h] = size(g, box);
          g.gl.uniform2fv(g.u.uScaleB, coverScale(img, w, h));
          const r = box.getBoundingClientRect();
          g.gl.uniform1f(g.u.uZoom, 1.08 - Math.max(0, Math.min(1, -r.top / r.height)) * 0.06);
          g.gl.uniform1f(g.u.uVel, v);
          g.gl.drawArrays(g.gl.TRIANGLE_STRIP, 0, 4);
        }
        requestAnimationFrame(draw);
      };
      requestAnimationFrame(draw);
    });
  }

  window.GA_GL = { watchReveals, slideshow, velocity, canGL };
})();
