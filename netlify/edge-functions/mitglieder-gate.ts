import type { Config, Context } from "@netlify/edge-functions";
import { COOKIE, validToken } from "../shared/session.ts";

// Schützt alles unter /intern/ (Seite, Inhalte, Dokumente, Videos).
export default async (req: Request, context: Context) => {
  const url = new URL(req.url);
  const ok = await validToken(context.cookies.get(COOKIE));

  if (url.pathname.startsWith("/mitglieder")) {
    // Bereits eingeloggt? Direkt rein.
    if (ok && !url.searchParams.has("abgemeldet")) return Response.redirect(new URL("/intern/", req.url), 303);
    return;
  }
  if (!ok) {
    const login = new URL("/mitglieder/", req.url);
    login.searchParams.set("next", url.pathname);
    return Response.redirect(login, 303);
  }
  const res = await context.next();
  const h = new Headers(res.headers);
  h.set("Cache-Control", "private, no-store");
  h.set("X-Robots-Tag", "noindex, nofollow");
  return new Response(res.body, { status: res.status, headers: h });
};

export const config: Config = { path: ["/intern", "/intern/*", "/mitglieder", "/mitglieder/"] };
