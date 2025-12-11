import type { Express } from "express";
import { createServer, type Server } from "http";
import { storage } from "./storage";
import { getUncachableSpotifyClient } from "./spotify";
import type { NowPlayingResponse } from "@shared/types";

export async function registerRoutes(
  httpServer: Server,
  app: Express
): Promise<Server> {
  // Spotify Now Playing API endpoint
  app.get("/api/now-playing", async (req, res) => {
    try {
      const spotify = await getUncachableSpotifyClient();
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
      res.status(500).json({
        error: "spotify_error",
        message: error.message || "Failed to fetch currently playing track",
      });
    }
  });

  return httpServer;
}
