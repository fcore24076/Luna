import { drizzle } from "drizzle-orm/node-postgres";
import pg from "pg";

if (!process.env.DATABASE_URL) {
  throw new Error("DATABASE_URL is not set");
}

const pool = new pg.Pool({
  connectionString: process.env.DATABASE_URL,
});

export const db = drizzle(pool);

// Initialize database schema on startup
export async function initializeDatabase() {
  let client;
  try {
    client = await Promise.race([
      pool.connect(),
      new Promise((_, reject) =>
        setTimeout(() => reject(new Error("Database connection timeout")), 10000)
      ),
    ]) as any;

    try {
      // Create sessions table if it doesn't exist
      await client.query(`
        CREATE TABLE IF NOT EXISTS sessions (
          sid varchar PRIMARY KEY,
          sess jsonb NOT NULL,
          expire timestamp NOT NULL
        );
      `);

      // Create index on expire column
      await client.query(`
        CREATE INDEX IF NOT EXISTS IDX_session_expire ON sessions (expire);
      `);

      // Create users table if it doesn't exist
      await client.query(`
        CREATE TABLE IF NOT EXISTS users (
          id varchar PRIMARY KEY,
          email varchar UNIQUE,
          first_name varchar,
          last_name varchar,
          profile_image_url varchar,
          created_at timestamp DEFAULT now(),
          updated_at timestamp DEFAULT now()
        );
      `);

      // Create spotify_tokens table if it doesn't exist
      await client.query(`
        CREATE TABLE IF NOT EXISTS spotify_tokens (
          user_id varchar PRIMARY KEY,
          access_token text NOT NULL,
          refresh_token text NOT NULL,
          expires_at bigint NOT NULL
        );
      `);

      // Create chat_messages table if it doesn't exist
      await client.query(`
        CREATE TABLE IF NOT EXISTS chat_messages (
          id varchar PRIMARY KEY,
          user_id varchar NOT NULL,
          role varchar(20) NOT NULL,
          content text NOT NULL,
          created_at timestamp DEFAULT now()
        );
      `);

      // Create index on user_id for chat_messages
      await client.query(`
        CREATE INDEX IF NOT EXISTS IDX_chat_user ON chat_messages (user_id);
      `);

      // Create user_preferences table if it doesn't exist
      await client.query(`
        CREATE TABLE IF NOT EXISTS user_preferences (
          user_id varchar PRIMARY KEY,
          nickname varchar,
          favorite_genres text[],
          favorite_artists text[],
          music_mood varchar,
          autoplay_enabled text DEFAULT 'false',
          setup_completed timestamp,
          created_at timestamp DEFAULT now(),
          updated_at timestamp DEFAULT now()
        );
      `);

      // Create google_calendar_tokens table if it doesn't exist
      await client.query(`
        CREATE TABLE IF NOT EXISTS google_calendar_tokens (
          user_id varchar PRIMARY KEY,
          access_token text NOT NULL,
          refresh_token text NOT NULL,
          expires_at bigint NOT NULL,
          email varchar
        );
      `);

      // Create oauth_states table if it doesn't exist
      await client.query(`
        CREATE TABLE IF NOT EXISTS oauth_states (
          state varchar PRIMARY KEY,
          user_id varchar NOT NULL,
          created_at timestamp DEFAULT now()
        );
      `);

      // Create memory_entries table if it doesn't exist
      await client.query(`
        CREATE TABLE IF NOT EXISTS memory_entries (
          id varchar PRIMARY KEY,
          user_id varchar NOT NULL,
          key varchar(255) NOT NULL,
          value text NOT NULL,
          created_at timestamp DEFAULT now(),
          updated_at timestamp DEFAULT now()
        );
      `);

      // Create indexes on memory_entries
      await client.query(`
        CREATE INDEX IF NOT EXISTS IDX_memory_user ON memory_entries (user_id);
      `);

      await client.query(`
        CREATE INDEX IF NOT EXISTS IDX_memory_user_key ON memory_entries (user_id, key);
      `);

      console.log("Database schema initialized successfully");
    } finally {
      client.release();
    }
  } catch (error) {
    console.error("Failed to initialize database schema:", error);
    // Don't throw - allow app to continue even if schema init fails
    // The queries will fail later if tables don't exist, which is acceptable
  }
}
