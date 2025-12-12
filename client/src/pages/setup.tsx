import { useState, useRef, useEffect } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import { useLocation } from "wouter";
import { queryClient, apiRequest } from "@/lib/queryClient";
import { HamburgerMenu } from "@/components/hamburger-menu";
import { useAuth } from "@/hooks/useAuth";
import lunaAvatar from "@assets/WhatsApp_Bild_2025-11-22_um_12.55.16_c8e74e8f_1765468057709.jpg";

interface UserPreferences {
  userId: string;
  setupCompleted: string | null;
  nickname?: string | null;
  favoriteGenres?: string[] | null;
  favoriteArtists?: string[] | null;
  musicMood?: string | null;
}

interface SetupMessage {
  id: string;
  role: "luna" | "user";
  content: string;
  timestamp?: string;
}

interface SetupState {
  step: number;
  nickname: string;
  favoriteGenres: string[];
  favoriteArtists: string[];
  musicMood: string;
}

const SETUP_QUESTIONS = [
  "Hey! Ich bin Luna, dein persönlicher Musikassistent. Bevor wir loslegen, würde ich dich gerne ein bisschen kennenlernen. Wie darf ich dich nennen?",
  "Schön, dich kennenzulernen, {nickname}! Welche Musikgenres hörst du am liebsten? Du kannst mir gerne mehrere nennen.",
  "Toller Geschmack! Und wer sind deine Lieblingskünstler oder -bands? Nenn mir ruhig ein paar.",
  "Super! Noch eine letzte Frage: In welcher Stimmung hörst du meistens Musik? Entspannt, energiegeladen, zum Konzentrieren...?",
  "Perfekt, {nickname}! Ich hab alles, was ich brauche. Ich freue mich darauf, dir die beste Musik zu empfehlen. Los geht's!",
];

