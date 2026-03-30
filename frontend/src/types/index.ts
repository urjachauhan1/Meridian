/**
 * Shared TypeScript types for the Meridian frontend.
 * These mirror the Pydantic schemas defined in the backend.
 */

// ─── Auth ────────────────────────────────────────────────────────────────────

export interface User {
  id: string;
  email: string;
  full_name: string;
  email_reminders_enabled: boolean;
  created_at: string;
}

export interface Token {
  access_token: string;
  token_type: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface RegisterRequest {
  email: string;
  password: string;
  full_name: string;
}

// ─── Courses & Topics ────────────────────────────────────────────────────────

export interface Topic {
  id: string;
  course_id: string;
  title: string;
  description: string | null;
  difficulty: number;
  mastery_level: number;
  is_complete: boolean;
  created_at: string;
}

export interface Course {
  id: string;
  user_id: string;
  name: string;
  description: string | null;
  color: string;
  exam_date: string | null;
  credit_hours: number;
  topics: Topic[];
  created_at: string;
  updated_at: string;
}

export interface CourseCreate {
  name: string;
  description?: string;
  color?: string;
  exam_date?: string;
  credit_hours?: number;
}

export interface TopicCreate {
  title: string;
  description?: string;
  difficulty?: number;
}

// ─── Study Sessions ──────────────────────────────────────────────────────────

export type Mood = "focused" | "distracted" | "tired" | "energized";

export interface StudySession {
  id: string;
  user_id: string;
  topic_id: string;
  started_at: string;
  ended_at: string | null;
  duration_minutes: number | null;
  notes: string | null;
  mood: Mood | null;
  created_at: string;
}

export interface SessionStats {
  total_minutes_this_week: number;
  session_count: number;
}

// ─── Flashcards ──────────────────────────────────────────────────────────────

export interface Flashcard {
  id: string;
  topic_id: string;
  front: string;
  back: string;
  ease_factor: number;
  interval_days: number;
  next_review_at: string | null;
  created_at: string;
}

export type FlashcardRating = 0 | 1 | 2 | 3;

// ─── Schedules ───────────────────────────────────────────────────────────────

export interface ScheduleSession {
  topic_id: string;
  topic_name: string;
  course_name: string;
  duration_minutes: number;
  focus_type: "new_material" | "review" | "practice" | "exam_prep";
  reasoning: string;
}

export interface ScheduleDay {
  date: string;
  day_name: string;
  total_minutes: number;
  sessions: ScheduleSession[];
}

export interface SchedulePlan {
  week_start: string;
  total_hours: number;
  days: ScheduleDay[];
  overall_reasoning: string;
}

export interface Schedule {
  id: string;
  user_id: string;
  generated_at: string;
  plan: SchedulePlan;
  is_active: boolean;
}

// ─── API Errors ──────────────────────────────────────────────────────────────

export interface APIError {
  detail: string;
}
