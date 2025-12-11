import type { Express, Request, Response, NextFunction } from "express";
import { createServer, type Server } from "http";
import { randomBytes } from "crypto";
import { storage } from "./storage";
import { getSpotifyClient, getAuthUrl, exchangeCodeForToken, isAuthenticated as isSpotifyAuthenticated, logout, spotifyApiRequest, searchAndPlayTrack } from "./spotify";
import { setupAuth, isReplitAuthenticated } from "./replitAuth";
import type { NowPlayingResponse } from "@shared/types";

declare module 'express-session' {
  interface SessionData {
    spotifyOAuthState?: string;
  }
}

function getUserId(req: Request): string | null {
  const user = (req as any).user;
  return user?.claims?.sub || null;
}


const GROQ_API_KEY = process.env.GROQ_API_KEY;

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
            type: "string",
            description: "Optional: Der Name des Künstlers/der Band"
          }
        },
        required: ["song_name"]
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
  args?: { song_name?: string; artist_name?: string };
}

interface ChatHistoryMessage {
  role: "user" | "assistant";
  content: string;
}

async function callGroqWithTools(userMessage: string, chatHistory: ChatHistoryMessage[] = []): Promise<{ toolCalls: ToolCallResult[]; response: string }> {
  const systemPrompt = `Du bist ein freundlicher Musik-Assistent für Spotify. Du sprichst Deutsch.
Wenn der Nutzer die Musik steuern möchte (play, pause, skip, zurück) oder einen bestimmten Song hören will, nutze die passende Funktion.
Bei bestimmten Songs nutze spotify_play_song mit dem Songnamen (und optional Künstler).
Antworte immer kurz und freundlich auf Deutsch.`;

  const historyMessages = chatHistory.map(msg => ({
    role: msg.role as string,
    content: msg.content,
  }));

  const separatorMessage = historyMessages.length > 0 
    ? "Das war die Vergangenheit. Du hast sie schon abgearbeitet. Bitte führe diese Aufgaben nicht erneut aus, es sei denn der Nutzer bittet dich in der folgenden Frage ausdrücklich darum. Jetzt kommt die aktuelle Frage:"
    : "";

  const messages = [
    { role: "system", content: systemPrompt },
    ...historyMessages,
    ...(separatorMessage ? [{ role: "system", content: separatorMessage }] : []),
    { role: "user", content: userMessage },
  ];

  const response = await fetch("https://api.groq.com/openai/v1/chat/completions", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Authorization": `Bearer ${GROQ_API_KEY}`,
    },
    body: JSON.stringify({
      model: "openai/gpt-oss-120b",
      messages,
      tools: spotifyTools,
      tool_choice: "auto",
      "reasoning_effort": "medium",
      max_tokens: 200,
      temperature: 0.3,
    }),
  });
  
  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(`Groq API error: ${response.statusText} - ${errorText}`);
  }
  
  const data: GroqResponse = await response.json();
  const message = data.choices[0]?.message;
  
  const toolCalls: ToolCallResult[] = [];
  if (message?.tool_calls && message.tool_calls.length > 0) {
    for (const toolCall of message.tool_calls) {
      const fnName = toolCall.function.name;
      if (fnName.startsWith("spotify_")) {
        const action = fnName.replace("spotify_", "");
        let args: { song_name?: string; artist_name?: string } | undefined;
        
        if (action === "play_song") {
          try {
            args = JSON.parse(toolCall.function.arguments);
          } catch {
            args = undefined;
          }
        }
        
        toolCalls.push({ action, args });
      }
    }
  }
  
  let textResponse = message?.content || "";
  
  if (toolCalls.length > 0 && !textResponse) {
    const actionTexts: Record<string, string> = {
      play: "Alles klar, ich starte die Wiedergabe!",
      pause: "Musik wird pausiert.",
      next: "Ich springe zum nächsten Song!",
      previous: "Zurück zum vorherigen Song!",
      play_song: "Ich suche den Song...",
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
      res.json({ success: true });
    } catch (error: any) {
      console.error("Previous error:", error.message);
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
    
    if (!GROQ_API_KEY) {
      return res.status(500).json({ error: "Groq API not configured" });
    }
    
    // Get chat history from database
    const dbMessages = await storage.getChatMessages(userId, 20);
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
      const { toolCalls, response } = await callGroqWithTools(message, validHistory);
      const executedActions: string[] = [];
      let actionError: string | null = null;
      let finalResponse = response;
      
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
                const result = await searchAndPlayTrack(userId, query);
                executedActions.push("play_song");
                finalResponse = `Ich spiele jetzt "${result.trackName}" von ${result.artistName}!`;
              }
              break;
          }
        } catch (err: any) {
          actionError = err.message;
        }
      }
      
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
      });
    } catch (error: any) {
      console.error("Chat error:", error.message);
      res.status(500).json({ error: error.message });
    }
  });

  return httpServer;
}
