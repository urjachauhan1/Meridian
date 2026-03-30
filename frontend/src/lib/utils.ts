/**
 * Utility functions used throughout the Meridian frontend.
 */

import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";
import { format, formatDistanceToNow, differenceInDays } from "date-fns";

/**
 * Merges Tailwind CSS class names, resolving conflicts intelligently.
 * Combines clsx conditional logic with tailwind-merge deduplication.
 */
export function cn(...inputs: ClassValue[]): string {
  return twMerge(clsx(inputs));
}

/**
 * Formats minutes into a human-readable duration string.
 * @example formatDuration(90) → "1h 30m"
 */
export function formatDuration(minutes: number): string {
  if (minutes < 60) return `${minutes}m`;
  const h = Math.floor(minutes / 60);
  const m = minutes % 60;
  return m > 0 ? `${h}h ${m}m` : `${h}h`;
}

/**
 * Returns days until a future date, or null if date is in the past.
 */
export function daysUntil(dateStr: string): number | null {
  const days = differenceInDays(new Date(dateStr), new Date());
  return days >= 0 ? days : null;
}

/**
 * Formats a date string as "Jan 15, 2024".
 */
export function formatDate(dateStr: string): string {
  return format(new Date(dateStr), "MMM d, yyyy");
}

/**
 * Returns a relative time string like "2 hours ago" or "in 3 days".
 */
export function timeAgo(dateStr: string): string {
  return formatDistanceToNow(new Date(dateStr), { addSuffix: true });
}

/**
 * Converts a mastery level (0.0–1.0) to a percentage label.
 */
export function masteryLabel(level: number): string {
  if (level < 0.2) return "New";
  if (level < 0.4) return "Beginner";
  if (level < 0.6) return "Developing";
  if (level < 0.8) return "Proficient";
  return "Mastered";
}

/**
 * Returns a Tailwind color class based on difficulty (1–5).
 */
export function difficultyColor(difficulty: number): string {
  const colors = ["", "text-emerald-400", "text-green-400", "text-yellow-400", "text-orange-400", "text-red-400"];
  return colors[difficulty] ?? "text-muted-foreground";
}

/**
 * Generates a deterministic color from a string (for fallback course colors).
 */
export function stringToColor(str: string): string {
  const colors = ["#6366f1", "#f59e0b", "#10b981", "#3b82f6", "#ec4899", "#8b5cf6"];
  let hash = 0;
  for (let i = 0; i < str.length; i++) {
    hash = str.charCodeAt(i) + ((hash << 5) - hash);
  }
  return colors[Math.abs(hash) % colors.length];
}
