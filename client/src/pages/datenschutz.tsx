import { Link } from "wouter";
import { ArrowLeft } from "lucide-react";
import { Button } from "@/components/ui/button";

export default function Datenschutz() {
  return (
    <div className="min-h-screen bg-background">
      <header className="sticky top-0 z-50 bg-background/95 backdrop-blur border-b">
        <div className="max-w-3xl mx-auto px-4 py-4 flex items-center gap-4">
          <Link href="/">
            <Button variant="ghost" size="icon" data-testid="button-back">
              <ArrowLeft className="w-5 h-5" />
            </Button>
          </Link>
          <h1 className="text-xl font-bold" data-testid="text-privacy-title">Datenschutzerklärung</h1>
        </div>
      </header>

      <main className="max-w-3xl mx-auto px-4 py-8 space-y-8">
        <section className="space-y-4">
          <h2 className="text-lg font-semibold">1. Verantwortlicher</h2>
          <p className="text-muted-foreground">
            Verantwortlich für die Datenverarbeitung auf dieser Website ist:
          </p>
          <div className="bg-muted/50 p-4 rounded-md text-muted-foreground">
            <p className="font-medium text-foreground">Luna Music App</p>
            <p>Florian Buschmeier</p>
            <p>E-Mail: fcore2407@gmail.com</p>
            <p className="mt-2 text-sm">
              Bei Fragen zum Datenschutz können Sie uns jederzeit unter der oben genannten E-Mail-Adresse kontaktieren.
            </p>
          </div>
        </section>

        <section className="space-y-4">
          <h2 className="text-lg font-semibold">2. Erhebung und Speicherung personenbezogener Daten</h2>
          <p className="text-muted-foreground">
            Beim Besuch unserer Website werden automatisch folgende Daten erhoben:
          </p>
          <ul className="list-disc list-inside text-muted-foreground space-y-2 ml-4">
            <li>IP-Adresse</li>
            <li>Datum und Uhrzeit der Anfrage</li>
            <li>Browsertyp und -version</li>
            <li>Verwendetes Betriebssystem</li>
            <li>Referrer URL</li>
          </ul>
        </section>

        <section className="space-y-4">
          <h2 className="text-lg font-semibold">3. Spotify-Integration</h2>
          <p className="text-muted-foreground">
            Wenn Sie sich mit Ihrem Spotify-Konto anmelden, erhalten wir Zugriff auf folgende Daten:
          </p>
          <ul className="list-disc list-inside text-muted-foreground space-y-2 ml-4">
            <li>Aktuell abgespielter Song</li>
            <li>Wiedergabestatus (Play/Pause)</li>
            <li>Ihre Spotify-Benutzer-ID</li>
            <li>Profilinformationen (Name, E-Mail)</li>
          </ul>
          <p className="text-muted-foreground">
            Diese Daten werden verwendet, um Ihnen die Funktionen der App bereitzustellen. 
            Ihre Spotify-Zugangsdaten werden verschlüsselt gespeichert und können jederzeit widerrufen werden.
          </p>
        </section>

        <section className="space-y-4">
          <h2 className="text-lg font-semibold">4. Cookies</h2>
          <p className="text-muted-foreground">
            Diese Website verwendet Cookies. Cookies sind kleine Textdateien, die auf Ihrem Endgerät gespeichert werden. 
            Sie ermöglichen es, Ihren Browser beim nächsten Besuch wiederzuerkennen.
          </p>
          <p className="text-muted-foreground">
            Wir verwenden folgende Arten von Cookies:
          </p>
          <ul className="list-disc list-inside text-muted-foreground space-y-2 ml-4">
            <li><strong>Notwendige Cookies:</strong> Diese Cookies sind für den Betrieb der Website erforderlich (z.B. Session-Cookies für die Anmeldung).</li>
            <li><strong>Funktionale Cookies:</strong> Diese Cookies speichern Ihre Einstellungen und Präferenzen.</li>
          </ul>
          <p className="text-muted-foreground">
            Sie können Ihren Browser so einstellen, dass Sie über das Setzen von Cookies informiert werden und einzeln über deren Annahme entscheiden.
          </p>
        </section>

        <section className="space-y-4">
          <h2 className="text-lg font-semibold">5. Rechtsgrundlage</h2>
          <p className="text-muted-foreground">
            Die Verarbeitung Ihrer Daten erfolgt auf Grundlage von Art. 6 Abs. 1 lit. a DSGVO (Einwilligung), 
            Art. 6 Abs. 1 lit. b DSGVO (Vertragserfüllung) und Art. 6 Abs. 1 lit. f DSGVO (berechtigtes Interesse).
          </p>
        </section>

        <section className="space-y-4">
          <h2 className="text-lg font-semibold">6. Ihre Rechte</h2>
          <p className="text-muted-foreground">
            Sie haben das Recht auf:
          </p>
          <ul className="list-disc list-inside text-muted-foreground space-y-2 ml-4">
            <li>Auskunft über Ihre gespeicherten Daten</li>
            <li>Berichtigung unrichtiger Daten</li>
            <li>Löschung Ihrer Daten</li>
            <li>Einschränkung der Verarbeitung</li>
            <li>Datenübertragbarkeit</li>
            <li>Widerruf erteilter Einwilligungen</li>
          </ul>
        </section>

        <section className="space-y-4">
          <h2 className="text-lg font-semibold">7. Datensicherheit</h2>
          <p className="text-muted-foreground">
            Wir verwenden innerhalb des Website-Besuchs das verbreitete SSL-Verfahren (Secure Socket Layer) 
            in Verbindung mit der jeweils höchsten Verschlüsselungsstufe, die von Ihrem Browser unterstützt wird.
          </p>
        </section>

        <section className="space-y-4">
          <h2 className="text-lg font-semibold">8. Drittanbieter</h2>
          <p className="text-muted-foreground">
            Diese Anwendung nutzt folgende Drittanbieter-Dienste:
          </p>
          <ul className="list-disc list-inside text-muted-foreground space-y-2 ml-4">
            <li><strong>Spotify:</strong> Für die Musikwiedergabe und Kontoverknüpfung. <a href="https://www.spotify.com/de/legal/privacy-policy/" target="_blank" rel="noopener noreferrer" className="text-primary underline">Spotify Datenschutzrichtlinie</a></li>
            <li><strong>Replit:</strong> Für die Benutzerauthentifizierung. <a href="https://replit.com/site/privacy" target="_blank" rel="noopener noreferrer" className="text-primary underline">Replit Datenschutzrichtlinie</a></li>
          </ul>
        </section>

        <section className="space-y-4">
          <h2 className="text-lg font-semibold">9. Hinweis zu KI-generierten Inhalten</h2>
          <p className="text-muted-foreground">
            Luna ist ein KI-gestützter Assistent, der auf Large Language Model (LLM) Technologie basiert. 
            Trotz sorgfältiger Entwicklung können die von Luna generierten Antworten unvollständig, 
            ungenau oder fehlerhaft sein.
          </p>
          <p className="text-muted-foreground">
            <strong>Haftungsausschluss:</strong> Der Betreiber dieser Anwendung übernimmt keine Gewähr für die 
            Richtigkeit, Vollständigkeit oder Aktualität der von Luna bereitgestellten Informationen. 
            Die Nutzung der KI-generierten Inhalte erfolgt auf eigene Verantwortung des Nutzers. 
            Eine Haftung für Schäden, die durch die Verwendung oder das Vertrauen auf diese Informationen entstehen, 
            ist ausgeschlossen, soweit gesetzlich zulässig.
          </p>
          <p className="text-muted-foreground">
            Wir empfehlen, wichtige Informationen stets durch unabhängige Quellen zu verifizieren.
          </p>
        </section>

        <section className="space-y-4">
          <h2 className="text-lg font-semibold">10. Cookie-Einstellungen</h2>
          <p className="text-muted-foreground">
            Sie können Ihre Cookie-Einstellungen jederzeit ändern:
          </p>
          <button
            onClick={() => {
              localStorage.removeItem("luna_cookie_consent");
              window.location.reload();
            }}
            className="text-primary underline cursor-pointer"
            data-testid="button-reset-cookies"
          >
            Cookie-Einstellungen zurücksetzen
          </button>
        </section>

        <section className="space-y-4">
          <h2 className="text-lg font-semibold">11. Aktualität dieser Datenschutzerklärung</h2>
          <p className="text-muted-foreground">
            Diese Datenschutzerklärung wurde zuletzt am 15. Dezember 2025 aktualisiert.
          </p>
        </section>

        <div className="pt-8 border-t">
          <Link href="/">
            <Button variant="outline" data-testid="button-back-bottom">
              <ArrowLeft className="w-4 h-4 mr-2" />
              Zurück zur Startseite
            </Button>
          </Link>
        </div>
      </main>
    </div>
  );
}
