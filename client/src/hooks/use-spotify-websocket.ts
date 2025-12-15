import { useEffect, useRef, useCallback, useState } from 'react';
import type { NowPlayingResponse } from '@shared/types';
import { queryClient } from '@/lib/queryClient';

async function fetchWsToken(): Promise<string | null> {
  try {
    const res = await fetch('/api/ws-token', { credentials: 'include' });
    if (!res.ok) return null;
    const data = await res.json();
    return data.token;
  } catch {
    return null;
  }
}

export function useSpotifyWebSocket(enabled: boolean) {
  const wsRef = useRef<WebSocket | null>(null);
  const reconnectTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  const [isConnected, setIsConnected] = useState(false);
  const [spotifyAccessError, setSpotifyAccessError] = useState<string | null>(null);

  const connect = useCallback(async () => {
    if (!enabled || wsRef.current?.readyState === WebSocket.OPEN) {
      return;
    }

    const token = await fetchWsToken();
    if (!token) {
      return;
    }

    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const ws = new WebSocket(`${protocol}//${window.location.host}/ws`);
    wsRef.current = ws;

    ws.onopen = () => {
      ws.send(JSON.stringify({ type: 'auth', token }));
    };

    ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        
        if (data.type === 'connected') {
          setIsConnected(true);
        }
        
        if (data.type === 'now-playing') {
          queryClient.setQueryData<NowPlayingResponse>(['/api/now-playing'], data.data);
        }
        
        if (data.type === 'error') {
          console.error('WebSocket auth error:', data.message);
          setIsConnected(false);
        }
        
        if (data.type === 'spotify-access-error') {
          setSpotifyAccessError(data.message || 'Spotify-Zugriffsfehler');
        }
      } catch (error) {
        console.error('WebSocket message parse error:', error);
      }
    };

    ws.onclose = () => {
      setIsConnected(false);
      wsRef.current = null;
      
      if (enabled) {
        reconnectTimeoutRef.current = setTimeout(() => {
          connect();
        }, 5000);
      }
    };

    ws.onerror = () => {
      ws.close();
    };
  }, [enabled]);

  const requestRefresh = useCallback(() => {
    if (wsRef.current?.readyState === WebSocket.OPEN) {
      wsRef.current.send(JSON.stringify({ type: 'refresh' }));
    }
  }, []);

  const clearSpotifyAccessError = useCallback(() => {
    setSpotifyAccessError(null);
  }, []);

  useEffect(() => {
    if (enabled) {
      connect();
    }

    return () => {
      if (reconnectTimeoutRef.current) {
        clearTimeout(reconnectTimeoutRef.current);
      }
      if (wsRef.current) {
        wsRef.current.close();
        wsRef.current = null;
      }
    };
  }, [connect, enabled]);

  return { isConnected, requestRefresh, spotifyAccessError, clearSpotifyAccessError };
}
