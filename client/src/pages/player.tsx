import { useQuery, useMutation } from "@tanstack/react-query";
import { Music } from "lucide-react";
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
import { VinylDisc } from "@/components/vinyl-player/VinylDisc";
import { Tonearm } from "@/components/vinyl-player/Tonearm";
import { PlayerControls } from "@/components/vinyl-player/PlayerControls";

function formatTime(ms: number): string {
  const seconds = Math.floor(ms / 1000);
  const minutes = Math.floor(seconds / 60);
  const remainingSeconds = seconds % 60;
  return `${minutes}:${remainingSeconds.toString().padStart(2, '0')}`;
}

function LoadingState() {
  return (
    <div className="flex flex-col items-center gap-6 w-full max-w-md">
      <Skeleton className="w-[280px] h-[280px] md:w-[400px] md:h-[400px] rounded-full" />
      <div className="flex flex-col items-center gap-2 w-full">
        <Skeleton className="h-8 w-48" />
        <Skeleton className="h-5 w-32" />
        <Skeleton className="h-4 w-24" />
      </div>
      <Skeleton className="h-12 w-56 rounded-full" />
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
            Verbinde dein Spotify-Konto, um den Vinyl-Player zu nutzen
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
            Starte einen Song in Spotify
          </p>
        </div>
      </CardContent>
    </Card>
  );
}

function ErrorState() {
  return (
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
    <>
      <style>{`
        .vinyl-player-container {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: 2rem;
          width: 100%;
          max-width: 600px;
          padding: 1rem;
        }

        .vinyl-setup {
          position: relative;
          width: 100%;
          display: flex;
          justify-content: center;
          align-items: center;
          margin-bottom: 1rem;
        }

        .track-info {
          text-align: center;
          width: 100%;
          max-width: 400px;
        }

        .track-name {
          font-size: 1.5rem;
          font-weight: 700;
          margin-bottom: 0.5rem;
          line-height: 1.3;
          overflow: hidden;
          text-overflow: ellipsis;
          display: -webkit-box;
          -webkit-line-clamp: 2;
          -webkit-box-orient: vertical;
        }

        .artist-name {
          font-size: 1.125rem;
          color: hsl(var(--muted-foreground));
          margin-bottom: 0.25rem;
        }

        .album-name {
          font-size: 0.875rem;
          color: hsl(var(--muted-foreground));
          opacity: 0.75;
        }

        .progress-section {
          width: 100%;
          max-width: 400px;
          display: flex;
          flex-direction: column;
          gap: 0.5rem;
        }

        .time-labels {
          display: flex;
          justify-content: space-between;
          font-size: 0.75rem;
          color: hsl(var(--muted-foreground));
        }

        @media (max-width: 768px) {
          .vinyl-player-container {
            gap: 1.5rem;
          }

          .track-name {
            font-size: 1.25rem;
          }

          .artist-name {
            font-size: 1rem;
          }
        }
      `}</style>

      <div className="vinyl-player-container" data-testid="vinyl-player-view">
        <div className="vinyl-setup">
          <VinylDisc albumImage={albumImage} isPlaying={isPlaying} />
          <Tonearm isPlaying={isPlaying} />
        </div>

        <div className="track-info">
          <h2 className="track-name" data-testid="text-track-name">
            {track.name}
          </h2>
          <p className="artist-name" data-testid="text-artist-name">
            {artistNames}
          </p>
          <p className="album-name" data-testid="text-album-name">
            {track.album.name}
          </p>
        </div>

        <PlayerControls
          isPlaying={isPlaying}
          isControlLoading={isControlLoading}
          onPlay={() => playMutation.mutate()}
          onPause={() => pauseMutation.mutate()}
          onNext={() => nextMutation.mutate()}
          onPrevious={() => previousMutation.mutate()}
        />

        <div className="progress-section">
          <Progress value={progressPercent} data-testid="progress-bar" />
          <div className="time-labels">
            <span data-testid="text-current-time">{formatTime(progress_ms || 0)}</span>
            <span data-testid="text-total-time">{formatTime(track.duration_ms)}</span>
          </div>
        </div>
      </div>
    </>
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
      <header className="flex items-center gap-2 p-4 md:p-6 shrink-0">
        <HamburgerMenu />
        <SiSpotify className="w-5 h-5 md:w-6 md:h-6 text-primary" />
        <span className="font-semibold text-base md:text-lg">Luna Vinyl-Player</span>
      </header>

      <main className="flex-1 flex flex-col items-center justify-center px-4 pb-20 md:pb-8">
        {!spotifyAuthenticated && <SpotifyLoginCard />}

        {spotifyAuthenticated && isLoading && <LoadingState />}

        {spotifyAuthenticated && error && !isAuthError && <ErrorState />}

        {spotifyAuthenticated && !isLoading && !error && !data && <ErrorState />}

        {spotifyAuthenticated && !isLoading && !error && data && <VinylPlayerView data={data} />}
      </main>

      {spotifyAuthenticated && <Chatbot />}
    </div>
  );
}
