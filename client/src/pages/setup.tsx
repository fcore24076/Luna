import { useState, useRef, useEffect } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import { Send, Loader2 } from "lucide-react";
import { useLocation } from "wouter";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { ScrollArea } from "@/components/ui/scroll-area";
import { queryClient, apiRequest } from "@/lib/queryClient";

interface SetupMessage {
  id: string;
  role: "luna" | "user";
  content: string;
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
  const scrollRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const saveMutation = useMutation({
    mutationFn: async (data: Partial<SetupState>) => {
      return apiRequest("POST", "/api/user/preferences", {
        nickname: data.nickname || null,
        favoriteGenres: data.favoriteGenres || null,
        favoriteArtists: data.favoriteArtists || null,
        musicMood: data.musicMood || null,
        setupCompleted: true,
      });
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["/api/user/preferences"] });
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
    <div className="min-h-screen bg-background flex flex-col">
      <header className="flex items-center justify-center p-4 border-b shrink-0">
        <div className="flex items-center gap-2">
          <div className="w-10 h-10 rounded-full bg-primary flex items-center justify-center text-primary-foreground font-bold">
            L
          </div>
          <span className="font-semibold text-xl">Luna</span>
        </div>
      </header>

      <div className="text-center py-4 text-muted-foreground text-sm">
        Lass uns dich kennenlernen
      </div>

      <main className="flex-1 flex flex-col max-w-2xl mx-auto w-full px-4">
        <ScrollArea className="flex-1 pr-4" ref={scrollRef}>
          <div className="space-y-4 pb-4">
            {messages.map((msg) => (
              <div
                key={msg.id}
                className={`flex gap-3 ${msg.role === "user" ? "justify-end" : "justify-start"}`}
              >
                {msg.role === "luna" && (
                  <div className="w-8 h-8 rounded-full bg-primary flex items-center justify-center text-primary-foreground font-bold text-sm shrink-0">
                    L
                  </div>
                )}
                <div
                  className={`max-w-[80%] rounded-2xl px-4 py-3 ${
                    msg.role === "user"
                      ? "bg-primary text-primary-foreground rounded-br-md"
                      : "bg-muted rounded-bl-md"
                  }`}
                  data-testid={`message-${msg.role}-${msg.id}`}
                >
                  {msg.content}
                </div>
                {msg.role === "user" && (
                  <div className="w-8 h-8 rounded-full bg-secondary flex items-center justify-center text-secondary-foreground font-bold text-sm shrink-0">
                    Du
                  </div>
                )}
              </div>
            ))}

            {isTyping && (
              <div className="flex gap-3 justify-start">
                <div className="w-8 h-8 rounded-full bg-primary flex items-center justify-center text-primary-foreground font-bold text-sm shrink-0">
                  L
                </div>
                <div className="bg-muted rounded-2xl rounded-bl-md px-4 py-3">
                  <div className="flex gap-1">
                    <span className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce" style={{ animationDelay: "0ms" }} />
                    <span className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce" style={{ animationDelay: "150ms" }} />
                    <span className="w-2 h-2 bg-muted-foreground rounded-full animate-bounce" style={{ animationDelay: "300ms" }} />
                  </div>
                </div>
              </div>
            )}

            {setupState.step >= 4 && !isTyping && (
              <div className="flex justify-center pt-4">
                <div className="flex items-center gap-2 text-muted-foreground">
                  <Loader2 className="w-4 h-4 animate-spin" />
                  <span>Weiterleitung zur App...</span>
                </div>
              </div>
            )}
          </div>
        </ScrollArea>

        <div className="py-4 border-t">
          <div className="flex gap-2">
            <Input
              ref={inputRef}
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyDown={handleKeyDown}
              placeholder={setupState.step >= 4 ? "Setup abgeschlossen!" : "Deine Antwort..."}
              disabled={isTyping || setupState.step >= 4}
              className="flex-1"
              data-testid="input-setup-message"
            />
            <Button
              onClick={handleSend}
              disabled={!input.trim() || isTyping || setupState.step >= 4}
              size="icon"
              data-testid="button-send-setup"
            >
              <Send className="w-4 h-4" />
            </Button>
          </div>
        </div>
      </main>
    </div>
  );
}
