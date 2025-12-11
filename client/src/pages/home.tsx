import { useQuery, useMutation } from "@tanstack/react-query";
import { useLocation } from "wouter";
import { useEffect } from "react";
import { Music, Pause, LogOut, Play, SkipBack, SkipForward, LogIn } from "lucide-react";
import { SiSpotify } from "react-icons/si";
import { Card, CardContent } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { Progress } from "@/components/ui/progress";
import { Button } from "@/components/ui/button";
import { queryClient, apiRequest } from "@/lib/queryClient";
import { Chatbot } from "@/components/chatbot";
import { useAuth } from "@/hooks/useAuth";
import { HamburgerMenu } from "@/components/hamburger-menu";
import type { NowPlayingResponse } from "@shared/types";

interface UserPreferences {
  userId: string;
  setupCompleted: string | null;
}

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

function LoginCard() {
  return (
    <div className="luna-login-container">
      <div className="luna-login-card">
        <div className="luna-login-avatar">
          <svg viewBox="0 0 24 24" fill="currentColor" className="luna-login-icon">
            <path d="M12 0C5.4 0 0 5.4 0 12s5.4 12 12 12 12-5.4 12-12S18.66 0 12 0zm5.521 17.34c-.24.359-.66.48-1.021.24-2.82-1.74-6.36-2.101-10.561-1.141-.418.122-.779-.179-.899-.539-.12-.421.18-.78.54-.9 4.56-1.021 8.52-.6 11.64 1.32.42.18.479.659.301 1.02zm1.44-3.3c-.301.42-.841.6-1.262.3-3.239-1.98-8.159-2.58-11.939-1.38-.479.12-1.02-.12-1.14-.6-.12-.48.12-1.021.6-1.141C9.6 9.9 15 10.561 18.72 12.84c.361.181.54.78.241 1.2zm.12-3.36C15.24 8.4 8.82 8.16 5.16 9.301c-.6.179-1.2-.181-1.38-.721-.18-.601.18-1.2.72-1.381 4.26-1.26 11.28-1.02 15.721 1.621.539.3.719 1.02.419 1.56-.299.421-1.02.599-1.559.3z"/>
          </svg>
        </div>
        <h2 className="luna-login-title" data-testid="text-login-title">Luna</h2>
        <p className="luna-login-subtitle" data-testid="text-login-subtitle">
          Dein KI-Musikassistent
        </p>
        <button 
          className="luna-login-button"
          onClick={() => window.location.href = '/api/replit-login'}
          data-testid="button-login"
        >
          <SiSpotify className="luna-login-button-icon" />
          Anmelden
        </button>
      </div>
    </div>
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
            Starten Sie einen Song in Spotify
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
    <div className="flex flex-col items-center gap-4 md:gap-6 w-full max-w-md transition-opacity duration-300 px-2">
      <div className="relative">
        {albumImage ? (
          <img
            src={albumImage}
            alt={`${track.album.name} cover`}
            className="w-56 h-56 sm:w-64 sm:h-64 md:w-80 md:h-80 rounded-lg shadow-2xl object-cover"
            data-testid="img-album-cover"
          />
        ) : (
          <div className="w-56 h-56 sm:w-64 sm:h-64 md:w-80 md:h-80 rounded-lg bg-muted flex items-center justify-center">
            <Music className="w-20 h-20 md:w-24 md:h-24 text-muted-foreground" />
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
          <div className={`w-2 h-2 rounded-full ${isPlaying ? 'bg-primary-foreground' : 'bg-muted-foreground'}`} />
          <span className="text-xs font-medium">
            {isPlaying ? 'Wird abgespielt' : 'Pausiert'}
          </span>
        </div>
      </div>

      <div className="text-center space-y-1 w-full">
        <h2 className="text-2xl font-bold line-clamp-2" data-testid="text-track-name">
          {track.name}
        </h2>
        <p className="text-muted-foreground" data-testid="text-artist-name">
          {artistNames}
        </p>
        <p className="text-sm text-muted-foreground/75" data-testid="text-album-name">
          {track.album.name}
        </p>
      </div>

      <div className="flex items-center justify-center gap-3">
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
  const [, navigate] = useLocation();
  const { isLoading: authLoading, isAuthenticated } = useAuth();
  
  const { data: preferences, isLoading: prefsLoading, isFetched: prefsFetched, isError: prefsError } = useQuery<UserPreferences>({
    queryKey: ['/api/user/preferences'],
    enabled: isAuthenticated,
    retry: false,
  });

  const { data: spotifyStatus } = useQuery<{ authenticated: boolean }>({
    queryKey: ['/api/auth/status'],
    refetchInterval: 10000,
    enabled: isAuthenticated,
  });

  const { data, isLoading, error } = useQuery<NowPlayingResponse>({
    queryKey: ['/api/now-playing'],
    refetchInterval: 5000,
    enabled: isAuthenticated && spotifyStatus?.authenticated === true,
  });

  const logoutMutation = useMutation({
    mutationFn: async () => {
      await apiRequest('POST', '/api/logout');
      window.location.href = '/api/replit-logout';
    },
  });

  useEffect(() => {
    if (isAuthenticated && prefsFetched && !prefsError && preferences && !preferences.setupCompleted) {
      navigate("/setup");
    }
  }, [isAuthenticated, prefsFetched, prefsError, preferences, navigate]);

  if (authLoading) {
    return (
      <div className="min-h-screen bg-background flex flex-col items-center justify-center p-6 md:p-8">
        <LoadingState />
      </div>
    );
  }

  if (!isAuthenticated) {
    return (
      <div className="min-h-screen bg-background flex flex-col items-center justify-center p-6 md:p-8">
        <LoginCard />
      </div>
    );
  }

  if (prefsLoading) {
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
      <header className="flex items-center justify-between gap-2 p-4 md:p-6 shrink-0">
        <div className="flex items-center gap-2">
          <HamburgerMenu />
          <SiSpotify className="w-5 h-5 md:w-6 md:h-6 text-primary" />
          <span className="font-semibold text-base md:text-lg">Luna</span>
        </div>
        <Button
          variant="ghost"
          size="icon"
          onClick={() => logoutMutation.mutate()}
          disabled={logoutMutation.isPending}
          data-testid="button-logout"
        >
          <LogOut className="w-5 h-5" />
        </Button>
      </header>

      <main className="flex-1 flex flex-col items-center justify-center px-4 pb-20 md:pb-8">
        {!spotifyAuthenticated && <SpotifyLoginCard />}
        
        {spotifyAuthenticated && isLoading && <LoadingState />}
        
        {spotifyAuthenticated && error && !isAuthError && (
          <Card className="w-full max-w-md">
            <CardContent className="flex flex-col items-center justify-center p-8 md:p-12 gap-4">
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

        <p className="mt-6 text-xs text-muted-foreground/50">
          Aktualisiert alle 5 Sekunden
        </p>
      </main>

      {spotifyAuthenticated && <Chatbot />}
    </div>
  );
}
