import { useQuery, useMutation } from "@tanstack/react-query";
import { useLocation, Link } from "wouter";
import { useEffect, useState } from "react";
import { Music, Pause, Play, SkipBack, SkipForward, LogIn, MessageCircle, Headphones, Sparkles, User, Mail, Send, CheckCircle, Loader2 } from "lucide-react";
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
import lunaAvatar from "@assets/WhatsApp_Bild_2025-11-22_um_12.55.16_c8e74e8f_1765468057709.jpg";
import florianImage from "@assets/WhatsApp_Bild_2025-12-12_um_12.05.21_12719c38_1765537532912.jpg";
import bgLandscape from "@assets/unnamed_1765537765217.jpg";
import bgPortrait from "@assets/unnamed_1765537840760.jpg";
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

function LandingPage() {
  return (
    <div className="min-h-screen relative">
      <picture className="absolute inset-0 w-full h-full">
        <source media="(max-width: 768px)" srcSet={bgPortrait} />
        <source media="(min-width: 769px)" srcSet={bgLandscape} />
        <img 
          src={bgLandscape} 
          alt="Hintergrund" 
          className="w-full h-full object-cover"
        />
      </picture>
      
      <div className="absolute inset-0 bg-gradient-to-b from-black/70 via-black/50 to-black/80" />
      
      <div className="relative z-10 min-h-screen flex flex-col">
        <header className="flex items-center justify-between p-4 md:p-6">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 md:w-12 md:h-12 rounded-full overflow-hidden border-2 border-white/20">
              <img src={lunaAvatar} alt="Luna" className="w-full h-full object-cover" />
            </div>
            <span className="text-white font-bold text-lg md:text-xl">Luna</span>
          </div>
          <Link href="/datenschutz">
            <span className="text-white/70 text-sm hover:text-white transition-colors">
              Datenschutz
            </span>
          </Link>
        </header>

        <main className="flex-1 flex flex-col items-center justify-center px-4 py-8 md:py-12">
          <div className="max-w-4xl w-full space-y-12 md:space-y-16">
            
            <section className="text-center space-y-6">
              <div className="w-24 h-24 md:w-32 md:h-32 mx-auto rounded-full overflow-hidden border-4 border-white/30 shadow-2xl">
                <img src={lunaAvatar} alt="Luna" className="w-full h-full object-cover" />
              </div>
              <div className="space-y-3">
                <h1 className="text-4xl md:text-6xl font-bold text-white" data-testid="text-landing-title">
                  Luna
                </h1>
                <p className="text-xl md:text-2xl text-white/80" data-testid="text-landing-subtitle">
                  Dein KI-Musikassistent
                </p>
              </div>
              <p className="text-white/70 max-w-xl mx-auto text-base md:text-lg" data-testid="text-landing-description">
                Luna verbindet sich mit deinem Spotify-Konto und zeigt dir in Echtzeit, 
                was gerade gespielt wird. Mit dem integrierten KI-Chat kannst du 
                Fragen zu deiner Musik stellen und Empfehlungen erhalten.
              </p>
              <Button 
                size="lg" 
                onClick={() => window.location.href = '/api/replit-login'}
                className="bg-white text-black hover:bg-white/90 font-semibold px-8 py-6 text-lg"
                data-testid="button-login"
              >
                Jetzt anmelden
              </Button>
            </section>

            <section className="grid grid-cols-1 md:grid-cols-3 gap-4 md:gap-6">
              <div className="bg-white/10 backdrop-blur-md rounded-lg p-6 text-center space-y-3 border border-white/10">
                <div className="w-12 h-12 mx-auto rounded-full bg-white/20 flex items-center justify-center">
                  <Headphones className="w-6 h-6 text-white" />
                </div>
                <h3 className="text-white font-semibold text-lg">Echtzeit-Anzeige</h3>
                <p className="text-white/70 text-sm">
                  Sieh sofort, welcher Song gerade auf Spotify lauft. Mit Cover, Interpret und Fortschrittsanzeige.
                </p>
              </div>
              
              <div className="bg-white/10 backdrop-blur-md rounded-lg p-6 text-center space-y-3 border border-white/10">
                <div className="w-12 h-12 mx-auto rounded-full bg-white/20 flex items-center justify-center">
                  <MessageCircle className="w-6 h-6 text-white" />
                </div>
                <h3 className="text-white font-semibold text-lg">KI-Musikchat</h3>
                <p className="text-white/70 text-sm">
                  Frag Luna nach Infos zu Songs, Kuenstlern oder lass dir neue Musik empfehlen.
                </p>
              </div>
              
              <div className="bg-white/10 backdrop-blur-md rounded-lg p-6 text-center space-y-3 border border-white/10">
                <div className="w-12 h-12 mx-auto rounded-full bg-white/20 flex items-center justify-center">
                  <SiSpotify className="w-6 h-6 text-white" />
                </div>
                <h3 className="text-white font-semibold text-lg">Spotify-Integration</h3>
                <p className="text-white/70 text-sm">
                  Steuere die Wiedergabe direkt in Luna. Play, Pause, vor und zurueck - alles in einer App.
                </p>
              </div>
            </section>

            <section className="bg-white/10 backdrop-blur-md rounded-lg p-6 md:p-8 border border-white/10">
              <div className="flex flex-col md:flex-row items-center gap-6 md:gap-8">
                <div className="w-28 h-28 md:w-36 md:h-36 shrink-0 rounded-full overflow-hidden border-4 border-white/30">
                  <img src={florianImage} alt="Florian Buschmeier" className="w-full h-full object-cover" />
                </div>
                <div className="text-center md:text-left space-y-3">
                  <div className="flex items-center justify-center md:justify-start gap-2">
                    <User className="w-5 h-5 text-white/70" />
                    <span className="text-white/70 text-sm">Der Entwickler</span>
                  </div>
                  <h3 className="text-white font-bold text-xl md:text-2xl" data-testid="text-developer-name">
                    Florian Buschmeier
                  </h3>
                  <p className="text-white/70 text-sm md:text-base max-w-lg" data-testid="text-developer-bio">
                    Ich habe Luna entwickelt, um Musikliebhabern eine einfache Moeglichkeit zu geben, 
                    ihre aktuell gehoerte Musik zu sehen und mit KI-Unterstuetzung mehr ueber ihre 
                    Lieblingsmusik zu erfahren. Luna ist ein Prototyp und aktuell nur fuer ausgewaehlte Tester verfuegbar. 
                  </p>
                </div>
              </div>
            </section>

            <ContactForm />

          </div>
        </main>

        <footer className="text-center py-6 text-white/50 text-sm">
          <p>Luna - Ein Projekt von Florian Buschmeier</p>
          <p className="mt-1">Kontakt: fcore2407@gmail.com</p>
        </footer>
      </div>
    </div>
  );
}

