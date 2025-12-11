import { useState, useRef, useEffect, useCallback } from "react";
import { useMutation } from "@tanstack/react-query";
import { apiRequest, queryClient } from "@/lib/queryClient";
import lunaAvatar from "@assets/WhatsApp_Bild_2025-11-22_um_12.55.16_c8e74e8f_1765468057709.jpg";

interface Message {
  id: number;
  role: "user" | "assistant";
  content: string;
  timestamp?: string;
}

interface ChatResponse {
  response: string;
  action: string | null;
  actionExecuted: boolean;
  actionError: string | null;
}

export function Chatbot() {
  const [messages, setMessages] = useState<Message[]>([
    { 
      id: 0, 
      role: "assistant", 
      content: "Hallo! Ich bin Luna, deine persönliche Assistentin. Wie kann ich dir heute helfen?",
      timestamp: "Jetzt"
    }
  ]);
  const [input, setInput] = useState("");
  const [isListening, setIsListening] = useState(false);
  const [hasSpeechSupport, setHasSpeechSupport] = useState(false);
  const scrollRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);
  const recognitionRef = useRef<SpeechRecognition | null>(null);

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
      const chatHistory = messages
        .filter(m => m.id !== 0)
        .map(m => ({ role: m.role, content: m.content }));
      const res = await apiRequest("POST", "/api/chat", { message, chatHistory });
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
          position: fixed;
          inset: 0;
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
        
        .luna-input-container {
          padding: 1rem 1.5rem;
          position: relative;
          z-index: 10;
          margin-top: auto;
        }
        
        .luna-input-wrapper {
          position: relative;
          background: var(--secondary-color);
          border-radius: 24px;
          min-height: 54px;
          border: 2px solid transparent;
          display: flex;
          align-items: center;
          padding-right: 0.5rem;
          transition: border-color 0.3s ease;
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
          gap: 0.5rem;
          align-items: center;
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
        
        .luna-btn-spotify svg {
          width: 32px;
          height: 32px;
          fill: #1DB954;
        }
        
        @media (max-width: 768px) {
          .luna-header {
            padding: 0.8rem 1rem;
          }
          
          .luna-messages {
            padding: 1.2rem;
            gap: 1.2rem;
          }
          
          .luna-message {
            max-width: 90%;
          }
          
          .luna-input-container {
            padding: 0.8rem 1rem;
          }
          
          .luna-btn-mic,
          .luna-btn-send {
            width: 38px;
            height: 38px;
            font-size: 1.1rem;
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
        }
      `}</style>
      
      <div className="luna-app" data-testid="chatbot-container">
        <header className="luna-header">
          <button className="luna-header-btn" data-testid="button-menu">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <line x1="3" y1="12" x2="21" y2="12"></line>
              <line x1="3" y1="6" x2="21" y2="6"></line>
              <line x1="3" y1="18" x2="21" y2="18"></line>
            </svg>
          </button>
          
          <div className="luna-logo">
            <div className="luna-logo-icon">
              <img src={lunaAvatar} alt="Luna" />
            </div>
            <span className="luna-logo-text">Luna</span>
          </div>
          
          <button className="luna-header-btn" data-testid="button-logout">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
              <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"></path>
              <polyline points="16 17 21 12 16 7"></polyline>
              <line x1="21" y1="12" x2="9" y2="12"></line>
            </svg>
          </button>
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
                  <div className="luna-message-bubble" data-testid={`message-${msg.role}-${msg.id}`}>
                    {msg.content}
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
          
          <div className="luna-input-container">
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
                <button type="button" className="luna-btn-spotify" data-testid="button-spotify">
                  <svg viewBox="0 0 24 24">
                    <path d="M12 0C5.4 0 0 5.4 0 12s5.4 12 12 12 12-5.4 12-12S18.66 0 12 0zm5.521 17.34c-.24.359-.66.48-1.021.24-2.82-1.74-6.36-2.101-10.561-1.141-.418.122-.779-.179-.899-.539-.12-.421.18-.78.54-.9 4.56-1.021 8.52-.6 11.64 1.32.42.18.479.659.301 1.02zm1.44-3.3c-.301.42-.841.6-1.262.3-3.239-1.98-8.159-2.58-11.939-1.38-.479.12-1.02-.12-1.14-.6-.12-.48.12-1.021.6-1.141C9.6 9.9 15 10.561 18.72 12.84c.361.181.54.78.241 1.2zm.12-3.36C15.24 8.4 8.82 8.16 5.16 9.301c-.6.179-1.2-.181-1.38-.721-.18-.601.18-1.2.72-1.381 4.26-1.26 11.28-1.02 15.721 1.621.539.3.719 1.02.419 1.56-.299.421-1.02.599-1.559.3z"/>
                  </svg>
                </button>
                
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
              </div>
            </form>
          </div>
        </main>
      </div>
    </>
  );
}
