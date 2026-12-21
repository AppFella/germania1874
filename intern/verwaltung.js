/* Schreibstube: Mitglieder und Buchungen verwalten (nur Spieß und Admin) */
(() => {
  const $ = (s, r = document) => r.querySelector(s);
  const esc = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const euro = n => Number(n).toLocaleString('de-DE', { style: 'currency', currency: 'EUR' });
  const ART = { beitrag: 'Beitrag', strafe: 'Strafe', zahlung: 'Zahlung', gutschrift: 'Gutschrift' };
  const ROLLE = { mitglied: 'Mitglied', spiess: 'Spieß', admin: 'Admin' };
  const heute = () => new Date().toISOString().slice(0, 10);
  const msg = $('[data-msg]');
  let ich = null, daten = [], offen = new Set();

  const sag = (t, gut = true) => { msg.innerHTML = t; msg.className = 'verw-msg ' + (gut ? 'gut' : 'schlecht'); msg.scrollIntoView({ behavior: 'smooth', block: 'center' }); };
  const api = async (pfad, body) => {
    const r = await fetch(pfad, body ? { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify(body) } : { cache: 'no-store' });
    const j = await r.json().catch(() => ({}));
    if (!r.ok) throw new Error(j.fehler || 'Fehler ' + r.status);
    return j;
  };

  const laden = async () => {
    try {
      const j = await api('/api/verwaltung/mitglieder');
      ich = j.ich; daten = j.mitglieder;
      $('[data-hallo]').textContent = `Angemeldet als ${ROLLE[ich.rolle]}`;
      document.querySelectorAll('[data-nur-admin]').forEach(e => e.hidden = ich.rolle !== 'admin');
      $('[data-summe]').textContent = euro(daten.filter(m => m.aktiv).reduce((s, m) => s + Math.max(0, m.saldo), 0));
      $('[data-anzahl]').textContent = daten.filter(m => m.aktiv).length;
      zeichnen();
    } catch (e) { $('#liste').innerHTML = `<p class="empty">${esc(e.message)}</p>`; }
  };

  const zeichnen = () => {
    const admin = ich.rolle === 'admin';
    $('#liste').innerHTML = daten.map(m => `
      <article class="verw-m${m.aktiv ? '' : ' gesperrt'}${offen.has(m.benutzer) ? ' offen' : ''}" data-b="${esc(m.benutzer)}">
        <button type="button" class="verw-zeile" data-auf>
          <span class="n"><b>${esc(m.name)}</b><small>${esc(m.benutzer)} · ${ROLLE[m.rolle]}${m.aktiv ? '' : ' · gesperrt'}${m.passwortAendern ? ' · Startpasswort' : ''}</small></span>
          <span class="s ${m.saldo > 0.005 ? 'soll' : 'haben'}">${m.saldo > 0.005 ? euro(m.saldo) + ' offen' : m.saldo < -0.005 ? euro(-m.saldo) + ' Guthaben' : 'ausgeglichen'}</span>
        </button>
        <div class="verw-detail">
          <form class="form verw-buchen" data-buchen>
            <label>Art<select name="art"><option value="zahlung">Zahlung erhalten</option><option value="beitrag">Beitrag</option><option value="strafe">Strafe</option><option value="gutschrift">Gutschrift</option></select></label>
            <label>Betrag in €<input name="betrag" inputmode="decimal" required></label>
            <label>Datum<input type="date" name="datum" value="${heute()}"></label>
            <label>Text<input name="text" placeholder="z. B. Strafe: ohne Hut erschienen"></label>
            <div class="full"><button class="btn" type="submit">Buchen →</button></div>
          </form>
          ${m.buchungen.length ? `<table class="konto-tab"><thead><tr><th>Datum</th><th>Art</th><th>Text</th><th class="num">Betrag</th><th></th></tr></thead><tbody>${m.buchungen.map(b => `<tr><td>${new Date(b.datum).toLocaleDateString('de-DE')}</td><td>${ART[b.art] || b.art}</td><td>${esc(b.text)}</td><td class="num ${['beitrag', 'strafe'].includes(b.art) ? 'soll' : 'haben'}">${['beitrag', 'strafe'].includes(b.art) ? '' : '−'}${euro(b.betrag)}</td><td><button type="button" class="mini" data-weg="${esc(b.id)}" title="Buchung löschen">✕</button></td></tr>`).join('')}</tbody></table>` : '<p class="small">Noch keine Buchungen.</p>'}
          ${admin ? `<div class="verw-admin">
            <label>Rolle <select data-rolle>${Object.entries(ROLLE).map(([k, v]) => `<option value="${k}"${k === m.rolle ? ' selected' : ''}>${v}</option>`).join('')}</select></label>
            <button type="button" class="btn ghost" data-pw>Neues Startpasswort</button>
            ${m.benutzer !== ich.benutzer ? `<button type="button" class="btn ghost" data-sperren>${m.aktiv ? 'Sperren' : 'Entsperren'}</button><button type="button" class="btn ghost warn" data-loeschen>Löschen</button>` : ''}
          </div>` : ''}
        </div>
      </article>`).join('') || '<p class="empty">Noch keine Mitglieder.</p>';
  };

  $('#liste').addEventListener('click', async e => {
    const art = e.target.closest('[data-b]'); if (!art) return;
    const b = art.dataset.b, m = daten.find(x => x.benutzer === b);
    if (e.target.closest('[data-auf]')) { offen.has(b) ? offen.delete(b) : offen.add(b); art.classList.toggle('offen'); return; }
    try {
      if (e.target.closest('[data-weg]')) {
        if (!confirm('Diese Buchung löschen?')) return;
        await api('/api/verwaltung/buchung', { aktion: 'loeschen', benutzer: b, id: e.target.closest('[data-weg]').dataset.weg });
        sag('Buchung gelöscht.');
      } else if (e.target.closest('[data-pw]')) {
        if (!confirm(`Neues Startpasswort für ${m.name} erzeugen? Das alte gilt dann nicht mehr.`)) return;
        const j = await api('/api/verwaltung/mitglied', { aktion: 'passwort', benutzer: b });
        sag(`Neues Startpasswort für <b>${esc(m.name)}</b>: <code>${esc(j.startpasswort)}</code> – bitte jetzt notieren und weitergeben, es wird nicht noch einmal angezeigt.`);
      } else if (e.target.closest('[data-sperren]')) {
        await api('/api/verwaltung/mitglied', { aktion: m.aktiv ? 'sperren' : 'entsperren', benutzer: b });
        sag(`${esc(m.name)} ist jetzt ${m.aktiv ? 'gesperrt' : 'wieder freigeschaltet'}.`);
      } else if (e.target.closest('[data-loeschen]')) {
        if (!confirm(`${m.name} mit allen Buchungen endgültig löschen?`)) return;
        await api('/api/verwaltung/mitglied', { aktion: 'loeschen', benutzer: b });
        offen.delete(b); sag(`${esc(m.name)} wurde gelöscht.`);
      } else return;
      await laden();
    } catch (err) { sag(esc(err.message), false); }
  });
  $('#liste').addEventListener('change', async e => {
    const sel = e.target.closest('[data-rolle]'); if (!sel) return;
    const b = e.target.closest('[data-b]').dataset.b;
    try { await api('/api/verwaltung/mitglied', { aktion: 'aendern', benutzer: b, rolle: sel.value }); sag('Rolle geändert.'); await laden(); } catch (err) { sag(esc(err.message), false); }
  });
  $('#liste').addEventListener('submit', async e => {
    const f = e.target.closest('[data-buchen]'); if (!f) return;
    e.preventDefault();
    const b = f.closest('[data-b]').dataset.b, d = Object.fromEntries(new FormData(f));
    try { await api('/api/verwaltung/buchung', { benutzer: b, ...d }); sag(`${ART[d.art]} über ${euro(String(d.betrag).replace(',', '.'))} gebucht.`); await laden(); } catch (err) { sag(esc(err.message), false); }
  });
  $('#f-neu').addEventListener('submit', async e => {
    e.preventDefault();
    const d = Object.fromEntries(new FormData(e.target));
    try {
      const j = await api('/api/verwaltung/mitglied', { aktion: 'anlegen', ...d });
      e.target.reset();
      sag(`<b>${esc(d.name)}</b> ist angelegt. Benutzername <code>${esc(j.benutzer)}</code>, Startpasswort <code>${esc(j.startpasswort)}</code> – bitte jetzt notieren und weitergeben, es wird nicht noch einmal angezeigt.`);
      await laden();
    } catch (err) { sag(esc(err.message), false); }
  });
  $('#f-alle').addEventListener('submit', async e => {
    e.preventDefault();
    const d = Object.fromEntries(new FormData(e.target));
    if (!confirm(`${ART[d.art]} über ${d.betrag} € für alle aktiven Mitglieder buchen?`)) return;
    try { const j = await api('/api/verwaltung/buchung', { alle: true, ...d }); e.target.reset(); sag(`Für ${j.gebucht} Mitglieder gebucht.`); await laden(); } catch (err) { sag(esc(err.message), false); }
  });
  laden();
})();
