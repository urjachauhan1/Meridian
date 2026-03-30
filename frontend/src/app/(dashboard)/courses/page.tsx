/**
 * Courses list page — grid of course cards with create/edit/delete actions.
 */

"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Plus } from "lucide-react";
import { useCourses, useDeleteCourse } from "@/hooks/useCourses";
import { Header } from "@/components/layout/Header";
import { CourseCard } from "@/components/courses/CourseCard";
import { CourseForm } from "@/components/courses/CourseForm";
import { Button } from "@/components/ui/button";

export default function CoursesPage() {
  const router = useRouter();
  const { data: courses = [], isLoading } = useCourses();
  const deleteCourse = useDeleteCourse();
  const [showForm, setShowForm] = useState(false);

  return (
    <div className="flex flex-col h-full">
      <Header
        title="Courses"
        description={`${courses.length} course${courses.length !== 1 ? "s" : ""}`}
        actions={
          <Button size="sm" onClick={() => setShowForm(true)}>
            <Plus className="mr-2 h-4 w-4" />
            New course
          </Button>
        }
      />

      <div className="flex-1 p-6">
        {isLoading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
            {[1, 2, 3].map((i) => (
              <div key={i} className="h-48 rounded-lg bg-secondary animate-pulse" />
            ))}
          </div>
        ) : courses.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-64 space-y-3">
            <p className="text-muted-foreground text-sm">No courses yet</p>
            <Button onClick={() => setShowForm(true)}>Add your first course</Button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
            {courses.map((course) => (
              <CourseCard
                key={course.id}
                course={course}
                onClick={() => router.push(`/courses/${course.id}`)}
                onDelete={() => deleteCourse.mutate(course.id)}
              />
            ))}
          </div>
        )}
      </div>

      {showForm && <CourseForm onClose={() => setShowForm(false)} />}
    </div>
  );
}
