# Spotify Now Playing App

## Overview

A multi-user Spotify "Now Playing" display application with AI-powered music assistant chatbot. Features real-time playback display, voice control, and Luna-style dark theme UI. Each authenticated user can link their own Spotify account.

## User Preferences

Preferred communication style: Simple, everyday language (German).

## System Architecture

### Authentication Flow (Two-Layer)
1. **Replit Auth**: Users first log in with Replit Auth (Google/GitHub). All authenticated users allowed.
2. **Spotify OAuth**: Each user can then link their own Spotify account. Tokens stored per-user in database.

### Frontend Architecture
- **Framework**: React 18 with TypeScript
- **Routing**: Wouter (lightweight alternative to React Router)
- **State Management**: TanStack React Query for server state and caching
- **Styling**: Tailwind CSS with CSS variables for theming
- **Component Library**: Shadcn/ui (Radix UI primitives with custom styling)
- **Build Tool**: Vite with React plugin
- **Voice Input**: Web Speech API for voice-controlled music commands

### Backend Architecture
- **Runtime**: Node.js with Express.js
- **Language**: TypeScript (ESM modules)
- **API Style**: REST endpoints under `/api/` prefix
- **AI Integration**: Groq API with Llama 3.3 70B for natural language music control
- **Development**: Vite dev server with HMR integration

### Data Storage
- **ORM**: Drizzle ORM with PostgreSQL dialect
- **Schema Location**: `shared/schema.ts` for shared type definitions
- **Tables**:
  - `sessions` - Express session storage for Replit Auth
  - `users` - User profiles from Replit Auth (id, email, name, profile image)
  - `spotifyTokens` - Per-user Spotify OAuth tokens (userId as primary key)
  - `googleCalendarTokens` - Per-user Google Calendar OAuth tokens (userId as primary key)
  - `chatMessages` - Per-user chat history (id, userId, role, content, createdAt)

### Spotify Integration
- **SDK**: `@spotify/web-api-ts-sdk` official Spotify TypeScript SDK
- **Authentication**: Direct OAuth 2.0 with per-user token storage in database
- **Token Handling**: Automatic refresh when tokens expire, stored in `spotify_tokens` table
- **Scopes**: `user-read-currently-playing`, `user-read-playback-state`, `user-read-recently-played`, `user-modify-playback-state`
- **Real-Time Updates**: WebSocket connection for instant playback state changes (replaces polling)

### Google Calendar Integration
- **Authentication**: OAuth 2.0 with per-user token storage in database
- **Token Storage**: `google_calendar_tokens` table (userId as primary key)
- **Token Handling**: Automatic refresh when tokens expire
- **Scopes**: `https://www.googleapis.com/auth/calendar.readonly`, `https://www.googleapis.com/auth/calendar.events`
- **Environment Variables**: `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`
- **Service File**: `server/googleCalendar.ts`
- **Features**:
  - View today's events
  - View upcoming events (configurable days)
  - Create new calendar events
  - Search calendar events
- **Luna AI Tools**: Calendar tools integrated for natural language commands (German)

### WebSocket System
- **Authentication**: Token-based auth via `/api/ws-token` (one-time, expires in 60s)
- **Connection**: `ws://{host}/ws?token={token}`
- **Server-Side Polling**: 2-second interval per connected user
- **Messages**: `nowPlaying` updates broadcast to all user connections
- **Refresh Trigger**: Player mutations trigger instant updates via `triggerRefreshForUser()`
- **Frontend Hook**: `useSpotifyWebSocket(enabled)` manages connection and auth

### AI Chatbot (Luna)
- **LLM**: Groq API with Llama 3.3 70B Versatile model
- **Function Calling**: Spotify control tools (play, pause, next, previous, play_song)
- **Language**: German responses
- **Voice Input**: Browser Speech Recognition API with auto-submit
- **UI**: Luna-style glass-morphism design with deep purple gradients

