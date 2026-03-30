/**
 * Progress page — study analytics including time distribution and streaks.
 */

"use client";

import { useQuery } from "@tanstack/react-query";
import { sessionsApi } from "@/lib/api";
import { useCourses } from "@/hooks/useCourses";
import { useSessionStats } from "@/hooks/useStudySessions";
import { Header } from "@/components/layout/Header";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { StudyStreakChart } from "@/components/dashboard/StudyStreakChart";
import {
  PieChart,
  Pie,
  Cell,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";
import { formatDuration } from "@/lib/utils";
import { useMemo } from "react";

export default function ProgressPage() {
  const { data: sessions = [] } = useQuery({
    queryKey: ["sessions"],
    queryFn: sessionsApi.list,
  });
  const { data: courses = [] } = useCourses();
  const { data: stats } = useSessionStats();

  // Build per-course time distribution for pie chart
  const courseTimeData = useMemo(() => {
    const topicToCourse = new Map<string, { name: string; color: string }>();
    courses.forEach((c) =>
      c.topics.forEach((t) => topicToCourse.set(t.id, { name: c.name, color: c.color }))
    );

    const totals = new Map<string, { minutes: number; color: string }>();
    sessions
      .filter((s) => s.duration_minutes && s.ended_at)
      .forEach((s) => {
        const course = topicToCourse.get(s.topic_id);
        if (!course) return;
        const existing = totals.get(course.name) ?? { minutes: 0, color: course.color };
        totals.set(course.name, {
          minutes: existing.minutes + (s.duration_minutes ?? 0),
          color: course.color,
        });
      });

    return Array.from(totals.entries()).map(([name, { minutes, color }]) => ({
      name,
      value: minutes,
      color,
    }));
  }, [sessions, courses]);

  // Compute study streak
  const streak = useMemo(() => {
    const days = new Set(
      sessions
        .filter((s) => s.ended_at)
        .map((s) => new Date(s.started_at).toDateString())
    );
    let count = 0;
    const today = new Date();
    for (let i = 0; i < 365; i++) {
      const d = new Date(today);
      d.setDate(d.getDate() - i);
      if (days.has(d.toDateString())) count++;
      else break;
    }
    return count;
  }, [sessions]);

  const totalMinutes = sessions
    .filter((s) => s.duration_minutes && s.ended_at)
    .reduce((sum, s) => sum + (s.duration_minutes ?? 0), 0);

  return (
    <div className="flex flex-col h-full">
      <Header title="Progress" description="Your study analytics" />

      <div className="flex-1 p-6 space-y-6">
        {/* Top stats */}
        <div className="grid grid-cols-3 gap-4">
          <Card className="p-4">
            <p className="text-xs text-muted-foreground uppercase tracking-wide mb-2">Total time</p>
            <p className="text-2xl font-semibold">{formatDuration(totalMinutes)}</p>
            <p className="text-xs text-muted-foreground mt-1">{sessions.length} sessions</p>
          </Card>
          <Card className="p-4">
            <p className="text-xs text-muted-foreground uppercase tracking-wide mb-2">This week</p>
            <p className="text-2xl font-semibold">
              {formatDuration(stats?.total_minutes_this_week ?? 0)}
            </p>
            <p className="text-xs text-muted-foreground mt-1">{stats?.session_count ?? 0} sessions</p>
          </Card>
          <Card className="p-4">
            <p className="text-xs text-muted-foreground uppercase tracking-wide mb-2">Study streak</p>
            <p className="text-2xl font-semibold">{streak}d</p>
            <p className="text-xs text-muted-foreground mt-1">consecutive days</p>
          </Card>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Streak chart */}
          <StudyStreakChart sessions={sessions} />

          {/* Pie chart */}
          <Card>
            <CardHeader>
              <CardTitle className="text-sm font-medium">Time by Course</CardTitle>
            </CardHeader>
            <CardContent>
              {courseTimeData.length === 0 ? (
                <div className="h-40 flex items-center justify-center">
                  <p className="text-sm text-muted-foreground">No session data yet</p>
                </div>
              ) : (
                <ResponsiveContainer width="100%" height={200}>
                  <PieChart>
                    <Pie
                      data={courseTimeData}
                      cx="50%"
                      cy="50%"
                      innerRadius={50}
                      outerRadius={80}
                      paddingAngle={3}
                      dataKey="value"
                    >
                      {courseTimeData.map((entry, i) => (
                        <Cell key={i} fill={entry.color} />
                      ))}
                    </Pie>
                    <Tooltip
                      formatter={(v: number) => [formatDuration(v), "Study time"]}
                      contentStyle={{
                        background: "hsl(var(--card))",
                        border: "1px solid hsl(var(--border))",
                        borderRadius: "6px",
                        fontSize: "12px",
                        color: "hsl(var(--foreground))",
                      }}
                    />
                    <Legend
                      iconSize={8}
                      formatter={(v) => (
                        <span style={{ fontSize: "11px", color: "hsl(var(--muted-foreground))" }}>
                          {v}
                        </span>
                      )}
                    />
                  </PieChart>
                </ResponsiveContainer>
              )}
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
