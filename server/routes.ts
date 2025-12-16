import type { Express, Request, Response, NextFunction } from "express";
import { createServer, type Server } from "http";
import { randomBytes } from "crypto";
import { WebSocketServer, WebSocket } from "ws";
import { storage } from "./storage";
import { getSpotifyClient, getAuthUrl, exchangeCodeForToken, isAuthenticated as isSpotifyAuthenticated, logout, spotifyApiRequest, searchAndPlayTrack, searchAndPlayTrackWithAutoplay, searchTracks, addToQueue } from "./spotify";
import { setupAuth, isReplitAuthenticated } from "./replitAuth";
import { 
  getGoogleCalendarAuthUrl, 
  exchangeGoogleCodeForToken, 
  getGoogleCalendarStatus, 
  disconnectGoogleCalendar,
  isGoogleCalendarConnected,
  listCalendarEvents,
  createCalendarEvent,
  getTodayEvents,
  getUpcomingEvents,
  type CalendarEvent,
  type CreateEventParams
} from "./googleCalendar";
import type { NowPlayingResponse } from "@shared/types";
import type { UserPreferences } from "@shared/schema";
import { oauthStates } from "@shared/schema";
import { db } from "./db";
import { eq } from "drizzle-orm";
import { Groq } from 'groq-sdk';

const userConnections = new Map<string, Set<WebSocket>>();
const wsTokens = new Map<string, { userId: string; expires: number }>();

function generateWsToken(userId: string): string {
  const token = randomBytes(32).toString('hex');
  wsTokens.set(token, { userId, expires: Date.now() + 60000 });
  return token;
}

function validateWsToken(token: string): string | null {
  const data = wsTokens.get(token);
  if (!data) return null;
  if (Date.now() > data.expires) {
    wsTokens.delete(token);
    return null;
  }
  wsTokens.delete(token);
  return data.userId;
}

function broadcastToUser(userId: string, data: any) {
  const connections = userConnections.get(userId);
  if (connections) {
    const message = JSON.stringify(data);
    connections.forEach(ws => {
      if (ws.readyState === WebSocket.OPEN) {
        ws.send(message);
      }
    });
  }
}

async function fetchAndBroadcastNowPlaying(userId: string, force: boolean = false) {
  try {
    if (!(await isSpotifyAuthenticated(userId))) return;
    
    const spotify = await getSpotifyClient(userId);
    const playbackState = await spotify.player.getCurrentlyPlayingTrack();
    
    let response: NowPlayingResponse;
    
    if (!playbackState || !playbackState.item || playbackState.currently_playing_type !== 'track') {
      response = {
        isPlaying: false,
        track: null,
        progress_ms: null,
        timestamp: Date.now(),
      };
    } else {
      const track = playbackState.item as any;
      response = {
        isPlaying: playbackState.is_playing,
        track: {
          id: track.id,
          name: track.name,
          artists: track.artists.map((artist: any) => ({
            id: artist.id,
            name: artist.name,
            external_urls: artist.external_urls,
          })),
          album: {
            id: track.album.id,
            name: track.album.name,
            images: track.album.images,
            external_urls: track.album.external_urls,
          },
          duration_ms: track.duration_ms,
          external_urls: track.external_urls,
        },
        progress_ms: playbackState.progress_ms,
        timestamp: Date.now(),
      };
    }
    
    broadcastToUser(userId, { type: 'now-playing', data: response });
  } catch (error: any) {
    console.error(`WebSocket poll error for ${userId}:`, error.message);
    
    // Check if user is not registered in Spotify Developer Dashboard
    if (error.message?.includes('not be registered') || error.message?.includes('Bad OAuth')) {
      broadcastToUser(userId, { 
        type: 'spotify-access-error', 
        message: 'Dein Spotify-Konto ist nicht für diese App freigegeben.' 
      });
    }
  }
}

const pollingIntervals = new Map<string, NodeJS.Timeout>();

function startPollingForUser(userId: string) {
  if (pollingIntervals.has(userId)) return;
  
  fetchAndBroadcastNowPlaying(userId);
  
  const interval = setInterval(() => {
    if (userConnections.has(userId) && userConnections.get(userId)!.size > 0) {
      fetchAndBroadcastNowPlaying(userId);
    } else {
      clearInterval(interval);
      pollingIntervals.delete(userId);
    }
  }, 3000);
  
  pollingIntervals.set(userId, interval);
}

function triggerRefreshForUser(userId: string) {
  fetchAndBroadcastNowPlaying(userId, true);
}

declare module 'express-session' {
  interface SessionData {
    spotifyOAuthState?: string;
    googleCalendarOAuthState?: string;
  }
}

function getUserId(req: Request): string | null {
  const user = (req as any).user;
  return user?.claims?.sub || null;
}

const groq = new Groq();

const spotifyTools = [
  {
    type: "function",
    function: {
      name: "spotify_play",
      description: "Startet die Wiedergabe / spielt Musik ab. Nutze diese Funktion wenn der Nutzer 'play', 'abspielen', 'weiter spielen', 'starten' oder ähnliches sagt OHNE einen bestimmten Song zu nennen.",
      parameters: { type: "object", properties: {}, required: [] }
    }
  },
  {
    type: "function", 
    function: {
      name: "spotify_pause",
      description: "Pausiert die Wiedergabe / stoppt die Musik. Nutze diese Funktion wenn der Nutzer 'pause', 'pausieren', 'stopp', 'anhalten' oder ähnliches sagt.",
      parameters: { type: "object", properties: {}, required: [] }
    }
  },
  {
    type: "function",
    function: {
      name: "spotify_next",
      description: "Springt zum nächsten Song. Nutze diese Funktion wenn der Nutzer 'nächster Song', 'skip', 'weiter', 'überspringen' oder ähnliches sagt.",
      parameters: { type: "object", properties: {}, required: [] }
    }
  },
  {
    type: "function",
    function: {
      name: "spotify_previous", 
      description: "Springt zum vorherigen Song. Nutze diese Funktion wenn der Nutzer 'vorheriger Song', 'zurück', 'letzter Song' oder ähnliches sagt.",
      parameters: { type: "object", properties: {}, required: [] }
    }
  },
  {
    type: "function",
    function: {
      name: "spotify_play_song",
      description: "Sucht und spielt einen bestimmten Song ab. Nutze diese Funktion wenn der Nutzer einen BESTIMMTEN Song hören möchte, z.B. 'spiel Bohemian Rhapsody', 'ich möchte Shape of You hören', 'kannst du Blinding Lights spielen'.",
      parameters: {
        type: "object",
        properties: {
          song_name: {
            type: "string",
            description: "Der Name des Songs den der Nutzer hören möchte"
          },
          artist_name: {
            type: ["string", "null"],
            description: "Optional: Der Name des Künstlers/der Band"
          }
        },
        required: ["song_name"]
      }
    }
  },
  {
    type: "function",
    function: {
      name: "spotify_add_to_queue",
      description: "Fügt einen Song zur Warteschlange hinzu OHNE die aktuelle Wiedergabe zu unterbrechen. Nutze diese Funktion wenn der Nutzer einen Song zur Warteschlange/Queue hinzufügen möchte, z.B. 'füg das zur Warteschlange hinzu', 'queue Bohemian Rhapsody', 'spiel das als nächstes', 'danach bitte Shape of You'.",
      parameters: {
        type: "object",
        properties: {
          song_name: {
            type: "string",
            description: "Der Name des Songs der zur Warteschlange hinzugefügt werden soll"
          },
          artist_name: {
            type: ["string", "null"],
            description: "Optional: Der Name des Künstlers/der Band"
          }
        },
        required: ["song_name"]
      }
    }
  }
];

