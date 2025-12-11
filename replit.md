# Spotify Now Playing App

## Overview

A real-time Spotify "Now Playing" display application that shows the currently playing track from a connected Spotify account. The app features a clean, minimal interface inspired by Spotify's design language, with album artwork as the primary visual element and real-time playback status updates.

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Frontend Architecture
- **Framework**: React 18 with TypeScript
- **Routing**: Wouter (lightweight alternative to React Router)
- **State Management**: TanStack React Query for server state and caching
- **Styling**: Tailwind CSS with CSS variables for theming
- **Component Library**: Shadcn/ui (Radix UI primitives with custom styling)
- **Build Tool**: Vite with React plugin

The frontend follows a simple page-based structure with the main "Now Playing" display on the home route. Components are organized into reusable UI primitives (`client/src/components/ui/`) following the Shadcn pattern.

### Backend Architecture
- **Runtime**: Node.js with Express.js
- **Language**: TypeScript (ESM modules)
- **API Style**: REST endpoints under `/api/` prefix
- **Development**: Vite dev server with HMR integration

The server uses a minimal Express setup with JSON body parsing and request logging. Routes are registered through a centralized `registerRoutes` function.

### Data Storage
- **ORM**: Drizzle ORM with PostgreSQL dialect
- **Schema Location**: `shared/schema.ts` for shared type definitions
- **Current Storage**: In-memory storage implementation (`MemStorage` class) for development
- **Database Ready**: Drizzle config points to `DATABASE_URL` environment variable for PostgreSQL

The schema currently defines a basic users table, though the main functionality relies on the Spotify API rather than local storage.

### Spotify Integration
- **SDK**: `@spotify/web-api-ts-sdk` official Spotify TypeScript SDK
- **Authentication**: Replit Connectors integration for OAuth token management
- **Token Handling**: Tokens are fetched fresh on each API call (no caching to handle expiration)
- **Endpoint**: `/api/now-playing` returns current playback state

The Spotify client retrieves access tokens through Replit's connector infrastructure, which handles OAuth refresh automatically.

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

## External Dependencies

### Spotify API
- **Purpose**: Fetch currently playing track information
- **Authentication**: OAuth 2.0 via Replit Connectors
- **Required Scopes**: `user-read-currently-playing`, `user-read-playback-state`
- **Connection**: Managed through Replit's connector system (requires `REPLIT_CONNECTORS_HOSTNAME` and identity tokens)

### PostgreSQL Database
- **Connection**: `DATABASE_URL` environment variable
- **ORM**: Drizzle ORM with `drizzle-kit` for migrations
- **Session Storage**: `connect-pg-simple` available for session persistence

### Replit Infrastructure
- **Connectors**: Spotify OAuth token management
- **Identity**: `REPL_IDENTITY` or `WEB_REPL_RENEWAL` tokens for API authentication
- **Dev Plugins**: Cartographer and dev banner for Replit environment