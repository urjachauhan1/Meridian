/**
 * Dashboard page — overview of study stats, upcoming tasks, and streak.
 */

"use client";

import { useQuery } from "@tanstack/react-query";
import { sessionsApi, flashcardsApi, scheduleApi } from "@/lib/api";
import { useCourses } from "@/hooks/useCourses";
import { useSessionStats } from "@/hooks/useStudySessions";
import { Header } from "@/components/layout/Header";
import { StatsCard } from "@/components/dashboard/StatsCard";
import { UpcomingTasks } from "@/components/dashboard/UpcomingTasks";
import { StudyStreakChart } from "@/components/dashboard/StudyStreakChart";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { formatDuration, daysUntil, formatDate } from "@/lib/utils";
import { BookOpen, Clock, CreditCard, Calendar } from "lucide-react";

export default function DashboardPage() {
  const { data: courses = [] } = useCourses();
  const { data: stats } = useSessionStats();
  const { data: dueCards = [] } = useQuery({
    queryKey: ["flashcards", "due"],
    queryFn: flashcardsApi.due,
  });
  const { data: sessions = [] } = useQuery({
    queryKey: ["sessions"],
    queryFn: sessionsApi.list,
  });

  // Find next exam
  const upcomingExams = courses
    .filter((c) => c.exam_date && daysUntil(c.exam_date) !== null)
    .sort((a, b) => {
      const da = daysUntil(a.exam_date!) ?? 999;
      const db = daysUntil(b.exam_date!) ?? 999;
      return da - db;
    });

  const nextExam = upcomingExams[0];
  const nextExamDays = nextExam?.exam_date ? daysUntil(nextExam.exam_date) : null;

  // Total topics across all courses
  const totalTopics = courses.reduce((sum, c) => sum + c.topics.length, 0);
  const completedTopics = courses.reduce(
    (sum, c) => sum + c.topics.filter((t) => t.is_complete).length,
    0
  );

  return (
    <div className="flex flex-col h-full">
      <Header title="Dashboard" description="Your study overview" />

      <div className="flex-1 p-6 space-y-6">
        {/* Stats row */}
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <StatsCard
            title="Study time this week"
            value={formatDuration(stats?.total_minutes_this_week ?? 0)}
            icon={Clock}
            description={`${stats?.session_count ?? 0} sessions`}
          />
          <StatsCard
            title="Cards due today"
            value={String(dueCards.length)}
            icon={CreditCard}
            description="Spaced repetition"
            accent={dueCards.length > 0}
          />
          <StatsCard
            title="Courses"
            value={String(courses.length)}
            icon={BookOpen}
            description={`${completedTopics}/${totalTopics} topics done`}
          />
          <StatsCard
            title="Next exam"
            value={nextExamDays !== null ? `${nextExamDays}d` : "—"}
            icon={Calendar}
            description={nextExam?.name ?? "No exams scheduled"}
            accent={nextExamDays !== null && nextExamDays <= 3}
          />
        </div>

        {/* Charts + tasks */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2">
            <StudyStreakChart sessions={sessions} />
          </div>
          <div>
            <UpcomingTasks dueCards={dueCards} upcomingExams={upcomingExams} />
          </div>
        </div>

        {/* Course progress */}
        {courses.length > 0 && (
          <Card>
            <CardHeader>
              <CardTitle className="text-sm font-medium">Course Progress</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              {courses.map((course) => {
                const total = course.topics.length;
                const done = course.topics.filter((t) => t.is_complete).length;
                const pct = total > 0 ? Math.round((done / total) * 100) : 0;
                return (
                  <div key={course.id} className="space-y-1.5">
                    <div className="flex items-center justify-between text-sm">
                      <div className="flex items-center gap-2">
                        <div
                          className="h-2.5 w-2.5 rounded-full"
                          style={{ backgroundColor: course.color }}
                        />
                        <span className="font-medium">{course.name}</span>
                      </div>
                      <span className="text-muted-foreground text-xs">
                        {done}/{total} topics
                      </span>
                    </div>
                    <div className="h-1.5 w-full rounded-full bg-secondary overflow-hidden">
                      <div
                        className="h-full rounded-full transition-all"
                        style={{ width: `${pct}%`, backgroundColor: course.color }}
                      />
                    </div>
                  </div>
                );
              })}
            </CardContent>
          </Card>
        )}
      </div>
    </div>
  );
}
