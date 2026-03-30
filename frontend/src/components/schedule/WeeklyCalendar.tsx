/**
 * Weekly calendar view for displaying an AI-generated study schedule.
 * Shows each day as a column with color-coded study session blocks.
 */

import type { Schedule } from "@/types";
import { formatDuration } from "@/lib/utils";
import { format, parseISO } from "date-fns";

interface WeeklyCalendarProps {
  schedule: Schedule;
}

const FOCUS_COLORS: Record<string, string> = {
  new_material: "bg-primary/20 border-primary/40 text-primary",
  review: "bg-emerald-500/20 border-emerald-500/40 text-emerald-400",
  practice: "bg-amber-500/20 border-amber-500/40 text-amber-400",
  exam_prep: "bg-red-500/20 border-red-500/40 text-red-400",
};

export function WeeklyCalendar({ schedule }: WeeklyCalendarProps) {
  const { plan } = schedule;

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <p className="text-sm font-medium">
          Week of {format(parseISO(plan.week_start), "MMMM d, yyyy")}
        </p>
        <p className="text-xs text-muted-foreground">
          {plan.total_hours}h total
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-7 gap-3">
        {plan.days.map((day) => (
          <div key={day.date} className="space-y-2">
            <div className="text-center">
              <p className="text-xs font-medium text-muted-foreground uppercase tracking-wide">
                {day.day_name.slice(0, 3)}
              </p>
              <p className="text-xs text-muted-foreground">
                {format(parseISO(day.date), "d")}
              </p>
            </div>

            <div className="space-y-1.5">
              {day.sessions.map((session, i) => (
                <div
                  key={i}
                  className={`rounded-md border px-2 py-1.5 text-xs transition-colors ${
                    FOCUS_COLORS[session.focus_type] ?? "bg-secondary border-border"
                  }`}
                  title={session.reasoning}
                >
                  <p className="font-medium truncate">{session.topic_name}</p>
                  <p className="opacity-70 truncate">{session.course_name}</p>
                  <p className="opacity-60 mt-0.5">
                    {formatDuration(session.duration_minutes)}
                  </p>
                </div>
              ))}
              {day.sessions.length === 0 && (
                <div className="rounded-md border border-dashed border-border py-3 text-center">
                  <p className="text-xs text-muted-foreground">Rest</p>
                </div>
              )}
            </div>

            {day.total_minutes > 0 && (
              <p className="text-xs text-muted-foreground text-center">
                {formatDuration(day.total_minutes)}
              </p>
            )}
          </div>
        ))}
      </div>

      {plan.overall_reasoning && (
        <div className="rounded-md bg-muted/30 border border-border p-3">
          <p className="text-xs text-muted-foreground">
            <span className="font-medium text-foreground">AI reasoning: </span>
            {plan.overall_reasoning}
          </p>
        </div>
      )}
    </div>
  );
}
