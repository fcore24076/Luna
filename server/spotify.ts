// Per-User Spotify OAuth Integration with Database Token Storage
import { SpotifyApi } from "@spotify/web-api-ts-sdk";
import { db } from "./db";
import { spotifyTokens } from "@shared/schema";
import { eq } from "drizzle-orm";

const SPOTIFY_CLIENT_ID = process.env.SPOTIFY_CLIENT_ID!;
const SPOTIFY_CLIENT_SECRET = process.env.SPOTIFY_CLIENT_SECRET!;

interface TokenData {
  accessToken: string;
  refreshToken: string;
  expiresAt: number;
}

// Per-user token cache
const tokenCache = new Map<string, TokenData>();

async function loadTokenFromDb(userId: string): Promise<TokenData | null> {
  const cached = tokenCache.get(userId);
  if (cached) return cached;
  
  const result = await db.select().from(spotifyTokens).where(eq(spotifyTokens.userId, userId));
  if (result.length > 0) {
    const token = {
      accessToken: result[0].accessToken,
      refreshToken: result[0].refreshToken,
      expiresAt: result[0].expiresAt,
    };
    tokenCache.set(userId, token);
    return token;
  }
  return null;
}

async function saveTokenToDb(userId: string, token: TokenData): Promise<void> {
  tokenCache.set(userId, token);
  await db
    .insert(spotifyTokens)
    .values({
      userId,
      accessToken: token.accessToken,
      refreshToken: token.refreshToken,
      expiresAt: token.expiresAt,
    })
    .onConflictDoUpdate({
      target: spotifyTokens.userId,
      set: {
        accessToken: token.accessToken,
        refreshToken: token.refreshToken,
        expiresAt: token.expiresAt,
      },
    });
}

async function deleteTokenFromDb(userId: string): Promise<void> {
  tokenCache.delete(userId);
  await db.delete(spotifyTokens).where(eq(spotifyTokens.userId, userId));
}

export function getRedirectUri(host: string): string {
  const protocol = host.includes('localhost') ? 'http' : 'https';
  return `${protocol}://${host}/api/callback`;
}

export function getAuthUrl(host: string, state: string): string {
  const redirectUri = getRedirectUri(host);
  const scopes = [
    'user-read-currently-playing',
    'user-read-playback-state',
    'user-read-recently-played',
    'user-modify-playback-state',
    'playlist-read-private',
    'playlist-modify-public',
    'playlist-modify-private'
  ].join(' ');
  
  const params = new URLSearchParams({
    client_id: SPOTIFY_CLIENT_ID,
    response_type: 'code',
    redirect_uri: redirectUri,
    scope: scopes,
    show_dialog: 'true',
    state: state
  });
  
  return `https://accounts.spotify.com/authorize?${params.toString()}`;
}

export async function exchangeCodeForToken(code: string, host: string, userId: string): Promise<void> {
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
  
  await saveTokenToDb(userId, {
    accessToken: data.access_token,
    refreshToken: data.refresh_token,
    expiresAt: Date.now() + (data.expires_in * 1000)
  });
}

async function refreshAccessToken(userId: string): Promise<void> {
  const tokenData = await loadTokenFromDb(userId);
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
    await deleteTokenFromDb(userId);
    throw new Error('Token refresh failed - please login again');
  }
  
  const data = await response.json();
  
  await saveTokenToDb(userId, {
    accessToken: data.access_token,
    refreshToken: data.refresh_token || tokenData.refreshToken,
    expiresAt: Date.now() + (data.expires_in * 1000)
  });
}

export async function isAuthenticated(userId: string): Promise<boolean> {
  const token = await loadTokenFromDb(userId);
  return token !== null;
}

export async function logout(userId: string): Promise<void> {
  await deleteTokenFromDb(userId);
}

