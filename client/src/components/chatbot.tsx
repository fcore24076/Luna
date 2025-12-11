import { useState, useRef, useEffect, useCallback } from "react";
import { useMutation } from "@tanstack/react-query";
import { Send, User, Mic } from "lucide-react";
import { apiRequest, queryClient } from "@/lib/queryClient";
import lunaAvatar from "@assets/WhatsApp_Bild_2025-11-22_um_12.55.16_c8e74e8f_1765468057709.jpg";

interface Message {
  id: number;
  role: "user" | "assistant";
  content: string;
  action?: string | null;
  actionExecuted?: boolean;
}

interface ChatResponse {
  response: string;
  action: string | null;
  actionExecuted: boolean;
  actionError: string | null;
}

export function Chatbot() {
  const [messages, setMessages] = useState<Message[]>([
    { id: 0, role: "assistant", content: "Hallo! Ich bin dein Musik-Assistent. Sag mir, was du hören möchtest - z.B. 'Play', 'Pause', 'Nächster Song' oder 'Vorheriger Song'." }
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
      { id: Date.now(), role: "user", content: messageText.trim() },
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
          action: data.action,
          actionExecuted: data.actionExecuted,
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
    <div className="fixed inset-0 flex flex-col luna-chat-container" data-testid="chatbot-container">
      <style>{`
        .luna-chat-container {
          background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #0f172a 100%);
          background-attachment: fixed;
        }
        .luna-chat-container::before {
          content: '';
          position: fixed;
          top: 0;
          left: 0;
          width: 100%;
          height: 100%;
          background: 
            radial-gradient(circle at 20% 50%, rgba(99, 102, 241, 0.15) 0%, transparent 50%),
            radial-gradient(circle at 80% 20%, rgba(236, 72, 153, 0.15) 0%, transparent 50%),
            radial-gradient(circle at 40% 80%, rgba(139, 92, 246, 0.1) 0%, transparent 50%);
          pointer-events: none;
          z-index: 0;
        }
        .luna-header {
          background: rgba(15, 23, 42, 0.8);
          backdrop-filter: blur(20px);
          border-bottom: 1px solid rgba(255, 255, 255, 0.1);
          position: relative;
          z-index: 10;
        }
        .luna-messages {
          position: relative;
          z-index: 1;
        }
        .luna-message-assistant {
          background: rgba(51, 65, 85, 0.8);
          border: 1px solid rgba(255, 255, 255, 0.1);
          backdrop-filter: blur(10px);
        }
        .luna-message-user {
          background: linear-gradient(135deg, #6366f1, #8b5cf6);
        }
        .luna-input-container {
          background: rgba(15, 23, 42, 0.9);
          backdrop-filter: blur(20px);
          border-top: 1px solid rgba(255, 255, 255, 0.1);
          position: relative;
          z-index: 10;
        }
        .luna-input {
          background: rgba(30, 41, 59, 0.8);
          border: 1px solid rgba(255, 255, 255, 0.1);
          color: #f8fafc;
        }
        .luna-input::placeholder {
          color: rgba(248, 250, 252, 0.5);
        }
        .luna-input:focus {
          border-color: #6366f1;
          outline: none;
          box-shadow: 0 0 0 3px rgba(99, 102, 241, 0.2);
        }
        .luna-send-btn {
          background: linear-gradient(135deg, #6366f1, #8b5cf6);
          transition: all 0.3s ease;
        }
        .luna-send-btn:hover:not(:disabled) {
          transform: scale(1.05);
          box-shadow: 0 0 20px rgba(99, 102, 241, 0.5);
        }
        .luna-send-btn:disabled {
          opacity: 0.5;
          cursor: not-allowed;
        }
        .luna-mic-btn {
          background: rgba(30, 41, 59, 0.8);
          border: 1px solid rgba(255, 255, 255, 0.1);
          transition: all 0.3s ease;
        }
        .luna-mic-btn:hover:not(:disabled) {
          border-color: #6366f1;
          box-shadow: 0 0 15px rgba(99, 102, 241, 0.3);
        }
        .luna-mic-btn.listening {
          background: linear-gradient(135deg, #ec4899, #f472b6);
          border-color: #ec4899;
          animation: pulse-glow 1.5s ease-in-out infinite;
        }
        @keyframes pulse-glow {
          0%, 100% {
            box-shadow: 0 0 10px rgba(236, 72, 153, 0.5);
          }
          50% {
            box-shadow: 0 0 25px rgba(236, 72, 153, 0.8);
          }
        }
        .luna-avatar-assistant {
          background: linear-gradient(135deg, #334155, #475569);
          border: 1px solid rgba(255, 255, 255, 0.1);
        }
        .luna-avatar-user {
          background: linear-gradient(135deg, #6366f1, #8b5cf6);
        }
        .luna-typing-indicator span {
          animation: typing-bounce 1.4s ease-in-out infinite;
        }
        .luna-typing-indicator span:nth-child(2) {
          animation-delay: 0.2s;
        }
        .luna-typing-indicator span:nth-child(3) {
          animation-delay: 0.4s;
        }
        @keyframes typing-bounce {
          0%, 60%, 100% {
            transform: translateY(0);
          }
          30% {
            transform: translateY(-4px);
          }
        }
      `}</style>

      <header className="luna-header px-4 py-3 md:px-6 md:py-4">
        <div className="flex items-center gap-3 max-w-4xl mx-auto w-full">
          <div className="w-10 h-10 md:w-12 md:h-12 rounded-xl overflow-hidden">
            <img src={lunaAvatar} alt="Luna" className="w-full h-full object-cover" />
          </div>
          <div className="flex-1">
            <h1 className="text-white font-bold text-base md:text-lg">Luna</h1>
            <div className="flex items-center gap-1.5">
              <div className="w-2 h-2 bg-green-500 rounded-full" />
              <span className="text-green-400 text-xs md:text-sm">Online</span>
            </div>
          </div>
        </div>
      </header>

      <div 
        ref={scrollRef}
        className="luna-messages flex-1 overflow-y-auto px-4 py-4 md:px-6 md:py-6"
      >
        <div className="max-w-4xl mx-auto flex flex-col gap-4">
          {messages.map((msg) => (
            <div
              key={msg.id}
              className={`flex items-end gap-2 md:gap-3 ${
                msg.role === "user" ? "flex-row-reverse" : ""
              }`}
            >
              <div
                className={`w-8 h-8 md:w-10 md:h-10 rounded-xl flex items-center justify-center shrink-0 overflow-hidden ${
                  msg.role === "user" ? "luna-avatar-user" : ""
                }`}
              >
                {msg.role === "user" ? (
                  <User className="w-4 h-4 md:w-5 md:h-5 text-white" />
                ) : (
                  <img src={lunaAvatar} alt="Luna" className="w-full h-full object-cover" />
                )}
              </div>
              <div
                className={`px-4 py-3 rounded-2xl text-sm md:text-base max-w-[75%] ${
                  msg.role === "user"
                    ? "luna-message-user text-white rounded-br-md"
                    : "luna-message-assistant text-slate-100 rounded-bl-md"
                }`}
                data-testid={`message-${msg.role}-${msg.id}`}
              >
                {msg.content}
              </div>
            </div>
          ))}
          
          {chatMutation.isPending && (
            <div className="flex items-end gap-2 md:gap-3">
              <div className="w-8 h-8 md:w-10 md:h-10 rounded-xl overflow-hidden shrink-0">
                <img src={lunaAvatar} alt="Luna" className="w-full h-full object-cover" />
              </div>
              <div className="luna-message-assistant px-4 py-3 rounded-2xl rounded-bl-md">
                <div className="luna-typing-indicator flex gap-1">
                  <span className="w-2 h-2 bg-slate-400 rounded-full" />
                  <span className="w-2 h-2 bg-slate-400 rounded-full" />
                  <span className="w-2 h-2 bg-slate-400 rounded-full" />
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      <div className="luna-input-container px-4 py-3 md:px-6 md:py-4">
        <form
          onSubmit={handleSubmit}
          className="max-w-4xl mx-auto flex items-center gap-2 md:gap-3"
        >
          {hasSpeechSupport && (
            <button
              type="button"
              onClick={startListening}
              disabled={chatMutation.isPending || isListening}
              className={`luna-mic-btn w-10 h-10 md:w-12 md:h-12 rounded-xl flex items-center justify-center text-white shrink-0 ${isListening ? 'listening' : ''}`}
              data-testid="button-voice-input"
            >
              <Mic className="w-5 h-5 md:w-6 md:h-6" />
            </button>
          )}
          
          <input
            ref={inputRef}
            type="text"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            placeholder={isListening ? "Ich höre zu..." : "Nachricht eingeben..."}
            disabled={chatMutation.isPending || isListening}
            className="luna-input flex-1 px-4 py-3 rounded-xl text-sm md:text-base"
            data-testid="input-chat-message"
          />
          
          <button
            type="submit"
            disabled={!input.trim() || chatMutation.isPending}
            className="luna-send-btn w-10 h-10 md:w-12 md:h-12 rounded-xl flex items-center justify-center text-white shrink-0"
            data-testid="button-send-message"
          >
            <Send className="w-5 h-5 md:w-6 md:h-6" />
          </button>
        </form>
      </div>
    </div>
  );
}
