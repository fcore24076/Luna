import { db } from "./db";
import { googleCalendarTokens } from "@shared/schema";
import { eq } from "drizzle-orm";

const GOOGLE_CLIENT_ID = process.env.GOOGLE_CLIENT_ID!;
const GOOGLE_CLIENT_SECRET = process.env.GOOGLE_CLIENT_SECRET!;
const SCOPES = [
  "https://www.googleapis.com/auth/calendar.readonly",
  "https://www.googleapis.com/auth/calendar.events",
  "https://www.googleapis.com/auth/userinfo.email",
];

export function getGoogleCalendarAuthUrl(host: string, state: string): string {
  // Use a fixed production URL for OAuth to avoid redirect_uri_mismatch
  // This ensures consistent redirect URI regardless of which URL the user accesses the app from
  const productionHost = "spotify-announcer--pankhurl.replit.app";
  const redirectUri = `https://${productionHost}/api/google-calendar/callback`;
  
  console.log("Google Calendar OAuth - Original Host:", host);
  console.log("Google Calendar OAuth - Redirect URI:", redirectUri);
  
  const params = new URLSearchParams({
    client_id: GOOGLE_CLIENT_ID,
    redirect_uri: redirectUri,
    response_type: "code",
    scope: SCOPES.join(" "),
    access_type: "offline",
    prompt: "consent",
    state,
  });
  
  return `https://accounts.google.com/o/oauth2/v2/auth?${params.toString()}`;
}

export async function exchangeGoogleCodeForToken(
  code: string,
  host: string,
  userId: string
): Promise<{ email: string }> {
  // Must use the same fixed production URL as in getGoogleCalendarAuthUrl
  const productionHost = "spotify-announcer--pankhurl.replit.app";
  const redirectUri = `https://${productionHost}/api/google-calendar/callback`;
  
  const tokenResponse = await fetch("https://oauth2.googleapis.com/token", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded" },
    body: new URLSearchParams({
      client_id: GOOGLE_CLIENT_ID,
      client_secret: GOOGLE_CLIENT_SECRET,
      code,
      grant_type: "authorization_code",
      redirect_uri: redirectUri,
    }),
  });
  
  if (!tokenResponse.ok) {
    const error = await tokenResponse.text();
    throw new Error(`Failed to exchange code: ${error}`);
  }
  
  const tokens = await tokenResponse.json();
  
  // Get user email from Google
  const userInfoResponse = await fetch(
    "https://www.googleapis.com/oauth2/v2/userinfo",
    {
      headers: { Authorization: `Bearer ${tokens.access_token}` },
    }
  );
  
  const userInfo = await userInfoResponse.json();
  const email = userInfo.email || null;
  
  // Store tokens in database
  await db
    .insert(googleCalendarTokens)
    .values({
      userId,
      accessToken: tokens.access_token,
      refreshToken: tokens.refresh_token,
      expiresAt: Date.now() + tokens.expires_in * 1000,
      email,
    })
    .onConflictDoUpdate({
      target: googleCalendarTokens.userId,
      set: {
        accessToken: tokens.access_token,
        refreshToken: tokens.refresh_token,
        expiresAt: Date.now() + tokens.expires_in * 1000,
        email,
      },
    });
  
  return { email };
}

export async function getGoogleCalendarToken(userId: string): Promise<string | null> {
  const [token] = await db
    .select()
    .from(googleCalendarTokens)
    .where(eq(googleCalendarTokens.userId, userId));
  
  if (!token) return null;
  
  // Check if token is expired (with 5 minute buffer)
  if (Date.now() > token.expiresAt - 5 * 60 * 1000) {
    // Refresh the token
    const refreshResponse = await fetch("https://oauth2.googleapis.com/token", {
      method: "POST",
      headers: { "Content-Type": "application/x-www-form-urlencoded" },
      body: new URLSearchParams({
        client_id: GOOGLE_CLIENT_ID,
        client_secret: GOOGLE_CLIENT_SECRET,
        refresh_token: token.refreshToken,
        grant_type: "refresh_token",
      }),
    });
    
    if (!refreshResponse.ok) {
      // Token refresh failed, remove from database
      await db.delete(googleCalendarTokens).where(eq(googleCalendarTokens.userId, userId));
      return null;
    }
    
    const newTokens = await refreshResponse.json();
    
    // Update tokens in database
    await db
      .update(googleCalendarTokens)
      .set({
        accessToken: newTokens.access_token,
        expiresAt: Date.now() + newTokens.expires_in * 1000,
      })
      .where(eq(googleCalendarTokens.userId, userId));
    
    return newTokens.access_token;
  }
  
  return token.accessToken;
}