function ContactForm() {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [status, setStatus] = useState<"idle" | "loading" | "success" | "error">("idle");
  const [errorMessage, setErrorMessage] = useState("");

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setStatus("loading");
    setErrorMessage("");

    try {
      const response = await fetch("/api/contact", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ name, email }),
      });

      if (!response.ok) {
        const data = await response.json();
        throw new Error(data.error || "Fehler beim Senden");
      }

      setStatus("success");
      setName("");
      setEmail("");
    } catch (error: any) {
      setStatus("error");
      setErrorMessage(error.message || "Ein Fehler ist aufgetreten");
    }
  };

  if (status === "success") {
    return (
      <section className="bg-white/10 backdrop-blur-md rounded-lg p-6 md:p-8 border border-white/10">
        <div className="text-center space-y-4">
          <div className="w-16 h-16 mx-auto rounded-full bg-green-500/20 flex items-center justify-center">
            <CheckCircle className="w-8 h-8 text-green-400" />
          </div>
          <h3 className="text-white font-bold text-xl">Vielen Dank!</h3>
          <p className="text-white/70">
            Deine Anmeldung wurde erfolgreich gesendet. Wir melden uns bei dir, sobald Luna fuer dich freigeschaltet wird.
          </p>
        </div>
      </section>
    );
  }

  return (
    <section className="bg-white/10 backdrop-blur-md rounded-lg p-6 md:p-8 border border-white/10">
      <div className="space-y-6">
        <div className="text-center space-y-2">
          <div className="w-12 h-12 mx-auto rounded-full bg-white/20 flex items-center justify-center">
            <Mail className="w-6 h-6 text-white" />
          </div>
          <h3 className="text-white font-bold text-xl">Interesse an Luna?</h3>
          <p className="text-white/70 text-sm">
            Melde dich an und wir informieren dich, sobald Luna fuer dich verfuegbar ist.
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4 max-w-md mx-auto">
          <div className="space-y-2">
            <label htmlFor="name" className="text-white/80 text-sm font-medium">
              Dein Name
            </label>
            <input
              type="text"
              id="name"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="Max Mustermann"
              required
              className="w-full px-4 py-3 rounded-lg bg-white/10 border border-white/20 text-white placeholder:text-white/40 focus:outline-none focus:border-white/50 transition-colors"
              data-testid="input-contact-name"
            />
          </div>

          <div className="space-y-2">
            <label htmlFor="email" className="text-white/80 text-sm font-medium">
              E-Mail-Adresse (am besten die von Spotify)
            </label>
            <input
              type="email"
              id="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="deine@email.de"
              required
              className="w-full px-4 py-3 rounded-lg bg-white/10 border border-white/20 text-white placeholder:text-white/40 focus:outline-none focus:border-white/50 transition-colors"
              data-testid="input-contact-email"
            />
          </div>

          {status === "error" && (
            <p className="text-red-400 text-sm text-center">{errorMessage}</p>
          )}

          <Button
            type="submit"
            disabled={status === "loading"}
            className="w-full bg-white text-black hover:bg-white/90 font-semibold py-3"
            data-testid="button-contact-submit"
          >
            {status === "loading" ? (
              <>
                <Loader2 className="w-4 h-4 mr-2 animate-spin" />
                Wird gesendet...
              </>
            ) : (
              <>
                <Send className="w-4 h-4 mr-2" />
                Anmelden
              </>
            )}
          </Button>
        </form>
      </div>
    </section>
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

  const spotifyEnabled = isAuthenticated && spotifyStatus?.authenticated === true;
  
  const { isConnected, requestRefresh } = useSpotifyWebSocket(spotifyEnabled);

  const { data, isLoading, error } = useQuery<NowPlayingResponse>({
    queryKey: ['/api/now-playing'],
    refetchInterval: isConnected ? false : 5000,
    enabled: spotifyEnabled,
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
    return <LandingPage />;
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
      <header className="flex items-center gap-2 p-4 md:p-6 shrink-0">
        <HamburgerMenu />
        <SiSpotify className="w-5 h-5 md:w-6 md:h-6 text-primary" />
        <span className="font-semibold text-base md:text-lg">Luna</span>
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
