import { useQuery, useMutation } from "@tanstack/react-query";
import { Music, Pause, Volume2, LogIn, LogOut, Play, SkipBack, SkipForward } from "lucide-react";
import { SiSpotify } from "react-icons/si";
import { Card, CardContent } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { Progress } from "@/components/ui/progress";
import { Button } from "@/components/ui/button";
import { queryClient, apiRequest } from "@/lib/queryClient";
import { Chatbot } from "@/components/chatbot";
import { useAuth } from "@/hooks/useAuth";
import type { NowPlayingResponse } from "@shared/types";

function formatTime(ms: number): string {
  const seconds = Math.floor(ms / 1000);
  const minutes = Math.floor(seconds / 60);
  const remainingSeconds = seconds % 60;
  return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`;
}

function LoadingState() {
  return (
    <div className="flex flex-col items-center gap-6 w-full max-w-md">
      <Skeleton className="w-64 h-64 md:w-80 md:h-80 rounded-lg" />
      <div className="flex flex-col items-center gap-2 w-full">
        <Skeleton className="h-8 w-48" />
        <Skeleton className="h-5 w-32" />
        <Skeleton className="h-4 w-24" />
      </div>
      <Skeleton className="h-1 w-full max-w-xs" />
    </div>
  );
}

function ReplitLoginCard() {
  return (
    <Card className="w-full max-w-md">
      <CardContent className="flex flex-col items-center justify-center p-12 gap-6">
        <div className="w-24 h-24 rounded-full bg-primary/10 flex items-center justify-center">
          <LogIn className="w-12 h-12 text-primary" />
        </div>
        <div className="text-center space-y-2">
          <h2 className="text-xl font-semibold" data-testid="text-login-title">
            Willkommen
          </h2>
          <p className="text-muted-foreground text-sm" data-testid="text-login-subtitle">
            Melden Sie sich mit Google an, um fortzufahren
          </p>
        </div>
        <Button 
          size="lg" 
          onClick={() => window.location.href = '/api/replit-login'}
          data-testid="button-replit-login"
        >
          <LogIn className="w-4 h-4 mr-2" />
          Mit Google anmelden
        </Button>
      </CardContent>
    </Card>
  );
}

function SpotifyLoginCard() {
  return (
    <Card className="w-full max-w-md">
      <CardContent className="flex flex-col items-center justify-center p-12 gap-6">
        <div className="w-24 h-24 rounded-full bg-primary/10 flex items-center justify-center">
          <SiSpotify className="w-12 h-12 text-primary" />
        </div>
        <div className="text-center space-y-2">
          <h2 className="text-xl font-semibold" data-testid="text-spotify-login-title">
            Mit Spotify verbinden
          </h2>
          <p className="text-muted-foreground text-sm" data-testid="text-spotify-login-subtitle">
            Verbinden Sie Ihr Spotify-Konto, um Ihren aktuellen Song anzuzeigen
          </p>
        </div>
        <Button 
          size="lg" 
          onClick={() => window.location.href = '/api/login'}
          data-testid="button-spotify-login"
        >
          <SiSpotify className="w-4 h-4 mr-2" />
          Mit Spotify verbinden
        </Button>
      </CardContent>
    </Card>
  );
}

function EmptyState() {
  return (
    <Card className="w-full max-w-md">
      <CardContent className="flex flex-col items-center justify-center p-12 gap-6">
        <div className="w-24 h-24 rounded-full bg-muted flex items-center justify-center">
          <Music className="w-12 h-12 text-muted-foreground" />
        </div>
        <div className="text-center space-y-2">
          <h2 className="text-xl font-semibold" data-testid="text-empty-title">
            Nichts wird abgespielt
          </h2>
          <p className="text-muted-foreground text-sm" data-testid="text-empty-subtitle">
            Starte einen Song in Spotify und er wird hier angezeigt
          </p>
        </div>
      </CardContent>
    </Card>
  );
}

function NowPlayingCard({ data }: { data: NowPlayingResponse }) {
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
    <div className="flex flex-col items-center gap-6 w-full max-w-md transition-opacity duration-300">
      <div className="relative">
        {albumImage ? (
          <img
            src={albumImage}
            alt={`${track.album.name} cover`}
            className="w-64 h-64 md:w-80 md:h-80 rounded-lg shadow-2xl object-cover"
            data-testid="img-album-cover"
          />
        ) : (
          <div className="w-64 h-64 md:w-80 md:h-80 rounded-lg bg-muted flex items-center justify-center">
            <Music className="w-24 h-24 text-muted-foreground" />
          </div>
        )}
        
        <div 
          className={`absolute top-3 right-3 flex items-center gap-1.5 px-2.5 py-1 rounded-full ${
            isPlaying 
              ? 'bg-primary text-primary-foreground' 
              : 'bg-muted text-muted-foreground'
          }`}
          data-testid="status-playback"
        >
          {isPlaying ? (
            <>
              <Volume2 className="w-3.5 h-3.5 animate-pulse" />
              <span className="text-xs font-medium">Live</span>
            </>
          ) : (
            <>
              <Pause className="w-3.5 h-3.5" />
              <span className="text-xs font-medium">Pausiert</span>
            </>
          )}
        </div>
      </div>

      <div className="flex flex-col items-center text-center gap-1 w-full px-4">
        <h1 
          className="text-2xl md:text-3xl font-bold truncate max-w-full"
          data-testid="text-track-name"
        >
          {track.name}
        </h1>
        <p 
          className="text-base md:text-lg font-medium text-muted-foreground truncate max-w-full"
          data-testid="text-artist-name"
        >
          {artistNames}
        </p>
        <p 
          className="text-sm text-muted-foreground/70 truncate max-w-full"
          data-testid="text-album-name"
        >
          {track.album.name}
        </p>
      </div>

      <div className="flex items-center gap-4">
        <Button
          variant="ghost"
          size="icon"
          onClick={() => previousMutation.mutate()}
          disabled={isControlLoading}
          data-testid="button-previous"
        >
          <SkipBack className="w-5 h-5" />
        </Button>
        
        <Button
          variant="default"
          size="icon"
          className="w-14 h-14 rounded-full"
          onClick={() => isPlaying ? pauseMutation.mutate() : playMutation.mutate()}
          disabled={isControlLoading}
          data-testid="button-play-pause"
        >
          {isPlaying ? (
            <Pause className="w-6 h-6" />
          ) : (
            <Play className="w-6 h-6 ml-0.5" />
          )}
        </Button>
        
        <Button
          variant="ghost"
          size="icon"
          onClick={() => nextMutation.mutate()}
          disabled={isControlLoading}
          data-testid="button-next"
        >
          <SkipForward className="w-5 h-5" />
        </Button>
      </div>

      <div className="w-full max-w-xs space-y-2">
        <Progress value={progressPercent} className="h-1" />
        <div className="flex justify-between text-xs text-muted-foreground">
          <span data-testid="text-progress">{formatTime(progress_ms || 0)}</span>
          <span data-testid="text-duration">{formatTime(track.duration_ms)}</span>
        </div>
      </div>

      <a
        href={track.external_urls.spotify}
        target="_blank"
        rel="noopener noreferrer"
        className="flex items-center gap-2 text-sm text-muted-foreground hover-elevate active-elevate-2 px-4 py-2 rounded-full transition-colors"
        data-testid="link-spotify"
      >
        <SiSpotify className="w-4 h-4 text-primary" />
        <span>In Spotify öffnen</span>
      </a>
    </div>
  );
}

export default function Home() {
  const { user: replitUser, isLoading: replitLoading, isAuthenticated: replitAuthenticated } = useAuth();
  
  const { data: spotifyStatus } = useQuery<{ authenticated: boolean }>({
    queryKey: ['/api/auth/status'],
    refetchInterval: 10000,
    enabled: replitAuthenticated,
  });

  const { data, isLoading, error } = useQuery<NowPlayingResponse>({
    queryKey: ['/api/now-playing'],
    refetchInterval: 5000,
    enabled: replitAuthenticated && spotifyStatus?.authenticated === true,
  });

  const logoutMutation = useMutation({
    mutationFn: async () => {
      await apiRequest('POST', '/api/logout');
      window.location.href = '/api/replit-logout';
    },
  });

  const spotifyAuthenticated = spotifyStatus?.authenticated;
  const isAuthError = error && (error as any)?.message?.includes('401');

  if (replitLoading) {
    return (
      <div className="min-h-screen bg-background flex flex-col items-center justify-center p-6 md:p-8">
        <LoadingState />
      </div>
    );
  }

  if (!replitAuthenticated) {
    return (
      <div className="min-h-screen bg-background flex flex-col items-center justify-center p-6 md:p-8">
        <ReplitLoginCard />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-background flex flex-col items-center justify-center p-6 md:p-8">
      <div className="absolute top-6 left-6 flex items-center gap-2">
        <SiSpotify className="w-6 h-6 text-primary" />
        <span className="font-semibold text-lg">Now Playing</span>
      </div>

      <Button
        variant="ghost"
        size="icon"
        className="absolute top-6 right-6"
        onClick={() => logoutMutation.mutate()}
        disabled={logoutMutation.isPending}
        data-testid="button-logout"
      >
        <LogOut className="w-5 h-5" />
      </Button>

      {!spotifyAuthenticated && <SpotifyLoginCard />}
      
      {spotifyAuthenticated && isLoading && <LoadingState />}
      
      {spotifyAuthenticated && error && !isAuthError && (
        <Card className="w-full max-w-md">
          <CardContent className="flex flex-col items-center justify-center p-12 gap-4">
            <div className="w-16 h-16 rounded-full bg-destructive/10 flex items-center justify-center">
              <Music className="w-8 h-8 text-destructive" />
            </div>
            <div className="text-center space-y-1">
              <h2 className="text-lg font-semibold" data-testid="text-error-title">
                Verbindungsfehler
              </h2>
              <p className="text-muted-foreground text-sm" data-testid="text-error-message">
                Spotify konnte nicht erreicht werden
              </p>
            </div>
          </CardContent>
        </Card>
      )}

      {spotifyAuthenticated && data && !isLoading && <NowPlayingCard data={data} />}

      <p className="absolute bottom-6 text-xs text-muted-foreground/50">
        Aktualisiert alle 5 Sekunden
      </p>

      {spotifyAuthenticated && <Chatbot />}
    </div>
  );
}
