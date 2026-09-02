"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { api, ApiError } from "@/lib/api";
import { useAuthStore } from "@/stores/auth-store";
import type { AuthUser } from "@/types/auth";

/**
 * Populates the auth store from the httpOnly session cookie. The Next.js
 * middleware already blocks unauthenticated requests to protected routes at
 * the edge; this covers the case where a valid-looking cookie has expired
 * or been revoked server-side since the middleware only checks the JWT
 * signature/expiry, not live session state.
 */
export function AuthProvider({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const setUser = useAuthStore((s) => s.setUser);
  const setStatus = useAuthStore((s) => s.setStatus);
  const status = useAuthStore((s) => s.status);

  useEffect(() => {
    let cancelled = false;
    setStatus("loading");

    api
      .get<AuthUser>("/api/v1/auth/me")
      .then((user) => {
        if (cancelled) return;
        setUser(user);
        setStatus("authenticated");
      })
      .catch((err) => {
        if (cancelled) return;
        setUser(null);
        setStatus("unauthenticated");
        if (err instanceof ApiError && err.status === 401) {
          router.replace("/login");
        }
      });

    return () => {
      cancelled = true;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  if (status === "idle" || status === "loading") {
    return (
      <div className="flex flex-1 items-center justify-center">
        <div className="size-6 animate-spin rounded-full border-2 border-border border-t-primary" />
      </div>
    );
  }

  return <>{children}</>;
}
