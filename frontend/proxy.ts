import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";
import { jwtVerify } from "jose";

const COOKIE_NAME = "nexus_session";

/**
 * Gates every route under the matcher below before the app renders, without
 * a round trip to the backend: verifies the same HS256 JWT the FastAPI
 * backend issues, using a secret shared via env vars (AUTH_SECRET here must
 * equal SECRET_KEY in backend/.env — see .env.example). This only checks
 * signature + expiry; AuthProvider still calls /auth/me client-side to
 * catch a session that's been revoked server-side.
 *
 * Named `proxy` (not `middleware`) — Next.js 16 renamed the convention;
 * see node_modules/next/dist/docs/01-app/03-api-reference/03-file-conventions/proxy.md.
 */
export async function proxy(request: NextRequest) {
  const token = request.cookies.get(COOKIE_NAME)?.value;
  const secret = process.env.AUTH_SECRET;

  if (token && secret) {
    try {
      await jwtVerify(token, new TextEncoder().encode(secret));
      return NextResponse.next();
    } catch {
      // invalid or expired — fall through to redirect
    }
  }

  const loginUrl = new URL("/login", request.url);
  loginUrl.searchParams.set("from", request.nextUrl.pathname);
  return NextResponse.redirect(loginUrl);
}

export const config = {
  matcher: [
    "/command-center/:path*",
    "/digital-twin/:path*",
    "/builder/:path*",
    "/analytics/:path*",
    "/ai/:path*",
    "/simulation/:path*",
    "/timeline/:path*",
    "/settings/:path*",
  ],
};
