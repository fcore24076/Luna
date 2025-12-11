import type { Express } from "express";
import { createServer, type Server } from "http";
import { storage } from "./storage";
import { getSpotifyClient, getAuthUrl, exchangeCodeForToken, isAuthenticated, logout, spotifyApiRequest } from "./spotify";
import type { NowPlayingResponse } from "@shared/types";

const GROQ_API_KEY = process.env.GROQ_API_KEY;

async function callGroq(messages: { role: string; content: string }[]): Promise<string> {
  const response = await fetch("https://api.groq.com/openai/v1/chat/completions", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      "Authorization": `Bearer ${GROQ_API_KEY}`,
    },
    body: JSON.stringify({
      model: "llama-3.1-8b-instant",
      messages,
      max_tokens: 150,
      temperature: 0.3,
    }),
  });
  
  if (!response.ok) {
    throw new Error(`Groq API error: ${response.statusText}`);
  }
  
  const data = await response.json();
  return data.choices[0]?.message?.content || "";
}

async function parseSpotifyCommand(userMessage: string): Promise<{ action: string | null; response: string }> {
  const systemPrompt = `Du bist ein freundlicher Musik-Assistent für Spotify. Analysiere die Nachricht und bestimme die Aktion.

Mögliche Aktionen:
- "play" - wenn der Nutzer abspielen/play/weiter spielen möchte
- "pause" - wenn der Nutzer pausieren/stoppen möchte  
- "next" - wenn der Nutzer den nächsten Song/skip/weiter möchte
- "previous" - wenn der Nutzer den vorherigen Song/zurück möchte
- null - wenn keine Aktion erkannt wird

Antworte NUR im JSON-Format:
{"action": "play|pause|next|previous|null", "response": "Kurze freundliche Antwort auf Deutsch"}`;

  const result = await callGroq([
    { role: "system", content: systemPrompt },
    { role: "user", content: userMessage },
  ]);
  
  try {
    const parsed = JSON.parse(result);
    return { action: parsed.action, response: parsed.response };
  } catch {
    return { action: null, response: result };
  }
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

  // Chatbot endpoint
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
      const { action, response } = await parseSpotifyCommand(message);
      let actionExecuted = false;
      let actionError: string | null = null;
      
      if (action && await isAuthenticated()) {
        try {
          switch (action) {
            case "play":
              await spotifyApiRequest("/play", "PUT");
              actionExecuted = true;
              break;
            case "pause":
              await spotifyApiRequest("/pause", "PUT");
              actionExecuted = true;
              break;
            case "next":
              await spotifyApiRequest("/next", "POST");
              actionExecuted = true;
              break;
            case "previous":
              await spotifyApiRequest("/previous", "POST");
              actionExecuted = true;
              break;
          }
        } catch (err: any) {
          actionError = err.message;
        }
      }
      
      res.json({
        response,
        action,
        actionExecuted,
        actionError,
      });
    } catch (error: any) {
      console.error("Chat error:", error.message);
      res.status(500).json({ error: error.message });
    }
  });

  return httpServer;
}
