import { NextResponse } from "next/server";

import { auth } from "@/auth";

const PROTECTED_PREFIXES = ["/dashboard", "/projects", "/profile"];

export default auth((req) => {
  const isProtected = PROTECTED_PREFIXES.some((prefix) =>
    req.nextUrl.pathname.startsWith(prefix)
  );
  if (isProtected && !req.auth) {
    const loginUrl = new URL("/auth/login", req.nextUrl.origin);
    loginUrl.searchParams.set("callbackUrl", req.nextUrl.pathname);
    return NextResponse.redirect(loginUrl);
  }
});

export const config = {
  matcher: ["/dashboard/:path*", "/projects/:path*", "/profile/:path*"],
};
