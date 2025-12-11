// Custom Spotify OAuth Integration
import { SpotifyApi } from "@spotify/web-api-ts-sdk";

const SPOTIFY_CLIENT_ID = process.env.SPOTIFY_CLIENT_ID!;
const SPOTIFY_CLIENT_SECRET = process.env.SPOTIFY_CLIENT_SECRET!;

// In-memory token storage (for single user)
let tokenData: {
  accessToken: string;
  refreshToken: string;
  expiresAt: number;
} | null = null;

export function getRedirectUri(host: string): string {
  const protocol = host.includes('localhost') ? 'http' : 'https';
  return `${protocol}://${host}/api/callback`;
}

export function getAuthUrl(host: string): string {
  const redirectUri = getRedirectUri(host);
  const scopes = [
    'user-read-currently-playing',
    'user-read-playback-state',
    'user-read-recently-played'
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
  
  tokenData = {
    accessToken: data.access_token,
    refreshToken: data.refresh_token,
    expiresAt: Date.now() + (data.expires_in * 1000)
  };
}

async function refreshAccessToken(): Promise<void> {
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
    tokenData = null;
    throw new Error('Token refresh failed - please login again');
  }
  
  const data = await response.json();
  
  tokenData = {
    accessToken: data.access_token,
    refreshToken: data.refresh_token || tokenData.refreshToken,
    expiresAt: Date.now() + (data.expires_in * 1000)
  };
}

export function isAuthenticated(): boolean {
  return tokenData !== null;
}

export function logout(): void {
  tokenData = null;
}

export async function getSpotifyClient(): Promise<SpotifyApi> {
  if (!tokenData) {
    throw new Error('Not authenticated - please login with Spotify');
  }
  
  // Refresh token if expired or about to expire (within 5 minutes)
  if (Date.now() > tokenData.expiresAt - 300000) {
    await refreshAccessToken();
  }
  
  const spotify = SpotifyApi.withAccessToken(SPOTIFY_CLIENT_ID, {
    access_token: tokenData.accessToken,
    token_type: "Bearer",
    expires_in: Math.floor((tokenData.expiresAt - Date.now()) / 1000),
    refresh_token: tokenData.refreshToken,
  });
  
  return spotify;
}

// Direct API call for player controls (more reliable than SDK)
export async function spotifyApiRequest(endpoint: string, method: string = 'PUT'): Promise<void> {
  if (!tokenData) {
    throw new Error('Not authenticated - please login with Spotify');
  }
  
  // Refresh token if expired or about to expire
  if (Date.now() > tokenData.expiresAt - 300000) {
    await refreshAccessToken();
  }
  
  const response = await fetch(`https://api.spotify.com/v1/me/player${endpoint}`, {
    method,
    headers: {
      'Authorization': `Bearer ${tokenData.accessToken}`,
      'Content-Type': 'application/json'
    }
  });
  
  if (!response.ok && response.status !== 204) {
    const errorText = await response.text();
    throw new Error(errorText || `Spotify API error: ${response.status}`);
  }
}
