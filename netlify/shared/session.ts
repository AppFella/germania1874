// Signiertes Sitzungs-Cookie, geteilt von Edge Function (Prüfung) und Function (Ausstellung).
// Format: base64url(JSON{u,r,n,exp}) + "." + base64url(HMAC-SHA256)
export const COOKIE = "germania_session";

const enc = new TextEncoder();
const b64u = (bytes: Uint8Array) => btoa(String.fromCharCode(...bytes)).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
const fromB64u = (s: string) => atob(s.replace(/-/g, "+").replace(/_/g, "/"));

async function hmac(data: string): Promise<string> {
  const secret = Netlify.env.get("SESSION_SECRET") || "";
  const key = await crypto.subtle.importKey("raw", enc.encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  return b64u(new Uint8Array(await crypto.subtle.sign("HMAC", key, enc.encode(data))));
}
function safeEqual(a: string, b: string): boolean {
  if (a.length !== b.length) return false;
  let r = 0;
  for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return r === 0;
}
export type Sitzung = { u: string; r: string; n: string; exp: number };
export async function readToken(token?: string): Promise<Sitzung | null> {
  if (!token || !Netlify.env.get("SESSION_SECRET")) return null;
  const [p, sig] = token.split(".");
  if (!p || !sig || !safeEqual(sig, await hmac(p))) return null;
  try {
    const s = JSON.parse(decodeURIComponent(escape(fromB64u(p)))) as Sitzung;
    if (!s.exp || s.exp < Date.now() / 1000) return null;
    return s;
  } catch { return null; }
}
