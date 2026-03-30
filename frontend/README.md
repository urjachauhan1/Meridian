# Meridian Frontend

Next.js 14 (App Router) frontend for the Meridian AI Study Planner.

## Stack

- **Next.js 14** with App Router
- **TypeScript** (strict mode)
- **Tailwind CSS** with custom dark theme
- **TanStack Query v5** for data fetching and caching
- **React Hook Form + Zod** for form validation
- **Recharts** for data visualizations
- **Radix UI** primitives

## Local Setup

```bash
npm install
cp .env.local.example .env.local
npm run dev
```

Visit http://localhost:3000

## Pages

| Route | Description |
|---|---|
| `/login` | Email/password login |
| `/register` | Account creation |
| `/dashboard` | Stats overview, streak chart, upcoming tasks |
| `/courses` | Course list with add/delete |
| `/courses/[id]` | Course detail with topic management |
| `/flashcards` | Review due cards, generate from notes |
| `/schedule` | AI schedule generator, weekly calendar |
| `/progress` | Study time charts, streak, course distribution |

## Component Architecture

```
components/
├── ui/          # Base components (Button, Input, Card, etc.)
├── layout/      # Sidebar, Header
├── dashboard/   # StatsCard, StudyStreakChart, UpcomingTasks
├── courses/     # CourseCard, CourseForm, TopicList
├── flashcards/  # FlashcardReview (3D flip), FlashcardDeck
└── schedule/    # WeeklyCalendar
```

## Environment Variables

| Variable | Description |
|---|---|
| `NEXT_PUBLIC_API_URL` | Backend API base URL |
