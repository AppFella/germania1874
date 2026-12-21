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

  /* Wordle – täglich ein Wort, mit Archiv */
  const wr = $('#wordle');
  if (wr) {
    const D = JSON.parse(wr.dataset.json);
    const dec = b => new TextDecoder().decode(Uint8Array.from(atob(b), c => c.charCodeAt(0)));
    const tag0 = new Date(D.start + 'T00:00:00');
    const heute = new Date(); heute.setHours(0, 0, 0, 0);
    const heuteIdx = Math.max(0, Math.round((heute - tag0) / 864e5));
    const MAX = 5;
    const grid = $('.wgrid', wr), msg = $('.wmsg', wr), titel = $('[data-titel]', wr), tippBtn = $('[data-tipp]', wr), tippText = $('[data-tipptext]', wr);
    const wende = $('.wende', wr), archiv = $('.archiv', wr), agrid = $('.archiv-grid', wr), heuteBtn = $('[data-heute]', wr);
    const keys = $$('.key', wr);
    let idx, sol, L, state, cur = '';
    const key = i => 'germania-wordle-' + (i + 1);
    const load = i => { try { return JSON.parse(store.get(key(i))) || { g: [], done: false, won: false }; } catch (e) { return { g: [], done: false, won: false }; } };
    const save = () => store.set(key(idx), JSON.stringify(state));
    const bewerte = g => {
      const res = Array(L).fill('no'), rest = [...sol];
      for (let k = 0; k < L; k++) if (g[k] === sol[k]) { res[k] = 'ok'; rest[k] = null; }
      for (let k = 0; k < L; k++) if (res[k] !== 'ok') { const j = rest.indexOf(g[k]); if (j > -1) { res[k] = 'da'; rest[j] = null; } }
      return res;
    };
    const malen = (anim) => {
      grid.style.gridTemplateColumns = `repeat(${L},1fr)`;
      grid.style.maxWidth = (L * 62) + 'px';
      grid.innerHTML = '';
      const rang = { no: 1, da: 2, ok: 3 }, kstat = {};
      for (let r = 0; r < MAX; r++) {
        const g = state.g[r], res = g ? bewerte(g) : null;
        for (let k = 0; k < L; k++) {
          const c = document.createElement('div'); c.className = 'wcell';
          if (g) { c.textContent = g[k]; c.classList.add(res[k]); if (anim && r === state.g.length - 1) { c.style.animationDelay = k * .12 + 's'; c.classList.add('flipin'); } if (!kstat[g[k]] || rang[res[k]] > rang[kstat[g[k]]]) kstat[g[k]] = res[k]; }
          else if (r === state.g.length && !state.done && cur[k]) { c.textContent = cur[k]; c.classList.add('filled'); }
          grid.appendChild(c);
        }
      }
      keys.forEach(b => { b.classList.remove('ok', 'da', 'no'); const s = kstat[b.dataset.k]; if (s) b.classList.add(s); });
    };
    const ende = () => {
      if (!state.done) { wende.hidden = true; return; }
      msg.textContent = state.won ? ['Volltreffer im ersten Versuch!', 'Stark. Das gibt einen Orden.', 'Gut geschossen!', 'Knapp, aber König.', 'Puh – gerade so.'][state.g.length - 1] : `Leider vorbei. Gesucht war: ${sol}`;
      wende.hidden = false;
    };
    const spiel = i => {
      idx = i; sol = dec(D.w[i % D.w.length][0]).toUpperCase(); L = [...sol].length; sol = [...sol];
      state = load(i); cur = '';
      titel.innerHTML = `Wordle <b>#${i + 1}</b> · ${i === heuteIdx ? 'heute' : new Date(tag0.getTime() + i * 864e5).toLocaleDateString('de-DE', { day: '2-digit', month: 'long' })} · ${L} Buchstaben`;
      tippText.textContent = 'Tipp: ' + D.w[i % D.w.length][1]; tippText.hidden = true; tippBtn.hidden = false;
      msg.textContent = ''; heuteBtn.hidden = i === heuteIdx; archiv.hidden = true;
      malen(false); ende();
    };
    const raten = () => {
      if (state.done) return;
      const g = [...cur];
      if (g.length !== L) { msg.textContent = `Das Wort hat ${L} Buchstaben.`; return; }
      state.g.push(g); cur = '';
      if (g.join('') === sol.join('')) { state.done = true; state.won = true; }
      else if (state.g.length >= MAX) state.done = true;
      save(); malen(true); msg.textContent = '';
      setTimeout(ende, L * 120 + 300);
    };
    const tippe = k => {
      if (state.done) return;
      if (k === 'ENTER') return raten();
      if (k === 'BACK') cur = [...cur].slice(0, -1).join('');
      else if ([...cur].length < L && /^[A-ZÄÖÜ]$/.test(k)) cur += k;
      msg.textContent = ''; malen(false);
    };
    keys.forEach(b => b.addEventListener('click', () => tippe(b.dataset.k)));
    document.addEventListener('keydown', e => {
      if (e.metaKey || e.ctrlKey || e.altKey || e.target.closest('input,textarea')) return;
      const r = wr.getBoundingClientRect(); if (r.bottom < 0 || r.top > innerHeight) return;
      if (e.key === 'Enter') { e.preventDefault(); tippe('ENTER'); }
      else if (e.key === 'Backspace') tippe('BACK');
      else if (/^[a-zäöüA-ZÄÖÜ]$/.test(e.key)) tippe(e.key.toUpperCase());
      else if (e.key === 'ß') { tippe('S'); tippe('S'); }
    });
    tippBtn.addEventListener('click', () => { tippText.hidden = false; tippBtn.hidden = true; });
    $('[data-archiv]', wr).addEventListener('click', () => {
      const von = Math.max(0, heuteIdx - 29);
      let h = '';
      for (let i = heuteIdx; i >= von; i--) {
        const st = load(i);
        const d = new Date(tag0.getTime() + i * 864e5).toLocaleDateString('de-DE', { day: '2-digit', month: '2-digit' });
        h += `<button type="button" class="arch${i === idx ? ' aktiv' : ''} ${st.done ? (st.won ? 'gewonnen' : 'verloren') : ''}" data-i="${i}"><b>#${i + 1}</b><span>${i === heuteIdx ? 'Heute' : d}</span><i>${st.done ? (st.won ? '✓ gelöst' : '✗ verloren') : (st.g.length ? 'angefangen' : 'offen')}</i></button>`;
      }
      agrid.innerHTML = h + (heuteIdx === 0 ? '<p class="small" style="grid-column:1/-1">Das Germania-Wordle startet heute. Ab morgen sammeln sich hier die älteren Rätsel.</p>' : '');
      archiv.hidden = false; archiv.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
    agrid.addEventListener('click', e => { const b = e.target.closest('[data-i]'); if (!b) return; spiel(+b.dataset.i); wr.scrollIntoView({ behavior: 'smooth', block: 'start' }); });
    heuteBtn.addEventListener('click', () => spiel(heuteIdx));
    spiel(heuteIdx);
  }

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
  const ac = () => { try { ctx = ctx || new (window.AudioContext || window.webkitAudioContext)(); if (ctx.state === 'suspended') ctx.resume(); } catch (e) {} return ctx; };
  const plopp = (freq = 180, dur = .12, noise = true) => {
    if (!window.__germaniaTon) return;
    try {
      ac();
      const g = ctx.createGain(); g.connect(ctx.destination);
      g.gain.setValueAtTime(.35, ctx.currentTime); g.gain.exponentialRampToValueAtTime(.001, ctx.currentTime + dur);
      if (noise) {
        const b = ctx.createBuffer(1, ctx.sampleRate * dur, ctx.sampleRate), d = b.getChannelData(0);
        for (let i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / d.length);
        const s = ctx.createBufferSource(); s.buffer = b; const f = ctx.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = freq * 8; s.connect(f); f.connect(g); s.start();
      } else { const o = ctx.createOscillator(); o.frequency.value = freq; o.type = 'triangle'; o.connect(g); o.start(); o.stop(ctx.currentTime + dur); }
    } catch (e) {}
  };
  /* Spielgeräusche: Schuss, Splitter – spielen bei jedem Klick im Spiel */
  const SFX = { schuss: ['/audio/sfx/schuss1.mp3', '/audio/sfx/schuss2.mp3'], splitter: ['/audio/sfx/splitter1.mp3', '/audio/sfx/splitter2.mp3'] };
  const puffer = {};
  const ladeSfx = () => { if (!ac()) return; Object.values(SFX).flat().forEach(u => { if (puffer[u]) return; puffer[u] = 'laedt'; fetch(u).then(r => r.arrayBuffer()).then(b => ctx.decodeAudioData(b)).then(buf => { puffer[u] = buf; }).catch(() => { delete puffer[u]; }); }); };
  const sfx = (art, vol = .8, verz = 0) => {
    const liste = SFX[art]; if (!liste || !ac()) return;
    const u = liste[Math.floor(Math.random() * liste.length)], buf = puffer[u];
    if (!buf || buf === 'laedt') { const a = new Audio(u); a.volume = vol; setTimeout(() => a.play().catch(() => {}), verz * 1000); return; }
    const s = ctx.createBufferSource(); s.buffer = buf; s.playbackRate.value = .92 + Math.random() * .16;
    const g = ctx.createGain(); g.gain.value = vol; s.connect(g); g.connect(ctx.destination); s.start(ctx.currentTime + verz);
  };

  /* Vogelschuss – Treffer zählen dort, wo man hinzielt */
  const stange = $('[data-stange]');
  if (stange) {
    const svg = $('.vogel-svg', stange);
    const sec = stange.closest('section');
    const outS = $('[data-schuesse]', sec), outT = $('[data-teile]', sec), outR = $('[data-rekord]', sec);
    const meldung = $('.koenig-meldung', stange), mtext = $('[data-meldung]', stange);
    const NS = 'http://www.w3.org/2000/svg';
    let schuesse = 0, fertig = false;
    let rekord = parseInt(store.get('germania-vogel-rekord') || '0', 10) || 0;
    if (rekord) outR.textContent = rekord;
    const teile = () => $$('.teil:not(.fallen)', svg);
    const update = () => { outS.textContent = schuesse; outT.textContent = teile().length; };
    const pt = (cx, cy) => { const p = svg.createSVGPoint(); p.x = cx; p.y = cy; return p.matrixTransform(svg.getScreenCTM().inverse()); };
    const spaene = (x, y, n) => { for (let i = 0; i < n; i++) { const s = document.createElement('i'); s.className = 'span'; s.style.left = x + 'px'; s.style.top = y + 'px'; s.style.setProperty('--dx', (Math.random() * 160 - 80) + 'px'); s.style.setProperty('--dy', (Math.random() * 180 + 40) + 'px'); s.style.setProperty('--rot', (Math.random() * 720 - 360) + 'deg'); stange.appendChild(s); setTimeout(() => s.remove(), 1100); } };
    const info = (x, y, t) => { const e = document.createElement('span'); e.className = 'schuss-info'; e.textContent = t; e.style.left = x + 'px'; e.style.top = y + 'px'; stange.appendChild(e); setTimeout(() => e.remove(), 900); };
    const konfetti = () => { const cols = ['#1f5a3a', '#c8452b', '#d4a535', '#f2e6c9']; for (let i = 0; i < 70; i++) { const k = document.createElement('i'); k.className = 'konfetti'; k.style.left = (40 + Math.random() * 20) + '%'; k.style.top = '30%'; k.style.background = cols[i % 4]; k.style.setProperty('--dx', (Math.random() * 600 - 300) + 'px'); k.style.setProperty('--dy', (Math.random() * 500 + 100) + 'px'); k.style.setProperty('--rot', (Math.random() * 1080) + 'deg'); k.style.animationDelay = (Math.random() * .3) + 's'; stange.appendChild(k); setTimeout(() => k.remove(), 2800); } };
    const sag = { 'fluegel-l': d => `rotate(${-d * 5}deg)`, 'fluegel-r': d => `rotate(${d * 5}deg)`, 'kopf': d => `rotate(${d * 6}deg)`, 'krone': d => `rotate(${-d * 9}deg) translate(${d * 6}px,0)`, 'schwanz': d => `rotate(${d * 5}deg)`, 'rumpf': d => `rotate(${(d % 2 ? 1 : -1) * Math.min(d, 6) * .8}deg)` };
    /* Flugbahn mit Schwerkraft – schnell, ohne Ausblenden */
    const flug = (el, o) => {
      let x = 0, y = 0, r = 0, vx = o.vx, vy = o.vy, vr = o.vr, last = performance.now();
      const g = o.g || 3200, ende = o.ende || 1800, extra = o.extra || '';
      el.style.transition = 'none';
      const id = el.__flug = (el.__flug || 0) + 1;
      const step = now => {
        if (el.__flug !== id) return;
        const dt = Math.min(.05, (now - last) / 1000); last = now;
        vy += g * dt; x += vx * dt; y += vy * dt; r += vr * dt;
        el.style.transform = `translate(${x}px, ${y}px) rotate(${r}deg) ${extra}`;
        if (y < ende && el.isConnected) requestAnimationFrame(step); else o.fertig && o.fertig();
      };
      requestAnimationFrame(step);
    };
    const fallen = (t, delay = 0) => {
      if (t.classList.contains('fallen')) return;
      t.classList.add('fallen');
      const dir = Math.random() < .5 ? -1 : 1;
      setTimeout(() => {
        const vorher = t.style.transform || '';
        flug(t, { vx: dir * (120 + Math.random() * 260), vy: -(250 + Math.random() * 350), vr: dir * (260 + Math.random() * 420), g: 3000, ende: 1900, extra: vorher });
      }, delay);
    };
    /* Preußischer Präsentiermarsch, ca. 17 Sekunden */
    let marschAudio = null, ambienteWar = false;
    const marschStopp = () => {
      if (!marschAudio) return;
      const m = marschAudio; marschAudio = null;
      const t = setInterval(() => { m.volume = Math.max(0, m.volume - .08); if (m.volume <= 0) { clearInterval(t); m.pause(); } }, 40);
      if (ambienteWar && audio) audio.play().catch(() => {});
      ambienteWar = false;
    };
    const marsch = () => {
      marschStopp();
      const m = new Audio('/audio/praesentiermarsch.mp3'); m.volume = .85;
      ambienteWar = !!(audio && !audio.paused); if (ambienteWar) audio.pause();
      m.addEventListener('ended', () => { if (marschAudio === m) { marschAudio = null; if (ambienteWar && audio) audio.play().catch(() => {}); ambienteWar = false; } });
      marschAudio = m; m.play().catch(() => {});
    };
    const koenig = () => {
      fertig = true;
      teile().forEach((t, i) => fallen(t, i * 90));
      if (!rekord || schuesse < rekord) { rekord = schuesse; store.set('germania-vogel-rekord', String(rekord)); outR.textContent = rekord; }
      mtext.textContent = `Nach ${schuesse} Schuss fällt der Rumpf. Lang lebe der König!`;
      setTimeout(() => { meldung.classList.add('zeigen'); konfetti(); marsch(); }, 900);
    };
    /* Absplittern: Der Teil zwischen Einschuss und Außenkante bricht ab */
    const ANKER = { kopf: [530, 382], 'fluegel-l': [350, 500], 'fluegel-r': [674, 500], schwanz: [512, 752], rumpf: [511, 575] };
    let defs = svg.querySelector('defs'); if (!defs) { defs = document.createElementNS(NS, 'defs'); svg.prepend(defs); }
    let sid = 0;
    const splitter = (t, scr) => {
      const inv = t.querySelector('.wack');
      const wrap = document.createElementNS(NS, 'g');
      while (inv.firstChild) wrap.appendChild(inv.firstChild);
      inv.appendChild(wrap);
      const m = wrap.getScreenCTM().inverse(); const q = svg.createSVGPoint(); q.x = scr[0]; q.y = scr[1]; const P = q.matrixTransform(m);
      const teil = t.dataset.teil, O = ANKER[teil] || [512, 512];
      let poly;
      if (teil === 'rumpf') {
        // kleiner Span rund um das Einschussloch
        const n = 9, rad = 34 + Math.random() * 22;
        poly = Array.from({ length: n }, (_, i) => { const a = i / n * Math.PI * 2, rr = rad * (.6 + Math.random() * .6); return [P.x + Math.cos(a) * rr, P.y + Math.sin(a) * rr]; });
      } else {
        let dx = P.x - O[0], dy = P.y - O[1]; const len = Math.hypot(dx, dy) || 1; dx /= len; dy /= len;
        const px = -dy, py = dx, start = 6 + Math.random() * 18;
        const cut = []; for (let k = -1600; k <= 1600; k += 45) { const j = (Math.random() - .5) * 22; cut.push([P.x + dx * (start + j) + px * k, P.y + dy * (start + j) + py * k]); }
        poly = cut.concat([[P.x + dx * 2000 + px * 1600, P.y + dy * 2000 + py * 1600], [P.x + dx * 2000 - px * 1600, P.y + dy * 2000 - py * 1600]]);
      }
      const d = 'M' + poly.map(p => p[0].toFixed(1) + ' ' + p[1].toFixed(1)).join(' L') + 'Z';
      const id = 'sp' + (++sid);
      // Rest behält ein Loch, Splitter bekommt genau dieses Stück
      const cpRest = document.createElementNS(NS, 'clipPath'); cpRest.id = id + 'r'; cpRest.setAttribute('clipPathUnits', 'userSpaceOnUse');
      cpRest.innerHTML = `<path clip-rule="evenodd" d="M-3000 -3000 H4000 V4000 H-3000Z ${d}"/>`;
      const cpSp = document.createElementNS(NS, 'clipPath'); cpSp.id = id + 's'; cpSp.setAttribute('clipPathUnits', 'userSpaceOnUse');
      cpSp.innerHTML = `<path d="${d}"/>`;
      defs.append(cpRest, cpSp);
      const span = document.createElementNS(NS, 'g'); span.setAttribute('class', 'splitter');
      const inner = wrap.cloneNode(true); inner.setAttribute('clip-path', `url(#${id}s)`); span.appendChild(inner);
      wrap.setAttribute('clip-path', `url(#${id}r)`);
      inv.appendChild(span);
      span.style.transformOrigin = `${P.x}px ${P.y}px`;
      // weg vom Anker, nach außen – mit Wucht
      let ux = P.x - O[0], uy = P.y - O[1]; const ul = Math.hypot(ux, uy) || 1; ux /= ul; uy /= ul;
      const v = 1100 + Math.random() * 900;
      flug(span, { vx: ux * v + (Math.random() - .5) * 300, vy: uy * v * .6 - (380 + Math.random() * 420), vr: (Math.random() < .5 ? -1 : 1) * (700 + Math.random() * 900), g: 3400, ende: 2200, fertig: () => span.remove() });
      sfx('splitter', .9, .04);
    };
    const treffer = (t, p, sx, sy, scr) => {
      const hp = (+t.dataset.hp) - 1; t.dataset.hp = hp;
      const dmg = (+t.dataset.max) - hp;
      // Einschussloch im Teil
      const g = document.createElementNS(NS, 'g'); g.setAttribute('class', 'loch');
      const inv = t.querySelector('.wack');
      g.innerHTML = `<circle cx="${p.x}" cy="${p.y}" r="13" fill="#e9c891" opacity=".9"/><circle cx="${p.x}" cy="${p.y}" r="8" fill="#2a1606"/>` + [0, 1, 2, 3, 4].map(k => { const a = k * 1.26 + Math.random(), l = 14 + Math.random() * 12; return `<line x1="${p.x}" y1="${p.y}" x2="${p.x + Math.cos(a) * l}" y2="${p.y + Math.sin(a) * l}" stroke="#2a1606" stroke-width="3" stroke-linecap="round"/>`; }).join('');
      inv.appendChild(g);
      inv.classList.remove('wackel'); void inv.getBBox(); inv.classList.add('wackel');
      spaene(sx, sy, 7);
      if (hp > 0 && Math.random() < .22 + dmg * .12) splitter(t, scr);
      if (hp <= 0) {
        if (t.dataset.teil === 'rumpf') return koenig();
        fallen(t); info(sx, sy, 'Ab!'); sfx('splitter', 1, .03);
      } else {
        t.style.transform = (sag[t.dataset.teil] || (() => ''))(dmg);
        info(sx, sy, 'Treffer');
      }
    };
    const schuss = (cx, cy) => {
      if (fertig) return;
      schuesse++;
      const r = stange.getBoundingClientRect();
      const ring = document.createElement('i'); ring.className = 'treffer'; ring.style.left = (cx - r.left) + 'px'; ring.style.top = (cy - r.top) + 'px'; stange.appendChild(ring); setTimeout(() => ring.remove(), 600);
      sfx('schuss', .75);
      const el = document.elementFromPoint(cx, cy);
      const t = el && el.closest('.teil:not(.fallen)');
      if (t) treffer(t, pt(cx, cy), cx - r.left, cy - r.top, [cx, cy]);
      else info(cx - r.left, cy - r.top, 'Daneben');
      update();
    };
    const neu = () => {
      marschStopp();
      fertig = false; schuesse = 0; meldung.classList.remove('zeigen');
      $$('.teil', svg).forEach(t => { t.__flug = (t.__flug || 0) + 1; t.style.transition = 'none'; t.style.transform = ''; t.style.opacity = ''; t.classList.remove('fallen'); t.dataset.hp = t.dataset.max; t.querySelectorAll('.loch,.splitter').forEach(l => l.remove()); t.querySelectorAll('[clip-path]').forEach(g => g.removeAttribute('clip-path')); void t.getBBox(); t.style.transition = ''; });
      update();
    };
    $$('.teil', svg).forEach(t => t.dataset.max = t.dataset.hp);
    ['pointerdown', 'focusin'].forEach(ev => sec.addEventListener(ev, ladeSfx, { once: true }));
    stange.addEventListener('click', e => { if (e.target.closest('.koenig-meldung')) return; schuss(e.clientX, e.clientY); });
    // Knopf: zufälliger Schuss auf den Vogel (mit Streuung)
    $('[data-schuss]', sec).addEventListener('click', () => {
      const rest = teile(); if (!rest.length) return;
      const t = rest[Math.floor(Math.random() * rest.length)].getBoundingClientRect();
      schuss(t.left + t.width * (.2 + Math.random() * .6) + (Math.random() * 80 - 40), t.top + t.height * (.2 + Math.random() * .6) + (Math.random() * 80 - 40));
    });
    $$('[data-neu]', sec).forEach(b => b.addEventListener('click', e => { e.stopPropagation(); neu(); }));
    update();
  }
})();
