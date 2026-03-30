/**
 * Flashcards page — review due cards and generate new ones from notes.
 */

"use client";

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { flashcardsApi } from "@/lib/api";
import { useCourses } from "@/hooks/useCourses";
import { Header } from "@/components/layout/Header";
import { FlashcardReview } from "@/components/flashcards/FlashcardReview";
import { FlashcardDeck } from "@/components/flashcards/FlashcardDeck";
import { Button } from "@/components/ui/button";
import { CreditCard, Sparkles } from "lucide-react";
import type { FlashcardRating } from "@/types";

export default function FlashcardsPage() {
  const qc = useQueryClient();
  const { data: dueCards = [], isLoading } = useQuery({
    queryKey: ["flashcards", "due"],
    queryFn: flashcardsApi.due,
  });
  const { data: courses = [] } = useCourses();

  const [reviewMode, setReviewMode] = useState(false);
  const [currentIndex, setCurrentIndex] = useState(0);

  const reviewCard = useMutation({
    mutationFn: ({ cardId, rating }: { cardId: string; rating: FlashcardRating }) =>
      flashcardsApi.review(cardId, rating),
    onSuccess: () => {
      qc.invalidateQueries({ queryKey: ["flashcards", "due"] });
    },
  });

  const handleRate = async (rating: FlashcardRating) => {
    const card = dueCards[currentIndex];
    if (!card) return;
    await reviewCard.mutateAsync({ cardId: card.id, rating });
    if (currentIndex < dueCards.length - 1) {
      setCurrentIndex((i) => i + 1);
    } else {
      setReviewMode(false);
      setCurrentIndex(0);
    }
  };

  if (reviewMode && dueCards.length > 0) {
    return (
      <div className="flex flex-col h-full">
        <Header
          title="Review"
          description={`${currentIndex + 1} / ${dueCards.length}`}
          actions={
            <Button variant="ghost" size="sm" onClick={() => { setReviewMode(false); setCurrentIndex(0); }}>
              Exit review
            </Button>
          }
        />
        <div className="flex-1 flex items-center justify-center p-6">
          <FlashcardReview
            card={dueCards[currentIndex]}
            onRate={handleRate}
            isLoading={reviewCard.isPending}
          />
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-full">
      <Header
        title="Flashcards"
        description={`${dueCards.length} due for review`}
        actions={
          dueCards.length > 0 ? (
            <Button size="sm" onClick={() => setReviewMode(true)}>
              <CreditCard className="mr-2 h-4 w-4" />
              Start review
            </Button>
          ) : undefined
        }
      />

      <div className="flex-1 p-6 space-y-6">
        {isLoading ? (
          <div className="h-32 rounded-lg bg-secondary animate-pulse" />
        ) : dueCards.length === 0 ? (
          <div className="flex flex-col items-center justify-center h-48 space-y-2">
            <CreditCard className="h-10 w-10 text-muted-foreground" />
            <p className="text-sm text-muted-foreground">No cards due — check back tomorrow.</p>
          </div>
        ) : (
          <div className="space-y-2">
            <p className="text-sm font-medium">{dueCards.length} cards due today</p>
            <FlashcardDeck cards={dueCards.slice(0, 5)} />
          </div>
        )}

        {/* Generate from notes section */}
        <GenerateFromNotes courses={courses} />
      </div>
    </div>
  );
}

function GenerateFromNotes({ courses }: { courses: ReturnType<typeof useCourses>["data"] }) {
  const qc = useQueryClient();
  const [topicId, setTopicId] = useState("");
  const [notes, setNotes] = useState("");
  const [generated, setGenerated] = useState(0);

  const generate = useMutation({
    mutationFn: () =>
      flashcardsApi.generateFromNotes({ topic_id: topicId, notes, max_cards: 15 }),
    onSuccess: (cards) => {
      setGenerated(cards.length);
      setNotes("");
      qc.invalidateQueries({ queryKey: ["flashcards"] });
    },
  });

  const allTopics = (courses ?? []).flatMap((c) =>
    c.topics.map((t) => ({ ...t, courseName: c.name }))
  );

  return (
    <div className="rounded-lg border border-border bg-card p-5 space-y-4">
      <div className="flex items-center gap-2">
        <Sparkles className="h-4 w-4 text-primary" />
        <h3 className="text-sm font-semibold">Generate flashcards from notes</h3>
      </div>

      <div className="space-y-3">
        <select
          value={topicId}
          onChange={(e) => setTopicId(e.target.value)}
          className="w-full h-10 rounded-md border border-input bg-input px-3 text-sm"
        >
          <option value="">Select a topic...</option>
          {allTopics.map((t) => (
            <option key={t.id} value={t.id}>
              {t.courseName} — {t.title}
            </option>
          ))}
        </select>

        <textarea
          value={notes}
          onChange={(e) => setNotes(e.target.value)}
          placeholder="Paste your study notes here and AI will extract key flashcard concepts..."
          className="w-full min-h-[120px] rounded-md border border-input bg-input px-3 py-2 text-sm resize-none focus:outline-none focus:ring-2 focus:ring-ring"
        />

        <div className="flex items-center gap-3">
          <Button
            onClick={() => generate.mutate()}
            disabled={!topicId || notes.length < 10 || generate.isPending}
            size="sm"
          >
            {generate.isPending ? "Generating..." : "Generate cards"}
          </Button>
          {generated > 0 && (
            <p className="text-xs text-muted-foreground">
              Created {generated} new flashcards
            </p>
          )}
        </div>
      </div>
    </div>
  );
}
