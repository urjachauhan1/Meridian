/**
 * Topic list with add/complete/delete actions for a course detail page.
 */

"use client";

import { useState } from "react";
import { Check, Plus, Trash2 } from "lucide-react";
import { useCreateTopic, useUpdateTopic } from "@/hooks/useCourses";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Progress } from "@/components/ui/progress";
import { Badge } from "@/components/ui/badge";
import type { Course, Topic } from "@/types";
import { cn, difficultyColor } from "@/lib/utils";
import { coursesApi } from "@/lib/api";
import { useQueryClient } from "@tanstack/react-query";

interface TopicListProps {
  course: Course;
}

const DIFFICULTY_LABELS = ["", "Easy", "Easy-Med", "Medium", "Hard", "Very Hard"];

export function TopicList({ course }: TopicListProps) {
  const [showAdd, setShowAdd] = useState(false);
  const [newTopicTitle, setNewTopicTitle] = useState("");
  const [newDifficulty, setNewDifficulty] = useState(3);
  const createTopic = useCreateTopic();
  const updateTopic = useUpdateTopic();
  const qc = useQueryClient();

  const handleAdd = async () => {
    if (!newTopicTitle.trim()) return;
    await createTopic.mutateAsync({
      courseId: course.id,
      data: { title: newTopicTitle.trim(), difficulty: newDifficulty },
    });
    setNewTopicTitle("");
    setShowAdd(false);
  };

  const handleToggleComplete = async (topic: Topic) => {
    await updateTopic.mutateAsync({
      courseId: course.id,
      topicId: topic.id,
      data: { is_complete: !topic.is_complete },
    });
  };

  const handleDelete = async (topicId: string) => {
    await coursesApi.deleteTopic(course.id, topicId);
    qc.invalidateQueries({ queryKey: ["courses"] });
  };

  return (
    <div className="space-y-3">
      <div className="flex items-center justify-between">
        <p className="text-sm font-medium text-muted-foreground uppercase tracking-wide">
          Topics ({course.topics.length})
        </p>
        <Button variant="ghost" size="sm" onClick={() => setShowAdd(true)}>
          <Plus className="h-4 w-4 mr-1" /> Add topic
        </Button>
      </div>

      {/* Add topic inline form */}
      {showAdd && (
        <div className="flex gap-2 p-3 rounded-md border border-border bg-card">
          <Input
            placeholder="Topic title..."
            value={newTopicTitle}
            onChange={(e) => setNewTopicTitle(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && handleAdd()}
            className="flex-1"
            autoFocus
          />
          <select
            value={newDifficulty}
            onChange={(e) => setNewDifficulty(Number(e.target.value))}
            className="h-10 rounded-md border border-input bg-input px-2 text-sm"
          >
            {[1, 2, 3, 4, 5].map((d) => (
              <option key={d} value={d}>{DIFFICULTY_LABELS[d]}</option>
            ))}
          </select>
          <Button size="sm" onClick={handleAdd}>Add</Button>
          <Button size="sm" variant="ghost" onClick={() => setShowAdd(false)}>Cancel</Button>
        </div>
      )}

      {/* Topic items */}
      <div className="space-y-2">
        {course.topics.map((topic) => (
          <div
            key={topic.id}
            className={cn(
              "group flex items-center gap-3 p-3 rounded-md border border-border bg-card/50 transition-opacity",
              topic.is_complete && "opacity-60"
            )}
          >
            <button
              onClick={() => handleToggleComplete(topic)}
              className={cn(
                "h-5 w-5 rounded-full border-2 flex items-center justify-center transition-colors shrink-0",
                topic.is_complete
                  ? "bg-primary border-primary"
                  : "border-muted-foreground hover:border-primary"
              )}
            >
              {topic.is_complete && <Check className="h-3 w-3 text-primary-foreground" />}
            </button>

            <div className="flex-1 min-w-0 space-y-1">
              <div className="flex items-center gap-2">
                <span className={cn("text-sm font-medium", topic.is_complete && "line-through")}>
                  {topic.title}
                </span>
                <Badge variant="outline" className={cn("text-xs", difficultyColor(topic.difficulty))}>
                  {DIFFICULTY_LABELS[topic.difficulty]}
                </Badge>
              </div>
              <Progress value={topic.mastery_level * 100} className="h-1" />
            </div>

            <button
              onClick={() => handleDelete(topic.id)}
              className="opacity-0 group-hover:opacity-100 transition-opacity"
            >
              <Trash2 className="h-4 w-4 text-muted-foreground hover:text-destructive" />
            </button>
          </div>
        ))}

        {course.topics.length === 0 && (
          <p className="text-sm text-muted-foreground text-center py-8">
            No topics yet — add your first topic above.
          </p>
        )}
      </div>
    </div>
  );
}
