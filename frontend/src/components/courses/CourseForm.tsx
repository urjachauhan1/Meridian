/**
 * Modal form for creating a new course.
 * Uses React Hook Form + Zod validation.
 */

"use client";

import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { X } from "lucide-react";
import { useCreateCourse } from "@/hooks/useCourses";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

const COLORS = [
  "#6366f1", "#f59e0b", "#10b981", "#3b82f6",
  "#ec4899", "#8b5cf6", "#ef4444", "#14b8a6",
];

const schema = z.object({
  name: z.string().min(1, "Course name is required"),
  description: z.string().optional(),
  color: z.string(),
  exam_date: z.string().optional(),
  credit_hours: z.coerce.number().min(1).max(6),
});

type FormData = z.infer<typeof schema>;

interface CourseFormProps {
  onClose: () => void;
}

export function CourseForm({ onClose }: CourseFormProps) {
  const createCourse = useCreateCourse();
  const { register, handleSubmit, watch, setValue, formState: { errors, isSubmitting } } =
    useForm<FormData>({
      resolver: zodResolver(schema),
      defaultValues: { color: "#6366f1", credit_hours: 3 },
    });

  const selectedColor = watch("color");

  const onSubmit = async (data: FormData) => {
    await createCourse.mutateAsync(data);
    onClose();
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4">
      <div className="w-full max-w-md rounded-lg border border-border bg-card p-6 space-y-5">
        <div className="flex items-center justify-between">
          <h2 className="font-semibold">New Course</h2>
          <button onClick={onClose} className="text-muted-foreground hover:text-foreground">
            <X className="h-4 w-4" />
          </button>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-4">
          <div className="space-y-2">
            <Label>Course name</Label>
            <Input placeholder="e.g. Algorithms & Data Structures" {...register("name")} />
            {errors.name && <p className="text-xs text-destructive">{errors.name.message}</p>}
          </div>

          <div className="space-y-2">
            <Label>Description (optional)</Label>
            <Input placeholder="Brief description..." {...register("description")} />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div className="space-y-2">
              <Label>Exam date</Label>
              <Input type="date" {...register("exam_date")} />
            </div>
            <div className="space-y-2">
              <Label>Credit hours</Label>
              <Input type="number" min={1} max={6} {...register("credit_hours")} />
            </div>
          </div>

          <div className="space-y-2">
            <Label>Color</Label>
            <div className="flex gap-2 flex-wrap">
              {COLORS.map((color) => (
                <button
                  key={color}
                  type="button"
                  onClick={() => setValue("color", color)}
                  className={`h-7 w-7 rounded-full transition-all ${
                    selectedColor === color ? "ring-2 ring-offset-2 ring-offset-card ring-white scale-110" : ""
                  }`}
                  style={{ backgroundColor: color }}
                />
              ))}
            </div>
          </div>

          <div className="flex gap-2 pt-2">
            <Button type="button" variant="outline" className="flex-1" onClick={onClose}>
              Cancel
            </Button>
            <Button type="submit" className="flex-1" disabled={isSubmitting}>
              Create course
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
}
