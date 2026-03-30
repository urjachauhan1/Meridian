/**
 * TanStack Query hooks for study session management.
 */

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { sessionsApi } from "@/lib/api";
import { toast } from "@/hooks/use-toast";

export function useStudySessions() {
  return useQuery({
    queryKey: ["sessions"],
    queryFn: sessionsApi.list,
  });
}

export function useSessionStats() {
  return useQuery({
    queryKey: ["sessions", "stats"],
    queryFn: sessionsApi.stats,
  });
}

export function useStartSession() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (topicId: string) => sessionsApi.start(topicId),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["sessions"] }),
  });
}

export function useEndSession() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({
      sessionId,
      data,
    }: {
      sessionId: string;
      data: { mood?: string; notes?: string };
    }) => sessionsApi.end(sessionId, data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["sessions"] });
      qc.invalidateQueries({ queryKey: ["sessions", "stats"] });
      toast({ title: "Session saved" });
    },
  });
}
