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

/* v2: Parallax, Ton, Einstellungen, Vogelschuss */
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const root = document.documentElement;
  const store = { get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} } };

  /* Parallax */
  const els = $$('[data-parallax]');
  let ticking = false;
  const run = () => {
    ticking = false;
    if (root.classList.contains('no-motion')) return;
    const vh = innerHeight;
    els.forEach(el => {
      const r = el.parentElement.getBoundingClientRect();
      if (r.bottom < -200 || r.top > vh + 200) return;
      const f = parseFloat(el.dataset.parallax);
      const c = r.top + r.height / 2 - vh / 2;
      el.style.transform = `translate3d(0,${(-c * f).toFixed(1)}px,0)`;
    });
  };
  const req = () => { if (!ticking) { ticking = true; requestAnimationFrame(run); } };
  addEventListener('scroll', req, { passive: true }); addEventListener('resize', req); run();

  /* Ton */
  const audio = $('#ambiente');
  const tonBtn = $('[data-ton]');
  const setTon = (on, user) => {
    if (!audio) return;
    tonBtn && tonBtn.setAttribute('aria-pressed', String(on));
    const cb = $('[data-set="ton"]'); if (cb) cb.checked = on;
    if (on) { audio.volume = 0; audio.play().then(() => { let v = 0; const t = setInterval(() => { v = Math.min(.35, v + .03); audio.volume = v; if (v >= .35) clearInterval(t); }, 80); }).catch(() => {}); }
    else audio.pause();
    if (user) store.set('germania-ton', on ? 'an' : 'aus');
    window.__germaniaTon = on;
  };
  tonBtn && tonBtn.addEventListener('click', () => setTon(tonBtn.getAttribute('aria-pressed') !== 'true', true));
  // Ton startet nie von selbst – nur nach Klick.
  $$('.player audio').forEach(a => a.addEventListener('play', () => { if (audio && !audio.paused) setTon(false); }));

  /* Einstellungen */
  const sb = $('[data-set-open]'), sp = $('#set-panel');
  if (sb && sp) {
    sb.addEventListener('click', e => { e.stopPropagation(); const o = sp.classList.toggle('open'); sb.setAttribute('aria-expanded', String(o)); });
    document.addEventListener('click', e => { if (!sp.contains(e.target) && e.target !== sb) { sp.classList.remove('open'); sb.setAttribute('aria-expanded', 'false'); } });
    const m = $('[data-set="motion"]'); m.checked = !root.classList.contains('no-motion');
    m.addEventListener('change', () => { root.classList.toggle('no-motion', !m.checked); store.set('germania-motion', m.checked ? 'an' : 'aus'); if (!m.checked) els.forEach(el => el.style.transform = ''); else run(); });
    const n = $('[data-set="nacht"]'); n.checked = root.dataset.theme === 'nacht';
    n.addEventListener('change', () => { const b = $(`[data-theme-btn="${n.checked ? 'nacht' : 'tag'}"]`); b && b.click(); });
    $$('[data-theme-btn]').forEach(b => b.addEventListener('click', () => { n.checked = b.dataset.themeBtn === 'nacht'; }));
    $('[data-set="ton"]').addEventListener('change', e => setTon(e.target.checked, true));
  }

  /* Kleiner Klang per WebAudio */
  let ctx;
  const plopp = (freq = 180, dur = .12, noise = true) => {
    if (!window.__germaniaTon) return;
    try {
      ctx = ctx || new (window.AudioContext || window.webkitAudioContext)();
      const g = ctx.createGain(); g.connect(ctx.destination);
      g.gain.setValueAtTime(.35, ctx.currentTime); g.gain.exponentialRampToValueAtTime(.001, ctx.currentTime + dur);
      if (noise) {
        const b = ctx.createBuffer(1, ctx.sampleRate * dur, ctx.sampleRate), d = b.getChannelData(0);
        for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / d.length);
        const s = ctx.createBufferSource(); s.buffer = b; const f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = freq * 8; s.connect(f); f.connect(g); s.start();
      } else { const o = ctx.createOscillator(); o.frequency.value = freq; o.type = 'triangle'; o.connect(g); o.start(); o.stop(ctx.currentTime + dur); }
    } catch (e) {}
  };

  /* Vogelschuss */
  const stange = $('[data-stange]');
  if (stange) {
    const svg = $('.vogel-svg', stange);
    const sec = stange.closest('section');
    const outS = $('[data-schuesse]', sec), outT = $('[data-teile]', sec), outR = $('[data-rekord]', sec);
    const meldung = $('.koenig-meldung', stange), mtext = $('[data-meldung]', stange);
    let schuesse = 0, fertig = false;
    let rekord = parseInt(store.get('germania-vogel-rekord') || '0', 10) || 0;
    if (rekord) outR.textContent = rekord;
    const teile = () => $$('.teil:not(.fallen)', svg);
    const reihenfolge = ['krone', 'kopf', 'fluegel-l', 'fluegel-r', 'schwanz', 'rumpf'];
    const update = () => { outS.textContent = schuesse; outT.textContent = teile().length; };
    const spaene = (x, y, n = 8) => { for (let i = 0; i < n; i++) { const s = document.createElement('i'); s.className = 'span'; s.style.left = x + 'px'; s.style.top = y + 'px'; s.style.setProperty('--dx', (Math.random() * 160 - 80) + 'px'); s.style.setProperty('--dy', (Math.random() * 180 + 60) + 'px'); s.style.setProperty('--rot', (Math.random() * 720 - 360) + 'deg'); stange.appendChild(s); setTimeout(() => s.remove(), 1100); } };
    const konfetti = () => { const cols = ['#1f5a3a', '#c8452b', '#d4a535', '#f2e6c9']; for (let i = 0; i < 70; i++) { const k = document.createElement('i'); k.className = 'konfetti'; k.style.left = (40 + Math.random() * 20) + '%'; k.style.top = '30%'; k.style.background = cols[i % 4]; k.style.setProperty('--dx', (Math.random() * 600 - 300) + 'px'); k.style.setProperty('--dy', (Math.random() * 500 + 100) + 'px'); k.style.setProperty('--rot', (Math.random() * 1080) + 'deg'); k.style.animationDelay = (Math.random() * .3) + 's'; stange.appendChild(k); setTimeout(() => k.remove(), 2800); } };
    const schuss = (x, y) => {
      if (fertig) return;
      schuesse++;
      const r = stange.getBoundingClientRect();
      const px = x ?? r.width / 2 + (Math.random() * 120 - 60), py = y ?? r.height * .35 + (Math.random() * 80 - 40);
      const ring = document.createElement('i'); ring.className = 'treffer'; ring.style.left = px + 'px'; ring.style.top = py + 'px'; stange.appendChild(ring); setTimeout(() => ring.remove(), 600);
      plopp(140, .14);
      const rest = teile();
      const naechstes = reihenfolge.find(n => rest.some(t => t.dataset.teil === n));
      const ziel = rest.find(t => t.dataset.teil === naechstes);
      const chance = naechstes === 'rumpf' ? .22 : .42;
      if (ziel && Math.random() < chance) {
        spaene(px, py, naechstes === 'rumpf' ? 18 : 9);
        const dir = Math.random() < .5 ? -1 : 1;
        ziel.style.transform = `translate(${dir * (60 + Math.random() * 90)}px, ${420 + Math.random() * 120}px) rotate(${dir * (120 + Math.random() * 200)}deg)`;
        ziel.classList.add('fallen');
        setTimeout(() => plopp(70, .2, false), 900);
        if (naechstes === 'rumpf') {
          fertig = true;
          if (!rekord || schuesse < rekord) { rekord = schuesse; store.set('germania-vogel-rekord', String(rekord)); outR.textContent = rekord; }
          mtext.textContent = `Nach ${schuesse} Schuss fällt der Rumpf. Die Germania ist wieder Königszug.`;
          setTimeout(() => { meldung.classList.add('zeigen'); konfetti(); [523, 659, 784].forEach((f, i) => setTimeout(() => plopp(f, .25, false), i * 140)); }, 700);
        }
      } else if (ziel) { ziel.classList.remove('wackel'); void ziel.getBBox(); ziel.classList.add('wackel'); spaene(px, py, 3); }
      update();
    };
    const neu = () => {
      fertig = false; schuesse = 0; meldung.classList.remove('zeigen');
      $$('.teil', svg).forEach(t => { t.style.transition = 'none'; t.style.transform = ''; t.classList.remove('fallen', 'wackel'); void t.getBBox(); t.style.transition = ''; });
      update();
    };
    stange.addEventListener('click', e => { if (e.target.closest('.koenig-meldung')) return; const r = stange.getBoundingClientRect(); schuss(e.clientX - r.left, e.clientY - r.top); });
    $('[data-schuss]', sec).addEventListener('click', () => schuss());
    $$('[data-neu]', sec).forEach(b => b.addEventListener('click', e => { e.stopPropagation(); neu(); }));
    update();
  }
})();