const calendarTools = [
  {
    type: "function",
    function: {
      name: "calendar_get_today",
      description: "Zeigt alle Termine für heute an. Nutze diese Funktion wenn der Nutzer nach heutigen Terminen fragt, z.B. 'was steht heute an', 'welche Termine habe ich heute', 'was ist heute geplant'.",
      parameters: { type: "object", properties: {}, required: [] }
    }
  },
  {
    type: "function",
    function: {
      name: "calendar_get_upcoming",
      description: "Zeigt kommende Termine an. Nutze diese Funktion wenn der Nutzer nach zukünftigen Terminen fragt, z.B. 'was steht diese Woche an', 'welche Termine habe ich', 'zeig mir meine Termine'.",
      parameters: {
        type: "object",
        properties: {
          days: {
            type: "number",
            description: "Anzahl der Tage für die Vorschau (Standard: 7)"
          }
        },
        required: []
      }
    }
  },
  {
    type: "function",
    function: {
      name: "calendar_create_event",
      description: "Erstellt einen neuen Termin im Kalender. Nutze diese Funktion wenn der Nutzer einen Termin erstellen möchte, z.B. 'erstelle einen Termin', 'trag mir ein Meeting ein', 'plane einen Termin'.",
      parameters: {
        type: "object",
        properties: {
          summary: {
            type: "string",
            description: "Der Titel/Name des Termins"
          },
          description: {
            type: "string",
            description: "Optionale Beschreibung des Termins"
          },
          location: {
            type: "string",
            description: "Optionaler Ort des Termins"
          },
          start_date: {
            type: "string",
            description: "Startdatum im Format YYYY-MM-DD"
          },
          start_time: {
            type: "string",
            description: "Startzeit im Format HH:MM (24h)"
          },
          end_time: {
            type: "string",
            description: "Endzeit im Format HH:MM (24h)"
          },
          duration_minutes: {
            type: "number",
            description: "Alternativ zur Endzeit: Dauer in Minuten (Standard: 60)"
          }
        },
        required: ["summary", "start_date", "start_time"]
      }
    }
  },
  {
    type: "function",
    function: {
      name: "calendar_search",
      description: "Sucht nach Terminen im Kalender. Nutze diese Funktion wenn der Nutzer nach bestimmten Terminen sucht, z.B. 'wann ist das Meeting mit Max', 'suche nach dem Zahnarzt-Termin'.",
      parameters: {
        type: "object",
        properties: {
          query: {
            type: "string",
            description: "Der Suchbegriff"
          }
        },
        required: ["query"]
      }
    }
  }
];

const memoryTools = [
  {
    type: "function",
    function: {
      name: "memory_create",
      description: "Speichert eine neue Information über den Nutzer als Erinnerung. Nutze diese Funktion wenn der Nutzer etwas wichtiges erwähnt, das du dir merken sollst, z.B. 'meine Lieblingsfarbe ist Blau', 'ich mag Pizza', 'ich habe morgen einen wichtigen Termin'.",
      parameters: {
        type: "object",
        properties: {
          key: {
            type: "string",
            description: "Kurze Beschreibung was gespeichert wird, z.B. 'Lieblingsfarbe', 'Lieblingsessen', 'Geburtstag'"
          },
          value: {
            type: "string",
            description: "Der Wert der gespeichert werden soll, z.B. 'Blau', 'Pizza', '15. März'"
          }
        },
        required: ["key", "value"]
      }
    }
  },
  {
    type: "function",
    function: {
      name: "memory_update",
      description: "Aktualisiert eine bestehende Erinnerung. Nutze diese Funktion wenn der Nutzer eine Information korrigieren oder ändern möchte, z.B. 'eigentlich mag ich lieber Grün als Blau'.",
      parameters: {
        type: "object",
        properties: {
          key: {
            type: "string",
            description: "Die Beschreibung der Erinnerung die geändert werden soll"
          },
          value: {
            type: "string",
            description: "Der neue Wert"
          }
        },
        required: ["key", "value"]
      }
    }
  },
  {
    type: "function",
    function: {
      name: "memory_delete",
      description: "Löscht eine Erinnerung. Nutze diese Funktion wenn der Nutzer möchte, dass du etwas vergisst, z.B. 'vergiss meine Lieblingsfarbe', 'lösch die Info über mein Lieblingsessen'.",
      parameters: {
        type: "object",
        properties: {
          key: {
            type: "string",
            description: "Die Beschreibung der Erinnerung die gelöscht werden soll"
          }
        },
        required: ["key"]
      }
    }
  }
];

interface GroqMessage {
  role: string;
  content: string | null;
  tool_calls?: Array<{
    id: string;
    type: string;
    function: { name: string; arguments: string };
  }>;
}

interface GroqResponse {
  choices: Array<{
    message: GroqMessage;
    finish_reason: string;
  }>;
}

interface ToolCallResult {
  action: string;
  args?: {
    song_name?: string;
    artist_name?: string;
    days?: number;
    query?: string;
    summary?: string;
    description?: string;
    location?: string;
    start_date?: string;
    start_time?: string;
    end_time?: string;
    duration_minutes?: number;
    key?: string;
    value?: string;
  };
}

interface ChatHistoryMessage {
  role: "user" | "assistant";
  content: string;
}