export default function Setup() {
  const [, navigate] = useLocation();
  const { isLoading: authLoading, isAuthenticated } = useAuth();
  const [messages, setMessages] = useState<SetupMessage[]>([]);
  const [input, setInput] = useState("");
  const [setupState, setSetupState] = useState<SetupState>({
    step: 0,
    nickname: "",
    favoriteGenres: [],
    favoriteArtists: [],
    musicMood: "",
  });
  const [isTyping, setIsTyping] = useState(false);
  const [setupJustCompleted, setSetupJustCompleted] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const { data: preferences, isLoading: prefsLoading } = useQuery<UserPreferences>({
    queryKey: ['/api/user/preferences'],
    enabled: isAuthenticated,
  });

  useEffect(() => {
    if (!authLoading && !prefsLoading && preferences?.setupCompleted && !setupJustCompleted) {
      navigate("/");
    }
  }, [authLoading, prefsLoading, preferences, navigate, setupJustCompleted]);

  const saveMutation = useMutation({
    mutationFn: async (data: Partial<SetupState>) => {
      const response = await apiRequest("POST", "/api/user/preferences", {
        nickname: data.nickname || null,
        favoriteGenres: data.favoriteGenres || null,
        favoriteArtists: data.favoriteArtists || null,
        musicMood: data.musicMood || null,
        setupCompleted: true,
      });
      return response.json();
    },
    onSuccess: (data) => {
      setSetupJustCompleted(true);
      queryClient.setQueryData(["/api/user/preferences"], data);
      setTimeout(() => {
        navigate("/");
      }, 2000);
    },
    onError: (error) => {
      console.error("Setup save error:", error);
      addLunaMessage("Es gab ein Problem beim Speichern. Bitte versuche es noch einmal.");
    },
  });

  const addLunaMessage = (content: string) => {
    setIsTyping(true);
    setTimeout(() => {
      setMessages(prev => [...prev, {
        id: `luna-${Date.now()}`,
        role: "luna",
        content,
        timestamp: "Jetzt",
      }]);
      setIsTyping(false);
    }, 800);
  };

  useEffect(() => {
    if (messages.length === 0) {
      addLunaMessage(SETUP_QUESTIONS[0]);
    }
  }, []);

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages, isTyping]);

  const processAnswer = (answer: string) => {
    const step = setupState.step;
    let nextQuestion = "";
    
    switch (step) {
      case 0:
        setSetupState(prev => ({ ...prev, nickname: answer, step: 1 }));
        nextQuestion = SETUP_QUESTIONS[1].replace("{nickname}", answer);
        break;
      case 1:
        const genres = answer.split(/[,]+/).map(g => g.trim()).filter(Boolean);
        setSetupState(prev => ({ ...prev, favoriteGenres: genres, step: 2 }));
        nextQuestion = SETUP_QUESTIONS[2];
        break;
      case 2:
        const artists = answer.split(/[,]+/).map(a => a.trim()).filter(Boolean);
        setSetupState(prev => ({ ...prev, favoriteArtists: artists, step: 3 }));
        nextQuestion = SETUP_QUESTIONS[3];
        break;
      case 3:
        const newState = { ...setupState, musicMood: answer, step: 4 };
        setSetupState(newState);
        nextQuestion = SETUP_QUESTIONS[4].replace("{nickname}", setupState.nickname);
        saveMutation.mutate(newState);
        break;
    }

    if (nextQuestion) {
      addLunaMessage(nextQuestion);
    }
  };

  const handleSend = () => {
    if (!input.trim() || isTyping || setupState.step >= 4) return;

    const userMessage: SetupMessage = {
      id: `user-${Date.now()}`,
      role: "user",
      content: input.trim(),
      timestamp: "Jetzt",
    };

    setMessages(prev => [...prev, userMessage]);
    processAnswer(input.trim());
    setInput("");
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <>
      <style>{`
        .luna-setup,
        .luna-setup *,
        .luna-setup *::before,
        .luna-setup *::after {
          box-sizing: border-box;
        }
        
        .luna-setup {
          --primary-color: #6366f1;
          --primary-light: #818cf8;
          --primary-dark: #4338ca;
          --secondary-color: #1e293b;
          --accent-color: #ec4899;
          --bg-color: #0f172a;
          --text-color: #f8fafc;
          --text-light: #cbd5e1;
          --luna-msg-bg: rgba(51, 65, 85, 0.8);
          --glass-bg: rgba(255, 255, 255, 0.05);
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
          position: fixed;
          top: 0;
          left: 0;
          right: 0;
          bottom: 0;
          padding-top: env(safe-area-inset-top, 0);
          padding-left: env(safe-area-inset-left, 0);
          padding-right: env(safe-area-inset-right, 0);
          padding-bottom: env(safe-area-inset-bottom, 0);
          box-sizing: border-box;
          -webkit-font-smoothing: antialiased;
          -moz-osx-font-smoothing: grayscale;
        }
        
        .luna-setup input,
        .luna-setup button {
          font-family: inherit;
          color: inherit;
        }
        
        .luna-setup::before {
          content: '';
          position: fixed;
          top: 0;
          left: 0;
          width: 100%;
          height: 100%;
          background: 
            linear-gradient(135deg, transparent 0%, rgba(99, 102, 241, 0.1) 50%, transparent 100%),
            linear-gradient(45deg, transparent 0%, rgba(236, 72, 153, 0.05) 50%, transparent 100%);
          pointer-events: none;
          z-index: 0;
          animation: backgroundShift 20s ease-in-out infinite;
        }
        
        @keyframes backgroundShift {
          0%, 100% { 
            background-position: 0% 0%, 100% 100%; 
            opacity: 0.8;
          }
          50% { 
            background-position: 100% 100%, 0% 0%; 
            opacity: 1;
          }
        }

        .luna-setup-header {
          padding: 1.5rem 2rem;
          display: flex;
          justify-content: space-between;
          align-items: center;
          background: transparent;
          position: relative;
          z-index: 100;
        }
        
        .luna-setup-header-spacer {
          width: 44px;
          height: 44px;
        }
        
        .luna-setup-logo {
          display: flex;
          align-items: center;
          gap: 0.8rem;
          justify-content: center;
          flex: 1;
        }
        
        .luna-setup-logo-icon {
          width: 48px;
          height: 48px;
          border-radius: 50%;
          overflow: hidden;
        }
        
        .luna-setup-logo-icon img {
          width: 100%;
          height: 100%;
          object-fit: cover;
        }
        
        .luna-setup-logo-text {
          font-size: 1.8rem;
          font-weight: 800;
          color: var(--text-color);
          letter-spacing: -1px;
        }
        
        .luna-setup-main {
          flex: 1;
          display: flex;
          flex-direction: column;
          padding: 0.5rem;
          overflow: hidden;
          position: relative;
          z-index: 1;
        }
        
        .luna-setup-messages {
          flex: 1;
          padding: 2rem;
          overflow-y: auto;
          display: flex;
          flex-direction: column;
          gap: 1.5rem;
          scroll-behavior: smooth;
        }
        
        .luna-setup-messages::-webkit-scrollbar {
          width: 8px;
        }
        
        .luna-setup-messages::-webkit-scrollbar-track {
          background: rgba(51, 51, 51, 0.3);
          border-radius: 4px;
        }
        
        .luna-setup-messages::-webkit-scrollbar-thumb {
          background: rgba(102, 102, 102, 0.5);
          border-radius: 4px;
        }
        
        .luna-setup-message {
          max-width: 75%;
          word-break: break-word;
          line-height: 1.6;
          position: relative;
        }
        
        .luna-setup-message-user {
          align-self: flex-end;
          margin-left: auto;
        }
        
        .luna-setup-message-user .luna-setup-message-bubble {
          background: linear-gradient(135deg, #6366f1, #8b5cf6);
          color: white;
          border-bottom-right-radius: 4px;
        }
        
        .luna-setup-message-luna {
          align-self: flex-start;
          display: flex;
          gap: 0.8rem;
        }
        
        .luna-setup-message-luna .luna-setup-message-bubble {
          background: var(--luna-msg-bg);
          color: var(--text-color);
          border-bottom-left-radius: 4px;
          border: 1px solid rgba(51, 51, 51, 0.5);
        }
        
        .luna-setup-message-bubble {
          padding: 1.2rem 1.5rem;
          border-radius: 12px;
          position: relative;
        }
        
        .luna-setup-message-avatar {
          width: 32px;
          height: 32px;
          min-width: 32px;
          border-radius: 50%;
          overflow: hidden;
          margin-top: 4px;
        }
        
        .luna-setup-message-avatar img {
          width: 100%;
          height: 100%;
          object-fit: cover;
        }
        
        .luna-setup-message-time {
          font-size: 0.75rem;
          color: var(--text-light);
          margin-top: 0.4rem;
          text-align: right;
          opacity: 0.8;
        }
        
        .luna-setup-typing {
          display: flex;
          align-items: center;
          gap: 0.3rem;
          padding: 0.5rem 1rem;
          background: var(--luna-msg-bg);
          border-radius: 18px;
          max-width: fit-content;
          margin-left: 40px;
        }
        
        .luna-setup-typing-dot {
          width: 8px;
          height: 8px;
          background: var(--text-light);
          border-radius: 50%;
          animation: typingBounce 1.4s infinite;
          opacity: 0.7;
        }
        
        .luna-setup-typing-dot:nth-child(2) { animation-delay: 0.2s; }
        .luna-setup-typing-dot:nth-child(3) { animation-delay: 0.4s; }
        
        @keyframes typingBounce {
          0%, 100% { transform: translateY(0); }
          50% { transform: translateY(-5px); }
        }
        
        .luna-setup-input-container {
          padding: 1rem 1.5rem;
          position: sticky;
          bottom: 0;
          z-index: 10;
          margin-top: auto;
          background: transparent;
        }
        
        .luna-setup-input-wrapper {
          position: relative;
          background: var(--secondary-color);
          border-radius: 24px;
          min-height: 54px;
          border: 2px solid transparent;
          display: flex;
          align-items: center;
          padding-right: 0.75rem;
          transition: border-color 0.3s ease;
          width: 100%;
          box-sizing: border-box;
        }
        
        .luna-setup-input-wrapper:focus-within {
          border-color: rgba(102, 102, 102, 0.5);
        }
        
        .luna-setup-input {
          flex: 1;
          padding: 0.9rem 1.2rem;
          border: none;
          font-size: 1rem;
          outline: none;
          background: transparent;
          color: var(--text-color);
        }
        
        .luna-setup-input::placeholder {
          color: var(--text-light);
          opacity: 0.7;
        }
        
        .luna-setup-btn-send {
          border: none;
          border-radius: 50%;
          cursor: pointer;
          transition: all 0.4s cubic-bezier(0.25, 0.8, 0.25, 1);
          width: 42px;
          height: 42px;
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 1.2rem;
          background: var(--primary-color);
          color: white;
          flex-shrink: 0;
        }
        
        .luna-setup-btn-send:hover:not(:disabled) {
          transform: scale(1.05);
          box-shadow: 0 0 20px rgba(99, 102, 241, 0.5);
        }
        
        .luna-setup-btn-send:disabled {
          opacity: 0.5;
          cursor: not-allowed;
        }
        
        .luna-setup-redirect {
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 0.5rem;
          color: var(--text-light);
          font-size: 0.9rem;
          padding: 1rem;
        }
        
        .luna-setup-spinner {
          width: 16px;
          height: 16px;
          border: 2px solid var(--text-light);
          border-top-color: transparent;
          border-radius: 50%;
          animation: spin 1s linear infinite;
        }
        
        @keyframes spin {
          to { transform: rotate(360deg); }
        }
        
        @media (max-width: 768px) {
          .luna-setup-header {
            padding: 0.8rem 1rem;
          }
          
          .luna-setup-messages {
            padding: 1.2rem;
            gap: 1.2rem;
          }
          
          .luna-setup-message {
            max-width: 90%;
          }
          
          .luna-setup-input-container {
            padding: 0.8rem 1rem;
          }
        }
        
        @media (max-width: 480px) {
          .luna-setup-logo-text {
            font-size: 1.3rem;
          }
          
          .luna-setup-logo-icon {
            width: 32px;
            height: 32px;
          }
          
          .luna-setup-messages {
            padding: 1rem;
            gap: 1rem;
          }
          
          .luna-setup-message {
            max-width: 95%;
          }
          
          .luna-setup-message-bubble {
            padding: 0.8rem 0.9rem;
          }
          
          .luna-setup-message-avatar {
            width: 28px;
            height: 28px;
            min-width: 28px;
          }
          
          .luna-setup-header-spacer {
            width: 36px;
            height: 36px;
          }
        }
      `}</style>
      
      <div className="luna-setup">
        <header className="luna-setup-header">
          <HamburgerMenu />
          <div className="luna-setup-logo">
            <div className="luna-setup-logo-icon">
              <img src={lunaAvatar} alt="Luna" />
            </div>
            <span className="luna-setup-logo-text">Luna</span>
          </div>
          <div className="luna-setup-header-spacer" />
        </header>

        <main className="luna-setup-main">
          <div className="luna-setup-messages" ref={scrollRef}>
            {messages.map((msg) => (
              <div
                key={msg.id}
                className={`luna-setup-message luna-setup-message-${msg.role}`}
              >
                {msg.role === "luna" && (
                  <div className="luna-setup-message-avatar">
                    <img src={lunaAvatar} alt="Luna" />
                  </div>
                )}
                <div>
                  <div className="luna-setup-message-bubble" data-testid={`message-${msg.role}-${msg.id}`}>
                    {msg.content}
                  </div>
                  {msg.timestamp && (
                    <div className="luna-setup-message-time">{msg.timestamp}</div>
                  )}
                </div>
              </div>
            ))}

            {isTyping && (
              <div className="luna-setup-message luna-setup-message-luna">
                <div className="luna-setup-message-avatar">
                  <img src={lunaAvatar} alt="Luna" />
                </div>
                <div className="luna-setup-typing">
                  <span className="luna-setup-typing-dot" />
                  <span className="luna-setup-typing-dot" />
                  <span className="luna-setup-typing-dot" />
                </div>
              </div>
            )}

            {setupState.step >= 4 && !isTyping && (
              <div className="luna-setup-redirect">
                <div className="luna-setup-spinner" />
                <span>Weiterleitung zur App...</span>
              </div>
            )}
          </div>

          <div className="luna-setup-input-container">
            <div className="luna-setup-input-wrapper">
              <input
                ref={inputRef}
                type="text"
                className="luna-setup-input"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder={setupState.step >= 4 ? "Setup abgeschlossen!" : "Deine Antwort..."}
                disabled={isTyping || setupState.step >= 4}
                data-testid="input-setup-message"
              />
              <button
                className="luna-setup-btn-send"
                onClick={handleSend}
                disabled={!input.trim() || isTyping || setupState.step >= 4}
                data-testid="button-send-setup"
              >
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                  <line x1="22" y1="2" x2="11" y2="13"></line>
                  <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
                </svg>
              </button>
            </div>
          </div>
        </main>
      </div>
    </>
  );
}
