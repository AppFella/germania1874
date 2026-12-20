import type { Config, Context } from "@netlify/edge-functions";
import { COOKIE, createToken, maxAge, safeEqual } from "../shared/session.ts";

export default async (req: Request, context: Context) => {
  const url = new URL(req.url);
  if (url.pathname === "/api/logout") {
    context.cookies.delete({ name: COOKIE, path: "/" });
    return new Response(null, { status: 303, headers: { Location: "/mitglieder/?abgemeldet=1", "Set-Cookie": `${COOKIE}=; Path=/; Max-Age=0; HttpOnly; Secure; SameSite=Lax` } });
  }
  if (req.method !== "POST") return Response.redirect(new URL("/mitglieder/", req.url), 303);

  const form = await req.formData();
  const given = String(form.get("passwort") || "").trim();
  let next = String(form.get("next") || "/intern/");
  if (!next.startsWith("/intern")) next = "/intern/";

  // Mehrere Passwörter möglich, durch Komma getrennt (z. B. für Vorstand und Mitglieder).
  const allowed = (Netlify.env.get("MITGLIEDER_PASSWORT") || "").split(",").map((s) => s.trim()).filter(Boolean);
  const ok = allowed.some((pw) => safeEqual(pw, given));
  if (!ok) {
    await new Promise((r) => setTimeout(r, 700));
    return new Response(null, { status: 303, headers: { Location: `/mitglieder/?fehler=1&next=${encodeURIComponent(next)}` } });
  }
  const token = await createToken();
  return new Response(null, {
    status: 303,
    headers: {
      Location: next,
      "Set-Cookie": `${COOKIE}=${token}; Path=/; Max-Age=${maxAge}; HttpOnly; Secure; SameSite=Lax`,
      "Cache-Control": "no-store",
    },
  });
};

export const config: Config = { path: ["/api/login", "/api/logout"] };