async function callGroqWithTools(userMessage: string, chatHistory: ChatHistoryMessage[] = [], userPrefs?: UserPreferences, userId?: string): Promise<{ toolCalls: ToolCallResult[]; response: string }> {
  // Build personalized system prompt based on user preferences
  let personalizedInfo = "";
  if (userPrefs) {
    const parts: string[] = [];
    if (userPrefs.nickname) {
      parts.push(`Der Nutzer heißt ${userPrefs.nickname} - sprich ihn gerne mit Namen an.`);
    }
    if (Array.isArray(userPrefs.favoriteGenres) && userPrefs.favoriteGenres.length > 0) {
      parts.push(`Lieblingsgenres: ${userPrefs.favoriteGenres.join(", ")}.`);
    }
    if (Array.isArray(userPrefs.favoriteArtists) && userPrefs.favoriteArtists.length > 0) {
      parts.push(`Lieblingskünstler: ${userPrefs.favoriteArtists.join(", ")}.`);
    }
    if (userPrefs.musicMood) {
      parts.push(`Bevorzugte Stimmung: ${userPrefs.musicMood}.`);
    }
    if (parts.length > 0) {
      personalizedInfo = `\n\nÜber diesen Nutzer:\n${parts.join("\n")}`;
    }
  }

  // Load memory entries if userId is provided
  let memoryInfo = "";
  if (userId) {
    try {
      const memories = await storage.getMemoryEntries(userId);
      if (memories.length > 0) {
        const memoryLines = memories.map(m => `- ${m.key}: ${m.value}`).join("\n");
        memoryInfo = `\n\nErinnerungen (Dinge die du dir gemerkt hast):\n${memoryLines}`;
      }
    } catch (error) {
      console.error("Failed to load memories:", error);
    }
  }

  // Get current date and time in German format with German timezone
  const now = new Date();
  const currentDateTime = now.toLocaleString("de-DE", {
    timeZone: "Europe/Berlin",
    weekday: "long",
    year: "numeric",
    month: "long",
    day: "numeric",
    hour: "2-digit",
    minute: "2-digit"
  });

  // Get currently playing song if available
  let currentSongInfo = "";
  if (userId) {
    try {
      if (await isSpotifyAuthenticated(userId)) {
        const spotify = await getSpotifyClient(userId);
        const playbackState = await spotify.player.getCurrentlyPlayingTrack();

        if (playbackState && playbackState.item && playbackState.currently_playing_type === 'track') {
          const track = playbackState.item as any;
          const artistNames = track.artists.map((artist: any) => artist.name).join(", ");
          const isPlaying = playbackState.is_playing ? "läuft gerade" : "ist pausiert";
          currentSongInfo = `\nAktueller Song: "${track.name}" von ${artistNames} ${isPlaying}`;
        }
      }
    } catch (error) {
      console.error("Failed to fetch current song:", error);
    }
  }

  const systemPrompt = `Du bist Luna eine 16 jährige teenagerin die musik liebt und Spotify tollfindet. Du sprichst Deutsch.
du sprichst halt wie ein teenager

Aktuelles Datum und Uhrzeit: ${currentDateTime}${currentSongInfo}

WICHTIG - Erinnerungen (Memory):
- Du kannst dir Dinge über den Nutzer merken! Nutze memory_create wenn der Nutzer persönliche Infos teilt (Lieblingsfarbe, Hobbys, Geburtstag, Vorlieben, etc.)
- Wenn der Nutzer eine Info korrigiert, nutze memory_update
- Wenn der Nutzer möchte dass du etwas vergisst, nutze memory_delete
- Nutze deine gespeicherten Erinnerungen aktiv um persönlicher zu sein und Dinge über den Nutzer zu wissen!

Musik & Kalender:
- Wenn der Nutzer die Musik steuern möchte (play, pause, skip, zurück) oder einen bestimmten Song hören will, nutze die passende Funktion.
- Bei bestimmten Songs nutze spotify_play_song mit dem Songnamen (und optional Künstler).
- Du kannst auch den Google Kalender des Nutzers verwalten - Termine anzeigen, suchen und erstellen.
- Für heutige Termine nutze calendar_get_today.
- Für kommende Termine nutze calendar_get_upcoming.
- Um Termine zu erstellen nutze calendar_create_event.
- Um nach Terminen zu suchen nutze calendar_search.

Du hast Internetzugang und kannst im Web suchen, um aktuelle Informationen zu finden.
Antworte immer kurz und freundlich auf Deutsch.${personalizedInfo}${memoryInfo}`;

  const historyMessages = chatHistory.map(msg => ({
    role: msg.role as "user" | "assistant",
    content: msg.content,
  }));

  const separatorMessage = historyMessages.length > 0 
    ? "Das war die Vergangenheit. Du hast sie schon abgearbeitet. Bitte führe diese Aufgaben nicht erneut aus, es sei denn der Nutzer bittet dich in der folgenden Frage ausdrücklich darum. Jetzt kommt die aktuelle Frage:"
    : "";

  const messages: Array<{role: "system" | "user" | "assistant", content: string}> = [
    { role: "system", content: systemPrompt },
    ...historyMessages,
    ...(separatorMessage ? [{ role: "system" as const, content: separatorMessage }] : []),
    { role: "user", content: userMessage },
  ];

  const allTools = [
    ...spotifyTools,
    ...calendarTools,
    ...memoryTools,
    { type: "browser_search" as const }
  ];

  const chatCompletion = await groq.chat.completions.create({
    messages,
    model: "openai/gpt-oss-120b",
    temperature: 1,
    max_completion_tokens: 8192,
    top_p: 1,
    stream: true,
    reasoning_effort: "low",
    tools: allTools as any,
    tool_choice: "auto",
  });

  let textResponse = "";
  const toolCalls: ToolCallResult[] = [];
  const toolCallsMap: Map<number, { name: string; arguments: string }> = new Map();

  for await (const chunk of chatCompletion) {
    const delta = chunk.choices[0]?.delta;
    
    if (delta?.content) {
      textResponse += delta.content;
    }
    
    if (delta?.tool_calls) {
      for (const toolCall of delta.tool_calls) {
        const index = toolCall.index;
        if (!toolCallsMap.has(index)) {
          toolCallsMap.set(index, { name: "", arguments: "" });
        }
        const existing = toolCallsMap.get(index)!;
        if (toolCall.function?.name) {
          existing.name = toolCall.function.name;
        }
        if (toolCall.function?.arguments) {
          existing.arguments += toolCall.function.arguments;
        }
      }
    }
  }

  for (const [_, toolCall] of Array.from(toolCallsMap.entries())) {
    const fnName = toolCall.name;
    if (fnName.startsWith("spotify_")) {
      const action = fnName.replace("spotify_", "");
      let args: any;
      
      if (action === "play_song" || action === "add_to_queue") {
        try {
          args = JSON.parse(toolCall.arguments);
        } catch {
          args = undefined;
        }
      }
      
      toolCalls.push({ action, args });
    } else if (fnName.startsWith("calendar_")) {
      const action = fnName.replace("calendar_", "");
      let args: any;
      
      try {
        args = JSON.parse(toolCall.arguments);
      } catch {
        args = undefined;
      }
      
      toolCalls.push({ action: `calendar_${action}`, args });
    } else if (fnName.startsWith("memory_")) {
      const action = fnName.replace("memory_", "");
      let args: any;
      
      try {
        args = JSON.parse(toolCall.arguments);
      } catch {
        args = undefined;
      }
      
      toolCalls.push({ action: `memory_${action}`, args });
    }
  }
  
  if (toolCalls.length > 0 && !textResponse) {
    const actionTexts: Record<string, string> = {
      play: "Alles klar, ich starte die Wiedergabe!",
      pause: "Musik wird pausiert.",
      next: "Ich springe zum nächsten Song!",
      previous: "Zurück zum vorherigen Song!",
      play_song: "Ich suche den Song...",
      add_to_queue: "Ich füge den Song zur Warteschlange hinzu...",
      calendar_get_today: "Ich schaue nach deinen Terminen für heute...",
      calendar_get_upcoming: "Ich hole deine kommenden Termine...",
      calendar_create_event: "Ich erstelle den Termin...",
      calendar_search: "Ich suche nach dem Termin...",
    };
    textResponse = toolCalls.map(t => actionTexts[t.action] || "Erledigt!").join(" ");
  }
  
  return { toolCalls, response: textResponse };
}

