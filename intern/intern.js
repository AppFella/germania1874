/* Mitgliederbereich: lädt intern/inhalte.json (nur mit gültigem Login erreichbar) */
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  // Tabs
  const tabs = [...document.querySelectorAll('[role=tab]')];
  const show = id => tabs.forEach(t => { const on = t.id === id; t.setAttribute('aria-selected', on); $('#' + t.getAttribute('aria-controls')).hidden = !on; });
  tabs.forEach(t => t.addEventListener('click', () => { show(t.id); history.replaceState(null, '', '#' + t.id.slice(2)); }));
  if (location.hash && $('#t-' + location.hash.slice(1))) show('t-' + location.hash.slice(1));

  const ytId = u => (u.match(/(?:youtu\.be\/|v=|embed\/|shorts\/)([\w-]{11})/) || [])[1];
  const vimeoId = u => (u.match(/vimeo\.com\/(?:video\/)?(\d+)/) || [])[1];
  const euro = n => Number(n).toLocaleString('de-DE', { style: 'currency', currency: 'EUR' });
  const ART = { beitrag: 'Beitrag', strafe: 'Strafe', zahlung: 'Zahlung', gutschrift: 'Gutschrift' };
  const fmtDat = d => new Date(d).toLocaleDateString('de-DE', { weekday: 'short', day: '2-digit', month: 'long', year: 'numeric' });
  const fmtZeit = d => new Date(d).toLocaleTimeString('de-DE', { hour: '2-digit', minute: '2-digit' });

  fetch('/intern/inhalte.json', { credentials: 'same-origin', cache: 'no-store' })
    .then(r => { if (r.redirected || !r.ok) throw new Error('login'); return r.json(); })
    .then(d => {
      // Infos
      $('#infos').innerHTML = (d.infos || []).map(i => `<article class="info"><p class="when">${esc(i.datum)}</p><h3>${esc(i.titel)}</h3>${[].concat(i.text || []).map(p => `<p>${esc(p)}</p>`).join('')}${i.link ? `<p><a class="link" href="${esc(i.link)}">${esc(i.linktext || 'Mehr')} →</a></p>` : ''}</article>`).join('') || '<p class="empty">Noch keine Infos.</p>';

      // Videos
      const vids = d.videos || [];
      $('#videos').innerHTML = vids.map((v, k) => {
        const yt = v.url && ytId(v.url), vm = v.url && vimeoId(v.url);
        const poster = v.vorschau || (yt ? `https://i.ytimg.com/vi/${yt}/hqdefault.jpg` : '/intern/bilder/videos-front.webp');
        let frame;
        if (yt || vm) frame = `<button class="poster" data-k="${k}" style="${poster ? `background-image:url('${esc(poster)}')` : ''}" aria-label="${esc(v.titel)} abspielen"><span><svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor"><path d="M7 4.5v15l13-7.5z"/></svg></span></button>`;
        else frame = `<video controls preload="metadata" ${v.vorschau ? `poster="${esc(v.vorschau)}"` : ''} src="${esc(v.datei)}"></video>`;
        return `<article class="vid"><div class="frame">${frame}</div><div class="meta"><p class="eyebrow">${esc(v.datum || '')}</p><h3>${esc(v.titel)}</h3>${v.beschreibung ? `<p class="small">${esc(v.beschreibung)}</p>` : ''}</div></article>`;
      }).join('') || '<p class="empty">Hier erscheinen bald die ersten Videos – vom Schützenfest, Ankerfest und den Touren.</p>';
      document.querySelectorAll('.poster').forEach(b => {
        const v = vids[b.dataset.k], vm = v.url && vimeoId(v.url);
        if (vm && !v.vorschau) fetch(`https://vimeo.com/api/oembed.json?url=${encodeURIComponent('https://vimeo.com/' + vm + (v.h ? '/' + v.h : ''))}&width=640`).then(r => r.ok ? r.json() : null).then(j => { if (j && j.thumbnail_url) b.style.backgroundImage = `url('${j.thumbnail_url}')`; }).catch(() => {});
      });
      document.querySelectorAll('.poster').forEach(b => b.addEventListener('click', () => {
        const v = vids[b.dataset.k], yt = ytId(v.url), vm = vimeoId(v.url);
        const src = yt ? `https://www.youtube-nocookie.com/embed/${yt}?autoplay=1&rel=0` : `https://player.vimeo.com/video/${vm}?${v.h ? 'h=' + v.h + '&' : ''}autoplay=1&dnt=1`;
        b.outerHTML = `<iframe src="${src}" allow="autoplay; fullscreen; picture-in-picture" allowfullscreen title="${esc(v.titel)}"></iframe>`;
      }));

      // Termine
      const jetzt = Date.now();
      const ts = (d.termine || []).slice().sort((a, b) => new Date(a.start) - new Date(b.start));
      const kommend = ts.filter(t => new Date(t.ende || t.start) >= jetzt), vorbei = ts.filter(t => new Date(t.ende || t.start) < jetzt).reverse();
      const tHtml = t => {
        const s = new Date(t.start), e = t.ende ? new Date(t.ende) : null;
        const zeitraum = fmtDat(t.start) + ', ' + fmtZeit(t.start) + (e ? ' – ' + (e.toDateString() === s.toDateString() ? fmtZeit(t.ende) : fmtDat(t.ende) + ', ' + fmtZeit(t.ende)) : '');
        return `<article class="termin${e && e < jetzt || (!e && s < jetzt) ? ' vorbei' : ''}">${t.bild ? `<img src="${esc(t.bild)}" alt="" loading="lazy">` : '<span></span>'}<div class="in"><div class="datum"><b>${s.toLocaleDateString('de-DE', { day: '2-digit', month: '2-digit' })}</b><span>${esc(zeitraum)}</span></div><h3>${esc(t.titel)}</h3><p class="small">${esc(t.ort || '')}</p><p>${esc(t.text || '')}</p><div class="links">${t.dokument ? `<a class="link" href="${esc(t.dokument)}" download>Ablauf herunterladen →</a>` : ''}${t.link ? `<a class="link" href="${esc(t.link)}">Bericht lesen →</a>` : ''}</div></div></article>`;
      };
      $('#termine').innerHTML = (kommend.length ? '<p class="termin-kopf">Bevorstehend</p>' + kommend.map(tHtml).join('') : '<p class="empty">Gerade stehen keine neuen Termine an. Der nächste kommt bestimmt.</p>') + (vorbei.length ? '<p class="termin-kopf">Vergangen</p>' + vorbei.map(tHtml).join('') : '');

      // Beiträge: echte Berechnung aus dem eigenen Konto
      const bt = d.beitraege || {};
      $('[data-btext]').textContent = bt.text || '';
      const rb = $('[data-rechnen]'), lb = $('.ladebalken'), lt = $('[data-lauf]'), er = $('[data-ergebnis]');
      rb.addEventListener('click', async () => {
        er.hidden = true; lb.hidden = false; lt.hidden = false; const i = lb.querySelector('i'); i.style.transition = 'none'; i.style.width = '0'; void i.offsetWidth; i.style.transition = ''; i.style.width = '100%';
        const [konto] = await Promise.all([fetch('/api/ich', { cache: 'no-store' }).then(r => r.ok ? r.json() : null).catch(() => null), new Promise(r => setTimeout(r, 4200))]);
        lb.hidden = true; lt.hidden = true; er.hidden = false;
        if (!konto) { er.innerHTML = 'So einiges!<small>Dein Konto konnte gerade nicht geladen werden.</small>'; return; }
        const s = konto.saldo;
        const titel = s > 0.005 ? euro(s) : s < -0.005 ? `Nichts – ${euro(-s)} Guthaben` : 'Nichts! Der Spieß ist zufrieden.';
        const zeilen = (konto.buchungen || []).map(b => `<tr><td>${new Date(b.datum).toLocaleDateString('de-DE')}</td><td>${esc(ART[b.art] || b.art)}</td><td>${esc(b.text || '')}</td><td class="num ${['beitrag', 'strafe'].includes(b.art) ? 'soll' : 'haben'}">${['beitrag', 'strafe'].includes(b.art) ? '' : '−'}${euro(b.betrag)}</td></tr>`).join('');
        er.innerHTML = `${esc(titel)}${zeilen ? `<table class="konto-tab"><thead><tr><th>Datum</th><th>Art</th><th>Text</th><th class="num">Betrag</th></tr></thead><tbody>${zeilen}</tbody></table>` : '<small>Noch keine Buchungen auf deinem Konto.</small>'}`;
      });

      // Dokumente
      const docs = d.dokumente || [];
      const cats = [...new Set(docs.map(x => x.kategorie).filter(Boolean))];
      const list = $('#dokumente'), filt = $('#doc-filter');
      const render = cat => {
        list.innerHTML = docs.filter(x => !cat || x.kategorie === cat).map(x => {
          const ext = (x.datei.split('.').pop() || '').toUpperCase().slice(0, 4);
          return `<li><span class="typ">${esc(ext)}</span><span><b>${esc(x.titel)}</b><small>${esc([x.kategorie, x.beschreibung, x.datum].filter(Boolean).join(' · '))}</small></span><a class="btn" href="${esc(x.datei)}" download>Herunterladen</a></li>`;
        }).join('') || '<li class="empty">Noch keine Dokumente.</li>';
        filt.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', String((b.dataset.cat || '') === (cat || ''))));
      };
      if (cats.length > 1) {
        filt.innerHTML = `<button type="button" data-cat="">Alle</button>` + cats.map(c => `<button type="button" data-cat="${esc(c)}">${esc(c)}</button>`).join('');
        filt.addEventListener('click', e => { const b = e.target.closest('button'); if (b) render(b.dataset.cat); });
      }
      render('');
    })
    .catch(() => { location.href = '/mitglieder/?next=/intern/'; });

  // Eigenes Konto: Begrüßung, Passwort
  fetch('/api/ich', { cache: 'no-store' }).then(r => r.ok ? r.json() : null).then(k => {
    if (!k) return;
    $('[data-hallo]').textContent = `Hallo ${k.name.split(' ')[0]}`;
    $('[data-konto-name]').textContent = k.name;
    $('[data-konto-info]').textContent = `Benutzername: ${k.benutzer} · Rolle: ${{ mitglied: 'Mitglied', spiess: 'Spieß', admin: 'Admin' }[k.rolle] || k.rolle}`;
    if (['admin', 'spiess'].includes(k.rolle)) $('[data-verwaltung]').hidden = false;
    if (k.passwortAendern) { $('[data-pw-hinweis]').hidden = false; if (location.hash === '#konto') show('t-konto'); }
  }).catch(() => {});
  const pf = $('#pw-form');
  pf && pf.addEventListener('submit', async e => {
    e.preventDefault();
    const f = new FormData(pf), msg = $('[data-pw-msg]');
    if (f.get('neu') !== f.get('neu2')) { msg.textContent = 'Die beiden neuen Passwörter sind nicht gleich.'; return; }
    const r = await fetch('/api/passwort', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ alt: f.get('alt'), neu: f.get('neu') }) });
    const j = await r.json().catch(() => ({}));
    msg.textContent = r.ok ? 'Passwort geändert.' : (j.fehler || 'Das hat nicht geklappt.');
    if (r.ok) { pf.reset(); $('[data-pw-hinweis]').hidden = true; }
  });
})();
