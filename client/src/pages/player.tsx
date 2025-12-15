import { useQuery, useMutation } from "@tanstack/react-query";
import { Music, Play, Pause, SkipBack, SkipForward } from "lucide-react";
import { SiSpotify } from "react-icons/si";
import { Card, CardContent } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { Progress } from "@/components/ui/progress";
import { Button } from "@/components/ui/button";
import { queryClient, apiRequest } from "@/lib/queryClient";
import { Chatbot } from "@/components/chatbot";
import { useAuth } from "@/hooks/useAuth";
import { HamburgerMenu } from "@/components/hamburger-menu";
import { useSpotifyWebSocket } from "@/hooks/use-spotify-websocket";
import type { NowPlayingResponse } from "@shared/types";

function formatTime(ms: number): string {
  const seconds = Math.floor(ms / 1000);
  const minutes = Math.floor(seconds / 60);
  const remainingSeconds = seconds % 60;
  return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`;
}

function LoadingState() {
  return (
    <div className="flex flex-col items-center gap-8 w-full max-w-2xl">
      <Skeleton className="w-64 h-64 md:w-80 md:h-80 rounded-2xl" />
      <div className="flex flex-col items-center gap-3 w-full px-4">
        <Skeleton className="h-8 w-3/4 rounded" />
        <Skeleton className="h-5 w-1/2 rounded" />
        <Skeleton className="h-4 w-2/5 rounded" />
      </div>
      <Skeleton className="h-2 w-full max-w-xs rounded-full" />
    </div>
  );
}

function SpotifyLoginCard() {
  return (
    <div className="w-full max-w-md">
      <div className="flex flex-col items-center justify-center gap-8 text-center">
        <div className="w-32 h-32 rounded-full bg-gradient-to-br from-green-400 to-green-600 flex items-center justify-center shadow-2xl">
          <SiSpotify className="w-16 h-16 text-white" />
        </div>
        <div className="space-y-3">
          <h2 className="text-3xl font-bold" data-testid="text-spotify-login-title">
            Mit Spotify verbinden
          </h2>
          <p className="text-muted-foreground text-lg" data-testid="text-spotify-login-subtitle">
            Verbinde dein Spotify-Konto um den Player zu nutzen
          </p>
        </div>
        <Button
          size="lg"
          onClick={() => window.location.href = '/api/login'}
          data-testid="button-spotify-login"
          className="mt-4"
        >
          <SiSpotify className="w-5 h-5 mr-2" />
          Mit Spotify verbinden
        </Button>
      </div>
    </div>
  );
}

function EmptyState() {
  return (
    <div className="w-full max-w-md flex flex-col items-center justify-center gap-8 text-center">
      <div className="w-32 h-32 rounded-full bg-muted flex items-center justify-center">
        <Music className="w-16 h-16 text-muted-foreground" />
      </div>
      <div className="space-y-2">
        <h2 className="text-2xl font-bold" data-testid="text-empty-title">
          Nichts wird abgespielt
        </h2>
        <p className="text-muted-foreground text-lg" data-testid="text-empty-subtitle">
          Starte einen Song in Spotify, um ihn hier zu sehen
        </p>
      </div>
    </div>
  );
}

function VinylPlayerView({ data }: { data: NowPlayingResponse }) {
  const { track, isPlaying, progress_ms } = data;

  const playMutation = useMutation({
    mutationFn: () => apiRequest('POST', '/api/player/play'),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['/api/now-playing'] });
    },
  });

  const pauseMutation = useMutation({
    mutationFn: () => apiRequest('POST', '/api/player/pause'),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['/api/now-playing'] });
    },
  });

  const nextMutation = useMutation({
    mutationFn: () => apiRequest('POST', '/api/player/next'),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['/api/now-playing'] });
    },
  });

  const previousMutation = useMutation({
    mutationFn: () => apiRequest('POST', '/api/player/previous'),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['/api/now-playing'] });
    },
  });

  const isControlLoading = playMutation.isPending || pauseMutation.isPending || nextMutation.isPending || previousMutation.isPending;

  if (!track) {
    return <EmptyState />;
  }

  const albumImage = track.album.images[0]?.url;
  const artistNames = track.artists.map(a => a.name).join(", ");
  const progressPercent = progress_ms && track.duration_ms
    ? (progress_ms / track.duration_ms) * 100
    : 0;

  return (
    <div className="flex flex-col items-center gap-10 w-full max-w-2xl px-4">
      {/* Album Artwork */}
      <div className="relative w-full max-w-xs">
        <div className="aspect-square rounded-3xl overflow-hidden shadow-2xl">
          {albumImage ? (
            <img 
              src={albumImage} 
              alt={track.album.name}
              className={`w-full h-full object-cover transition-transform duration-300 ${isPlaying ? 'scale-105' : 'scale-100'}`}
            />
          ) : (
            <div className="w-full h-full bg-gradient-to-br from-slate-700 to-slate-900 flex items-center justify-center">
              <Music className="w-24 h-24 text-slate-500" />
            </div>
          )}
        </div>
        
        {/* Playback Indicator */}
        <div className="absolute bottom-4 right-4 w-12 h-12 rounded-full bg-white/20 backdrop-blur-sm flex items-center justify-center border border-white/30">
          {isPlaying ? (
            <div className="w-3 h-3 bg-green-400 rounded-full animate-pulse" />
          ) : (
            <div className="w-3 h-3 bg-gray-400 rounded-full" />
          )}
        </div>
      </div>

      {/* Track Information */}
      <div className="flex flex-col items-center gap-2 w-full text-center">
        <h2 
          className="text-2xl md:text-3xl font-bold line-clamp-2" 
          data-testid="text-track-name"
        >
          {track.name}
        </h2>
        <p 
          className="text-lg text-muted-foreground" 
          data-testid="text-artist-name"
        >
          {artistNames}
        </p>
        <p 
          className="text-sm text-muted-foreground/70" 
          data-testid="text-album-name"
        >
          {track.album.name}
        </p>
      </div>

      {/* Progress Bar */}
      <div className="flex flex-col gap-2 w-full max-w-xs">
        <Progress 
          value={progressPercent} 
          data-testid="progress-bar"
          className="h-1"
        />
        <div className="flex justify-between text-xs text-muted-foreground px-1">
          <span data-testid="text-current-time">
            {formatTime(progress_ms || 0)}
          </span>
          <span data-testid="text-total-time">
            {formatTime(track.duration_ms)}
          </span>
        </div>
      </div>

      {/* Player Controls */}
      <div className="flex items-center gap-4 md:gap-6">
        <Button
          size="icon"
          variant="outline"
          onClick={() => previousMutation.mutate()}
          disabled={isControlLoading}
          className="hover-elevate"
          data-testid="button-previous"
        >
          <SkipBack className="w-5 h-5" />
        </Button>

        <Button
          size="lg"
          onClick={() => isPlaying ? pauseMutation.mutate() : playMutation.mutate()}
          disabled={isControlLoading}
          className="w-16 h-16 rounded-full hover-elevate"
          data-testid={isPlaying ? "button-pause" : "button-play"}
        >
          {isPlaying ? (
            <Pause className="w-7 h-7 fill-current" />
          ) : (
            <Play className="w-7 h-7 fill-current ml-1" />
          )}
        </Button>

        <Button
          size="icon"
          variant="outline"
          onClick={() => nextMutation.mutate()}
          disabled={isControlLoading}
          className="hover-elevate"
          data-testid="button-next"
        >
          <SkipForward className="w-5 h-5" />
        </Button>
      </div>
    </div>
  );
}

export default function Player() {
  const { isLoading: authLoading, isAuthenticated } = useAuth();

  const { data: spotifyStatus } = useQuery<{ authenticated: boolean }>({
    queryKey: ['/api/auth/status'],
    refetchInterval: 10000,
    enabled: isAuthenticated,
  });

  const spotifyEnabled = isAuthenticated && spotifyStatus?.authenticated === true;

  const { isConnected } = useSpotifyWebSocket(spotifyEnabled);

  const { data, isLoading, error } = useQuery<NowPlayingResponse>({
    queryKey: ['/api/now-playing'],
    refetchInterval: isConnected ? false : 5000,
    enabled: spotifyEnabled,
  });

  if (authLoading) {
    return (
      <div className="min-h-screen bg-background flex flex-col items-center justify-center p-6 md:p-8">
        <LoadingState />
      </div>
    );
  }

  const spotifyAuthenticated = spotifyStatus?.authenticated;
  const isAuthError = error && (error as any)?.message?.includes('401');

  return (
    <div className="min-h-screen bg-background flex flex-col">
      <header className="flex items-center gap-3 p-4 md:p-6 shrink-0 border-b border-border/50">
        <HamburgerMenu />
        <SiSpotify className="w-6 h-6 md:w-7 md:h-7 text-green-500" />
        <span className="font-semibold text-lg md:text-xl">Luna Player</span>
      </header>

      <main className="flex-1 flex flex-col items-center justify-center p-6 md:p-12">
        {!spotifyAuthenticated && <SpotifyLoginCard />}
        {spotifyAuthenticated && isLoading && <LoadingState />}
        {spotifyAuthenticated && error && !isAuthError && <EmptyState />}
        {spotifyAuthenticated && !isLoading && !error && !data && <EmptyState />}
        {spotifyAuthenticated && !isLoading && !error && data && <VinylPlayerView data={data} />}
      </main>

      {spotifyAuthenticated && <Chatbot />}
    </div>
  );
}
