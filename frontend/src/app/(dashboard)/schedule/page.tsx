/**
 * Schedule page — AI weekly study plan generator and calendar view.
 */

"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { scheduleApi } from "@/lib/api";
import { Header } from "@/components/layout/Header";
import { WeeklyCalendar } from "@/components/schedule/WeeklyCalendar";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Sparkles, Loader2 } from "lucide-react";
import { format, startOfWeek, addDays } from "date-fns";
import { toast } from "@/hooks/use-toast";

const DAYS = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"];

export default function SchedulePage() {
  const qc = useQueryClient();
  const { data: schedule, isLoading } = useQuery({
    queryKey: ["schedule", "active"],
    queryFn: scheduleApi.active,
  });

  const [hours, setHours] = useState<Record<string, string>>({
    monday: "3", tuesday: "2", wednesday: "3",
    thursday: "2", friday: "1.5", saturday: "4", sunday: "2",
  });

  const generate = useMutation({
    mutationFn: () => {
      const weekStart = format(
        startOfWeek(new Date(), { weekStartsOn: 1 }),
        "yyyy-MM-dd"
      );
      const available_hours_per_day = Object.fromEntries(
        DAYS.map((d) => [d, parseFloat(hours[d] ?? "0") || 0])
      );
      return scheduleApi.generate({ available_hours_per_day, week_start_date: weekStart });
    },
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["schedule"] });
      toast({ title: "Schedule generated" });
    },
    onError: () =>
      toast({ title: "Failed to generate schedule", variant: "destructive" }),
  });

  return (
    <div className="flex flex-col h-full">
      <Header
        title="Study Schedule"
        description="AI-generated weekly plan"
        actions={
          <Button size="sm" onClick={() => generate.mutate()} disabled={generate.isPending}>
            {generate.isPending ? (
              <><Loader2 className="mr-2 h-4 w-4 animate-spin" />Generating...</>
            ) : (
              <><Sparkles className="mr-2 h-4 w-4" />Generate schedule</>
            )}
          </Button>
        }
      />

      <div className="flex-1 p-6 space-y-6">
        {/* Hours input */}
        <div className="rounded-lg border border-border bg-card p-5 space-y-3">
          <p className="text-sm font-medium">Available hours per day</p>
          <div className="grid grid-cols-7 gap-2">
            {DAYS.map((day) => (
              <div key={day} className="space-y-1.5">
                <Label className="text-xs capitalize">{day.slice(0, 3)}</Label>
                <Input
                  type="number"
                  min={0}
                  max={12}
                  step={0.5}
                  value={hours[day]}
                  onChange={(e) => setHours((h) => ({ ...h, [day]: e.target.value }))}
                  className="text-center px-1"
                />
              </div>
            ))}
          </div>
        </div>

        {/* Calendar view */}
        {isLoading ? (
          <div className="h-64 rounded-lg bg-secondary animate-pulse" />
        ) : schedule ? (
          <WeeklyCalendar schedule={schedule} />
        ) : (
          <div className="flex flex-col items-center justify-center h-48 space-y-3">
            <Sparkles className="h-10 w-10 text-muted-foreground" />
            <p className="text-sm text-muted-foreground">
              No schedule yet — click Generate to create your personalized plan.
            </p>
          </div>
        )}
      </div>
    </div>
  );
}
