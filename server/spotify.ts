// Custom Spotify OAuth Integration with Database Token Storage
import { SpotifyApi } from "@spotify/web-api-ts-sdk";
import { db } from "./db";
import { spotifyTokens } from "@shared/schema";
import { eq } from "drizzle-orm";

const SPOTIFY_CLIENT_ID = process.env.SPOTIFY_CLIENT_ID!;
const SPOTIFY_CLIENT_SECRET = process.env.SPOTIFY_CLIENT_SECRET!;
const TOKEN_ID = "default";

// Erlaubte Redirect URIs für verschiedene Deployments
const ALLOWED_REDIRECT_URIS = [
  'https://spotify-announcer--pankhurl.replit.app/api/callback',
  'https://fcore2407.com/api/callback'
];

interface TokenData {
  accessToken: string;
  refreshToken: string;
  expiresAt: number;
}

let cachedToken: TokenData | null = null;

async function loadTokenFromDb(): Promise<TokenData | null> {
  if (cachedToken) return cachedToken;
  
  const result = await db.select().from(spotifyTokens).where(eq(spotifyTokens.id, TOKEN_ID));
  if (result.length > 0) {
    cachedToken = {
      accessToken: result[0].accessToken,
      refreshToken: result[0].refreshToken,
      expiresAt: result[0].expiresAt,
    };
    return cachedToken;
  }
  return null;
}

async function saveTokenToDb(token: TokenData): Promise<void> {
  cachedToken = token;
  await db
    .insert(spotifyTokens)
    .values({
      id: TOKEN_ID,
      accessToken: token.accessToken,
      refreshToken: token.refreshToken,
      expiresAt: token.expiresAt,
    })
    .onConflictDoUpdate({
      target: spotifyTokens.id,
      set: {
        accessToken: token.accessToken,
        refreshToken: token.refreshToken,
        expiresAt: token.expiresAt,
      },
    });
}

async function deleteTokenFromDb(): Promise<void> {
  cachedToken = null;
  await db.delete(spotifyTokens).where(eq(spotifyTokens.id, TOKEN_ID));
}

export function getRedirectUri(host: string): string {
  const protocol = host.includes('localhost') ? 'http' : 'https';
  return `${protocol}://${host}/api/callback`;
}

export function getAuthUrl(host: string): string {
  const redirectUri = getRedirectUri(host);
  const scopes = [
    'user-read-currently-playing',
    'user-read-playback-state',
    'user-read-recently-played',
    'user-modify-playback-state'
  ].join(' ');
  
  const params = new URLSearchParams({
    client_id: SPOTIFY_CLIENT_ID,
    response_type: 'code',
    redirect_uri: redirectUri,
    scope: scopes,
    show_dialog: 'true'
  });
  
  return `https://accounts.spotify.com/authorize?${params.toString()}`;
}

export async function exchangeCodeForToken(code: string, host: string): Promise<void> {
  const redirectUri = getRedirectUri(host);
  
  const response = await fetch('https://accounts.spotify.com/api/token', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded',
      'Authorization': 'Basic ' + Buffer.from(`${SPOTIFY_CLIENT_ID}:${SPOTIFY_CLIENT_SECRET}`).toString('base64')
    },
    body: new URLSearchParams({
      grant_type: 'authorization_code',
      code,
      redirect_uri: redirectUri
    })
  });
  
  if (!response.ok) {
    const error = await response.text();
    throw new Error(`Token exchange failed: ${error}`);
  }
  
  const data = await response.json();
  
  await saveTokenToDb({
    accessToken: data.access_token,
    refreshToken: data.refresh_token,
    expiresAt: Date.now() + (data.expires_in * 1000)
  });
}

