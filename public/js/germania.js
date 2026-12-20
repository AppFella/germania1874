/* Germania 1874 – Interaktionen */
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const store = {
    get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} }
  };

  /* Tag / Nacht */
  const setTheme = (t) => {
    document.documentElement.dataset.theme = t;
    $$('[data-theme-btn]').forEach(b => b.setAttribute('aria-pressed', String(b.dataset.themeBtn === t)));
    store.set('germania-theme', t);
  };
  setTheme(store.get('germania-theme') || 'tag');
  $$('[data-theme-btn]').forEach(b => b.addEventListener('click', () => setTheme(b.dataset.themeBtn)));

  /* Menü */
  const menu = $('#menu');
  const openBtn = $('[data-menu-open]');
  if (menu && openBtn) {
    const open = () => { menu.classList.add('open'); menu.removeAttribute('inert'); openBtn.setAttribute('aria-expanded', 'true'); document.body.style.overflow = 'hidden'; setTimeout(() => $('a', menu)?.focus(), 350); };
    const close = () => { menu.classList.remove('open'); menu.setAttribute('inert', ''); openBtn.setAttribute('aria-expanded', 'false'); document.body.style.overflow = ''; openBtn.focus(); };
    openBtn.addEventListener('click', open);
    $('[data-menu-close]', menu).addEventListener('click', close);
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && menu.classList.contains('open')) close(); });
    $$('.stagger', menu).forEach((el, i) => el.style.transitionDelay = (0.25 + i * 0.05) + 's');
  }

  /* Reveal */
  const io = 'IntersectionObserver' in window ? new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } }), { rootMargin: '0px 0px -8% 0px' }) : null;
  $$('.rv').forEach(el => io ? io.observe(el) : el.classList.add('in'));

  /* Hero-Slider */
  const slides = $$('.hero-slide');
  if (slides.length > 1) {
    const arts = $$('.hero-art[data-slide]');
    const dots = $$('.hero-dots button');
    let i = 0, timer;
    const show = n => {
      i = (n + slides.length) % slides.length;
      slides.forEach((s, k) => s.classList.toggle('on', k === i));
      arts.forEach((a, k) => a.style.opacity = k === i ? 1 : 0);
      dots.forEach((d, k) => d.setAttribute('aria-current', String(k === i)));
    };
    const auto = () => { clearInterval(timer); timer = setInterval(() => show(i + 1), 8000); };
    dots.forEach((d, k) => d.addEventListener('click', () => { show(k); auto(); }));
    show(0); auto();
  }

  /* Audio-Player */
  const fmt = s => isFinite(s) ? Math.floor(s / 60) + ':' + String(Math.floor(s % 60)).padStart(2, '0') : '0:00';
  const PLAY = '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M7 4.5v15l13-7.5z"/></svg>';
  const PAUSE = '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M6 4h4v16H6zM14 4h4v16h-4z"/></svg>';
  $$('.player').forEach(p => {
    const a = $('audio', p), b = $('button', p), bar = $('.track i', p), t = $('time', p), track = $('.track', p);
    b.innerHTML = PLAY;
    b.addEventListener('click', () => {
      if (a.paused) { $$('audio').forEach(x => x !== a && x.pause()); a.play(); } else a.pause();
    });
    a.addEventListener('play', () => { b.innerHTML = PAUSE; b.setAttribute('aria-label', 'Pause'); });
    a.addEventListener('pause', () => { b.innerHTML = PLAY; b.setAttribute('aria-label', 'Abspielen'); });
    a.addEventListener('timeupdate', () => { bar.style.width = (a.currentTime / a.duration * 100 || 0) + '%'; t.textContent = fmt(a.currentTime) + ' / ' + (isFinite(a.duration) ? fmt(a.duration) : p.dataset.dauer); });
    track.addEventListener('click', e => { const r = track.getBoundingClientRect(); if (isFinite(a.duration)) a.currentTime = (e.clientX - r.left) / r.width * a.duration; });
  });

  /* Karte: ziehen & zoomen */
  const karte = $('.karte');
  if (karte) {
    const stage = $('.karte-stage', karte);
    const W = 1600, H = 1500;
    let s = 1, x = 0, y = 0, min = 0.3;
    const clamp = () => {
      const vw = karte.clientWidth, vh = karte.clientHeight;
      x = Math.min(0, Math.max(vw - W * s, x)); y = Math.min(0, Math.max(vh - H * s, y));
      if (W * s < vw) x = (vw - W * s) / 2; if (H * s < vh) y = (vh - H * s) / 2;
    };
    const apply = (anim) => { clamp(); stage.style.transition = anim ? 'transform .7s cubic-bezier(.2,.7,.2,1)' : 'none'; stage.style.transform = `translate(${x}px,${y}px) scale(${s})`; $$('.pin', stage).forEach(p => p.style.transform = `translate(-50%,-100%) scale(${1 / Math.max(s, .55)})`); };
    const fit = (anim) => { min = Math.max(karte.clientWidth / W, karte.clientHeight / H); s = Math.max(min, 0.62); const h = $('.pin.home', stage); focus(+h.dataset.x, +h.dataset.y, s, anim); };
    const focus = (px, py, scale, anim) => { s = scale; x = karte.clientWidth / 2 - px / 100 * W * s; y = karte.clientHeight / 2 - py / 100 * H * s; apply(anim); };
    const zoomAt = (f, cx, cy) => { const ns = Math.min(2.4, Math.max(min, s * f)); const r = karte.getBoundingClientRect(); const ox = (cx ?? r.width / 2), oy = (cy ?? r.height / 2); x = ox - (ox - x) * ns / s; y = oy - (oy - y) * ns / s; s = ns; apply(true); };
    let drag = null, moved = 0;
    karte.addEventListener('pointerdown', e => { if (e.target.closest('.karte-ui')) return; drag = { px: e.clientX, py: e.clientY, x, y }; moved = 0; karte.classList.add('drag'); karte.setPointerCapture(e.pointerId); });
    karte.addEventListener('pointermove', e => { if (!drag) return; moved += Math.abs(e.movementX) + Math.abs(e.movementY); x = drag.x + e.clientX - drag.px; y = drag.y + e.clientY - drag.py; apply(false); });
    const end = () => { drag = null; karte.classList.remove('drag'); };
    karte.addEventListener('pointerup', end); karte.addEventListener('pointercancel', end);
    karte.addEventListener('wheel', e => { if (!e.ctrlKey && !e.metaKey) return; e.preventDefault(); const r = karte.getBoundingClientRect(); zoomAt(e.deltaY < 0 ? 1.15 : 0.87, e.clientX - r.left, e.clientY - r.top); }, { passive: false });
    $('[data-zoom="in"]', karte).addEventListener('click', () => zoomAt(1.3));
    $('[data-zoom="out"]', karte).addEventListener('click', () => zoomAt(0.77));
    $('[data-zoom="reset"]', karte).addEventListener('click', () => fit(true));
    const select = $('select', karte);
    const choose = (idx, scroll) => {
      const p = $$('.pin', stage)[idx]; if (!p) return;
      $$('.pin', stage).forEach(q => q.classList.toggle('on', q === p));
      focus(+p.dataset.x, +p.dataset.y, Math.max(s, 1.25), true);
      select.value = idx;
      if (scroll) karte.scrollIntoView({ behavior: 'smooth', block: 'center' });
    };
    $$('.pin', stage).forEach((p, idx) => p.addEventListener('click', e => { if (moved > 6) return; choose(idx); }));
    select.addEventListener('change', () => choose(+select.value));
    $$('[data-ziel]').forEach(b => b.addEventListener('click', () => choose(+b.dataset.ziel, true)));
    window.addEventListener('resize', () => apply(false));
    fit(false);
  }

  /* Wordle */
  $$('.wordle').forEach(w => {
    const sol = atob(w.dataset.w).toUpperCase(), L = sol.length, MAX = 5;
    const grid = $('.wgrid', w), input = $('input', w), msg = $('.wmsg', w), btn = $('button', w);
    let row = 0, done = false;
    for (let k = 0; k < L * MAX; k++) { const c = document.createElement('div'); c.className = 'wcell'; grid.appendChild(c); }
    const cells = $$('.wcell', grid);
    input.maxLength = L;
    input.addEventListener('input', () => {
      input.value = input.value.replace(/[^a-zäöüß]/gi, '').toUpperCase();
      for (let k = 0; k < L; k++) { const c = cells[row * L + k]; if (!c) break; c.textContent = input.value[k] || ''; c.classList.toggle('filled', !!input.value[k]); }
    });
    const guess = () => {
      if (done) return;
      const g = input.value.toUpperCase();
      if (g.length !== L) { msg.textContent = `Das Wort muss ${L} Buchstaben lang sein!`; return; }
      const res = Array(L).fill('no'), rest = sol.split('');
      for (let k = 0; k < L; k++) if (g[k] === sol[k]) { res[k] = 'ok'; rest[k] = null; }
      for (let k = 0; k < L; k++) if (res[k] !== 'ok') { const j = rest.indexOf(g[k]); if (j > -1) { res[k] = 'da'; rest[j] = null; } }
      res.forEach((r, k) => { const c = cells[row * L + k]; setTimeout(() => { c.classList.add('flip', r); }, k * 120); });
      row++; input.value = ''; msg.textContent = '';
      if (g === sol) { done = true; setTimeout(() => msg.textContent = 'Gewonnen! Prost.', L * 120 + 200); }
      else if (row >= MAX) { done = true; setTimeout(() => msg.textContent = 'Leider verloren. Gesucht war: ' + sol, L * 120 + 200); }
      if (done) { input.disabled = true; btn.disabled = true; }
    };
    btn.addEventListener('click', guess);
    input.addEventListener('keydown', e => { if (e.key === 'Enter') guess(); });
  });

  /* Wörterbuch */
  const wb = $('#wb');
  if (wb) {
    const q = $('#wb-q'), count = $('#wb-count');
    fetch('/data/woerterbuch.json').then(r => r.json()).then(data => {
      const esc = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
      const norm = s => s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
      const render = (term) => {
        const t = norm(term || '');
        const key = w => norm(w).replace(/[^a-z]/g, '');
        const hits = data.slice().sort((a, b) => key(a.w).localeCompare(key(b.w))).filter(e => !t || norm(e.w + ' ' + e.d).includes(t));
        const groups = {};
        hits.forEach(e => { const L = (norm(e.w).replace(/[^a-z]/g, '')[0] || '#').toUpperCase(); (groups[L] = groups[L] || []).push(e); });
        wb.innerHTML = Object.keys(groups).sort().map(L => `<h2 class="wb-letter" id="b-${L}">${L}</h2><div class="wb-list">` + groups[L].map(e => `<div class="wb-e"><b>${esc(e.w)}</b>${e.s ? `<span class="sil">(${esc(e.s)})</span>` : ''}${e.t ? `<span class="typ">${esc(e.t)}</span>` : ''}<p>${esc(e.d)}</p></div>`).join('') + '</div>').join('') || '<p class="empty">Kein Eintrag gefunden. Vielleicht kallt man dat anders?</p>';
        count.textContent = `${hits.length} von ${data.length} Begriffen`;
      };
      render('');
      q.addEventListener('input', () => render(q.value));
    });
  }

  /* Jahres-Navigation Historie */
  const jn = $('.jahr-nav');
  if (jn && io) {
    const links = $$('a', jn);
    const obs = new IntersectionObserver(es => es.forEach(e => {
      if (e.isIntersecting) { links.forEach(l => l.classList.toggle('on', l.getAttribute('href') === '#' + e.target.id)); const a = links.find(l => l.classList.contains('on')); a && jn.scrollTo({ left: a.offsetLeft - jn.clientWidth / 2, behavior: 'smooth' }); }
    }), { rootMargin: '-45% 0px -50% 0px' });
    $$('.zeit-item[id]').forEach(el => obs.observe(el));
  }
})();
