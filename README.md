# Germania 1874 – Website

Neubau von germania1874.de als schnelle, statische Seite auf Netlify. Kein CMS, keine Datenbank: Texte stehen in `content.py`, das Skript `build.py` baut daraus die fertigen Seiten nach `dist/`. Netlify macht das bei jedem Push automatisch.

## Ordner

| Pfad | Inhalt |
|---|---|
| `content.py` | Alle Texte: Artikel, Historie, Könige, Essen, Lieder, Wordles, Zitate |
| `build.py` | Baut die Seiten (nur Python-Standardbibliothek) |
| `public/` | Bilder, Schriften, CSS, JS, Audio, Wörterbuch-Daten |
| `public/img/illustrationen/` | Gemalte Illustrationen (siehe `bild-prompts.html`). Fehlt eine Datei, nimmt die Seite automatisch ein Foto oder Icon. |
| `intern/` | Mitgliederbereich – nur mit Login erreichbar |
| `netlify/edge-functions/` | Login und Schutz für `/intern/` |

## Mitgliederbereich pflegen

Alles steuert `intern/inhalte.json`:

- **Info hinzufügen:** neuen Eintrag oben in `infos` (`datum`, `titel`, `text`).
- **Video:** in `videos` z. B.
  `{ "titel": "Schützenfest 2026", "datum": "Juli 2026", "url": "https://youtu.be/…" }`
  YouTube-Videos am besten auf *nicht gelistet* stellen. Alternativ MP4 nach `intern/videos/` legen und `"datei": "/intern/videos/name.mp4"` angeben (max. ca. 90 MB, GitHub-Grenze).
- **Dokument:** Datei nach `intern/dokumente/`, dann in `dokumente` eintragen (`titel`, `kategorie`, `datei`).

## Passwort

Netlify → Project configuration → Environment variables:

- `MITGLIEDER_PASSWORT` – das Passwort (mehrere durch Komma möglich)
- `SESSION_SECRET` – zufällige Zeichenkette

Nach einer Änderung einmal neu deployen. Wer das Passwort ändert, meldet automatisch alle aus.

## Lokal bauen

```
python3 build.py
python3 -m http.server -d dist 8000
```
(Login funktioniert lokal nur mit `netlify dev`.)
