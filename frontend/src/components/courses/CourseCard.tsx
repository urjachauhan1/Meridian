/**
 * Course card component for the courses grid.
 * Shows color accent, name, exam countdown, and topic stats.
 *
 * @param course - Course data to display
 * @param onClick - Navigate to course detail
 * @param onDelete - Delete this course
 */

import { Trash2, Calendar, BookOpen } from "lucide-react";
import { Card, CardContent } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import type { Course } from "@/types";
import { daysUntil, formatDate } from "@/lib/utils";

interface CourseCardProps {
  course: Course;
  onClick: () => void;
  onDelete: () => void;
}

export function CourseCard({ course, onClick, onDelete }: CourseCardProps) {
  const examDays = course.exam_date ? daysUntil(course.exam_date) : null;
  const completedTopics = course.topics.filter((t) => t.is_complete).length;
  const totalTopics = course.topics.length;

  return (
    <Card
      className="cursor-pointer transition-colors hover:border-primary/40 group relative overflow-hidden"
      onClick={onClick}
    >
      {/* Color accent bar */}
      <div
        className="absolute top-0 left-0 right-0 h-0.5"
        style={{ backgroundColor: course.color }}
      />

      <CardContent className="p-5 space-y-4">
        <div className="flex items-start justify-between gap-2">
          <div className="space-y-1 min-w-0">
            <h3 className="font-semibold text-sm leading-tight truncate">{course.name}</h3>
            {course.description && (
              <p className="text-xs text-muted-foreground line-clamp-2">{course.description}</p>
            )}
          </div>
          <Button
            variant="ghost"
            size="icon"
            className="h-7 w-7 opacity-0 group-hover:opacity-100 transition-opacity shrink-0"
            onClick={(e) => {
              e.stopPropagation();
              onDelete();
            }}
          >
            <Trash2 className="h-3.5 w-3.5 text-muted-foreground hover:text-destructive" />
          </Button>
        </div>

        <div className="flex items-center gap-3 text-xs text-muted-foreground">
          <div className="flex items-center gap-1">
            <BookOpen className="h-3.5 w-3.5" />
            <span>
              {completedTopics}/{totalTopics} topics
            </span>
          </div>
          <span>·</span>
          <span>{course.credit_hours} credits</span>
        </div>

        {examDays !== null && (
          <div className="flex items-center gap-2 text-xs">
            <Calendar className="h-3.5 w-3.5 text-muted-foreground" />
            <span className="text-muted-foreground">{formatDate(course.exam_date!)}</span>
            <Badge
              variant={examDays <= 3 ? "destructive" : examDays <= 7 ? "default" : "outline"}
              className="ml-auto text-xs px-1.5 py-0"
            >
              {examDays === 0 ? "Today" : `${examDays}d`}
            </Badge>
          </div>
        )}
      </CardContent>
    </Card>
  );
}
