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