### Shared Code
- **Location**: `shared/` directory
- **Purpose**: Type definitions and database schema shared between client and server
- **Key Files**: 
  - `schema.ts` - Drizzle database schema
  - `types.ts` - TypeScript interfaces for API responses (NowPlayingResponse, Track, Artist, Album)

### Build System
- **Development**: `tsx` for TypeScript execution, Vite dev server
- **Production**: Custom build script using esbuild for server bundling, Vite for client
- **Output**: `dist/` directory with `index.cjs` (server) and `public/` (client assets)

## API Routes

### Authentication
- `GET /api/replit-login` - Initiate Replit Auth flow
- `GET /api/replit-callback` - Replit Auth callback
- `GET /api/replit-logout` - Logout from Replit Auth
- `GET /api/auth/replit-user` - Get current Replit user
- `GET /api/auth/status` - Check Spotify connection status
- `GET /api/login` - Initiate Spotify OAuth (requires Replit auth)
- `POST /api/logout` - Disconnect Spotify account

### Spotify
- `GET /api/now-playing` - Current playback state
- `POST /api/player/play` - Resume playback
- `POST /api/player/pause` - Pause playback
- `POST /api/player/next` - Skip to next track
- `POST /api/player/previous` - Go to previous track

### Chat
- `GET /api/chat/history` - Get user's chat history from database
- `DELETE /api/chat/history` - Clear user's chat history
- `POST /api/chat` - AI chatbot for music control and calendar management (saves messages to DB)

### Google Calendar
- `GET /api/google-calendar/status` - Check Google Calendar connection status
- `GET /api/google-calendar/connect` - Initiate Google Calendar OAuth
- `GET /api/google-calendar/callback` - Google Calendar OAuth callback
- `POST /api/google-calendar/disconnect` - Disconnect Google Calendar
- `GET /api/google-calendar/events/today` - Get today's calendar events
- `GET /api/google-calendar/events/upcoming` - Get upcoming events (query: days)
- `GET /api/google-calendar/events/search` - Search calendar events (query: q)
- `POST /api/google-calendar/events` - Create a new calendar event

## External Dependencies

### Spotify API
- **Purpose**: Fetch and control music playback
- **Authentication**: OAuth 2.0 with per-user tokens in database
- **Environment Variables**: `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET`

### Groq API
- **Purpose**: AI chatbot for natural language music control
- **Environment Variable**: `GROQ_API_KEY`

### PostgreSQL Database
- **Connection**: `DATABASE_URL` environment variable
- **ORM**: Drizzle ORM with `drizzle-kit` for migrations
- **Session Storage**: `connect-pg-simple` for Express sessions

### Replit Infrastructure
- **Auth**: Replit OpenID Connect for user authentication
- **Environment**: `SESSION_SECRET` for session encryption
- **Dev Plugins**: Cartographer and dev banner for Replit environment

## Changelog Maintenance

When making changes to this application, always update the changelog file at `client/src/lib/changelog.ts`:

### Guidelines
- **Major Features/Changes**: Add a new entry with detailed description and list of changes
- **Minor Bugfixes**: Add entry with just "Bugfix" as description
- **Version Numbering**: 
  - Major features: Increment minor version (1.1.0 -> 1.2.0)
  - Bugfixes: Increment patch version (1.2.0 -> 1.2.1)

### Entry Format
```typescript
{
  version: "X.Y.Z",
  date: "YYYY-MM-DD",
  title: "Brief Title",
  description: "Short description of what changed.",
  changes: [
    "First change...",
    "Second change...",
  ],
}
```

### What to Document
- New features and functionality
- UI/UX improvements
- API changes
- Performance improvements
- Bug fixes (can be grouped as "Bugfix" for minor ones)

## Navigation

### Hamburger Menu
The app uses a centralized hamburger menu configured in `client/src/lib/menuConfig.ts`. This menu appears on all pages and contains:
- Start (Home)
- Einstellungen (Settings)
- Was gibt's Neues? (What's New/Changelog)

### Pages
- `/` - Main app (Now Playing + Chatbot)
- `/setup` - Interview-style onboarding for new users
- `/settings` - User preferences editor
- `/whats-new` - Changelog display