export async function isGoogleCalendarConnected(userId: string): Promise<boolean> {
  const [token] = await db
    .select()
    .from(googleCalendarTokens)
    .where(eq(googleCalendarTokens.userId, userId));
  
  return !!token;
}

export async function getGoogleCalendarStatus(userId: string): Promise<{ connected: boolean; email: string | null }> {
  const [token] = await db
    .select()
    .from(googleCalendarTokens)
    .where(eq(googleCalendarTokens.userId, userId));
  
  if (!token) {
    return { connected: false, email: null };
  }
  
  return { connected: true, email: token.email };
}

export async function disconnectGoogleCalendar(userId: string): Promise<void> {
  const [token] = await db
    .select()
    .from(googleCalendarTokens)
    .where(eq(googleCalendarTokens.userId, userId));
  
  if (token) {
    // Revoke the token
    try {
      await fetch(`https://oauth2.googleapis.com/revoke?token=${token.accessToken}`, {
        method: "POST",
      });
    } catch (error) {
      console.error("Failed to revoke Google token:", error);
    }
    
    // Delete from database
    await db.delete(googleCalendarTokens).where(eq(googleCalendarTokens.userId, userId));
  }
}

// Calendar API Functions

export interface CalendarEvent {
  id: string;
  summary: string;
  description?: string;
  start: { dateTime?: string; date?: string };
  end: { dateTime?: string; date?: string };
  location?: string;
  htmlLink?: string;
}

export async function listCalendarEvents(
  userId: string,
  options: {
    timeMin?: string;
    timeMax?: string;
    maxResults?: number;
    query?: string;
  } = {}
): Promise<CalendarEvent[]> {
  const accessToken = await getGoogleCalendarToken(userId);
  if (!accessToken) {
    throw new Error("Google Calendar not connected");
  }
  
  const params = new URLSearchParams({
    maxResults: String(options.maxResults || 10),
    orderBy: "startTime",
    singleEvents: "true",
    timeMin: options.timeMin || new Date().toISOString(),
  });
  
  if (options.timeMax) {
    params.set("timeMax", options.timeMax);
  }
  
  if (options.query) {
    params.set("q", options.query);
  }
  
  const response = await fetch(
    `https://www.googleapis.com/calendar/v3/calendars/primary/events?${params.toString()}`,
    {
      headers: { Authorization: `Bearer ${accessToken}` },
    }
  );
  
  if (!response.ok) {
    const error = await response.text();
    throw new Error(`Failed to fetch calendar events: ${error}`);
  }
  
  const data = await response.json();
  return data.items || [];
}

export interface CreateEventParams {
  summary: string;
  description?: string;
  location?: string;
  startDateTime: string;
  endDateTime: string;
  attendees?: string[];
}

export async function createCalendarEvent(
  userId: string,
  params: CreateEventParams
): Promise<CalendarEvent> {
  const accessToken = await getGoogleCalendarToken(userId);
  if (!accessToken) {
    throw new Error("Google Calendar not connected");
  }
  
  const event: any = {
    summary: params.summary,
    start: { dateTime: params.startDateTime, timeZone: "Europe/Berlin" },
    end: { dateTime: params.endDateTime, timeZone: "Europe/Berlin" },
  };
  
  if (params.description) {
    event.description = params.description;
  }
  
  if (params.location) {
    event.location = params.location;
  }
  
  if (params.attendees && params.attendees.length > 0) {
    event.attendees = params.attendees.map((email) => ({ email }));
  }
  
  const response = await fetch(
    "https://www.googleapis.com/calendar/v3/calendars/primary/events",
    {
      method: "POST",
      headers: {
        Authorization: `Bearer ${accessToken}`,
        "Content-Type": "application/json",
      },
      body: JSON.stringify(event),
    }
  );
  
  if (!response.ok) {
    const error = await response.text();
    throw new Error(`Failed to create calendar event: ${error}`);
  }
  
  return response.json();
}

export async function getTodayEvents(userId: string): Promise<CalendarEvent[]> {
  const now = new Date();
  const startOfDay = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  const endOfDay = new Date(now.getFullYear(), now.getMonth(), now.getDate() + 1);
  
  return listCalendarEvents(userId, {
    timeMin: startOfDay.toISOString(),
    timeMax: endOfDay.toISOString(),
    maxResults: 20,
  });
}

export async function getUpcomingEvents(userId: string, days: number = 7): Promise<CalendarEvent[]> {
  const now = new Date();
  const endDate = new Date(now.getTime() + days * 24 * 60 * 60 * 1000);
  
  return listCalendarEvents(userId, {
    timeMin: now.toISOString(),
    timeMax: endDate.toISOString(),
    maxResults: 50,
  });
}