async function refreshAccessToken(): Promise<void> {
  const tokenData = await loadTokenFromDb();
  if (!tokenData?.refreshToken) {
    throw new Error('No refresh token available');
  }
  
  const response = await fetch('https://accounts.spotify.com/api/token', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/x-www-form-urlencoded',
      'Authorization': 'Basic ' + Buffer.from(`${SPOTIFY_CLIENT_ID}:${SPOTIFY_CLIENT_SECRET}`).toString('base64')
    },
    body: new URLSearchParams({
      grant_type: 'refresh_token',
      refresh_token: tokenData.refreshToken
    })
  });
  
  if (!response.ok) {
    await deleteTokenFromDb();
    throw new Error('Token refresh failed - please login again');
  }
  
  const data = await response.json();
  
  await saveTokenToDb({
    accessToken: data.access_token,
    refreshToken: data.refresh_token || tokenData.refreshToken,
    expiresAt: Date.now() + (data.expires_in * 1000)
  });
}

export async function isAuthenticated(): Promise<boolean> {
  const token = await loadTokenFromDb();
  return token !== null;
}

export async function logout(): Promise<void> {
  await deleteTokenFromDb();
}

export async function getSpotifyClient(): Promise<SpotifyApi> {
  let tokenData = await loadTokenFromDb();
  if (!tokenData) {
    throw new Error('Not authenticated - please login with Spotify');
  }
  
  if (Date.now() > tokenData.expiresAt - 300000) {
    await refreshAccessToken();
    tokenData = await loadTokenFromDb();
  }
  
  const spotify = SpotifyApi.withAccessToken(SPOTIFY_CLIENT_ID, {
    access_token: tokenData!.accessToken,
    token_type: "Bearer",
    expires_in: Math.floor((tokenData!.expiresAt - Date.now()) / 1000),
    refresh_token: tokenData!.refreshToken,
  });
  
  return spotify;
}

export async function spotifyApiRequest(endpoint: string, method: string = 'PUT', body?: object): Promise<void> {
  let tokenData = await loadTokenFromDb();
  if (!tokenData) {
    throw new Error('Not authenticated - please login with Spotify');
  }
  
  if (Date.now() > tokenData.expiresAt - 300000) {
    await refreshAccessToken();
    tokenData = await loadTokenFromDb();
  }
  
  const response = await fetch(`https://api.spotify.com/v1/me/player${endpoint}`, {
    method,
    headers: {
      'Authorization': `Bearer ${tokenData!.accessToken}`,
      'Content-Type': 'application/json'
    },
    body: body ? JSON.stringify(body) : undefined
  });
  
  if (!response.ok && response.status !== 204) {
    const errorText = await response.text();
    throw new Error(errorText || `Spotify API error: ${response.status}`);
  }
}

export async function searchAndPlayTrack(query: string): Promise<{ trackName: string; artistName: string }> {
  let tokenData = await loadTokenFromDb();
  if (!tokenData) {
    throw new Error('Not authenticated - please login with Spotify');
  }
  
  if (Date.now() > tokenData.expiresAt - 300000) {
    await refreshAccessToken();
    tokenData = await loadTokenFromDb();
  }
  
  const searchParams = new URLSearchParams({
    q: query,
    type: 'track',
    limit: '1'
  });
  
  const searchResponse = await fetch(`https://api.spotify.com/v1/search?${searchParams}`, {
    headers: {
      'Authorization': `Bearer ${tokenData!.accessToken}`
    }
  });
  
  if (!searchResponse.ok) {
    throw new Error('Suche fehlgeschlagen');
  }
  
  const searchData = await searchResponse.json();
  const track = searchData.tracks?.items?.[0];
  
  if (!track) {
    throw new Error('Kein Song gefunden');
  }
  
  const playResponse = await fetch('https://api.spotify.com/v1/me/player/play', {
    method: 'PUT',
    headers: {
      'Authorization': `Bearer ${tokenData!.accessToken}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      uris: [track.uri]
    })
  });
  
  if (!playResponse.ok && playResponse.status !== 204) {
    const errorText = await playResponse.text();
    throw new Error(errorText || 'Wiedergabe fehlgeschlagen');
  }
  
  return {
    trackName: track.name,
    artistName: track.artists.map((a: { name: string }) => a.name).join(', ')
  };
}
