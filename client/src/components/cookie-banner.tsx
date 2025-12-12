import { useState, useEffect } from "react";
import { Link } from "wouter";
import { Cookie, X } from "lucide-react";
import { Button } from "@/components/ui/button";

const COOKIE_CONSENT_KEY = "luna_cookie_consent";

export function CookieBanner() {
  const [isVisible, setIsVisible] = useState(false);

  useEffect(() => {
    const consent = localStorage.getItem(COOKIE_CONSENT_KEY);
    if (!consent) {
      const timer = setTimeout(() => {
        setIsVisible(true);
      }, 500);
      return () => clearTimeout(timer);
    }
  }, []);

  const handleAccept = () => {
    localStorage.setItem(COOKIE_CONSENT_KEY, "accepted");
    setIsVisible(false);
  };

  const handleDecline = () => {
    localStorage.setItem(COOKIE_CONSENT_KEY, "declined");
    setIsVisible(false);
  };

  if (!isVisible) return null;

  return (
    <div 
      className="fixed bottom-0 left-0 right-0 z-50 p-4 bg-background/95 backdrop-blur border-t shadow-lg"
      role="dialog"
      aria-label="Cookie-Einstellungen"
      data-testid="cookie-banner"
    >
      <div className="max-w-4xl mx-auto flex flex-col sm:flex-row items-start sm:items-center gap-4">
        <div className="flex items-start gap-3 flex-1">
          <div className="shrink-0 w-10 h-10 rounded-full bg-primary/10 flex items-center justify-center">
            <Cookie className="w-5 h-5 text-primary" />
          </div>
          <div className="space-y-1">
            <h3 className="font-semibold text-sm" data-testid="text-cookie-title">
              Cookie-Einstellungen
            </h3>
            <p className="text-sm text-muted-foreground" data-testid="text-cookie-description">
              Wir verwenden Cookies, um Ihnen die bestmögliche Erfahrung auf unserer Website zu bieten. 
              Einige Cookies sind für den Betrieb der Website erforderlich.{" "}
              <Link href="/datenschutz" className="text-primary underline">
                Mehr erfahren
              </Link>
            </p>
          </div>
        </div>
        <div className="flex items-center gap-2 shrink-0 w-full sm:w-auto">
          <Button 
            variant="outline" 
            size="sm" 
            onClick={handleDecline}
            className="flex-1 sm:flex-none"
            data-testid="button-cookie-decline"
          >
            Ablehnen
          </Button>
          <Button 
            size="sm" 
            onClick={handleAccept}
            className="flex-1 sm:flex-none"
            data-testid="button-cookie-accept"
          >
            Akzeptieren
          </Button>
        </div>
      </div>
    </div>
  );
}
