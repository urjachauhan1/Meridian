/**
 * A preview of stacked flashcards showing the upcoming review queue.
 */

import type { Flashcard } from "@/types";

interface FlashcardDeckProps {
  cards: Flashcard[];
}

export function FlashcardDeck({ cards }: FlashcardDeckProps) {
  return (
    <div className="relative h-20">
      {cards.slice(0, 3).map((card, i) => (
        <div
          key={card.id}
          className="absolute w-full rounded-lg border border-border bg-card px-4 py-3 text-sm"
          style={{
            top: `${i * 6}px`,
            left: `${i * 2}px`,
            right: `${i * 2}px`,
            zIndex: 3 - i,
            opacity: 1 - i * 0.2,
          }}
        >
          <p className="truncate text-muted-foreground">{card.front}</p>
        </div>
      ))}
    </div>
  );
}
