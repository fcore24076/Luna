import { useState, useRef, useEffect, useCallback } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import { apiRequest, queryClient } from "@/lib/queryClient";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import lunaAvatar from "@assets/WhatsApp_Bild_2025-11-22_um_12.55.16_c8e74e8f_1765468057709.jpg";
import spotifyLogo from "@assets/spotifylogo_1765470218386.png";
import type { NowPlayingResponse } from "@shared/types";
import { HamburgerMenu } from "@/components/hamburger-menu";
import { useSpotifyWebSocket } from "@/hooks/use-spotify-websocket";
import {
  AlertDialog,
  AlertDialogAction,
  AlertDialogCancel,
  AlertDialogContent,
  AlertDialogDescription,
  AlertDialogFooter,
  AlertDialogHeader,
  AlertDialogTitle,
  AlertDialogTrigger,
} from "@/components/ui/alert-dialog";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";

interface CalendarEventInfo {
  name: string;
  date: string;
  time: string;
  link: string;
}

interface Message {
  id: number;
  role: "user" | "assistant";
  content: string;
  timestamp?: string;
  albumCover?: string;
  trackInfo?: { name: string; artist: string };
  usedCalendar?: boolean;
  calendarEvent?: CalendarEventInfo;
  usedMemory?: boolean;
}

interface ChatResponse {
  response: string;
  actions: string[];
  executedActions: string[];
  actionExecuted: boolean;
  actionError: string | null;
  usedCalendar?: boolean;
  calendarEvent?: CalendarEventInfo;
  trackInfo?: { name: string; artist: string; albumCover?: string };
  usedMemory?: boolean;
}

interface DbChatMessage {
  id: string;
  userId: string;
  role: string;
  content: string;
  createdAt: string | null;
}

interface ChatHistoryResponse {
  messages: DbChatMessage[];
}

interface UserPreferences {
  userId: string;
  nickname?: string | null;
  favoriteGenres?: string[] | null;
  favoriteArtists?: string[] | null;
  musicMood?: string | null;
  setupCompleted?: string | null;
  autoplayEnabled?: string | null;
}

// Simple hash function for stable IDs from DB message IDs
function hashStringToNumber(str: string): number {
  let hash = 0;
  for (let i = 0; i < str.length; i++) {
    const char = str.charCodeAt(i);
    hash = ((hash << 5) - hash) + char;
    hash = hash & hash;
  }
  return Math.abs(hash);
}

const getWelcomeMessage = (nickname?: string | null): Message => ({
  id: 0,
  role: "assistant",
  content: `Hallo${nickname ? ` ${nickname}` : ''}! Ich bin Luna, deine persönliche Assistentin. Wie kann ich dir heute helfen?`,
  timestamp: "Jetzt"
});

