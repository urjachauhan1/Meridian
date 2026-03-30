/**
 * Study streak bar chart — shows daily study minutes for the past 7 days.
 * Uses Recharts BarChart with a minimal dark-mode aesthetic.
 */

"use client";

import { useMemo } from "react";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { format, subDays, startOfDay, isSameDay } from "date-fns";
import type { StudySession } from "@/types";

interface StudyStreakChartProps {
  sessions: StudySession[];
}

export function StudyStreakChart({ sessions }: StudyStreakChartProps) {
  const data = useMemo(() => {
    const today = new Date();
    return Array.from({ length: 7 }, (_, i) => {
      const day = subDays(today, 6 - i);
      const minutes = sessions
        .filter(
          (s) =>
            s.ended_at &&
            s.duration_minutes &&
            isSameDay(new Date(s.started_at), day)
        )
        .reduce((sum, s) => sum + (s.duration_minutes ?? 0), 0);
      return {
        day: format(day, "EEE"),
        minutes,
      };
    });
  }, [sessions]);

  const maxMinutes = Math.max(...data.map((d) => d.minutes), 60);

  return (
    <Card>
      <CardHeader>
        <CardTitle className="text-sm font-medium">Study Time — Last 7 Days</CardTitle>
      </CardHeader>
      <CardContent>
        <ResponsiveContainer width="100%" height={160}>
          <BarChart data={data} barCategoryGap="30%">
            <XAxis
              dataKey="day"
              axisLine={false}
              tickLine={false}
              tick={{ fill: "hsl(var(--muted-foreground))", fontSize: 12 }}
            />
            <YAxis
              domain={[0, maxMinutes]}
              axisLine={false}
              tickLine={false}
              tickFormatter={(v) => (v === 0 ? "" : `${Math.round(v / 60)}h`)}
              tick={{ fill: "hsl(var(--muted-foreground))", fontSize: 11 }}
              width={28}
            />
            <Tooltip
              cursor={{ fill: "hsl(var(--accent))" }}
              contentStyle={{
                background: "hsl(var(--card))",
                border: "1px solid hsl(var(--border))",
                borderRadius: "6px",
                fontSize: "12px",
                color: "hsl(var(--foreground))",
              }}
              formatter={(value: number) => [
                value >= 60 ? `${Math.floor(value / 60)}h ${value % 60}m` : `${value}m`,
                "Study time",
              ]}
            />
            <Bar
              dataKey="minutes"
              fill="hsl(var(--primary))"
              radius={[3, 3, 0, 0]}
              opacity={0.85}
            />
          </BarChart>
        </ResponsiveContainer>
      </CardContent>
    </Card>
  );
}