export async function getSpotifyClient(userId: string): Promise<SpotifyApi> {
  let tokenData = await loadTokenFromDb(userId);
  if (!tokenData) {
    throw new Error('Not authenticated - please login with Spotify');
  }
  
  if (Date.now() > tokenData.expiresAt - 300000) {
    await refreshAccessToken(userId);
    tokenData = await loadTokenFromDb(userId);
  }
  
  const spotify = SpotifyApi.withAccessToken(SPOTIFY_CLIENT_ID, {
    access_token: tokenData!.accessToken,
    token_type: "Bearer",
    expires_in: Math.floor((tokenData!.expiresAt - Date.now()) / 1000),
    refresh_token: tokenData!.refreshToken,
  });
  
  return spotify;
}

export async function spotifyApiRequest(userId: string, endpoint: string, method: string = 'PUT', body?: object): Promise<void> {
  let tokenData = await loadTokenFromDb(userId);
  if (!tokenData) {
    throw new Error('Not authenticated - please login with Spotify');
  }
  
  if (Date.now() > tokenData.expiresAt - 300000) {
    await refreshAccessToken(userId);
    tokenData = await loadTokenFromDb(userId);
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

export async function searchAndPlayTrack(userId: string, query: string): Promise<{ trackName: string; artistName: string; albumCover?: string }> {
  let tokenData = await loadTokenFromDb(userId);
  if (!tokenData) {
    throw new Error('Not authenticated - please login with Spotify');
  }
  
  if (Date.now() > tokenData.expiresAt - 300000) {
    await refreshAccessToken(userId);
    tokenData = await loadTokenFromDb(userId);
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
    artistName: track.artists.map((a: { name: string }) => a.name).join(', '),
    albumCover: track.album?.images?.[0]?.url
  };
}

export async function addToQueue(userId: string, query: string): Promise<{ trackName: string; artistName: string }> {
  let tokenData = await loadTokenFromDb(userId);
  if (!tokenData) {
    throw new Error('Not authenticated - please login with Spotify');
  }
  
  if (Date.now() > tokenData.expiresAt - 300000) {
    await refreshAccessToken(userId);
    tokenData = await loadTokenFromDb(userId);
  }
  
  const searchParams = new URLSearchParams({
    q: query,
    type: 'track',
    limit: '1'
  });
  
  const searchResponse = await fetch(`https://api.spotify.com/v1/search?${searchParams}`, {
    headers: { 'Authorization': `Bearer ${tokenData!.accessToken}` }
  });
  
  if (!searchResponse.ok) {
    throw new Error('Suche fehlgeschlagen');
  }
  
  const searchData = await searchResponse.json();
  const track = searchData.tracks?.items?.[0];
  
  if (!track) {
    throw new Error('Kein Song gefunden');
  }
  
  // Hole aktives Gerät für zuverlässigere Queue-Operation
  const devicesResponse = await fetch('https://api.spotify.com/v1/me/player/devices', {
    headers: { 'Authorization': `Bearer ${tokenData!.accessToken}` }
  });
  
  let deviceId = '';
  if (devicesResponse.ok) {
    const devicesData = await devicesResponse.json();
    const activeDevice = devicesData.devices?.find((d: any) => d.is_active);
    if (activeDevice) {
      deviceId = activeDevice.id;
    }
  }
  
  // Queue mit device_id für Zuverlässigkeit
  const queueUrl = deviceId 
    ? `https://api.spotify.com/v1/me/player/queue?uri=${encodeURIComponent(track.uri)}&device_id=${deviceId}`
    : `https://api.spotify.com/v1/me/player/queue?uri=${encodeURIComponent(track.uri)}`;
    
  const queueResponse = await fetch(queueUrl, {
    method: 'POST',
    headers: { 'Authorization': `Bearer ${tokenData!.accessToken}` }
  });
  
  if (!queueResponse.ok && queueResponse.status !== 204) {
    const errorText = await queueResponse.text();
    throw new Error(errorText || 'Zur Warteschlange hinzufügen fehlgeschlagen');
  }
  
  return {
    trackName: track.name,
    artistName: track.artists.map((a: { name: string }) => a.name).join(', ')
  };
}

// Autoplay-Funktion: Verwaltet die "Lunas Songs" Playlist
const LUNA_PLAYLIST_NAME = "Lunas Songs";

// Cache für Playlist-IDs pro User (vermeidet wiederholte API-Aufrufe)
const lunaPlaylistCache = new Map<string, string>();

interface PlaylistInfo {
  playlistId: string;
  trackCount: number;
  isNew: boolean;
}

async function getOrCreateLunaPlaylist(userId: string, accessToken: string): Promise<PlaylistInfo> {
  // Hole Playlists und User-ID parallel
  const [playlistsResponse, userResponse] = await Promise.all([
    fetch('https://api.spotify.com/v1/me/playlists?limit=50', {
      headers: { 'Authorization': `Bearer ${accessToken}` }
    }),
    fetch('https://api.spotify.com/v1/me', {
      headers: { 'Authorization': `Bearer ${accessToken}` }
    })
  ]);
  
  if (!playlistsResponse.ok) {
    throw new Error('Playlists konnten nicht abgerufen werden');
  }
  
  const playlistsData = await playlistsResponse.json();
  const lunaPlaylist = playlistsData.items?.find((p: any) => p.name === LUNA_PLAYLIST_NAME);
  
  if (lunaPlaylist) {
    // Playlist existiert - prüfe Cache für ID und gib Track-Anzahl zurück
    lunaPlaylistCache.set(userId, lunaPlaylist.id);
    return {
      playlistId: lunaPlaylist.id,
      trackCount: lunaPlaylist.tracks?.total || 0,
      isNew: false
    };
  }
  
  // Playlist existiert nicht, erstelle sie
  if (!userResponse.ok) {
    throw new Error('User-Daten konnten nicht abgerufen werden');
  }
  
  const userData = await userResponse.json();
  
  const createResponse = await fetch(`https://api.spotify.com/v1/users/${userData.id}/playlists`, {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${accessToken}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({
      name: LUNA_PLAYLIST_NAME,
      description: 'Songs, die Luna für dich abspielt',
      public: false
    })
  });
  
  if (!createResponse.ok) {
    throw new Error('Playlist konnte nicht erstellt werden');
  }
  
  const newPlaylist = await createResponse.json();
  lunaPlaylistCache.set(userId, newPlaylist.id);
  return {
    playlistId: newPlaylist.id,
    trackCount: 0,
    isNew: true
  };
}

export async function searchAndPlayTrackWithAutoplay(userId: string, query: string): Promise<{ trackName: string; artistName: string; albumCover?: string }> {
  let tokenData = await loadTokenFromDb(userId);
  if (!tokenData) {
    throw new Error('Not authenticated - please login with Spotify');
  }
  
  if (Date.now() > tokenData.expiresAt - 300000) {
    await refreshAccessToken(userId);
    tokenData = await loadTokenFromDb(userId);
  }
  
  const accessToken = tokenData!.accessToken;
  
  // Schritt 1: Pausiere aktuelle Wiedergabe und hole aktives Gerät
  let deviceId = '';
  try {
    const devicesResponse = await fetch('https://api.spotify.com/v1/me/player/devices', {
      headers: { 'Authorization': `Bearer ${accessToken}` }
    });
    if (devicesResponse.ok) {
      const devicesData = await devicesResponse.json();
      const activeDevice = devicesData.devices?.find((d: any) => d.is_active);
      if (activeDevice) {
        deviceId = activeDevice.id;
      }
    }
    
    // Pausiere Wiedergabe
    await fetch('https://api.spotify.com/v1/me/player/pause', {
      method: 'PUT',
      headers: { 'Authorization': `Bearer ${accessToken}` }
    });
  } catch (e) {
    console.log('[Autoplay] Pause fehlgeschlagen (evtl. nichts am Spielen)');
  }
  
  // Schritt 2: Suche Song und prüfe/erstelle Playlist parallel
  const [searchResponse, playlistInfo] = await Promise.all([
    fetch(`https://api.spotify.com/v1/search?${new URLSearchParams({ q: query, type: 'track', limit: '1' })}`, {
      headers: { 'Authorization': `Bearer ${accessToken}` }
    }),
    getOrCreateLunaPlaylist(userId, accessToken)
  ]);
  
  if (!searchResponse.ok) {
    throw new Error('Suche fehlgeschlagen');
  }
  
  const searchData = await searchResponse.json();
  const track = searchData.tracks?.items?.[0];
  
  if (!track) {
    throw new Error('Kein Song gefunden');
  }
  
  const { playlistId, trackCount, isNew } = playlistInfo;
  
  // Schritt 3: Playlist leeren (falls nötig) und warten
  if (!isNew && trackCount > 0) {
    console.log(`[Autoplay] Playlist hat ${trackCount} Tracks, leere sie zuerst...`);
    const clearResponse = await fetch(`https://api.spotify.com/v1/playlists/${playlistId}/tracks`, {
      method: 'PUT',
      headers: {
        'Authorization': `Bearer ${accessToken}`,
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ uris: [] })
    });
    
    if (!clearResponse.ok) {
      console.error('[Autoplay] Fehler beim Leeren der Playlist');
    }
    // Warte bis Spotify die Änderung verarbeitet hat
    await new Promise(resolve => setTimeout(resolve, 500));
  }
  
  // Schritt 4: Song zur Playlist hinzufügen
  const addResponse = await fetch(`https://api.spotify.com/v1/playlists/${playlistId}/tracks`, {
    method: 'POST',
    headers: {
      'Authorization': `Bearer ${accessToken}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify({ uris: [track.uri] })
  });
  
  if (!addResponse.ok) {
    throw new Error('Song konnte nicht zur Playlist hinzugefügt werden');
  }
  
  // Warte bis Spotify den Track indiziert hat
  await new Promise(resolve => setTimeout(resolve, 500));
  
  // Schritt 5: Starte Wiedergabe mit Playlist-Kontext auf spezifischem Gerät
  const playBody: any = {
    context_uri: `spotify:playlist:${playlistId}`,
    offset: { uri: track.uri }
  };
  
  const playUrl = deviceId 
    ? `https://api.spotify.com/v1/me/player/play?device_id=${deviceId}`
    : 'https://api.spotify.com/v1/me/player/play';
  
  const playResponse = await fetch(playUrl, {
    method: 'PUT',
    headers: {
      'Authorization': `Bearer ${accessToken}`,
      'Content-Type': 'application/json'
    },
    body: JSON.stringify(playBody)
  });
  
  if (!playResponse.ok && playResponse.status !== 204) {
    const errorText = await playResponse.text();
    throw new Error(errorText || 'Wiedergabe fehlgeschlagen');
  }
  
  console.log(`[Autoplay] ${track.name} wird abgespielt (Playlist: ${isNew ? 'neu erstellt' : 'existierte bereits'}, Device: ${deviceId || 'default'})`);
  
  return {
    trackName: track.name,
    artistName: track.artists.map((a: { name: string }) => a.name).join(', '),
    albumCover: track.album?.images?.[0]?.url
  };
}

export async function searchTracks(userId: string, query: string, limit: number = 5): Promise<Array<{ name: string; artist: string; album: string }>> {
  let tokenData = await loadTokenFromDb(userId);
  if (!tokenData) {
    throw new Error('Not authenticated - please login with Spotify');
  }
  
  if (Date.now() > tokenData.expiresAt - 300000) {
    await refreshAccessToken(userId);
    tokenData = await loadTokenFromDb(userId);
  }
  
  const searchParams = new URLSearchParams({
    q: query,
    type: 'track',
    limit: String(limit)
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
  const tracks = searchData.tracks?.items || [];
  
  return tracks.map((track: any) => ({
    name: track.name,
    artist: track.artists.map((a: { name: string }) => a.name).join(', '),
    album: track.album?.name || ''
  }));
}
