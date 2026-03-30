/**
 * Hook for accessing the current authenticated user.
 * Fetches from /api/auth/me using TanStack Query.
 */

"use client";

import { useQuery } from "@tanstack/react-query";
import { authApi } from "@/lib/api";
import { getToken } from "@/lib/auth";

export function useAuth() {
  const { data: user, isLoading, error } = useQuery({
    queryKey: ["auth", "me"],
    queryFn: authApi.me,
    enabled: typeof window !== "undefined" && !!getToken(),
    retry: false,
  });

  return {
    user,
    isLoading,
    isAuthenticated: !!user,
    error,
  };
}