export function Chatbot() {
  const [messages, setMessages] = useState<Message[]>([getWelcomeMessage()]);
  const [historyLoaded, setHistoryLoaded] = useState(false);

  // Load user preferences to get nickname
  const { data: userPreferences } = useQuery<UserPreferences>({
    queryKey: ["/api/user/preferences"],
    staleTime: Infinity,
    refetchOnWindowFocus: false,
  });

  // Load chat history from database (only on mount)
  const { data: chatHistory, isSuccess } = useQuery<ChatHistoryResponse>({
    queryKey: ["/api/chat/history"],
    staleTime: Infinity,
    refetchOnWindowFocus: false,
    refetchOnMount: false,
  });

  // Update welcome message when user preferences are loaded
  useEffect(() => {
    if (userPreferences && !historyLoaded) {
      setMessages([getWelcomeMessage(userPreferences.nickname)]);
    }
  }, [userPreferences, historyLoaded]);

  // Load messages from DB only once on initial mount
  useEffect(() => {
    if (isSuccess && !historyLoaded) {
      setHistoryLoaded(true);

      if (chatHistory?.messages && chatHistory.messages.length > 0) {
        const dbMessages: Message[] = chatHistory.messages.map((msg) => ({
          id: hashStringToNumber(msg.id),
          role: msg.role as "user" | "assistant",
          content: msg.content,
          timestamp: msg.createdAt
            ? new Date(msg.createdAt).toLocaleTimeString("de-DE", { hour: "2-digit", minute: "2-digit" })
            : undefined,
        }));

        setMessages([getWelcomeMessage(userPreferences?.nickname), ...dbMessages]);
      }
    }
  }, [isSuccess, chatHistory, historyLoaded, userPreferences]);
  const [input, setInput] = useState("");
  const [isListening, setIsListening] = useState(false);
  const [hasSpeechSupport, setHasSpeechSupport] = useState(false);
  const [showControls, setShowControls] = useState(false);
  const [accessRequestEmail, setAccessRequestEmail] = useState("");
  const [accessRequestSent, setAccessRequestSent] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const recognitionRef = useRef<SpeechRecognition | null>(null);

  const { spotifyAccessError, clearSpotifyAccessError } = useSpotifyWebSocket(true);

  const { data: nowPlaying } = useQuery<NowPlayingResponse>({
    queryKey: ["/api/now-playing"],
    refetchInterval: 3000,
  });

  const spotifyAccessRequestMutation = useMutation({
    mutationFn: async (email: string) => {
      const res = await apiRequest("POST", "/api/spotify-access-request", { email });
      return res.json();
    },
    onSuccess: () => {
      setAccessRequestSent(true);
      setAccessRequestEmail("");
    },
    onError: (error: Error) => {
      console.error("Spotify access request failed:", error);
    },
  });

  const playMutation = useMutation({
    mutationFn: () => apiRequest("POST", "/api/player/play"),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["/api/now-playing"] }),
  });

  const pauseMutation = useMutation({
    mutationFn: () => apiRequest("POST", "/api/player/pause"),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["/api/now-playing"] }),
  });

  const nextMutation = useMutation({
    mutationFn: () => apiRequest("POST", "/api/player/next"),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["/api/now-playing"] }),
  });

  const prevMutation = useMutation({
    mutationFn: () => apiRequest("POST", "/api/player/previous"),
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["/api/now-playing"] }),
  });

  const clearChatMutation = useMutation({
    mutationFn: () => apiRequest("DELETE", "/api/chat/history"),
    onSuccess: () => {
      setMessages([getWelcomeMessage(userPreferences?.nickname)]);
      setHistoryLoaded(true);
      queryClient.invalidateQueries({ queryKey: ["/api/chat/history"] });
    },
  });

  const sendMessage = useCallback((messageText: string) => {
    if (!messageText.trim()) return;
    
    setMessages((prev) => [
      ...prev,
      { id: Date.now(), role: "user", content: messageText.trim(), timestamp: "Jetzt" },
    ]);
    setInput("");
    chatMutation.mutate(messageText.trim());
  }, []);

  const chatMutation = useMutation({
    mutationFn: async (message: string) => {
      const res = await apiRequest("POST", "/api/chat", { message });
      return res.json() as Promise<ChatResponse>;
    },
    onSuccess: (data) => {
      setMessages((prev) => [
        ...prev,
        {
          id: Date.now(),
          role: "assistant",
          content: data.response,
          timestamp: "Jetzt",
          usedCalendar: data.usedCalendar,
          calendarEvent: data.calendarEvent,
          albumCover: data.trackInfo?.albumCover,
          trackInfo: data.trackInfo ? {
            name: data.trackInfo.name,
            artist: data.trackInfo.artist
          } : undefined,
          usedMemory: data.usedMemory,
        },
      ]);
      
      if (data.actionExecuted) {
        queryClient.invalidateQueries({ queryKey: ["/api/now-playing"] });
      }
    },
    onError: () => {
      setMessages((prev) => [
        ...prev,
        {
          id: Date.now(),
          role: "assistant",
          content: "Entschuldigung, etwas ist schiefgelaufen. Bitte versuche es erneut.",
          timestamp: "Jetzt",
        },
      ]);
    },
  });

  useEffect(() => {
    if (typeof window !== "undefined" && ("SpeechRecognition" in window || "webkitSpeechRecognition" in window)) {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      recognitionRef.current = new SpeechRecognition();
      recognitionRef.current.lang = "de-DE";
      recognitionRef.current.continuous = false;
      recognitionRef.current.interimResults = false;
      setHasSpeechSupport(true);

      recognitionRef.current.onresult = (event) => {
        const transcript = event.results[0][0].transcript;
        setIsListening(false);
        if (transcript.trim()) {
          sendMessage(transcript);
        }
      };

      recognitionRef.current.onerror = () => {
        setIsListening(false);
      };

      recognitionRef.current.onend = () => {
        setIsListening(false);
      };
    }

    return () => {
      if (recognitionRef.current) {
        recognitionRef.current.abort();
      }
    };
  }, [sendMessage]);

  const startListening = () => {
    if (!recognitionRef.current || chatMutation.isPending) return;
    recognitionRef.current.start();
    setIsListening(true);
  };

  useEffect(() => {
    if (scrollRef.current) {
      scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
    }
  }, [messages]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!input.trim() || chatMutation.isPending) return;
    sendMessage(input);
  };

  return (
    <>
      <style>{`
        .luna-app {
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
        }
        
        .luna-app::before {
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

        .luna-header {
          padding: 1.5rem 2rem;
          display: flex;
          justify-content: space-between;
          align-items: center;
          background: transparent;
          position: relative;
          z-index: 100;
        }
        
                
        .luna-header-btn {
          background: var(--glass-bg);
          color: var(--text-light);
          border: 1px solid var(--glass-border);
          border-radius: 12px;
          width: 44px;
          height: 44px;
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 1.2rem;
          cursor: pointer;
          transition: all 0.4s cubic-bezier(0.25, 0.8, 0.25, 1);
          backdrop-filter: blur(10px);
        }
        
        .luna-header-btn:hover {
          color: white;
          transform: translateY(-2px);
          box-shadow: 0 8px 25px rgba(0,0,0,0.3);
          border-color: var(--primary-color);
          background: var(--primary-color);
        }
        
        .luna-logo {
          display: flex;
          align-items: center;
          gap: 0.8rem;
          justify-content: center;
          flex: 1;
        }
        
        .luna-logo-icon {
          width: 48px;
          height: 48px;
          border-radius: 50%;
          overflow: hidden;
        }
        
        .luna-logo-icon img {
          width: 100%;
          height: 100%;
          object-fit: cover;
        }
        
        .luna-logo-text {
          font-size: 1.8rem;
          font-weight: 800;
          color: var(--text-color);
          letter-spacing: -1px;
        }
        
        .luna-main {
          flex: 1;
          display: flex;
          flex-direction: column;
          padding: 0.5rem;
          overflow: hidden;
          position: relative;
          z-index: 1;
        }
        
        .luna-messages {
          flex: 1;
          padding: 2rem;
          overflow-y: auto;
          display: flex;
          flex-direction: column;
          gap: 1.5rem;
          scroll-behavior: smooth;
        }
        
        .luna-messages::-webkit-scrollbar {
          width: 8px;
        }
        
        .luna-messages::-webkit-scrollbar-track {
          background: rgba(51, 51, 51, 0.3);
          border-radius: 4px;
        }
        
        .luna-messages::-webkit-scrollbar-thumb {
          background: rgba(102, 102, 102, 0.5);
          border-radius: 4px;
        }
        
        .luna-message {
          max-width: 75%;
          word-break: break-word;
          line-height: 1.6;
          position: relative;
        }
        
        .luna-message-user {
          align-self: flex-end;
          margin-left: auto;
        }
        
        .luna-message-user .luna-message-bubble {
          background: linear-gradient(135deg, #6366f1, #8b5cf6);
          color: white;
          border-bottom-right-radius: 4px;
        }
        
        .luna-message-assistant {
          align-self: flex-start;
          display: flex;
          gap: 0.8rem;
        }
        
        .luna-message-assistant .luna-message-bubble {
          background: var(--luna-msg-bg);
          color: var(--text-color);
          border-bottom-left-radius: 4px;
          border: 1px solid rgba(51, 51, 51, 0.5);
        }
        
        .luna-message-bubble {
          padding: 1.2rem 1.5rem;
          border-radius: 12px;
          position: relative;
        }
        
        .luna-message-avatar {
          width: 32px;
          height: 32px;
          min-width: 32px;
          border-radius: 50%;
          overflow: hidden;
          margin-top: 4px;
        }
        
        .luna-message-avatar img {
          width: 100%;
          height: 100%;
          object-fit: cover;
        }
        
        .luna-message-time {
          font-size: 0.75rem;
          color: var(--text-light);
          margin-top: 0.4rem;
          text-align: right;
          opacity: 0.8;
        }
        
        .luna-message-content {
          display: flex;
          align-items: flex-start;
          gap: 0.5rem;
        }
        
        .luna-markdown-content {
          flex: 1;
          min-width: 0;
        }
        
        .luna-markdown-content p {
          margin: 0;
        }
        
        .luna-markdown-content p + p {
          margin-top: 0.5rem;
        }
        
        .luna-markdown-content strong {
          font-weight: 600;
          color: var(--primary-light);
        }
        
        .luna-markdown-content em {
          font-style: italic;
        }
        
        .luna-markdown-content ul,
        .luna-markdown-content ol {
          margin: 0.5rem 0;
          padding-left: 1.5rem;
        }
        
        .luna-markdown-content li {
          margin: 0.25rem 0;
        }
        
        .luna-markdown-content code {
          background: rgba(0, 0, 0, 0.3);
          padding: 0.1rem 0.4rem;
          border-radius: 4px;
          font-family: 'SF Mono', 'Fira Code', monospace;
          font-size: 0.9em;
        }
        
        .luna-markdown-content pre {
          background: rgba(0, 0, 0, 0.3);
          padding: 0.75rem;
          border-radius: 8px;
          overflow-x: auto;
          margin: 0.5rem 0;
        }
        
        .luna-markdown-content pre code {
          background: none;
          padding: 0;
        }
        
        .luna-markdown-content h1,
        .luna-markdown-content h2,
        .luna-markdown-content h3 {
          margin: 0.75rem 0 0.5rem 0;
          font-weight: 600;
        }
        
        .luna-markdown-content h1 { font-size: 1.3em; }
        .luna-markdown-content h2 { font-size: 1.15em; }
        .luna-markdown-content h3 { font-size: 1.05em; }
        
        .luna-markdown-content table {
          border-collapse: collapse;
          margin: 0.5rem 0;
          width: 100%;
        }
        
        .luna-markdown-content th,
        .luna-markdown-content td {
          border: 1px solid rgba(255, 255, 255, 0.2);
          padding: 0.5rem;
          text-align: left;
        }
        
        .luna-markdown-content th {
          background: rgba(255, 255, 255, 0.1);
          font-weight: 600;
        }
        
        .luna-markdown-content blockquote {
          border-left: 3px solid var(--primary-color);
          margin: 0.5rem 0;
          padding-left: 1rem;
          color: var(--text-light);
        }
        
        .luna-calendar-icon {
          display: inline-flex;
          align-items: center;
          justify-content: center;
          color: #4285f4;
          flex-shrink: 0;
          margin-top: 2px;
        }

        .luna-memory-icon {
          display: inline-flex;
          align-items: center;
          justify-content: center;
          width: 20px;
          height: 20px;
          margin-right: 6px;
          color: #a78bfa;
          position: relative;
          animation: brainGlow 2s ease-in-out infinite;
        }

        @keyframes brainGlow {
          0%, 100% {
            filter: drop-shadow(0 0 2px rgba(167, 139, 250, 0.5));
            opacity: 1;
          }
          50% {
            filter: drop-shadow(0 0 8px rgba(167, 139, 250, 0.9));
            opacity: 0.85;
          }
        }

        .luna-calendar-event-card {
          display: flex;
          align-items: center;
          gap: 0.75rem;
          margin-top: 0.75rem;
          padding: 0.75rem 1rem;
          background: rgba(66, 133, 244, 0.15);
          border: 1px solid rgba(66, 133, 244, 0.3);
          border-radius: 8px;
          text-decoration: none;
          color: inherit;
          transition: all 0.2s ease;
        }
        
        .luna-calendar-event-card:hover {
          background: rgba(66, 133, 244, 0.25);
          border-color: rgba(66, 133, 244, 0.5);
        }
        
        .luna-calendar-event-icon {
          display: flex;
          align-items: center;
          justify-content: center;
          color: #4285f4;
          flex-shrink: 0;
        }
        
        .luna-calendar-event-info {
          display: flex;
          flex-direction: column;
          flex: 1;
          min-width: 0;
        }
        
        .luna-calendar-event-name {
          font-weight: 600;
          font-size: 0.9rem;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }
        
        .luna-calendar-event-datetime {
          font-size: 0.8rem;
          color: var(--text-light);
          opacity: 0.9;
        }
        
        .luna-calendar-event-arrow {
          color: var(--text-light);
          flex-shrink: 0;
          opacity: 0.6;
        }
        
        .luna-calendar-event-card:hover .luna-calendar-event-arrow {
          opacity: 1;
          transform: translateX(2px);
        }
        
        .luna-typing {
          display: flex;
          align-items: center;
          gap: 0.3rem;
          padding: 0.5rem 1rem;
          background: var(--luna-msg-bg);
          border-radius: 18px;
          max-width: fit-content;
          margin-left: 40px;
        }
        
        .luna-typing-dot {
          width: 8px;
          height: 8px;
          background: var(--text-light);
          border-radius: 50%;
          animation: typingBounce 1.4s infinite;
          opacity: 0.7;
        }
        
        .luna-typing-dot:nth-child(2) { animation-delay: 0.2s; }
        .luna-typing-dot:nth-child(3) { animation-delay: 0.4s; }
        
        @keyframes typingBounce {
          0%, 100% { transform: translateY(0); }
          50% { transform: translateY(-5px); }
        }
        
        .luna-footer {
          text-align: center;
          font-size: 0.75rem;
          color: var(--text-light);
          opacity: 0.6;
          padding: 0.5rem 1rem;
          padding-bottom: max(0.5rem, env(safe-area-inset-bottom, 0px));
        }
        
        .luna-input-container {
          padding: 1rem 1.5rem;
          padding-bottom: 0.5rem;
          padding-left: max(1.5rem, env(safe-area-inset-left, 0px));
          padding-right: max(1.5rem, env(safe-area-inset-right, 0px));
          position: sticky;
          bottom: 0;
          z-index: 10;
          margin-top: auto;
          background: transparent;
          position: relative;
        }
        
        .luna-input-wrapper {
          position: relative;
          background: var(--secondary-color);
          border-radius: 24px;
          min-height: 54px;
          border: 2px solid transparent;
          display: flex;
          align-items: center;
          padding-right: 0.75rem;
          padding-left: 0.75rem;
          transition: border-color 0.3s ease;
          width: 100%;
          box-sizing: border-box;
        }
        
        .luna-input-wrapper:focus-within {
          border-color: rgba(102, 102, 102, 0.5);
        }
        
        .luna-input {
          flex: 1;
          padding: 0.9rem 1.2rem;
          border: none;
          font-size: 1rem;
          outline: none;
          background: transparent;
          color: var(--text-color);
        }
        
        .luna-input::placeholder {
          color: var(--text-light);
          opacity: 0.7;
        }
        
        .luna-input-actions {
          display: flex;
          gap: 0.3rem;
          align-items: center;
          flex-shrink: 0;
          padding-right: 0.25rem;
        }
        
        .luna-btn-mic,
        .luna-btn-send {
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
        }
        
        .luna-btn-mic {
          position: absolute;
          right: 1.5rem;
          bottom: calc(54px + 2.5rem);
          background: var(--secondary-color);
          color: var(--primary-color);
        }
        
        .luna-btn-mic.recording {
          background: var(--accent-color);
          color: white;
          animation: pulse 1.5s ease-in-out infinite;
        }
        
        @keyframes pulse {
          0%, 100% { box-shadow: 0 0 0 0 rgba(236, 72, 153, 0.4); }
          50% { box-shadow: 0 0 0 10px rgba(236, 72, 153, 0); }
        }
        
        .luna-btn-send {
          background: var(--primary-color);
          color: white;
        }
        
        .luna-btn-send:hover:not(:disabled) {
          transform: scale(1.05);
          box-shadow: 0 0 20px rgba(99, 102, 241, 0.5);
        }
        
        .luna-btn-send:disabled {
          opacity: 0.5;
          cursor: not-allowed;
        }
        
        .luna-btn-spotify {
          background: transparent;
          border: none;
          width: 42px;
          height: 42px;
          display: flex;
          align-items: center;
          justify-content: center;
          cursor: pointer;
          transition: transform 0.2s ease;
        }
        
        .luna-btn-spotify:hover {
          transform: scale(1.05);
        }
        
        .luna-btn-spotify img {
          width: 36px;
          height: 36px;
          object-fit: contain;
        }
        
        .luna-btn-spotify.active {
          background: rgba(29, 185, 84, 0.15);
          border-radius: 50%;
        }
        
        @media (max-width: 768px) {
          .luna-header {
            padding: 0.8rem 1rem;
            padding-left: max(1rem, env(safe-area-inset-left, 0px));
            padding-right: max(1rem, env(safe-area-inset-right, 0px));
          }
          
          .luna-messages {
            padding: 1.2rem;
            padding-left: max(1.2rem, env(safe-area-inset-left, 0px));
            padding-right: max(1.2rem, env(safe-area-inset-right, 0px));
            gap: 1.2rem;
          }
          
          .luna-message {
            max-width: 90%;
          }
          
          .luna-input-container {
            padding: 0.8rem 1rem;
            padding-bottom: max(0.8rem, calc(env(safe-area-inset-bottom, 0px) + 0.5rem));
            padding-left: max(1rem, env(safe-area-inset-left, 0px));
            padding-right: max(1rem, env(safe-area-inset-right, 0px));
          }
          
          .luna-btn-mic,
          .luna-btn-send {
            width: 38px;
            height: 38px;
            font-size: 1.1rem;
          }
          
          .luna-btn-mic {
            right: 1rem;
            bottom: calc(38px + 2rem);
          }
        }
        
        @media (max-width: 480px) {
          .luna-logo-text {
            font-size: 1.3rem;
          }
          
          .luna-logo-icon {
            width: 32px;
            height: 32px;
          }
          
          .luna-messages {
            padding: 1rem;
            padding-left: max(1rem, env(safe-area-inset-left, 0px));
            padding-right: max(1rem, env(safe-area-inset-right, 0px));
            gap: 1rem;
          }
          
          .luna-message {
            max-width: 95%;
          }
          
          .luna-message-bubble {
            padding: 0.8rem 0.9rem;
          }
          
          .luna-message-avatar {
            width: 28px;
            height: 28px;
            min-width: 28px;
          }
          
          .luna-btn-mic,
          .luna-btn-send {
            width: 36px;
            height: 36px;
            font-size: 1rem;
          }
          
          .luna-header-btn {
            width: 36px;
            height: 36px;
            font-size: 1rem;
          }
          
          .luna-header-spacer {
            width: 36px;
            height: 36px;
          }
          
          .luna-input-container {
            padding: 0.6rem 0.75rem;
            padding-bottom: max(0.6rem, calc(env(safe-area-inset-bottom, 0px) + 0.5rem));
            padding-left: max(0.75rem, env(safe-area-inset-left, 0px));
            padding-right: max(0.75rem, env(safe-area-inset-right, 0px));
          }
        }
        
        .luna-album-card {
          background: rgba(30, 41, 59, 0.9);
          border-radius: 12px;
          padding: 1rem;
          margin-top: 0.8rem;
          border: 1px solid rgba(255, 255, 255, 0.1);
        }
        
        .luna-album-cover {
          width: 180px;
          height: 180px;
          border-radius: 8px;
          overflow: hidden;
          box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
        }
        
        .luna-album-cover img {
          width: 100%;
          height: 100%;
          object-fit: cover;
        }
        
        .luna-album-info {
          margin-top: 0.8rem;
          display: flex;
          align-items: center;
          gap: 0.5rem;
        }
        
        .luna-album-info svg {
          fill: #1DB954;
          width: 16px;
          height: 16px;
        }
        
        .luna-album-title {
          font-weight: 600;
          font-size: 0.9rem;
          color: var(--text-color);
        }
        
        .luna-album-artist {
          font-size: 0.85rem;
          color: var(--text-light);
        }
        
        .luna-controls {
          display: flex;
          align-items: center;
          justify-content: center;
          gap: 0.5rem;
          padding: 0.8rem 1.2rem;
          background: rgba(30, 41, 59, 0.95);
          border-radius: 999px;
          margin: 0 auto 1rem;
          width: fit-content;
          border: 1px solid rgba(255, 255, 255, 0.1);
          backdrop-filter: blur(10px);
        }
        
        .luna-controls-btn {
          background: transparent;
          border: none;
          width: 40px;
          height: 40px;
          border-radius: 50%;
          display: flex;
          align-items: center;
          justify-content: center;
          cursor: pointer;
          color: var(--text-color);
          transition: all 0.2s ease;
        }
        
        .luna-controls-btn:hover {
          background: rgba(255, 255, 255, 0.1);
        }
        
        .luna-controls-btn.play-btn {
          background: #1DB954;
          color: white;
          width: 44px;
          height: 44px;
        }
        
        .luna-controls-btn.play-btn:hover {
          transform: scale(1.05);
          background: #1ed760;
        }
        
        .luna-controls-info {
          display: flex;
          flex-direction: column;
          margin-left: 0.5rem;
          max-width: 120px;
        }
        
        .luna-controls-track {
          font-size: 0.85rem;
          font-weight: 600;
          color: var(--text-color);
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }
        
        .luna-controls-artist {
          font-size: 0.75rem;
          color: var(--text-light);
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
        }
        
        .luna-controls-spotify {
          background: transparent;
          border: none;
          padding: 0.3rem 0.6rem;
          display: flex;
          align-items: center;
          cursor: pointer;
        }
        
        .luna-controls-spotify img {
          width: 28px;
          height: 28px;
          object-fit: contain;
        }
      `}</style>
      
      <div className="luna-app" data-testid="chatbot-container">
        <header className="luna-header">
          <HamburgerMenu />
          
          <div className="luna-logo">
            <div className="luna-logo-icon">
              <img src={lunaAvatar} alt="Luna" />
            </div>
            <span className="luna-logo-text">Luna</span>
          </div>
          
          <AlertDialog>
            <AlertDialogTrigger asChild>
              <button 
                className="luna-header-btn" 
                data-testid="button-new-chat"
              >
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"></path>
                  <line x1="12" y1="8" x2="12" y2="14"></line>
                  <line x1="9" y1="11" x2="15" y2="11"></line>
                </svg>
              </button>
            </AlertDialogTrigger>
            <AlertDialogContent className="luna-alert-dialog">
              <AlertDialogHeader>
                <AlertDialogTitle>Neuer Chat starten?</AlertDialogTitle>
                <AlertDialogDescription>
                  Der bisherige Chatverlauf wird unwiderruflich gelöscht. Bist du sicher?
                </AlertDialogDescription>
              </AlertDialogHeader>
              <AlertDialogFooter>
                <AlertDialogCancel data-testid="button-cancel-clear">Abbrechen</AlertDialogCancel>
                <AlertDialogAction 
                  onClick={() => clearChatMutation.mutate()}
                  data-testid="button-confirm-clear"
                >
                  Ja, Chat löschen
                </AlertDialogAction>
              </AlertDialogFooter>
            </AlertDialogContent>
          </AlertDialog>
        </header>
        
        <main className="luna-main">
          <div className="luna-messages" ref={scrollRef}>
            {messages.map((msg) => (
              <div
                key={msg.id}
                className={`luna-message ${msg.role === "user" ? "luna-message-user" : "luna-message-assistant"}`}
              >
                {msg.role === "assistant" && (
                  <div className="luna-message-avatar">
                    <img src={lunaAvatar} alt="Luna" />
                  </div>
                )}
                <div>
                  {msg.albumCover && (
                    <div className="luna-album-card" data-testid={`album-card-${msg.id}`}>
                      <div className="luna-album-cover">
                        <img src={msg.albumCover} alt={msg.trackInfo?.name || "Album"} />
                      </div>
                      <div className="luna-album-info">
                        <svg viewBox="0 0 24 24">
                          <path d="M12 0C5.4 0 0 5.4 0 12s5.4 12 12 12 12-5.4 12-12S18.66 0 12 0zm5.521 17.34c-.24.359-.66.48-1.021.24-2.82-1.74-6.36-2.101-10.561-1.141-.418.122-.779-.179-.899-.539-.12-.421.18-.78.54-.9 4.56-1.021 8.52-.6 11.64 1.32.42.18.479.659.301 1.02zm1.44-3.3c-.301.42-.841.6-1.262.3-3.239-1.98-8.159-2.58-11.939-1.38-.479.12-1.02-.12-1.14-.6-.12-.48.12-1.021.6-1.141C9.6 9.9 15 10.561 18.72 12.84c.361.181.54.78.241 1.2zm.12-3.36C15.24 8.4 8.82 8.16 5.16 9.301c-.6.179-1.2-.181-1.38-.721-.18-.601.18-1.2.72-1.381 4.26-1.26 11.28-1.02 15.721 1.621.539.3.719 1.02.419 1.56-.299.421-1.02.599-1.559.3z"/>
                        </svg>
                        <span className="luna-album-title">{msg.trackInfo?.name} - {msg.trackInfo?.artist}</span>
                      </div>
                    </div>
                  )}
                  <div className="luna-message-bubble" data-testid={`message-${msg.role}-${msg.id}`}>
                    <div className="luna-message-content">
                      {msg.usedCalendar && (
                        <span className="luna-calendar-icon" title="Kalender-Aktion">
                          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                            <rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect>
                            <line x1="16" y1="2" x2="16" y2="6"></line>
                            <line x1="8" y1="2" x2="8" y2="6"></line>
                            <line x1="3" y1="10" x2="21" y2="10"></line>
                          </svg>
                        </span>
                      )}
                      {msg.usedMemory && (
                        <span className="luna-memory-icon" title="Erinnerung gespeichert">
                          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                            <path d="M12 2a10 10 0 0 1 7.07 17.07" />
                            <path d="M12 2a10 10 0 0 0-7.07 17.07" />
                            <circle cx="12" cy="12" r="3" fill="currentColor" />
                            <path d="M12 9v6" />
                            <path d="M9 12h6" />
                          </svg>
                        </span>
                      )}
                      <div className="luna-markdown-content">
                        <ReactMarkdown remarkPlugins={[remarkGfm]}>{msg.content}</ReactMarkdown>
                      </div>
                    </div>
                    {msg.calendarEvent && (
                      <a 
                        href={msg.calendarEvent.link} 
                        target="_blank" 
                        rel="noopener noreferrer"
                        className="luna-calendar-event-card"
                        data-testid={`calendar-event-${msg.id}`}
                      >
                        <div className="luna-calendar-event-icon">
                          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                            <rect x="3" y="4" width="18" height="18" rx="2" ry="2"></rect>
                            <line x1="16" y1="2" x2="16" y2="6"></line>
                            <line x1="8" y1="2" x2="8" y2="6"></line>
                            <line x1="3" y1="10" x2="21" y2="10"></line>
                          </svg>
                        </div>
                        <div className="luna-calendar-event-info">
                          <span className="luna-calendar-event-name">{msg.calendarEvent.name}</span>
                          <span className="luna-calendar-event-datetime">{msg.calendarEvent.date} um {msg.calendarEvent.time}</span>
                        </div>
                        <svg className="luna-calendar-event-arrow" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                          <line x1="5" y1="12" x2="19" y2="12"></line>
                          <polyline points="12 5 19 12 12 19"></polyline>
                        </svg>
                      </a>
                    )}
                  </div>
                  <div className="luna-message-time">{msg.timestamp}</div>
                </div>
              </div>
            ))}
            
            {chatMutation.isPending && (
              <div className="luna-message luna-message-assistant">
                <div className="luna-message-avatar">
                  <img src={lunaAvatar} alt="Luna" />
                </div>
                <div className="luna-typing">
                  <div className="luna-typing-dot"></div>
                  <div className="luna-typing-dot"></div>
                  <div className="luna-typing-dot"></div>
                </div>
              </div>
            )}
          </div>
          
          {showControls && nowPlaying?.track && (
            <div className="luna-controls" data-testid="playback-controls">
              <button 
                className="luna-controls-spotify" 
                onClick={() => setShowControls(false)}
                data-testid="button-spotify-logo"
              >
                <img src={spotifyLogo} alt="Spotify" />
              </button>
              
              <button 
                className="luna-controls-btn" 
                onClick={() => prevMutation.mutate()}
                disabled={prevMutation.isPending}
                data-testid="button-previous"
              >
                <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M6 6h2v12H6zm3.5 6l8.5 6V6z"/>
                </svg>
              </button>
              
              <button 
                className="luna-controls-btn play-btn" 
                onClick={() => nowPlaying.isPlaying ? pauseMutation.mutate() : playMutation.mutate()}
                disabled={playMutation.isPending || pauseMutation.isPending}
                data-testid="button-play-pause"
              >
                {nowPlaying.isPlaying ? (
                  <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
                    <path d="M6 19h4V5H6v14zm8-14v14h4V5h-4z"/>
                  </svg>
                ) : (
                  <svg width="24" height="24" viewBox="0 0 24 24" fill="currentColor">
                    <path d="M8 5v14l11-7z"/>
                  </svg>
                )}
              </button>
              
              <button 
                className="luna-controls-btn" 
                onClick={() => nextMutation.mutate()}
                disabled={nextMutation.isPending}
                data-testid="button-next"
              >
                <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
                  <path d="M6 18l8.5-6L6 6v12zM16 6v12h2V6h-2z"/>
                </svg>
              </button>
              
              <div className="luna-controls-info">
                <span className="luna-controls-track" data-testid="text-current-track">{nowPlaying.track.name}</span>
                <span className="luna-controls-artist" data-testid="text-current-artist">{nowPlaying.track.artists.map(a => a.name).join(", ")}</span>
              </div>
            </div>
          )}
          
          <div className="luna-input-container">
            {hasSpeechSupport && (
              <button
                type="button"
                onClick={startListening}
                disabled={chatMutation.isPending}
                className={`luna-btn-mic ${isListening ? 'recording' : ''}`}
                data-testid="button-voice-input"
              >
                <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                  <path d="M12 1a3 3 0 0 0-3 3v8a3 3 0 0 0 6 0V4a3 3 0 0 0-3-3z"></path>
                  <path d="M19 10v2a7 7 0 0 1-14 0v-2"></path>
                  <line x1="12" y1="19" x2="12" y2="23"></line>
                  <line x1="8" y1="23" x2="16" y2="23"></line>
                </svg>
              </button>
            )}
            <form onSubmit={handleSubmit} className="luna-input-wrapper">
              <input
                ref={inputRef}
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                placeholder="Schreibe Luna..."
                disabled={chatMutation.isPending || isListening}
                className="luna-input"
                data-testid="input-chat-message"
              />
              
              <div className="luna-input-actions">
                <button
                  type="submit"
                  disabled={!input.trim() || chatMutation.isPending}
                  className="luna-btn-send"
                  data-testid="button-send-message"
                >
                  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <line x1="22" y1="2" x2="11" y2="13"></line>
                    <polygon points="22 2 15 22 11 13 2 9 22 2"></polygon>
                  </svg>
                </button>
                
                <button 
                  type="button" 
                  className={`luna-btn-spotify ${showControls ? 'active' : ''}`} 
                  onClick={() => setShowControls(!showControls)}
                  data-testid="button-spotify"
                >
                  <img src={spotifyLogo} alt="Spotify" />
                </button>
              </div>
            </form>
          </div>
          <div className="luna-footer" data-testid="text-footer-disclaimer">
            Luna nutzt LLM-Technik und kann Fehler machen. Bitte überprüfe Lunas Antworten immer zweimal.
          </div>
        </main>
      </div>
      
      <Dialog 
        open={!!spotifyAccessError && !accessRequestSent} 
        onOpenChange={(open) => {
          if (!open) {
            clearSpotifyAccessError();
            setAccessRequestSent(false);
          }
        }}
      >
        <DialogContent className="luna-spotify-access-dialog" data-testid="dialog-spotify-access">
          <DialogHeader>
            <DialogTitle>Spotify-Zugriff erforderlich</DialogTitle>
            <DialogDescription>
              Diese App befindet sich noch im Entwicklungsmodus. Um Spotify zu nutzen, muss dein Konto erst freigeschaltet werden.
            </DialogDescription>
          </DialogHeader>
          <div className="flex flex-col gap-4 py-4">
            <div className="flex flex-col gap-2">
              <Label htmlFor="spotify-email">Deine Spotify E-Mail-Adresse</Label>
              <Input
                id="spotify-email"
                type="email"
                placeholder="deine@email.com"
                value={accessRequestEmail}
                onChange={(e) => setAccessRequestEmail(e.target.value)}
                required
                data-testid="input-spotify-email"
              />
              <p className="text-sm text-muted-foreground">
                Wichtig: Die E-Mail muss mit einem Spotify Premium Konto verbunden sein.
              </p>
              {spotifyAccessRequestMutation.isError && (
                <p className="text-sm text-destructive" data-testid="text-spotify-request-error">
                  Fehler beim Senden der Anfrage. Bitte versuche es erneut.
                </p>
              )}
            </div>
          </div>
          <DialogFooter>
            <Button
              variant="outline"
              onClick={() => {
                clearSpotifyAccessError();
              }}
              data-testid="button-cancel-spotify-access"
            >
              Abbrechen
            </Button>
            <Button
              onClick={() => {
                const email = accessRequestEmail.trim();
                const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
                if (email && emailRegex.test(email)) {
                  spotifyAccessRequestMutation.mutate(email);
                }
              }}
              disabled={!accessRequestEmail.trim() || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(accessRequestEmail.trim()) || spotifyAccessRequestMutation.isPending}
              data-testid="button-send-spotify-access"
            >
              {spotifyAccessRequestMutation.isPending ? "Wird gesendet..." : "Freischaltung anfragen"}
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
      
      <Dialog 
        open={accessRequestSent} 
        onOpenChange={(open) => {
          if (!open) {
            setAccessRequestSent(false);
            clearSpotifyAccessError();
          }
        }}
      >
        <DialogContent className="luna-spotify-access-dialog" data-testid="dialog-spotify-access-success">
          <DialogHeader>
            <DialogTitle>Anfrage gesendet</DialogTitle>
            <DialogDescription>
              Deine Freischaltungsanfrage wurde erfolgreich gesendet. Du wirst benachrichtigt, sobald dein Spotify-Konto freigeschaltet wurde.
            </DialogDescription>
          </DialogHeader>
          <DialogFooter>
            <Button
              onClick={() => {
                setAccessRequestSent(false);
                clearSpotifyAccessError();
              }}
              data-testid="button-close-spotify-success"
            >
              Verstanden
            </Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </>
  );
}
