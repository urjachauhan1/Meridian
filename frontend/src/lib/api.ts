/**
 * Axios API client configured for the Meridian backend.
 * Automatically attaches the JWT token from localStorage to all requests.
 */

import axios, { AxiosError } from "axios";
import type {
  Course,
  CourseCreate,
  Flashcard,
  FlashcardRating,
  LoginRequest,
  RegisterRequest,
  Schedule,
  SessionStats,
  StudySession,
  Token,
  Topic,
  TopicCreate,
  User,
} from "@/types";

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000";

export const apiClient = axios.create({
  baseURL: `${API_URL}/api`,
  headers: { "Content-Type": "application/json" },
});

// Attach JWT token to every request
apiClient.interceptors.request.use((config) => {
  if (typeof window !== "undefined") {
    const token = localStorage.getItem("meridian_token");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
  }
  return config;
});

// Redirect to login on 401
apiClient.interceptors.response.use(
  (res) => res,
  (error: AxiosError) => {
    if (error.response?.status === 401 && typeof window !== "undefined") {
      localStorage.removeItem("meridian_token");
      window.location.href = "/login";
    }
    return Promise.reject(error);
  }
);

// ─── Auth ─────────────────────────────────────────────────────────────────

export const authApi = {
  register: async (data: RegisterRequest): Promise<User> => {
    const res = await apiClient.post<User>("/auth/register", data);
    return res.data;
  },
  login: async (data: LoginRequest): Promise<Token> => {
    const res = await apiClient.post<Token>("/auth/login", data);
    return res.data;
  },
  me: async (): Promise<User> => {
    const res = await apiClient.get<User>("/auth/me");
    return res.data;
  },
};

// ─── Courses ──────────────────────────────────────────────────────────────

export const coursesApi = {
  list: async (): Promise<Course[]> => {
    const res = await apiClient.get<Course[]>("/courses/");
    return res.data;
  },
  get: async (id: string): Promise<Course> => {
    const res = await apiClient.get<Course>(`/courses/${id}`);
    return res.data;
  },
  create: async (data: CourseCreate): Promise<Course> => {
    const res = await apiClient.post<Course>("/courses/", data);
    return res.data;
  },
  update: async (id: string, data: Partial<CourseCreate>): Promise<Course> => {
    const res = await apiClient.patch<Course>(`/courses/${id}`, data);
    return res.data;
  },
  delete: async (id: string): Promise<void> => {
    await apiClient.delete(`/courses/${id}`);
  },
  createTopic: async (courseId: string, data: TopicCreate): Promise<Topic> => {
    const res = await apiClient.post<Topic>(`/courses/${courseId}/topics`, data);
    return res.data;
  },
  updateTopic: async (
    courseId: string,
    topicId: string,
    data: Partial<TopicCreate & { mastery_level: number; is_complete: boolean }>
  ): Promise<Topic> => {
    const res = await apiClient.patch<Topic>(`/courses/${courseId}/topics/${topicId}`, data);
    return res.data;
  },
  deleteTopic: async (courseId: string, topicId: string): Promise<void> => {
    await apiClient.delete(`/courses/${courseId}/topics/${topicId}`);
  },
};

// ─── Sessions ─────────────────────────────────────────────────────────────

export const sessionsApi = {
  list: async (): Promise<StudySession[]> => {
    const res = await apiClient.get<StudySession[]>("/sessions/");
    return res.data;
  },
  start: async (topicId: string): Promise<StudySession> => {
    const res = await apiClient.post<StudySession>("/sessions/", {
      topic_id: topicId,
      started_at: new Date().toISOString(),
    });
    return res.data;
  },
  end: async (
    sessionId: string,
    data: { mood?: string; notes?: string }
  ): Promise<StudySession> => {
    const res = await apiClient.patch<StudySession>(`/sessions/${sessionId}/end`, {
      ended_at: new Date().toISOString(),
      ...data,
    });
    return res.data;
  },
  stats: async (): Promise<SessionStats> => {
    const res = await apiClient.get<SessionStats>("/sessions/stats");
    return res.data;
  },
};

// ─── Flashcards ───────────────────────────────────────────────────────────

export const flashcardsApi = {
  due: async (): Promise<Flashcard[]> => {
    const res = await apiClient.get<Flashcard[]>("/flashcards/due");
    return res.data;
  },
  byTopic: async (topicId: string): Promise<Flashcard[]> => {
    const res = await apiClient.get<Flashcard[]>(`/flashcards/topic/${topicId}`);
    return res.data;
  },
  create: async (data: { topic_id: string; front: string; back: string }): Promise<Flashcard> => {
    const res = await apiClient.post<Flashcard>("/flashcards/", data);
    return res.data;
  },
  review: async (cardId: string, rating: FlashcardRating): Promise<Flashcard> => {
    const res = await apiClient.post<Flashcard>(`/flashcards/${cardId}/review`, { rating });
    return res.data;
  },
  delete: async (cardId: string): Promise<void> => {
    await apiClient.delete(`/flashcards/${cardId}`);
  },
  generateFromNotes: async (data: {
    topic_id: string;
    notes: string;
    max_cards?: number;
  }): Promise<Flashcard[]> => {
    const res = await apiClient.post<Flashcard[]>("/ai/generate-flashcards", data);
    return res.data;
  },
};

// ─── Schedule ─────────────────────────────────────────────────────────────

export const scheduleApi = {
  active: async (): Promise<Schedule | null> => {
    const res = await apiClient.get<Schedule | null>("/schedule/active");
    return res.data;
  },
  generate: async (data: {
    available_hours_per_day: Record<string, number>;
    week_start_date: string;
  }): Promise<Schedule> => {
    const res = await apiClient.post<Schedule>("/schedule/generate", data);
    return res.data;
  },
};