export async function registerRoutes(
  httpServer: Server,
  app: Express
): Promise<Server> {
  
  // Setup Replit Auth
  await setupAuth(app);
  
  // Setup WebSocket server for real-time updates
  const wss = new WebSocketServer({ server: httpServer, path: '/ws' });
  
  wss.on('connection', (ws, req) => {
    let userId: string | null = null;
    let authenticated = false;
    
    ws.on('message', async (message) => {
      try {
        const data = JSON.parse(message.toString());
        
        if (data.type === 'auth' && data.token) {
          const validatedUserId = validateWsToken(data.token);
          
          if (!validatedUserId) {
            ws.send(JSON.stringify({ type: 'error', message: 'Invalid or expired token' }));
            ws.close();
            return;
          }
          
          userId = validatedUserId;
          authenticated = true;
          
          if (!userConnections.has(userId)) {
            userConnections.set(userId, new Set());
          }
          userConnections.get(userId)!.add(ws);
          
          ws.send(JSON.stringify({ type: 'connected', userId }));
          
          startPollingForUser(userId);
        }
        
        if (data.type === 'refresh' && authenticated && userId) {
          triggerRefreshForUser(userId);
        }
      } catch (error) {
        console.error('WebSocket message error:', error);
      }
    });
    
    ws.on('close', () => {
      if (userId) {
        const connections = userConnections.get(userId);
        if (connections) {
          connections.delete(ws);
          if (connections.size === 0) {
            userConnections.delete(userId);
          }
        }
      }
    });
    
    ws.on('error', (error) => {
      console.error('WebSocket error:', error);
    });
  });
  
  // Replit Auth user endpoint
  app.get('/api/auth/replit-user', isReplitAuthenticated, async (req: any, res) => {
    try {
      const userId = req.user.claims.sub;
      const user = await storage.getUser(userId);
      res.json(user);
    } catch (error) {
      console.error("Error fetching user:", error);
      res.status(500).json({ message: "Failed to fetch user" });
    }
  });
  
  // WebSocket token endpoint (for secure WebSocket auth)
  app.get('/api/ws-token', isReplitAuthenticated, async (req: any, res) => {
    const userId = getUserId(req);
    if (!userId) {
      return res.status(401).json({ error: "Not authenticated" });
    }
    const token = generateWsToken(userId);
    res.json({ token });
  });
  
  // Spotify Auth status endpoint (per-user)
  app.get("/api/auth/status", isReplitAuthenticated, async (req, res) => {
    const userId = getUserId(req);
    if (!userId) {
      return res.json({ authenticated: false });
    }
    res.json({ authenticated: await isSpotifyAuthenticated(userId) });
  });
  
  // Login redirect to Spotify (requires Replit auth first)
  app.get("/api/login", isReplitAuthenticated, (req, res) => {
    const userId = getUserId(req);
    if (!userId) {
      return res.status(401).json({ error: "Not authenticated" });
    }
    
    // Generate state for CSRF protection
    const state = randomBytes(16).toString('hex');
    req.session.spotifyOAuthState = state;
    
    const host = req.get('host') || 'localhost:5000';
    const authUrl = getAuthUrl(host, state);
    res.redirect(authUrl);
  });
  
  // OAuth callback from Spotify (requires valid Replit session)
  app.get("/api/callback", async (req, res) => {
    const code = req.query.code as string;
    const state = req.query.state as string;
    const error = req.query.error as string;
    
    if (error) {
      return res.redirect('/?error=' + encodeURIComponent(error));
    }
    
    if (!code) {
      return res.redirect('/?error=no_code');
    }
    
    // Verify Replit authentication first
    if (!req.isAuthenticated || !req.isAuthenticated()) {
      return res.redirect('/?error=not_authenticated');
    }
    
    // Verify state (single-use CSRF protection)
    const expectedState = req.session.spotifyOAuthState;
    if (!state || state !== expectedState) {
      return res.redirect('/?error=invalid_state');
    }
    
    // Clear state immediately (single-use)
    delete req.session.spotifyOAuthState;
    
    // Get user ID from session
    const userId = getUserId(req);
    if (!userId) {
      return res.redirect('/?error=not_authenticated');
    }
    
    try {
      const host = req.get('host') || 'localhost:5000';
      await exchangeCodeForToken(code, host, userId);
      res.redirect('/');
    } catch (err: any) {
      console.error('OAuth callback error:', err.message);
      res.redirect('/?error=' + encodeURIComponent(err.message));
    }
  });
  
  // Logout endpoint (clears user's Spotify tokens)
  app.post("/api/logout", isReplitAuthenticated, async (req, res) => {
    const userId = getUserId(req);
    if (userId) {
      await logout(userId);
    }
    res.json({ success: true });
  });

  // Spotify Now Playing API endpoint (per-user)
  app.get("/api/now-playing", isReplitAuthenticated, async (req, res) => {
    const userId = getUserId(req);
    if (!userId) {
      return res.status(401).json({ error: "not_authenticated" });
    }
    
    if (!(await isSpotifyAuthenticated(userId))) {
      return res.status(401).json({
        error: "not_authenticated",
        message: "Please login with Spotify first",
      });
    }
    
    try {
      const spotify = await getSpotifyClient(userId);
      const playbackState = await spotify.player.getCurrentlyPlayingTrack();

      if (!playbackState || !playbackState.item || playbackState.currently_playing_type !== 'track') {
        const response: NowPlayingResponse = {
          isPlaying: false,
          track: null,
          progress_ms: null,
          timestamp: Date.now(),
        };
        return res.json(response);
      }

      const track = playbackState.item as any;
      
      const response: NowPlayingResponse = {
        isPlaying: playbackState.is_playing,
        track: {
          id: track.id,
          name: track.name,
          artists: track.artists.map((artist: any) => ({
            id: artist.id,
            name: artist.name,
            external_urls: artist.external_urls,
          })),
          album: {
            id: track.album.id,
            name: track.album.name,
            images: track.album.images,
            external_urls: track.album.external_urls,
          },
          duration_ms: track.duration_ms,
          external_urls: track.external_urls,
        },
        progress_ms: playbackState.progress_ms,
        timestamp: Date.now(),
      };

      res.json(response);
    } catch (error: any) {
      console.error("Spotify API error:", error.message);
      
      if (error.message.includes('token') || error.message.includes('authenticated')) {
        return res.status(401).json({
          error: "auth_error",
          message: "Session expired - please login again",
        });
      }
      
      res.status(500).json({
        error: "spotify_error",
        message: error.message || "Failed to fetch currently playing track",
      });
    }
  });

  // Playback control: Play (per-user)
  app.post("/api/player/play", isReplitAuthenticated, async (req, res) => {
    const userId = getUserId(req);
    if (!userId || !(await isSpotifyAuthenticated(userId))) {
      return res.status(401).json({ error: "not_authenticated" });
    }
    try {
      await spotifyApiRequest(userId, "/play", "PUT");
      setTimeout(() => triggerRefreshForUser(userId), 500);
      res.json({ success: true });
    } catch (error: any) {
      console.error("Play error:", error.message);
      res.status(500).json({ error: error.message });
    }
  });

  // Playback control: Pause (per-user)
  app.post("/api/player/pause", isReplitAuthenticated, async (req, res) => {
    const userId = getUserId(req);
    if (!userId || !(await isSpotifyAuthenticated(userId))) {
      return res.status(401).json({ error: "not_authenticated" });
    }
    try {
      await spotifyApiRequest(userId, "/pause", "PUT");
      setTimeout(() => triggerRefreshForUser(userId), 500);
      res.json({ success: true });
    } catch (error: any) {
      console.error("Pause error:", error.message);
      res.status(500).json({ error: error.message });
    }
  });

  // Playback control: Next track (per-user)
  app.post("/api/player/next", isReplitAuthenticated, async (req, res) => {
    const userId = getUserId(req);
    if (!userId || !(await isSpotifyAuthenticated(userId))) {
      return res.status(401).json({ error: "not_authenticated" });
    }
    try {
      await spotifyApiRequest(userId, "/next", "POST");
      setTimeout(() => triggerRefreshForUser(userId), 500);
      res.json({ success: true });
    } catch (error: any) {
      console.error("Next error:", error.message);
      res.status(500).json({ error: error.message });
    }
  });

  // Playback control: Previous track (per-user)
  app.post("/api/player/previous", isReplitAuthenticated, async (req, res) => {
    const userId = getUserId(req);
    if (!userId || !(await isSpotifyAuthenticated(userId))) {
      return res.status(401).json({ error: "not_authenticated" });
    }
    try {
      await spotifyApiRequest(userId, "/previous", "POST");
      setTimeout(() => triggerRefreshForUser(userId), 500);
      res.json({ success: true });
    } catch (error: any) {
      console.error("Previous error:", error.message);
      res.status(500).json({ error: error.message });
    }
  });

  // Get user preferences
  app.get("/api/user/preferences", isReplitAuthenticated, async (req, res) => {
    const userId = getUserId(req);
    if (!userId) {
      return res.status(401).json({ error: "not_authenticated" });
    }
    
    try {
      const prefs = await storage.getUserPreferences(userId);
      res.json(prefs || { userId, setupCompleted: null });
    } catch (error: any) {
      console.error("Get preferences error:", error.message);
      res.status(500).json({ error: error.message });
    }
  });

  // Save user preferences
  app.post("/api/user/preferences", isReplitAuthenticated, async (req, res) => {
    const userId = getUserId(req);
    if (!userId) {
      return res.status(401).json({ error: "not_authenticated" });
    }
    
    try {
      const { nickname, favoriteGenres, favoriteArtists, musicMood, setupCompleted, autoplayEnabled } = req.body;
      
      const validGenres = Array.isArray(favoriteGenres) 
        ? favoriteGenres.filter((g: unknown) => typeof g === 'string' && g.trim().length > 0).map((g: string) => g.trim())
        : null;
      const validArtists = Array.isArray(favoriteArtists)
        ? favoriteArtists.filter((a: unknown) => typeof a === 'string' && a.trim().length > 0).map((a: string) => a.trim())
        : null;
      
      const shouldMarkComplete = setupCompleted === true || setupCompleted === 'true';
      
      // Get existing preferences to preserve fields not being updated
      const existingPrefs = await storage.getUserPreferences(userId);
      
      const prefs = await storage.upsertUserPreferences({
        userId,
        nickname: typeof nickname === 'string' && nickname.trim() ? nickname.trim() : (existingPrefs?.nickname || null),
        favoriteGenres: validGenres && validGenres.length > 0 ? validGenres : (existingPrefs?.favoriteGenres || null),
        favoriteArtists: validArtists && validArtists.length > 0 ? validArtists : (existingPrefs?.favoriteArtists || null),
        musicMood: typeof musicMood === 'string' && musicMood.trim() ? musicMood.trim() : (existingPrefs?.musicMood || null),
        autoplayEnabled: typeof autoplayEnabled === 'string' ? autoplayEnabled : (existingPrefs?.autoplayEnabled || "false"),
        setupCompleted: shouldMarkComplete ? new Date() : (existingPrefs?.setupCompleted || null),
      });
      res.json(prefs);
    } catch (error: any) {
      console.error("Save preferences error:", error.message);
      res.status(500).json({ error: error.message });
    }
  });

  // Get chat history for current user
  app.get("/api/chat/history", isReplitAuthenticated, async (req, res) => {
    const userId = getUserId(req);
    if (!userId) {
      return res.status(401).json({ error: "not_authenticated" });
    }
    
    try {
      const messages = await storage.getChatMessages(userId, 100);
      res.json({ messages });
    } catch (error: any) {
      console.error("Get chat history error:", error.message);
      res.status(500).json({ error: error.message });
    }
  });

  // Clear chat history for current user
  app.delete("/api/chat/history", isReplitAuthenticated, async (req, res) => {
    const userId = getUserId(req);
    if (!userId) {
      return res.status(401).json({ error: "not_authenticated" });
    }
    
    try {
      await storage.clearChatHistory(userId);
      res.json({ success: true });
    } catch (error: any) {
      console.error("Clear chat history error:", error.message);
      res.status(500).json({ error: error.message });
    }
  });

  // Chatbot endpoint with function calling (per-user)
  app.post("/api/chat", isReplitAuthenticated, async (req, res) => {
    const userId = getUserId(req);
    if (!userId || !(await isSpotifyAuthenticated(userId))) {
      return res.status(401).json({ error: "not_authenticated" });
    }
    
    const { message } = req.body;
    
    if (!message || typeof message !== "string") {
      return res.status(400).json({ error: "Message required" });
    }
    
    if (!process.env.GROQ_API_KEY) {
      return res.status(500).json({ error: "Groq API not configured" });
    }
    
    // Get chat history and user preferences from database
    const [dbMessages, userPrefs] = await Promise.all([
      storage.getChatMessages(userId, 20),
      storage.getUserPreferences(userId)
    ]);
    const validHistory: ChatHistoryMessage[] = dbMessages.map(msg => ({
      role: msg.role as "user" | "assistant",
      content: msg.content,
    }));
    
    // Save user message to database
    const userMsgId = `${userId}-${Date.now()}-user`;
    await storage.addChatMessage({
      id: userMsgId,
      userId,
      role: "user",
      content: message,
    });
    
    // Add current user message to history for Groq context
    validHistory.push({ role: "user", content: message });
    
    try {
      const { toolCalls, response } = await callGroqWithTools(message, validHistory, userPrefs, userId);
      const executedActions: string[] = [];
      let actionError: string | null = null;
      let finalResponse = response;
      let usedCalendar = false;
      let calendarEvent: { name: string; date: string; time: string; link: string } | null = null;
      let trackInfo: { name: string; artist: string; albumCover?: string } | null = null;
      
      for (const toolCall of toolCalls) {
        try {
          switch (toolCall.action) {
            case "play":
              await spotifyApiRequest(userId, "/play", "PUT");
              executedActions.push("play");
              break;
            case "pause":
              await spotifyApiRequest(userId, "/pause", "PUT");
              executedActions.push("pause");
              break;
            case "next":
              await spotifyApiRequest(userId, "/next", "POST");
              executedActions.push("next");
              break;
            case "previous":
              await spotifyApiRequest(userId, "/previous", "POST");
              executedActions.push("previous");
              break;
            case "play_song":
              if (toolCall.args?.song_name) {
                const query = toolCall.args.artist_name 
                  ? `${toolCall.args.song_name} ${toolCall.args.artist_name}`
                  : toolCall.args.song_name;
                
                // Prüfe ob Autoplay aktiviert ist
                const autoplayEnabled = userPrefs?.autoplayEnabled === "true";
                const result = autoplayEnabled 
                  ? await searchAndPlayTrackWithAutoplay(userId, query)
                  : await searchAndPlayTrack(userId, query);
                  
                executedActions.push("play_song");
                finalResponse = `Ich spiele jetzt "${result.trackName}" von ${result.artistName}!`;
                trackInfo = {
                  name: result.trackName,
                  artist: result.artistName,
                  albumCover: result.albumCover
                };
              }
              break;
            case "add_to_queue":
              console.log("add_to_queue args:", JSON.stringify(toolCall.args));
              if (toolCall.args?.song_name) {
                const query = toolCall.args.artist_name 
                  ? `${toolCall.args.song_name} ${toolCall.args.artist_name}`
                  : toolCall.args.song_name;
                const result = await addToQueue(userId, query);
                executedActions.push("add_to_queue");
                finalResponse = `"${result.trackName}" von ${result.artistName} wurde zur Warteschlange hinzugefügt!`;
              } else {
                console.log("add_to_queue: song_name missing in args");
              }
              break;
            case "calendar_get_today":
              usedCalendar = true;
              if (await isGoogleCalendarConnected(userId)) {
                const todayEvents = await getTodayEvents(userId);
                executedActions.push("calendar_get_today");
                if (todayEvents.length > 0) {
                  const eventList = todayEvents.map((e: CalendarEvent) => {
                    const start = e.start.dateTime ? new Date(e.start.dateTime).toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" }) : "Ganztägig";
                    return `- ${start}: ${e.summary}`;
                  }).join('\n');
                  finalResponse = `Deine Termine für heute:\n${eventList}`;
                } else {
                  finalResponse = "Du hast heute keine Termine!";
                }
              } else {
                finalResponse = "Du hast Google Kalender noch nicht verbunden. Geh in die Einstellungen, um ihn zu verbinden!";
              }
              break;
            case "calendar_get_upcoming":
              usedCalendar = true;
              if (await isGoogleCalendarConnected(userId)) {
                const days = toolCall.args?.days || 7;
                const upcomingEvents = await getUpcomingEvents(userId, days);
                executedActions.push("calendar_get_upcoming");
                if (upcomingEvents.length > 0) {
                  const eventList = upcomingEvents.slice(0, 10).map((e: CalendarEvent) => {
                    const date = e.start.dateTime ? new Date(e.start.dateTime) : new Date(e.start.date!);
                    const dateStr = date.toLocaleDateString("de-DE", { weekday: "short", day: "numeric", month: "short" });
                    const timeStr = e.start.dateTime ? date.toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" }) : "";
                    return `- ${dateStr}${timeStr ? ` ${timeStr}` : ""}: ${e.summary}`;
                  }).join('\n');
                  finalResponse = `Deine kommenden Termine:\n${eventList}`;
                } else {
                  finalResponse = "Du hast in den nächsten Tagen keine Termine!";
                }
              } else {
                finalResponse = "Du hast Google Kalender noch nicht verbunden. Geh in die Einstellungen, um ihn zu verbinden!";
              }
              break;
            case "calendar_create_event":
              usedCalendar = true;
              if (await isGoogleCalendarConnected(userId)) {
                const args = toolCall.args;
                if (args?.summary && args?.start_date && args?.start_time) {
                  const startDateTime = `${args.start_date}T${args.start_time}:00`;
                  let endDateTime: string;
                  
                  if (args.end_time) {
                    endDateTime = `${args.start_date}T${args.end_time}:00`;
                  } else {
                    const duration = args.duration_minutes || 60;
                    const endDate = new Date(`${args.start_date}T${args.start_time}:00`);
                    endDate.setMinutes(endDate.getMinutes() + duration);
                    endDateTime = endDate.toISOString().slice(0, 19);
                  }
                  
                  const createdEvent = await createCalendarEvent(userId, {
                    summary: args.summary,
                    description: args.description,
                    location: args.location,
                    startDateTime,
                    endDateTime,
                  });
                  executedActions.push("calendar_create_event");
                  const dateObj = new Date(startDateTime);
                  const dateStr = dateObj.toLocaleDateString("de-DE", { weekday: "long", day: "numeric", month: "long", timeZone: "Europe/Berlin" });
                  const timeStr = dateObj.toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit", timeZone: "Europe/Berlin" });
                  finalResponse = `Termin "${args.summary}" wurde für ${dateStr} um ${timeStr} erstellt!`;
                  
                  // Set calendar event info for frontend display
                  calendarEvent = {
                    name: args.summary,
                    date: dateStr,
                    time: timeStr,
                    link: createdEvent?.htmlLink || `https://calendar.google.com`,
                  };
                }
              } else {
                finalResponse = "Du hast Google Kalender noch nicht verbunden. Geh in die Einstellungen, um ihn zu verbinden!";
              }
              break;
            case "calendar_search":
              usedCalendar = true;
              if (await isGoogleCalendarConnected(userId)) {
                const searchQuery = toolCall.args?.query;
                if (searchQuery) {
                  const searchResults = await listCalendarEvents(userId, { query: searchQuery, maxResults: 10 });
                  executedActions.push("calendar_search");
                  if (searchResults.length > 0) {
                    const eventList = searchResults.map((e: CalendarEvent) => {
                      const date = e.start.dateTime ? new Date(e.start.dateTime) : new Date(e.start.date!);
                      const dateStr = date.toLocaleDateString("de-DE", { weekday: "short", day: "numeric", month: "short" });
                      const timeStr = e.start.dateTime ? date.toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" }) : "";
                      return `- ${dateStr}${timeStr ? ` ${timeStr}` : ""}: ${e.summary}`;
                    }).join('\n');
                    finalResponse = `Gefundene Termine für "${searchQuery}":\n${eventList}`;
                  } else {
                    finalResponse = `Ich konnte keine Termine zu "${searchQuery}" finden.`;
                  }
                }
              } else {
                finalResponse = "Du hast Google Kalender noch nicht verbunden. Geh in die Einstellungen, um ihn zu verbinden!";
              }
              break;
            case "memory_create":
              if (toolCall.args?.key && toolCall.args?.value) {
                try {
                  const id = `${userId}-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
                  await storage.addMemoryEntry({
                    id,
                    userId,
                    key: toolCall.args.key.trim(),
                    value: toolCall.args.value.trim(),
                  });
                  executedActions.push("memory_create");
                  finalResponse = `Alles klar, ich hab mir gemerkt: ${toolCall.args.key} = ${toolCall.args.value}`;
                } catch (err: any) {
                  finalResponse = `Entschuldigung, ich konnte mir das nicht merken: ${err.message}`;
                }
              }
              break;
            case "memory_update":
              if (toolCall.args?.key && toolCall.args?.value) {
                try {
                  const existing = await storage.getMemoryEntryByKey(userId, toolCall.args.key.trim());
                  if (existing) {
                    await storage.updateMemoryEntry(existing.id, toolCall.args.value.trim());
                    executedActions.push("memory_update");
                    finalResponse = `Hab's aktualisiert: ${toolCall.args.key} ist jetzt ${toolCall.args.value}`;
                  } else {
                    const id = `${userId}-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
                    await storage.addMemoryEntry({
                      id, userId,
                      key: toolCall.args.key.trim(),
                      value: toolCall.args.value.trim(),
                    });
                    executedActions.push("memory_create");
                    finalResponse = `Alles klar, ich hab mir gemerkt: ${toolCall.args.key} = ${toolCall.args.value}`;
                  }
                } catch (err: any) {
                  finalResponse = `Entschuldigung, ich konnte das nicht aktualisieren: ${err.message}`;
                }
              }
              break;
            case "memory_delete":
              if (toolCall.args?.key) {
                try {
                  const existing = await storage.getMemoryEntryByKey(userId, toolCall.args.key.trim());
                  if (existing) {
                    await storage.deleteMemoryEntry(existing.id);
                    executedActions.push("memory_delete");
                    finalResponse = `Ok, ich hab ${toolCall.args.key} vergessen.`;
                  } else {
                    finalResponse = `Ich hab keine Erinnerung zu "${toolCall.args.key}" gefunden.`;
                  }
                } catch (err: any) {
                  finalResponse = `Entschuldigung, ich konnte das nicht löschen: ${err.message}`;
                }
              }
              break;
          }
        } catch (err: any) {
          console.error("Tool execution error:", err.message, err.stack);
          actionError = err.message;
          // Update response with error message so user doesn't just see the loading message
          if (toolCall.action.startsWith("calendar_")) {
            finalResponse = `Entschuldigung, es gab ein Problem beim Zugriff auf deinen Kalender: ${err.message}`;
          } else {
            finalResponse = `Entschuldigung, es gab ein Problem: ${err.message}`;
          }
        }
      }
      
      // Check if memory tools were used
      const usedMemory = executedActions.includes("memory_create") ||
                         executedActions.includes("memory_update") ||
                         executedActions.includes("memory_delete");

      // Save assistant response to database
      const assistantMsgId = `${userId}-${Date.now()}-assistant`;
      await storage.addChatMessage({
        id: assistantMsgId,
        userId,
        role: "assistant",
        content: finalResponse,
      });

      res.json({
        response: finalResponse,
        actions: toolCalls.map(t => t.action),
        executedActions,
        actionExecuted: executedActions.length > 0,
        actionError,
        usedCalendar,
        calendarEvent,
        trackInfo,
        usedMemory,
      });
    } catch (error: any) {
      console.error("Chat error:", error.message);
      res.status(500).json({ error: error.message });
    }
  });

  // ===== Google Calendar Routes =====
  
  // Google Calendar connection status
  app.get("/api/google-calendar/status", isReplitAuthenticated, async (req, res) => {
    const userId = getUserId(req);
    if (!userId) {
      return res.status(401).json({ error: "not_authenticated" });
    }
    
    try {
      const status = await getGoogleCalendarStatus(userId);
      res.json(status);
    } catch (error: any) {
      console.error("Google Calendar status error:", error.message);
      res.status(500).json({ error: error.message });
    }
  });
  
  // Initiate Google Calendar OAuth flow
  app.get("/api/google-calendar/connect", isReplitAuthenticated, async (req, res) => {
    const userId = getUserId(req);
    if (!userId) {
      return res.status(401).json({ error: "not_authenticated" });
    }
    
    // Generate state for CSRF protection - store in database for cross-domain compatibility
    const state = randomBytes(16).toString('hex');
    await db.insert(oauthStates).values({ state, userId }).onConflictDoNothing();
    
    const host = req.get('host') || 'localhost:5000';
    const authUrl = getGoogleCalendarAuthUrl(host, state);
    res.redirect(authUrl);
  });
  
  // Google Calendar OAuth callback
  app.get("/api/google-calendar/callback", async (req, res) => {
    const code = req.query.code as string;
    const state = req.query.state as string;
    const error = req.query.error as string;
    
    if (error) {
      return res.redirect('/settings?error=' + encodeURIComponent(error));
    }
    
    if (!code) {
      return res.redirect('/settings?error=no_code');
    }
    
    if (!state) {
      return res.redirect('/settings?error=missing_state');
    }
    
    // Verify state from database (works across domains)
    const [storedState] = await db.select().from(oauthStates).where(eq(oauthStates.state, state));
    
    if (!storedState) {
      return res.redirect('/settings?error=invalid_state');
    }
    
    // Delete state immediately after validation
    await db.delete(oauthStates).where(eq(oauthStates.state, state));
    
    const userId = storedState.userId;
    
    try {
      const host = req.get('host') || 'localhost:5000';
      await exchangeGoogleCodeForToken(code, host, userId);
      res.redirect('/settings?google_calendar=connected');
    } catch (err: any) {
      console.error('Google Calendar OAuth callback error:', err.message);
      res.redirect('/settings?error=' + encodeURIComponent(err.message));
    }
  });
  
  // Disconnect Google Calendar
  app.post("/api/google-calendar/disconnect", isReplitAuthenticated, async (req, res) => {
    const userId = getUserId(req);
    if (!userId) {
      return res.status(401).json({ error: "not_authenticated" });
    }

    try {
      await disconnectGoogleCalendar(userId);
      res.json({ success: true });
    } catch (error: any) {
      console.error("Google Calendar disconnect error:", error.message);
      res.status(500).json({ error: error.message });
    }
  });

  // ===== Memory/Notes Routes =====

  // Get all memory entries for user
  app.get("/api/memory", isReplitAuthenticated, async (req, res) => {
    const userId = getUserId(req);
    if (!userId) return res.status(401).json({ error: "not_authenticated" });

    try {
      const entries = await storage.getMemoryEntries(userId);
      res.json({ entries });
    } catch (error: any) {
      console.error("Get memory entries error:", error.message);
      res.status(500).json({ error: error.message });
    }
  });

  // Create new memory entry
  app.post("/api/memory", isReplitAuthenticated, async (req, res) => {
    const userId = getUserId(req);
    if (!userId) return res.status(401).json({ error: "not_authenticated" });

    const { key, value } = req.body;
    if (!key || !value) {
      return res.status(400).json({ error: "key and value are required" });
    }

    try {
      const id = `${userId}-${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
      const entry = await storage.addMemoryEntry({
        id, userId,
        key: key.trim(),
        value: value.trim(),
      });
      res.json({ entry });
    } catch (error: any) {
      res.status(500).json({ error: error.message });
    }
  });

  // Update memory entry
  app.put("/api/memory/:id", isReplitAuthenticated, async (req, res) => {
    const userId = getUserId(req);
    if (!userId) return res.status(401).json({ error: "not_authenticated" });

    const { id } = req.params;
    const { value } = req.body;
    if (!value) return res.status(400).json({ error: "value is required" });

    try {
      const entry = await storage.updateMemoryEntry(id, value.trim());
      res.json({ entry });
    } catch (error: any) {
      res.status(500).json({ error: error.message });
    }
  });

  // Delete memory entry
  app.delete("/api/memory/:id", isReplitAuthenticated, async (req, res) => {
    const userId = getUserId(req);
    if (!userId) return res.status(401).json({ error: "not_authenticated" });

    try {
      await storage.deleteMemoryEntry(req.params.id);
      res.json({ success: true });
    } catch (error: any) {
      res.status(500).json({ error: error.message });
    }
  });

  // Get today's calendar events
  app.get("/api/google-calendar/events/today", isReplitAuthenticated, async (req, res) => {
    const userId = getUserId(req);
    if (!userId) {
      return res.status(401).json({ error: "not_authenticated" });
    }
    
    try {
      const events = await getTodayEvents(userId);
      res.json({ events });
    } catch (error: any) {
      console.error("Get today's events error:", error.message);
      res.status(500).json({ error: error.message });
    }
  });
  
  // Get upcoming calendar events
  app.get("/api/google-calendar/events/upcoming", isReplitAuthenticated, async (req, res) => {
    const userId = getUserId(req);
    if (!userId) {
      return res.status(401).json({ error: "not_authenticated" });
    }
    
    const days = parseInt(req.query.days as string) || 7;
    
    try {
      const events = await getUpcomingEvents(userId, days);
      res.json({ events });
    } catch (error: any) {
      console.error("Get upcoming events error:", error.message);
      res.status(500).json({ error: error.message });
    }
  });
  
  // Search calendar events
  app.get("/api/google-calendar/events/search", isReplitAuthenticated, async (req, res) => {
    const userId = getUserId(req);
    if (!userId) {
      return res.status(401).json({ error: "not_authenticated" });
    }
    
    const query = req.query.q as string;
    
    try {
      const events = await listCalendarEvents(userId, { query, maxResults: 20 });
      res.json({ events });
    } catch (error: any) {
      console.error("Search events error:", error.message);
      res.status(500).json({ error: error.message });
    }
  });
  
  // Create calendar event
  app.post("/api/google-calendar/events", isReplitAuthenticated, async (req, res) => {
    const userId = getUserId(req);
    if (!userId) {
      return res.status(401).json({ error: "not_authenticated" });
    }
    
    const { summary, description, location, startDateTime, endDateTime, attendees } = req.body;
    
    if (!summary || !startDateTime || !endDateTime) {
      return res.status(400).json({ error: "summary, startDateTime, and endDateTime are required" });
    }
    
    try {
      const event = await createCalendarEvent(userId, {
        summary,
        description,
        location,
        startDateTime,
        endDateTime,
        attendees,
      });
      res.json({ event });
    } catch (error: any) {
      console.error("Create event error:", error.message);
      res.status(500).json({ error: error.message });
    }
  });

  // Spotify access request - public endpoint
  app.post("/api/spotify-access-request", async (req, res) => {
    const { email } = req.body;
    
    if (!email) {
      return res.status(400).json({ error: "E-Mail-Adresse ist erforderlich" });
    }
    
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) {
      return res.status(400).json({ error: "Ungültige E-Mail-Adresse" });
    }
    
    try {
      const { sendSpotifyAccessRequest } = await import("./resend");
      await sendSpotifyAccessRequest(email);
      res.json({ success: true, message: "Freischaltungsanfrage gesendet" });
    } catch (error: any) {
      console.error("Spotify access request error:", error.message);
      res.status(500).json({ error: "Fehler beim Senden der Anfrage" });
    }
  });

  // Contact form - public endpoint (no auth required)
  app.post("/api/contact", async (req, res) => {
    const { name, email } = req.body;
    
    if (!name || !email) {
      return res.status(400).json({ error: "Name und E-Mail sind erforderlich" });
    }
    
    // Basic email validation
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    if (!emailRegex.test(email)) {
      return res.status(400).json({ error: "Ungueltige E-Mail-Adresse" });
    }
    
    try {
      const { sendContactEmail } = await import("./resend");
      await sendContactEmail(name, email);
      res.json({ success: true, message: "Nachricht erfolgreich gesendet" });
    } catch (error: any) {
      console.error("Contact form error:", error.message);
      res.status(500).json({ error: "Fehler beim Senden der Nachricht" });
    }
  });

  return httpServer;
}
