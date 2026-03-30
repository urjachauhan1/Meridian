/**
 * Upcoming tasks panel — shows due flashcards and approaching exam dates.
 */

import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { CreditCard, Calendar } from "lucide-react";
import type { Course, Flashcard } from "@/types";
import { daysUntil, formatDate } from "@/lib/utils";

interface UpcomingTasksProps {
  dueCards: Flashcard[];
  upcomingExams: Course[];
}

export function UpcomingTasks({ dueCards, upcomingExams }: UpcomingTasksProps) {
  return (
    <Card className="h-full">
      <CardHeader>
        <CardTitle className="text-sm font-medium">Upcoming</CardTitle>
      </CardHeader>
      <CardContent className="space-y-4">
        {/* Due flashcards */}
        {dueCards.length > 0 && (
          <div className="flex items-start gap-3 p-3 rounded-md bg-primary/5 border border-primary/20">
            <CreditCard className="h-4 w-4 text-primary mt-0.5 shrink-0" />
            <div>
              <p className="text-sm font-medium">{dueCards.length} cards due</p>
              <p className="text-xs text-muted-foreground">Review them now to stay on track</p>
            </div>
          </div>
        )}

        {/* Upcoming exams */}
        {upcomingExams.slice(0, 4).map((course) => {
          const days = course.exam_date ? daysUntil(course.exam_date) : null;
          if (days === null) return null;
          return (
            <div key={course.id} className="flex items-start gap-3">
              <Calendar className="h-4 w-4 text-muted-foreground mt-0.5 shrink-0" />
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium truncate">{course.name}</p>
                <p className="text-xs text-muted-foreground">
                  {formatDate(course.exam_date!)}
                </p>
              </div>
              <Badge
                variant={days <= 3 ? "destructive" : days <= 7 ? "default" : "outline"}
                className="shrink-0"
              >
                {days === 0 ? "Today" : `${days}d`}
              </Badge>
            </div>
          );
        })}

        {dueCards.length === 0 && upcomingExams.length === 0 && (
          <p className="text-sm text-muted-foreground text-center py-4">
            Nothing upcoming — you're all caught up!
          </p>
        )}
      </CardContent>
    </Card>
  );
}
