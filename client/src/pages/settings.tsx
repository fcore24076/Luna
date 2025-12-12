import { useQuery, useMutation } from "@tanstack/react-query";
import { useForm } from "react-hook-form";
import { useToast } from "@/hooks/use-toast";
import { queryClient, apiRequest } from "@/lib/queryClient";
import { HamburgerMenu } from "@/components/hamburger-menu";
import lunaAvatar from "@assets/WhatsApp_Bild_2025-11-22_um_12.55.16_c8e74e8f_1765468057709.jpg";
import { useEffect, useState } from "react";
import { useLocation } from "wouter";
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
} from "@/components/ui/alert-dialog";

interface UserPreferences {
  userId: string;
  nickname: string | null;
  favoriteGenres: string[] | null;
  favoriteArtists: string[] | null;
  musicMood: string | null;
  autoplayEnabled: string | null;
  setupCompleted: string | null;
}

interface GoogleCalendarStatus {
  connected: boolean;
  email?: string;
}

interface FormData {
  nickname: string;
  favoriteGenres: string;
  favoriteArtists: string;
  musicMood: string;
}

export default function Settings() {
  const { toast } = useToast();
  const [, setLocation] = useLocation();
  const [showAutoplayDialog, setShowAutoplayDialog] = useState(false);
  
  const { data: preferences, isLoading } = useQuery<UserPreferences>({
    queryKey: ["/api/user/preferences"],
  });
  
  const autoplayMutation = useMutation({
    mutationFn: async (enabled: boolean) => {
      return apiRequest("POST", "/api/user/preferences", {
        autoplayEnabled: enabled ? "true" : "false"
      });
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["/api/user/preferences"] });
      toast({
        title: "Gespeichert",
        description: preferences?.autoplayEnabled === "true" 
          ? "Autoplay wurde deaktiviert." 
          : "Autoplay wurde aktiviert.",
      });
    },
    onError: () => {
      toast({
        title: "Fehler",
        description: "Einstellung konnte nicht gespeichert werden.",
        variant: "destructive",
      });
    },
  });
  
  const handleAutoplayToggle = () => {
    const isCurrentlyEnabled = preferences?.autoplayEnabled === "true";
    if (isCurrentlyEnabled) {
      autoplayMutation.mutate(false);
    } else {
      setShowAutoplayDialog(true);
    }
  };
  
  const confirmAutoplayEnable = () => {
    setShowAutoplayDialog(false);
    autoplayMutation.mutate(true);
  };

  const { data: calendarStatus, isLoading: calendarLoading } = useQuery<GoogleCalendarStatus>({
    queryKey: ["/api/google-calendar/status"],
  });

  const disconnectCalendarMutation = useMutation({
    mutationFn: async () => {
      return apiRequest("POST", "/api/google-calendar/disconnect");
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["/api/google-calendar/status"] });
      toast({
        title: "Getrennt",
        description: "Google Kalender wurde erfolgreich getrennt.",
      });
    },
    onError: () => {
      toast({
        title: "Fehler",
        description: "Google Kalender konnte nicht getrennt werden.",
        variant: "destructive",
      });
    },
  });

  useEffect(() => {
    const params = new URLSearchParams(window.location.search);
    if (params.get("google_calendar") === "connected") {
      toast({
        title: "Verbunden",
        description: "Google Kalender wurde erfolgreich verbunden!",
      });
      window.history.replaceState({}, "", "/settings");
      queryClient.invalidateQueries({ queryKey: ["/api/google-calendar/status"] });
    } else if (params.get("error")) {
      toast({
        title: "Fehler",
        description: `Verbindung fehlgeschlagen: ${params.get("error")}`,
        variant: "destructive",
      });
      window.history.replaceState({}, "", "/settings");
    }
  }, [toast]);

  const handleConnectCalendar = () => {
    window.location.href = "/api/google-calendar/connect";
  };

  const { register, handleSubmit, formState: { isDirty } } = useForm<FormData>({
    values: {
      nickname: preferences?.nickname || "",
      favoriteGenres: preferences?.favoriteGenres?.join(", ") || "",
      favoriteArtists: preferences?.favoriteArtists?.join(", ") || "",
      musicMood: preferences?.musicMood || "",
    },
  });

  const saveMutation = useMutation({
    mutationFn: async (data: FormData) => {
      return apiRequest("POST", "/api/user/preferences", {
        nickname: data.nickname || null,
        favoriteGenres: data.favoriteGenres ? data.favoriteGenres.split(",").map(s => s.trim()).filter(Boolean) : null,
        favoriteArtists: data.favoriteArtists ? data.favoriteArtists.split(",").map(s => s.trim()).filter(Boolean) : null,
        musicMood: data.musicMood || null,
      });
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["/api/user/preferences"] });
      toast({
        title: "Gespeichert",
        description: "Deine Einstellungen wurden aktualisiert.",
      });
    },
    onError: () => {
      toast({
        title: "Fehler",
        description: "Einstellungen konnten nicht gespeichert werden.",
        variant: "destructive",
      });
    },
  });

  const onSubmit = (data: FormData) => {
    saveMutation.mutate(data);
  };

  return (
    <>
      <style>{`
        .luna-settings,
        .luna-settings *,
        .luna-settings *::before,
        .luna-settings *::after {
          box-sizing: border-box;
        }
        
        .luna-settings input,
        .luna-settings button,
        .luna-settings label {
          font-family: inherit;
        }
        
        .luna-settings {
          --primary-color: #6366f1;
          --primary-light: #818cf8;
          --secondary-color: #1e293b;
          --bg-color: #0f172a;
          --text-color: #f8fafc;
          --text-light: #cbd5e1;
          --text-muted: #94a3b8;
          --card-bg: rgba(30, 41, 59, 0.8);
          --input-bg: rgba(15, 23, 42, 0.8);
          --glass-border: rgba(255, 255, 255, 0.1);
          
          font-family: 'SF Pro Display', -apple-system, BlinkMacSystemFont, 'Inter', 'Segoe UI', sans-serif;
          background: var(--bg-color);
          background-image: 
            radial-gradient(circle at 20% 50%, rgba(99, 102, 241, 0.3) 0%, transparent 50%),
            radial-gradient(circle at 80% 20%, rgba(236, 72, 153, 0.3) 0%, transparent 50%),
            radial-gradient(circle at 40% 80%, rgba(139, 92, 246, 0.2) 0%, transparent 50%);
          background-attachment: fixed;
          color: var(--text-color);
          display: flex;
          flex-direction: column;
          min-height: 100vh;
          min-height: 100dvh;
        }

        .luna-settings-header {
          padding: 1.5rem 2rem;
          display: flex;
          align-items: center;
          gap: 1rem;
          position: relative;
          z-index: 100;
        }
        
        .luna-settings-logo {
          display: flex;
          align-items: center;
          gap: 0.8rem;
          flex: 1;
          justify-content: center;
        }
        
        .luna-settings-logo-icon {
          width: 48px;
          height: 48px;
          border-radius: 50%;
          overflow: hidden;
        }
        
        .luna-settings-logo-icon img {
          width: 100%;
          height: 100%;
          object-fit: cover;
        }
        
        .luna-settings-logo-text {
          font-size: 1.8rem;
          font-weight: 800;
          color: var(--text-color);
          letter-spacing: -1px;
        }
        
        .luna-settings-spacer {
          width: 44px;
        }

        .luna-settings-main {
          flex: 1;
          padding: 1rem 1.5rem 2rem;
          max-width: 600px;
          margin: 0 auto;
          width: 100%;
        }

        .luna-settings-title {
          font-size: 1.5rem;
          font-weight: 700;
          color: var(--text-color);
          margin-bottom: 1.5rem;
          text-align: center;
        }

        .luna-settings-card {
          background: var(--card-bg);
          border: 1px solid var(--glass-border);
          border-radius: 16px;
          padding: 1.5rem;
          margin-bottom: 1.5rem;
          backdrop-filter: blur(10px);
        }

        .luna-settings-card-title {
          font-size: 1.1rem;
          font-weight: 600;
          color: var(--text-color);
          margin-bottom: 0.5rem;
        }

        .luna-settings-card-desc {
          font-size: 0.875rem;
          color: var(--text-muted);
          margin-bottom: 1.25rem;
        }

        .luna-settings-field {
          margin-bottom: 1rem;
        }

        .luna-settings-label {
          display: block;
          font-size: 0.875rem;
          font-weight: 500;
          color: var(--text-light);
          margin-bottom: 0.5rem;
        }

        .luna-settings-input {
          width: 100%;
          padding: 0.875rem 1rem;
          background: var(--input-bg);
          border: 1px solid var(--glass-border);
          border-radius: 12px;
          color: var(--text-color);
          font-size: 1rem;
          transition: border-color 0.2s ease;
          box-sizing: border-box;
        }

        .luna-settings-input:focus {
          outline: none;
          border-color: var(--primary-color);
        }

        .luna-settings-input::placeholder {
          color: var(--text-muted);
        }

        .luna-settings-hint {
          font-size: 0.75rem;
          color: var(--text-muted);
          margin-top: 0.375rem;
        }

        .luna-settings-btn {
          width: 100%;
          padding: 1rem;
          background: var(--primary-color);
          color: white;
          border: none;
          border-radius: 12px;
          font-size: 1rem;
          font-weight: 600;
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 0.5rem;
          transition: all 0.3s ease;
        }

        .luna-settings-btn:hover:not(:disabled) {
          transform: translateY(-2px);
          box-shadow: 0 8px 25px rgba(99, 102, 241, 0.4);
        }

        .luna-settings-btn:disabled {
          opacity: 0.5;
          cursor: not-allowed;
        }

        .luna-settings-spinner {
          width: 18px;
          height: 18px;
          border: 2px solid white;
          border-top-color: transparent;
          border-radius: 50%;
          animation: spin 1s linear infinite;
        }

        @keyframes spin {
          to { transform: rotate(360deg); }
        }

        .luna-settings-loading {
          display: flex;
          align-items: center;
          justify-content: center;
          height: 200px;
        }

        .luna-settings-loading-spinner {
          width: 40px;
          height: 40px;
          border: 3px solid var(--glass-border);
          border-top-color: var(--primary-color);
          border-radius: 50%;
          animation: spin 1s linear infinite;
        }

        .luna-settings-integration {
          display: flex;
          align-items: center;
          justify-content: space-between;
          gap: 1rem;
          padding: 1rem;
          background: var(--input-bg);
          border: 1px solid var(--glass-border);
          border-radius: 12px;
        }

        .luna-settings-integration-info {
          display: flex;
          align-items: center;
          gap: 0.75rem;
        }

        .luna-settings-integration-icon {
          width: 40px;
          height: 40px;
          display: flex;
          align-items: center;
          justify-content: center;
          background: rgba(255, 255, 255, 0.1);
          border-radius: 10px;
        }

        .luna-settings-integration-text h3 {
          font-size: 0.95rem;
          font-weight: 600;
          color: var(--text-color);
          margin: 0 0 0.25rem 0;
        }

        .luna-settings-integration-text p {
          font-size: 0.8rem;
          color: var(--text-muted);
          margin: 0;
        }

        .luna-settings-integration-status {
          display: flex;
          align-items: center;
          gap: 0.5rem;
          font-size: 0.8rem;
        }

        .luna-settings-integration-status.connected {
          color: #22c55e;
        }

        .luna-settings-integration-status.disconnected {
          color: var(--text-muted);
        }

        .luna-settings-status-dot {
          width: 8px;
          height: 8px;
          border-radius: 50%;
        }

        .luna-settings-status-dot.connected {
          background: #22c55e;
        }

        .luna-settings-status-dot.disconnected {
          background: var(--text-muted);
        }

        .luna-settings-btn-secondary {
          padding: 0.625rem 1rem;
          background: transparent;
          color: var(--text-color);
          border: 1px solid var(--glass-border);
          border-radius: 8px;
          font-size: 0.875rem;
          font-weight: 500;
          cursor: pointer;
          transition: all 0.2s ease;
          white-space: nowrap;
        }

        .luna-settings-btn-secondary:hover:not(:disabled) {
          background: rgba(255, 255, 255, 0.1);
        }

        .luna-settings-btn-secondary.connect {
          background: var(--primary-color);
          border-color: var(--primary-color);
        }

        .luna-settings-btn-secondary.connect:hover:not(:disabled) {
          background: var(--primary-light);
        }

        .luna-settings-btn-secondary.disconnect {
          border-color: #ef4444;
          color: #ef4444;
        }

        .luna-settings-btn-secondary.disconnect:hover:not(:disabled) {
          background: rgba(239, 68, 68, 0.1);
        }

        .luna-settings-btn-secondary:disabled {
          opacity: 0.5;
          cursor: not-allowed;
        }

        @media (max-width: 480px) {
          .luna-settings-header {
            padding: 0.8rem 1rem;
          }
          
          .luna-settings-logo-text {
            font-size: 1.3rem;
          }
          
          .luna-settings-logo-icon {
            width: 32px;
            height: 32px;
          }
          
          .luna-settings-spacer {
            width: 36px;
          }
          
          .luna-settings-main {
            padding: 1rem;
          }

          .luna-settings-integration {
            flex-direction: column;
            align-items: stretch;
            gap: 0.75rem;
          }

          .luna-settings-integration-info {
            justify-content: space-between;
          }
        }

        /* Luna Autoplay Dialog Styles */
        .luna-autoplay-dialog {
          background: linear-gradient(135deg, rgba(139, 92, 246, 0.95) 0%, rgba(99, 102, 241, 0.95) 100%) !important;
          border: 1px solid rgba(255, 255, 255, 0.2) !important;
          border-radius: 20px !important;
          padding: 1.5rem !important;
          max-width: 340px !important;
          backdrop-filter: blur(20px);
          box-shadow: 0 20px 50px rgba(139, 92, 246, 0.4);
        }

        .luna-autoplay-dialog-header {
          display: flex;
          flex-direction: column;
          align-items: center;
          text-align: center;
          gap: 0.75rem;
        }

        .luna-autoplay-dialog-avatar {
          width: 64px;
          height: 64px;
          border-radius: 50%;
          overflow: hidden;
          border: 3px solid rgba(255, 255, 255, 0.3);
          box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
        }

        .luna-autoplay-dialog-avatar img {
          width: 100%;
          height: 100%;
          object-fit: cover;
        }

        .luna-autoplay-dialog-title {
          color: white !important;
          font-size: 1.25rem !important;
          font-weight: 700 !important;
          margin: 0 !important;
        }

        .luna-autoplay-dialog-desc {
          color: rgba(255, 255, 255, 0.9) !important;
          font-size: 0.95rem !important;
          line-height: 1.5 !important;
          margin: 0 !important;
        }

        .luna-autoplay-dialog-footer {
          display: flex;
          gap: 0.75rem;
          margin-top: 1.25rem;
          justify-content: center;
        }

        .luna-autoplay-dialog-btn-cancel {
          flex: 1;
          padding: 0.75rem 1.5rem !important;
          background: rgba(255, 255, 255, 0.15) !important;
          border: 1px solid rgba(255, 255, 255, 0.3) !important;
          color: white !important;
          border-radius: 12px !important;
          font-weight: 600 !important;
          cursor: pointer;
          transition: all 0.2s ease;
        }

        .luna-autoplay-dialog-btn-cancel:hover {
          background: rgba(255, 255, 255, 0.25) !important;
        }

        .luna-autoplay-dialog-btn-confirm {
          flex: 1;
          padding: 0.75rem 1.5rem !important;
          background: white !important;
          border: none !important;
          color: #6366f1 !important;
          border-radius: 12px !important;
          font-weight: 600 !important;
          cursor: pointer;
          transition: all 0.2s ease;
        }

        .luna-autoplay-dialog-btn-confirm:hover {
          background: rgba(255, 255, 255, 0.9) !important;
          transform: translateY(-1px);
        }
      `}</style>
      
      <div className="luna-settings">
        <header className="luna-settings-header">
          <HamburgerMenu />
          <div className="luna-settings-logo">
            <div className="luna-settings-logo-icon">
              <img src={lunaAvatar} alt="Luna" />
            </div>
            <span className="luna-settings-logo-text">Luna</span>
          </div>
          <div className="luna-settings-spacer" />
        </header>

        <main className="luna-settings-main">
          <h1 className="luna-settings-title" data-testid="text-settings-title">Einstellungen</h1>
          
          {isLoading ? (
            <div className="luna-settings-loading">
              <div className="luna-settings-loading-spinner" />
            </div>
          ) : (
            <form onSubmit={handleSubmit(onSubmit)}>
              <div className="luna-settings-card">
                <h2 className="luna-settings-card-title">Persönliche Daten</h2>
                <p className="luna-settings-card-desc">
                  Diese Informationen helfen Luna, dich besser kennenzulernen.
                </p>
                <div className="luna-settings-field">
                  <label className="luna-settings-label" htmlFor="nickname">Spitzname</label>
                  <input
                    id="nickname"
                    className="luna-settings-input"
                    placeholder="Wie soll Luna dich nennen?"
                    {...register("nickname")}
                    data-testid="input-nickname"
                  />
                </div>
              </div>

              <div className="luna-settings-card">
                <h2 className="luna-settings-card-title">Musikvorlieben</h2>
                <p className="luna-settings-card-desc">
                  Erzähl Luna von deinem Musikgeschmack.
                </p>
                
                <div className="luna-settings-field">
                  <label className="luna-settings-label" htmlFor="favoriteGenres">Lieblingsgenres</label>
                  <input
                    id="favoriteGenres"
                    className="luna-settings-input"
                    placeholder="z.B. Pop, Rock, Hip-Hop"
                    {...register("favoriteGenres")}
                    data-testid="input-genres"
                  />
                  <p className="luna-settings-hint">Trenne mehrere Genres mit Kommas</p>
                </div>

                <div className="luna-settings-field">
                  <label className="luna-settings-label" htmlFor="favoriteArtists">Lieblingskünstler</label>
                  <input
                    id="favoriteArtists"
                    className="luna-settings-input"
                    placeholder="z.B. Taylor Swift, The Weeknd"
                    {...register("favoriteArtists")}
                    data-testid="input-artists"
                  />
                  <p className="luna-settings-hint">Trenne mehrere Künstler mit Kommas</p>
                </div>

                <div className="luna-settings-field">
                  <label className="luna-settings-label" htmlFor="musicMood">Typische Musikstimmung</label>
                  <input
                    id="musicMood"
                    className="luna-settings-input"
                    placeholder="z.B. entspannt, energiegeladen, melancholisch"
                    {...register("musicMood")}
                    data-testid="input-mood"
                  />
                </div>
              </div>

              <div className="luna-settings-card">
                <h2 className="luna-settings-card-title">Verbindungen</h2>
                <p className="luna-settings-card-desc">
                  Verbinde externe Dienste, damit Luna dir noch besser helfen kann.
                </p>
                
                <div className="luna-settings-integration" data-testid="integration-google-calendar">
                  <div className="luna-settings-integration-info">
                    <div className="luna-settings-integration-icon">
                      <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                        <rect x="3" y="4" width="18" height="18" rx="2" stroke="currentColor" strokeWidth="2"/>
                        <line x1="3" y1="10" x2="21" y2="10" stroke="currentColor" strokeWidth="2"/>
                        <line x1="16" y1="2" x2="16" y2="6" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/>
                        <line x1="8" y1="2" x2="8" y2="6" stroke="currentColor" strokeWidth="2" strokeLinecap="round"/>
                      </svg>
                    </div>
                    <div className="luna-settings-integration-text">
                      <h3>Google Kalender</h3>
                      {calendarLoading ? (
                        <p>Wird geladen...</p>
                      ) : calendarStatus?.connected ? (
                        <p>{calendarStatus.email || "Verbunden"}</p>
                      ) : (
                        <p>Termine verwalten mit Luna</p>
                      )}
                    </div>
                  </div>
                  <div style={{ display: "flex", alignItems: "center", gap: "0.75rem" }}>
                    {!calendarLoading && (
                      <div className={`luna-settings-integration-status ${calendarStatus?.connected ? "connected" : "disconnected"}`}>
                        <span className={`luna-settings-status-dot ${calendarStatus?.connected ? "connected" : "disconnected"}`} />
                        {calendarStatus?.connected ? "Verbunden" : "Nicht verbunden"}
                      </div>
                    )}
                    {calendarStatus?.connected ? (
                      <button
                        type="button"
                        className="luna-settings-btn-secondary disconnect"
                        onClick={() => disconnectCalendarMutation.mutate()}
                        disabled={disconnectCalendarMutation.isPending}
                        data-testid="button-disconnect-calendar"
                      >
                        {disconnectCalendarMutation.isPending ? "..." : "Trennen"}
                      </button>
                    ) : (
                      <button
                        type="button"
                        className="luna-settings-btn-secondary connect"
                        onClick={handleConnectCalendar}
                        disabled={calendarLoading}
                        data-testid="button-connect-calendar"
                      >
                        Verbinden
                      </button>
                    )}
                  </div>
                </div>
              </div>

              <div className="luna-settings-card">
                <h2 className="luna-settings-card-title">Erweiterte Funktionen</h2>
                <p className="luna-settings-card-desc">
                  Experimentelle Features, die dein Erlebnis mit Luna verbessern können.
                </p>
                
                <div className="luna-settings-integration" data-testid="setting-autoplay">
                  <div className="luna-settings-integration-info">
                    <div className="luna-settings-integration-icon">
                      <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                        <polygon points="5 3 19 12 5 21 5 3" />
                      </svg>
                    </div>
                    <div className="luna-settings-integration-text">
                      <h3>Autoplay</h3>
                      <p>Luna nutzt eine Playlist um Songs abzuspielen</p>
                    </div>
                  </div>
                  <div style={{ display: "flex", alignItems: "center", gap: "0.75rem" }}>
                    <div className={`luna-settings-integration-status ${preferences?.autoplayEnabled === "true" ? "connected" : "disconnected"}`}>
                      <span className={`luna-settings-status-dot ${preferences?.autoplayEnabled === "true" ? "connected" : "disconnected"}`} />
                      {preferences?.autoplayEnabled === "true" ? "Aktiviert" : "Deaktiviert"}
                    </div>
                    <button
                      type="button"
                      className={`luna-settings-btn-secondary ${preferences?.autoplayEnabled === "true" ? "disconnect" : "connect"}`}
                      onClick={handleAutoplayToggle}
                      disabled={autoplayMutation.isPending}
                      data-testid="button-toggle-autoplay"
                    >
                      {autoplayMutation.isPending ? "..." : (preferences?.autoplayEnabled === "true" ? "Deaktivieren" : "Aktivieren")}
                    </button>
                  </div>
                </div>
              </div>

              <button
                type="submit"
                className="luna-settings-btn"
                disabled={!isDirty || saveMutation.isPending}
                data-testid="button-save-settings"
              >
                {saveMutation.isPending ? (
                  <div className="luna-settings-spinner" />
                ) : (
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                    <path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2z"></path>
                    <polyline points="17 21 17 13 7 13 7 21"></polyline>
                    <polyline points="7 3 7 8 15 8"></polyline>
                  </svg>
                )}
                Speichern
              </button>
            </form>
          )}
        </main>
      </div>
      
      <AlertDialog open={showAutoplayDialog} onOpenChange={setShowAutoplayDialog}>
        <AlertDialogContent className="luna-autoplay-dialog">
          <AlertDialogHeader className="luna-autoplay-dialog-header">
            <div className="luna-autoplay-dialog-avatar">
              <img src={lunaAvatar} alt="Luna" />
            </div>
            <AlertDialogTitle className="luna-autoplay-dialog-title">
              Autoplay aktivieren?
            </AlertDialogTitle>
            <AlertDialogDescription className="luna-autoplay-dialog-desc">
              Oh, du möchtest Autoplay aktivieren - das kann zu Fehlern führen. Möchtest du trotzdem?
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter className="luna-autoplay-dialog-footer">
            <AlertDialogCancel 
              className="luna-autoplay-dialog-btn-cancel"
              data-testid="button-autoplay-cancel"
            >
              Nein
            </AlertDialogCancel>
            <AlertDialogAction 
              onClick={confirmAutoplayEnable}
              className="luna-autoplay-dialog-btn-confirm"
              data-testid="button-autoplay-confirm"
            >
              Ja
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </>
  );
}
