import { users, chatMessages, userPreferences, memoryEntries, type User, type UpsertUser, type ChatMessage, type InsertChatMessage, type UserPreferences, type InsertUserPreferences, type MemoryEntry, type InsertMemoryEntry } from "@shared/schema";
import { db } from "./db";
import { eq, desc, asc, and } from "drizzle-orm";

export interface IStorage {
  getUser(id: string): Promise<User | undefined>;
  upsertUser(user: UpsertUser): Promise<User>;
  getChatMessages(userId: string, limit?: number): Promise<ChatMessage[]>;
  addChatMessage(message: InsertChatMessage): Promise<ChatMessage>;
  clearChatHistory(userId: string): Promise<void>;
  getUserPreferences(userId: string): Promise<UserPreferences | undefined>;
  upsertUserPreferences(prefs: InsertUserPreferences): Promise<UserPreferences>;
  getMemoryEntries(userId: string): Promise<MemoryEntry[]>;
  addMemoryEntry(entry: InsertMemoryEntry): Promise<MemoryEntry>;
  updateMemoryEntry(id: string, value: string): Promise<MemoryEntry>;
  deleteMemoryEntry(id: string): Promise<void>;
  getMemoryEntryByKey(userId: string, key: string): Promise<MemoryEntry | undefined>;
}

export class DatabaseStorage implements IStorage {
  async getUser(id: string): Promise<User | undefined> {
    const [user] = await db.select().from(users).where(eq(users.id, id));
    return user;
  }

  async upsertUser(userData: UpsertUser): Promise<User> {
    const [user] = await db
      .insert(users)
      .values(userData)
      .onConflictDoUpdate({
        target: users.id,
        set: {
          ...userData,
          updatedAt: new Date(),
        },
      })
      .returning();
    return user;
  }

  async getChatMessages(userId: string, limit: number = 50): Promise<ChatMessage[]> {
    const messages = await db
      .select()
      .from(chatMessages)
      .where(eq(chatMessages.userId, userId))
      .orderBy(desc(chatMessages.createdAt))
      .limit(limit);
    return messages.reverse();
  }

  async addChatMessage(message: InsertChatMessage): Promise<ChatMessage> {
    const [chatMessage] = await db
      .insert(chatMessages)
      .values(message)
      .returning();
    return chatMessage;
  }

  async clearChatHistory(userId: string): Promise<void> {
    await db.delete(chatMessages).where(eq(chatMessages.userId, userId));
  }

  async getUserPreferences(userId: string): Promise<UserPreferences | undefined> {
    const [prefs] = await db.select().from(userPreferences).where(eq(userPreferences.userId, userId));
    return prefs;
  }

  async upsertUserPreferences(prefs: InsertUserPreferences): Promise<UserPreferences> {
    const [result] = await db
      .insert(userPreferences)
      .values(prefs)
      .onConflictDoUpdate({
        target: userPreferences.userId,
        set: {
          ...prefs,
          updatedAt: new Date(),
        },
      })
      .returning();
    return result;
  }

  async getMemoryEntries(userId: string): Promise<MemoryEntry[]> {
    const entries = await db
      .select()
      .from(memoryEntries)
      .where(eq(memoryEntries.userId, userId))
      .orderBy(asc(memoryEntries.key));
    return entries;
  }

  async addMemoryEntry(entry: InsertMemoryEntry): Promise<MemoryEntry> {
    const [memoryEntry] = await db
      .insert(memoryEntries)
      .values(entry)
      .returning();
    return memoryEntry;
  }

  async updateMemoryEntry(id: string, value: string): Promise<MemoryEntry> {
    const [updated] = await db
      .update(memoryEntries)
      .set({ value, updatedAt: new Date() })
      .where(eq(memoryEntries.id, id))
      .returning();
    return updated;
  }

  async deleteMemoryEntry(id: string): Promise<void> {
    await db.delete(memoryEntries).where(eq(memoryEntries.id, id));
  }

  async getMemoryEntryByKey(userId: string, key: string): Promise<MemoryEntry | undefined> {
    const [entry] = await db
      .select()
      .from(memoryEntries)
      .where(
        and(
          eq(memoryEntries.userId, userId),
          eq(memoryEntries.key, key)
        )
      );
    return entry;
  }
}

export const storage = new DatabaseStorage();
