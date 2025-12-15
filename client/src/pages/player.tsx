import { useQuery, useMutation } from "@tanstack/react-query";
import { Music } from "lucide-react";
import { SiSpotify } from "react-icons/si";
import { Card, CardContent } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { Progress } from "@/components/ui/progress";
import { Button } from "@/components/ui/button";
import { queryClient, apiRequest } from "@/lib/queryClient";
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
    <div className="flex flex-col items-center gap-6 w-full">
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
          <h2 className="text-xl font-semibold">
            Mit Spotify verbinden
          </h2>
          <p className="text-muted-foreground text-sm">
            Verbinde dein Spotify-Konto, um den Vinyl-Player zu nutzen
          </p>
        </div>
        <Button
          size="lg"
          onClick={() => window.location.href = '/api/login'}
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
          <h2 className="text-xl font-semibold">
            Nichts wird abgespielt
          </h2>
          <p className="text-muted-foreground text-sm">
            Starte einen Song in Spotify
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
        .vinyl-player-page {
          display: flex;
          flex-direction: column;
          align-items: center;
          gap: 2.5rem;
          width: 100%;
          max-width: 600px;
          padding: 2rem 1rem;
        }

        .vinyl-setup {
          position: relative;
          width: 100%;
          display: flex;
          justify-content: center;
          align-items: center;
        }

        .track-info {
          text-align: center;
          width: 100%;
          max-width: 500px;
          padding: 0 1rem;
        }

        .track-name {
          font-size: 1.75rem;
          font-weight: 700;
          margin-bottom: 0.75rem;
          line-height: 1.2;
          overflow: hidden;
          text-overflow: ellipsis;
          display: -webkit-box;
          -webkit-line-clamp: 2;
          -webkit-box-orient: vertical;
        }

        .artist-name {
          font-size: 1.25rem;
          color: hsl(var(--muted-foreground));
          margin-bottom: 0.5rem;
        }

        .album-name {
          font-size: 1rem;
          color: hsl(var(--muted-foreground));
          opacity: 0.75;
        }

        .progress-section {
          width: 100%;
          max-width: 400px;
          display: flex;
          flex-direction: column;
          gap: 0.75rem;
          padding: 0 1rem;
        }

        .time-labels {
          display: flex;
          justify-content: space-between;
          font-size: 0.875rem;
          color: hsl(var(--muted-foreground));
          font-variant-numeric: tabular-nums;
        }

        @media (max-width: 768px) {
          .vinyl-player-page {
            gap: 2rem;
            padding: 1.5rem 1rem;
          }

          .track-name {
            font-size: 1.5rem;
          }

          .artist-name {
            font-size: 1.125rem;
          }

          .album-name {
            font-size: 0.875rem;
          }
        }
      `}</style>

      <div className="vinyl-player-page">
        {/* Vinyl Disc with Tonearm */}
        <div className="vinyl-setup">
          <VinylDisc albumImage={albumImage} isPlaying={isPlaying} />
          <Tonearm isPlaying={isPlaying} />
        </div>

        {/* Track Information */}
        <div className="track-info">
          <h1 className="track-name">
            {track.name}
          </h1>
          <p className="artist-name">
            {artistNames}
          </p>
          <p className="album-name">
            {track.album.name}
          </p>
        </div>

        {/* Playback Controls */}
        <PlayerControls
          isPlaying={isPlaying}
          isControlLoading={isControlLoading}
          onPlay={() => playMutation.mutate()}
          onPause={() => pauseMutation.mutate()}
          onNext={() => nextMutation.mutate()}
          onPrevious={() => previousMutation.mutate()}
        />

        {/* Progress Bar */}
        <div className="progress-section">
          <Progress value={progressPercent} className="h-2" />
          <div className="time-labels">
            <span>{formatTime(progress_ms || 0)}</span>
            <span>{formatTime(track.duration_ms)}</span>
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
      <div className="min-h-screen bg-background flex flex-col items-center justify-center p-6">
        <LoadingState />
      </div>
    );
  }

  const spotifyAuthenticated = spotifyStatus?.authenticated;

  return (
    <div className="min-h-screen bg-background flex flex-col">
      <header className="flex items-center gap-3 p-4 md:p-6 border-b border-border/40">
        <HamburgerMenu />
        <SiSpotify className="w-6 h-6 text-primary" />
        <span className="font-bold text-lg">Vinyl-Player</span>
      </header>

      <main className="flex-1 flex items-center justify-center overflow-y-auto">
        {!spotifyAuthenticated && (
          <div className="p-6">
            <SpotifyLoginCard />
          </div>
        )}

        {spotifyAuthenticated && isLoading && <LoadingState />}

        {spotifyAuthenticated && !isLoading && (!data || !data.track) && (
          <div className="p-6">
            <EmptyState />
          </div>
        )}

        {spotifyAuthenticated && !isLoading && data && data.track && (
          <VinylPlayerView data={data} />
        )}
      </main>
    </div>
  );
}
