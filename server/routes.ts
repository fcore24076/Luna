import type { Express } from "express";
import { createServer, type Server } from "http";
import { storage } from "./storage";
import { getSpotifyClient, getAuthUrl, exchangeCodeForToken, isAuthenticated, logout, spotifyApiRequest } from "./spotify";
import type { NowPlayingResponse } from "@shared/types";

const GROQ_API_KEY = process.env.GROQ_API_KEY;

const spotifyTools = [
  {
    type: "function",
    function: {
      name: "spotify_play",
      description: "Startet die Wiedergabe / spielt Musik ab. Nutze diese Funktion wenn der Nutzer 'play', 'abspielen', 'weiter spielen', 'starten' oder ähnliches sagt.",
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

async function callGroqWithTools(userMessage: string): Promise<{ toolCalls: string[]; response: string }> {
  const systemPrompt = `Du bist ein freundlicher Musik-Assistent für Spotify. Du sprichst Deutsch.
Wenn der Nutzer die Musik steuern möchte (play, pause, skip, zurück), nutze die passende Funktion.
Antworte immer kurz und freundlich auf Deutsch.`;

  const response = await fetch("https://api.groq.com/openai/v1/chat/completions", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Authorization": `Bearer ${GROQ_API_KEY}`,
    },
    body: JSON.stringify({
      model: "llama-3.3-70b-versatile",
      messages: [
        { role: "system", content: systemPrompt },
        { role: "user", content: userMessage },
      ],
      tools: spotifyTools,
      tool_choice: "auto",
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
  
  const toolCalls: string[] = [];
  if (message?.tool_calls && message.tool_calls.length > 0) {
    for (const toolCall of message.tool_calls) {
      const fnName = toolCall.function.name;
      if (fnName.startsWith("spotify_")) {
        toolCalls.push(fnName.replace("spotify_", ""));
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
    };
    textResponse = toolCalls.map(t => actionTexts[t] || "Erledigt!").join(" ");
  }
  
  return { toolCalls, response: textResponse };
}

export async function registerRoutes(
  httpServer: Server,
  app: Express
): Promise<Server> {
  
  // Auth status endpoint
  app.get("/api/auth/status", async (req, res) => {
    res.json({ authenticated: await isAuthenticated() });
  });
  
  // Login redirect to Spotify
  app.get("/api/login", (req, res) => {
    const host = req.get('host') || 'localhost:5000';
    const authUrl = getAuthUrl(host);
    res.redirect(authUrl);
  });
  
  // OAuth callback from Spotify
  app.get("/api/callback", async (req, res) => {
    const code = req.query.code as string;
    const error = req.query.error as string;
    
    if (error) {
      return res.redirect('/?error=' + encodeURIComponent(error));
    }
    
    if (!code) {
      return res.redirect('/?error=no_code');
    }
    
    try {
      const host = req.get('host') || 'localhost:5000';
      await exchangeCodeForToken(code, host);
      res.redirect('/');
    } catch (err: any) {
      console.error('OAuth callback error:', err.message);
      res.redirect('/?error=' + encodeURIComponent(err.message));
    }
  });
  
  // Logout endpoint
  app.post("/api/logout", async (req, res) => {
    await logout();
    res.json({ success: true });
  });

  // Spotify Now Playing API endpoint
  app.get("/api/now-playing", async (req, res) => {
    if (!(await isAuthenticated())) {
      return res.status(401).json({
        error: "not_authenticated",
        message: "Please login with Spotify first",
      });
    }
    
    try {
      const spotify = await getSpotifyClient();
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
      
      // If token error, suggest re-login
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

  // Playback control: Play
  app.post("/api/player/play", async (req, res) => {
    if (!(await isAuthenticated())) {
      return res.status(401).json({ error: "not_authenticated" });
    }
    try {
      await spotifyApiRequest("/play", "PUT");
      res.json({ success: true });
    } catch (error: any) {
      console.error("Play error:", error.message);
      res.status(500).json({ error: error.message });
    }
  });

  // Playback control: Pause
  app.post("/api/player/pause", async (req, res) => {
    if (!(await isAuthenticated())) {
      return res.status(401).json({ error: "not_authenticated" });
    }
    try {
      await spotifyApiRequest("/pause", "PUT");
      res.json({ success: true });
    } catch (error: any) {
      console.error("Pause error:", error.message);
      res.status(500).json({ error: error.message });
    }
  });

  // Playback control: Next track
  app.post("/api/player/next", async (req, res) => {
    if (!(await isAuthenticated())) {
      return res.status(401).json({ error: "not_authenticated" });
    }
    try {
      await spotifyApiRequest("/next", "POST");
      res.json({ success: true });
    } catch (error: any) {
      console.error("Next error:", error.message);
      res.status(500).json({ error: error.message });
    }
  });

  // Playback control: Previous track
  app.post("/api/player/previous", async (req, res) => {
    if (!(await isAuthenticated())) {
      return res.status(401).json({ error: "not_authenticated" });
    }
    try {
      await spotifyApiRequest("/previous", "POST");
      res.json({ success: true });
    } catch (error: any) {
      console.error("Previous error:", error.message);
      res.status(500).json({ error: error.message });
    }
  });

  // Chatbot endpoint with function calling
  app.post("/api/chat", async (req, res) => {
    if (!(await isAuthenticated())) {
      return res.status(401).json({ error: "not_authenticated" });
    }
    
    const { message } = req.body;
    
    if (!message || typeof message !== "string") {
      return res.status(400).json({ error: "Message required" });
    }
    
    if (!GROQ_API_KEY) {
      return res.status(500).json({ error: "Groq API not configured" });
    }
    
    try {
      const { toolCalls, response } = await callGroqWithTools(message);
      const executedActions: string[] = [];
      let actionError: string | null = null;
      
      for (const action of toolCalls) {
        try {
          switch (action) {
            case "play":
              await spotifyApiRequest("/play", "PUT");
              executedActions.push("play");
              break;
            case "pause":
              await spotifyApiRequest("/pause", "PUT");
              executedActions.push("pause");
              break;
            case "next":
              await spotifyApiRequest("/next", "POST");
              executedActions.push("next");
              break;
            case "previous":
              await spotifyApiRequest("/previous", "POST");
              executedActions.push("previous");
              break;
          }
        } catch (err: any) {
          actionError = err.message;
        }
      }
      
      res.json({
        response,
        actions: toolCalls,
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
