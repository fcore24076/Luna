import { sql } from "drizzle-orm";
import { pgTable, text, varchar, bigint, timestamp, jsonb, index } from "drizzle-orm/pg-core";
import { createInsertSchema } from "drizzle-zod";
import { z } from "zod";

// Session storage table for Replit Auth
export const sessions = pgTable(
  "sessions",
  {
    sid: varchar("sid").primaryKey(),
    sess: jsonb("sess").notNull(),
    expire: timestamp("expire").notNull(),
  },
  (table) => [index("IDX_session_expire").on(table.expire)],
);

// User storage table for Replit Auth
export const users = pgTable("users", {
  id: varchar("id").primaryKey(),
  email: varchar("email").unique(),
  firstName: varchar("first_name"),
  lastName: varchar("last_name"),
  profileImageUrl: varchar("profile_image_url"),
  createdAt: timestamp("created_at").defaultNow(),
  updatedAt: timestamp("updated_at").defaultNow(),
});

// Spotify tokens per user (userId is the Replit sub claim)
export const spotifyTokens = pgTable("spotify_tokens", {
  userId: varchar("user_id").primaryKey(),
  accessToken: text("access_token").notNull(),
  refreshToken: text("refresh_token").notNull(),
  expiresAt: bigint("expires_at", { mode: "number" }).notNull(),
});

// Chat messages per user
export const chatMessages = pgTable("chat_messages", {
  id: varchar("id").primaryKey(),
  userId: varchar("user_id").notNull(),
  role: varchar("role", { length: 20 }).notNull(), // "user" or "assistant"
  content: text("content").notNull(),
  createdAt: timestamp("created_at").defaultNow(),
}, (table) => [index("IDX_chat_user").on(table.userId)]);

// User preferences for onboarding data
export const userPreferences = pgTable("user_preferences", {
  userId: varchar("user_id").primaryKey(),
  nickname: varchar("nickname"),
  favoriteGenres: text("favorite_genres").array(),
  favoriteArtists: text("favorite_artists").array(),
  musicMood: varchar("music_mood"),
  autoplayEnabled: text("autoplay_enabled").default("false"),
  setupCompleted: timestamp("setup_completed"),
  createdAt: timestamp("created_at").defaultNow(),
  updatedAt: timestamp("updated_at").defaultNow(),
});

// Google Calendar tokens per user (userId is the Replit sub claim)
export const googleCalendarTokens = pgTable("google_calendar_tokens", {
  userId: varchar("user_id").primaryKey(),
  accessToken: text("access_token").notNull(),
  refreshToken: text("refresh_token").notNull(),
  expiresAt: bigint("expires_at", { mode: "number" }).notNull(),
  email: varchar("email"),
});

// OAuth state storage for cross-domain OAuth flows
export const oauthStates = pgTable("oauth_states", {
  state: varchar("state").primaryKey(),
  userId: varchar("user_id").notNull(),
  createdAt: timestamp("created_at").defaultNow(),
});

// Memory entries - key-value pairs for Luna to remember
export const memoryEntries = pgTable("memory_entries", {
  id: varchar("id").primaryKey(),
  userId: varchar("user_id").notNull(),
  key: varchar("key", { length: 255 }).notNull(),
  value: text("value").notNull(),
  createdAt: timestamp("created_at").defaultNow(),
  updatedAt: timestamp("updated_at").defaultNow(),
}, (table) => [
  index("IDX_memory_user").on(table.userId),
  index("IDX_memory_user_key").on(table.userId, table.key),
]);

export type UpsertUser = typeof users.$inferInsert;
export type User = typeof users.$inferSelect;
export type SpotifyToken = typeof spotifyTokens.$inferSelect;
export type InsertSpotifyToken = typeof spotifyTokens.$inferInsert;
export type ChatMessage = typeof chatMessages.$inferSelect;
export type InsertChatMessage = typeof chatMessages.$inferInsert;
export type UserPreferences = typeof userPreferences.$inferSelect;
export type InsertUserPreferences = typeof userPreferences.$inferInsert;
export type GoogleCalendarToken = typeof googleCalendarTokens.$inferSelect;
export type InsertGoogleCalendarToken = typeof googleCalendarTokens.$inferInsert;
export type MemoryEntry = typeof memoryEntries.$inferSelect;
export type InsertMemoryEntry = typeof memoryEntries.$inferInsert;
