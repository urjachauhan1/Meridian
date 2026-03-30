/**
 * Course detail page — shows course info, topics list, and study session starter.
 */

"use client";

import { useParams } from "next/navigation";
import { ArrowLeft } from "lucide-react";
import Link from "next/link";
import { useCourse } from "@/hooks/useCourses";
import { Header } from "@/components/layout/Header";
import { TopicList } from "@/components/courses/TopicList";
import { Card, CardContent } from "@/components/ui/card";
import { formatDate, daysUntil } from "@/lib/utils";
import { Badge } from "@/components/ui/badge";

export default function CourseDetailPage() {
  const { id } = useParams<{ id: string }>();
  const { data: course, isLoading } = useCourse(id);

  if (isLoading) {
    return (
      <div className="p-6 space-y-4">
        <div className="h-8 w-48 rounded bg-secondary animate-pulse" />
        <div className="h-48 rounded-lg bg-secondary animate-pulse" />
      </div>
    );
  }

  if (!course) return <div className="p-6 text-muted-foreground">Course not found.</div>;

  const examDays = course.exam_date ? daysUntil(course.exam_date) : null;

  return (
    <div className="flex flex-col h-full">
      <Header
        title={course.name}
        description={course.description ?? undefined}
        actions={
          <Link
            href="/courses"
            className="flex items-center gap-1 text-sm text-muted-foreground hover:text-foreground"
          >
            <ArrowLeft className="h-4 w-4" />
            Back
          </Link>
        }
      />

      <div className="flex-1 p-6 space-y-6">
        {/* Course meta */}
        <div className="flex flex-wrap gap-3">
          <div className="flex items-center gap-2">
            <div className="h-3 w-3 rounded-full" style={{ backgroundColor: course.color }} />
            <span className="text-sm text-muted-foreground">{course.credit_hours} credits</span>
          </div>
          {course.exam_date && (
            <Badge variant={examDays !== null && examDays <= 7 ? "default" : "outline"}>
              Exam: {formatDate(course.exam_date)}
              {examDays !== null && ` (${examDays}d)`}
            </Badge>
          )}
        </div>

        {/* Topics */}
        <Card>
          <CardContent className="p-5">
            <TopicList course={course} />
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
