/**
 * Single flashcard review component with 3D flip animation.
 * Shows front, flips to reveal back, then shows rating buttons.
 *
 * @param card - Flashcard to review
 * @param onRate - Called with rating (0=Again, 1=Hard, 2=Good, 3=Easy)
 * @param isLoading - Whether rating submission is in progress
 */

"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import type { Flashcard, FlashcardRating } from "@/types";
import { cn } from "@/lib/utils";

interface FlashcardReviewProps {
  card: Flashcard;
  onRate: (rating: FlashcardRating) => void;
  isLoading?: boolean;
}

const RATINGS: Array<{ value: FlashcardRating; label: string; description: string; className: string }> = [
  { value: 0, label: "Again", description: "Complete blank", className: "border-red-500/40 text-red-400 hover:bg-red-500/10" },
  { value: 1, label: "Hard", description: "Very difficult", className: "border-orange-500/40 text-orange-400 hover:bg-orange-500/10" },
  { value: 2, label: "Good", description: "Correct effort", className: "border-blue-500/40 text-blue-400 hover:bg-blue-500/10" },
  { value: 3, label: "Easy", description: "Perfect recall", className: "border-emerald-500/40 text-emerald-400 hover:bg-emerald-500/10" },
];

export function FlashcardReview({ card, onRate, isLoading }: FlashcardReviewProps) {
  const [flipped, setFlipped] = useState(false);

  const handleFlip = () => setFlipped(true);

  const handleRate = (rating: FlashcardRating) => {
    setFlipped(false);
    onRate(rating);
  };

  return (
    <div className="w-full max-w-lg space-y-6">
      {/* Card */}
      <div
        className="perspective-1000 cursor-pointer"
        onClick={!flipped ? handleFlip : undefined}
      >
        <div
          className={cn(
            "relative h-56 transform-style-3d transition-transform duration-500",
            flipped && "rotate-y-180"
          )}
        >
          {/* Front */}
          <div className="absolute inset-0 backface-hidden rounded-xl border border-border bg-card flex flex-col items-center justify-center p-8 text-center">
            <p className="text-xs text-muted-foreground uppercase tracking-widest mb-4">Question</p>
            <p className="text-lg font-medium leading-relaxed">{card.front}</p>
            {!flipped && (
              <p className="absolute bottom-4 text-xs text-muted-foreground">Tap to reveal</p>
            )}
          </div>

          {/* Back */}
          <div className="absolute inset-0 backface-hidden rotate-y-180 rounded-xl border border-primary/30 bg-primary/5 flex flex-col items-center justify-center p-8 text-center">
            <p className="text-xs text-primary uppercase tracking-widest mb-4">Answer</p>
            <p className="text-base leading-relaxed">{card.back}</p>
          </div>
        </div>
      </div>

      {/* Rating buttons — shown only after flip */}
      {flipped && (
        <div className="grid grid-cols-4 gap-2 animate-in fade-in duration-300">
          {RATINGS.map(({ value, label, description, className }) => (
            <button
              key={value}
              onClick={() => handleRate(value)}
              disabled={isLoading}
              className={cn(
                "flex flex-col items-center gap-1 p-3 rounded-lg border text-center transition-colors disabled:opacity-50",
                className
              )}
            >
              <span className="text-sm font-semibold">{label}</span>
              <span className="text-xs opacity-70">{description}</span>
            </button>
          ))}
        </div>
      )}

      {!flipped && (
        <Button className="w-full" variant="outline" onClick={handleFlip}>
          Show answer
        </Button>
      )}
    </div>
  );
}
