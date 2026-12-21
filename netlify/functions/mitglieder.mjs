// Mitglieder-Backend: Login, eigenes Konto, Verwaltung von Mitgliedern und Buchungen.
// Daten liegen in Netlify Blobs (Store "mitglieder"), ein Eintrag je Mitglied.
import { getStore } from "@netlify/blobs";
import { scryptSync, randomBytes, timingSafeEqual, createHmac, randomUUID } from "node:crypto";

const COOKIE = "germania_session";
const MAX_AGE = 60 * 60 * 24 * 30; // 30 Tage
const ROLLEN = ["mitglied", "spiess", "admin"];
const ARTEN = ["beitrag", "strafe", "zahlung", "gutschrift"];

const store = () => getStore({ name: "mitglieder", consistency: "strong" });
const key = (b) => `u/${b}`;
const norm = (b) => String(b || "").trim().toLowerCase().replace(/[^a-z0-9._-]/g, "");
const json = (data, status = 200, headers = {}) => new Response(JSON.stringify(data), { status, headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store", ...headers } });
const fehler = (text, status = 400) => json({ fehler: text }, status);

// ---------- Passwörter ----------
const hashPw = (pw, salt = randomBytes(16).toString("hex")) => ({ salt, hash: scryptSync(pw, salt, 64).toString("hex") });
const checkPw = (pw, u) => {
  if (!u?.hash || !u?.salt) return false;
  const a = Buffer.from(scryptSync(pw, u.salt, 64).toString("hex"), "hex"), b = Buffer.from(u.hash, "hex");
  return a.length === b.length && timingSafeEqual(a, b);
};
const startPasswort = () => {
  const w = ["Vogel", "Fackel", "Fahne", "Kette", "Krone", "Trommel", "Wimpel", "Tambour", "Marsch", "Feder"];
  return `${w[Math.floor(Math.random() * w.length)]}-${w[Math.floor(Math.random() * w.length)]}-${Math.floor(1000 + Math.random() * 9000)}`;
};

// ---------- Sitzung ----------
const secret = () => Netlify.env.get("SESSION_SECRET") || "";
const sign = (p) => createHmac("sha256", secret()).update(p).digest("base64url");
const makeToken = (u) => {
  const p = Buffer.from(JSON.stringify({ u: u.benutzer, r: u.rolle, n: u.name, exp: Math.floor(Date.now() / 1000) + MAX_AGE }), "utf8").toString("base64url");
  return `${p}.${sign(p)}`;
};
const readToken = (t) => {
  if (!t || !secret()) return null;
  const [p, sig] = t.split(".");
  if (!p || !sig) return null;
  const exp = sign(p);
  if (exp.length !== sig.length || !timingSafeEqual(Buffer.from(exp), Buffer.from(sig))) return null;
  try { const s = JSON.parse(Buffer.from(p, "base64url").toString("utf8")); return s.exp > Date.now() / 1000 ? s : null; } catch { return null; }
};
const cookieSet = (token) => `${COOKIE}=${token}; Path=/; Max-Age=${MAX_AGE}; HttpOnly; Secure; SameSite=Lax`;
const cookieDel = `${COOKIE}=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax`;

// ---------- Konto ----------
const saldo = (buchungen = []) => buchungen.reduce((s, b) => s + (["beitrag", "strafe"].includes(b.art) ? 1 : -1) * Number(b.betrag || 0), 0);
const oeffentlich = (u) => ({ benutzer: u.benutzer, name: u.name, rolle: u.rolle, aktiv: u.aktiv !== false, passwortAendern: !!u.passwortAendern, saldo: Math.round(saldo(u.buchungen) * 100) / 100, buchungen: (u.buchungen || []).slice().sort((a, b) => (b.datum || "").localeCompare(a.datum || "")) });
const alleMitglieder = async () => {
  const s = store();
  const { blobs } = await s.list({ prefix: "u/" });
  const out = [];
  for (const b of blobs) { const u = await s.get(b.key, { type: "json" }); if (u) out.push(u); }
  return out.sort((a, b) => a.name.localeCompare(b.name, "de"));
};

export default async (req, context) => {
  const url = new URL(req.url);
  const path = url.pathname;
  const s = store();
  const sitzung = readToken(context.cookies.get(COOKIE));

  // ---- Ersteinrichtung: legt den ersten Admin an, nur solange noch niemand existiert
  if (path === "/api/setup" && req.method === "POST") {
    const t = Netlify.env.get("SETUP_TOKEN");
    const body = await req.json().catch(() => ({}));
    if (!t || body.token !== t) return fehler("Nicht erlaubt", 403);
    const { blobs } = await s.list({ prefix: "u/" });
    if (blobs.length) return fehler("Es gibt bereits Mitglieder", 409);
    const benutzer = norm(body.benutzer), pw = String(body.passwort || "");
    if (!benutzer || pw.length < 8) return fehler("Benutzer und Passwort (mind. 8 Zeichen) nötig");
    await s.setJSON(key(benutzer), { benutzer, name: body.name || benutzer, rolle: "admin", aktiv: true, ...hashPw(pw), passwortAendern: true, buchungen: [], erstellt: new Date().toISOString() });
    return json({ ok: true, benutzer });
  }

  // ---- Login
  if (path === "/api/login") {
    if (req.method !== "POST") return Response.redirect(new URL("/mitglieder/", req.url), 303);
    const f = await req.formData();
    const benutzer = norm(f.get("benutzer")), pw = String(f.get("passwort") || "");
    let next = String(f.get("next") || "/intern/");
    if (!next.startsWith("/intern")) next = "/intern/";
    const u = benutzer ? await s.get(key(benutzer), { type: "json" }) : null;
    if (!u || u.aktiv === false || !checkPw(pw, u)) {
      await new Promise((r) => setTimeout(r, 600));
      return new Response(null, { status: 303, headers: { Location: `/mitglieder/?fehler=1&next=${encodeURIComponent(next)}` } });
    }
    u.letzterLogin = new Date().toISOString();
    await s.setJSON(key(u.benutzer), u);
    return new Response(null, { status: 303, headers: { Location: u.passwortAendern ? "/intern/#konto" : next, "Set-Cookie": cookieSet(makeToken(u)), "Cache-Control": "no-store" } });
  }
  if (path === "/api/logout") {
    return new Response(null, { status: 303, headers: { Location: "/mitglieder/?abgemeldet=1", "Set-Cookie": cookieDel } });
  }

  // ---- ab hier nur mit Sitzung
  if (!sitzung) return fehler("Bitte einloggen", 401);
  const ich = await s.get(key(sitzung.u), { type: "json" });
  if (!ich || ich.aktiv === false) return fehler("Zugang gesperrt", 401, { "Set-Cookie": cookieDel });

  if (path === "/api/ich") return json(oeffentlich(ich));

  if (path === "/api/passwort" && req.method === "POST") {
    const { alt, neu } = await req.json().catch(() => ({}));
    if (!checkPw(String(alt || ""), ich)) return fehler("Das bisherige Passwort stimmt nicht");
    if (String(neu || "").length < 8) return fehler("Das neue Passwort braucht mindestens 8 Zeichen");
    Object.assign(ich, hashPw(String(neu)), { passwortAendern: false });
    await s.setJSON(key(ich.benutzer), ich);
    return json({ ok: true });
  }

  // ---- Verwaltung
  const darfBuchen = ["admin", "spiess"].includes(ich.rolle);
  const istAdmin = ich.rolle === "admin";
  if (path.startsWith("/api/verwaltung/")) {
    if (!darfBuchen) return fehler("Nur für Spieß und Admin", 403);

    if (path === "/api/verwaltung/mitglieder" && req.method === "GET") {
      return json({ ich: { benutzer: ich.benutzer, rolle: ich.rolle }, mitglieder: (await alleMitglieder()).map(oeffentlich) });
    }

    if (path === "/api/verwaltung/mitglied" && req.method === "POST") {
      if (!istAdmin) return fehler("Mitglieder verwaltet nur der Admin", 403);
      const b = await req.json().catch(() => ({}));
      const benutzer = norm(b.benutzer);
      if (!benutzer) return fehler("Benutzername fehlt");
      const vorhanden = await s.get(key(benutzer), { type: "json" });
      if (b.aktion === "anlegen") {
        if (vorhanden) return fehler("Diesen Benutzernamen gibt es schon");
        if (!b.name) return fehler("Name fehlt");
        const pw = startPasswort();
        await s.setJSON(key(benutzer), { benutzer, name: String(b.name).trim(), rolle: ROLLEN.includes(b.rolle) ? b.rolle : "mitglied", aktiv: true, ...hashPw(pw), passwortAendern: true, buchungen: [], erstellt: new Date().toISOString() });
        return json({ ok: true, benutzer, startpasswort: pw });
      }
      if (!vorhanden) return fehler("Mitglied nicht gefunden", 404);
      if (b.aktion === "aendern") {
        if (b.name) vorhanden.name = String(b.name).trim();
        if (ROLLEN.includes(b.rolle)) { if (benutzer === ich.benutzer && b.rolle !== "admin") return fehler("Du kannst dir die Admin-Rolle nicht selbst nehmen"); vorhanden.rolle = b.rolle; }
        await s.setJSON(key(benutzer), vorhanden);
        return json({ ok: true });
      }
      if (b.aktion === "passwort") {
        const pw = startPasswort();
        Object.assign(vorhanden, hashPw(pw), { passwortAendern: true });
        await s.setJSON(key(benutzer), vorhanden);
        return json({ ok: true, startpasswort: pw });
      }
      if (b.aktion === "sperren" || b.aktion === "entsperren") {
        if (benutzer === ich.benutzer) return fehler("Du kannst dich nicht selbst sperren");
        vorhanden.aktiv = b.aktion === "entsperren";
        await s.setJSON(key(benutzer), vorhanden);
        return json({ ok: true });
      }
      if (b.aktion === "loeschen") {
        if (benutzer === ich.benutzer) return fehler("Du kannst dich nicht selbst löschen");
        await s.delete(key(benutzer));
        return json({ ok: true });
      }
      return fehler("Unbekannte Aktion");
    }

    if (path === "/api/verwaltung/buchung" && req.method === "POST") {
      const b = await req.json().catch(() => ({}));
      if (b.aktion === "loeschen") {
        const u = await s.get(key(norm(b.benutzer)), { type: "json" });
        if (!u) return fehler("Mitglied nicht gefunden", 404);
        u.buchungen = (u.buchungen || []).filter((x) => x.id !== b.id);
        await s.setJSON(key(u.benutzer), u);
        return json({ ok: true });
      }
      const art = ARTEN.includes(b.art) ? b.art : null;
      const betrag = Math.round(Number(String(b.betrag).replace(",", ".")) * 100) / 100;
      if (!art) return fehler("Art fehlt");
      if (!(betrag > 0)) return fehler("Betrag muss größer als 0 sein");
      const eintrag = () => ({ id: randomUUID(), art, betrag, text: String(b.text || "").slice(0, 200), datum: /^\d{4}-\d{2}-\d{2}$/.test(b.datum) ? b.datum : new Date().toISOString().slice(0, 10), von: ich.benutzer, erstellt: new Date().toISOString() });
      const ziele = b.alle ? (await alleMitglieder()).filter((u) => u.aktiv !== false).map((u) => u.benutzer) : [norm(b.benutzer)];
      let n = 0;
      for (const z of ziele) {
        const u = await s.get(key(z), { type: "json" });
        if (!u) continue;
        (u.buchungen = u.buchungen || []).push(eintrag());
        await s.setJSON(key(z), u);
        n++;
      }
      return n ? json({ ok: true, gebucht: n }) : fehler("Kein Mitglied gefunden", 404);
    }
  }

  return fehler("Nicht gefunden", 404);
};

export const config = {
  path: ["/api/setup", "/api/login", "/api/logout", "/api/ich", "/api/passwort", "/api/verwaltung/*"],
};
