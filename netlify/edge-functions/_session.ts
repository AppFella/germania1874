// Gemeinsame Hilfsfunktionen für den Mitglieder-Login (signiertes Cookie).
export const COOKIE = "germania_session";
const MAX_AGE = 60 * 60 * 24 * 30; // 30 Tage

const enc = new TextEncoder();
function secret(): string {
  const s = Netlify.env.get("SESSION_SECRET") || "";
  const pw = Netlify.env.get("MITGLIEDER_PASSWORT") || "";
  // Ändert sich das Passwort, werden alte Sessions ungültig.
  return s + "|" + pw;
}
async function hmac(data: string): Promise<string> {
  const key = await crypto.subtle.importKey("raw", enc.encode(secret()), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const sig = await crypto.subtle.sign("HMAC", key, enc.encode(data));
  return btoa(String.fromCharCode(...new Uint8Array(sig))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
}
export async function createToken(): Promise<string> {
  const exp = Math.floor(Date.now() / 1000) + MAX_AGE;
  return `${exp}.${await hmac(String(exp))}`;
}
export async function validToken(token?: string): Promise<boolean> {
  if (!token || !Netlify.env.get("MITGLIEDER_PASSWORT")) return false;
  const [exp, sig] = token.split(".");
  if (!exp || !sig || Number(exp) < Date.now() / 1000) return false;
  return safeEqual(sig, await hmac(exp));
}
export function safeEqual(a: string, b: string): boolean {
  if (a.length !== b.length) return false;
  let r = 0;
  for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return r === 0;
}
export const maxAge = MAX_AGE;
