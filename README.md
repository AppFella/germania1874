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

## Logins & Beiträge

Jedes Mitglied hat einen eigenen Benutzernamen und ein eigenes Passwort. Die Daten liegen in Netlify Blobs (Store `mitglieder`), Passwörter nur als scrypt-Hash.

- **Schreibstube** unter `/intern/verwaltung/` (Rolle Admin oder Spieß):
  - Admin: Mitglieder anlegen (Startpasswort wird einmalig angezeigt), Rolle ändern, neues Startpasswort, sperren, löschen.
  - Spieß und Admin: Beiträge, Strafen, Zahlungen und Gutschriften buchen, auch als Sammelbuchung für alle.
- **Mitglied:** sieht unter „Beiträge“ seinen echten Kontostand, unter „Mein Konto“ ändert es sein Passwort (beim ersten Login Pflicht-Hinweis).
- Kontostand = Beiträge + Strafen − Zahlungen − Gutschriften.

Umgebungsvariablen in Netlify: `SESSION_SECRET` (zufällig, nicht ändern – sonst sind alle abgemeldet).

## Lokal bauen

```
python3 build.py
python3 -m http.server -d dist 8000
```
(Login funktioniert lokal nur mit `netlify dev`.)
