/**
 * TanStack Query hooks for course and topic data management.
 */

import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { coursesApi } from "@/lib/api";
import type { CourseCreate, TopicCreate } from "@/types";
import { toast } from "@/hooks/use-toast";

export function useCourses() {
  return useQuery({
    queryKey: ["courses"],
    queryFn: coursesApi.list,
  });
}

export function useCourse(id: string) {
  return useQuery({
    queryKey: ["courses", id],
    queryFn: () => coursesApi.get(id),
    enabled: !!id,
  });
}

export function useCreateCourse() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (data: CourseCreate) => coursesApi.create(data),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["courses"] });
      toast({ title: "Course created" });
    },
    onError: () => toast({ title: "Failed to create course", variant: "destructive" }),
  });
}

export function useUpdateCourse() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ id, data }: { id: string; data: Partial<CourseCreate> }) =>
      coursesApi.update(id, data),
    onSuccess: (_, { id }) => {
      qc.invalidateQueries({ queryKey: ["courses"] });
      qc.invalidateQueries({ queryKey: ["courses", id] });
    },
  });
}

export function useDeleteCourse() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => coursesApi.delete(id),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["courses"] });
      toast({ title: "Course deleted" });
    },
  });
}

export function useCreateTopic() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({ courseId, data }: { courseId: string; data: TopicCreate }) =>
      coursesApi.createTopic(courseId, data),
    onSuccess: (_, { courseId }) => {
      qc.invalidateQueries({ queryKey: ["courses"] });
      qc.invalidateQueries({ queryKey: ["courses", courseId] });
    },
  });
}

export function useUpdateTopic() {
  const qc = useQueryClient();
  return useMutation({
    mutationFn: ({
      courseId,
      topicId,
      data,
    }: {
      courseId: string;
      topicId: string;
      data: Partial<TopicCreate & { mastery_level: number; is_complete: boolean }>;
    }) => coursesApi.updateTopic(courseId, topicId, data),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["courses"] }),
  });
}
