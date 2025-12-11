export interface ChangelogEntry {
  version: string;
  date: string;
  title: string;
  description: string;
  changes: string[];
}

export const changelog: ChangelogEntry[] = [
  {
    version: "1.3.0",
    date: "2025-12-11",
    title: "Design Update",
    description: "Komplettes visuelles Update für ein einheitliches, modernes Erscheinungsbild.",
    changes: [
      "Neues Luna-Design mit lila/pink Gradient-Hintergrund auf allen Seiten",
      "Glasmorphismus-Effekte für moderne Optik",
      "Dark Theme als Standard - kein Aufblitzen mehr beim Laden",
      "Hamburger-Menü jetzt auf allen Seiten verfügbar",
      "Konsistentes Erscheinungsbild durchgehend",
    ],
  },
  {
    version: "1.2.0",
    date: "2025-12-11",
    title: "Interview-Style Setup & Verbessertes Menü",
    description: "Neues Onboarding-Erlebnis mit persönlichem Interview-Chat und verbesserter Navigation.",
    changes: [
      "Neues Interview-Style Setup: Luna lernt dich jetzt in einem persönlichen Chat-Gespräch kennen",
      "Hamburger-Menü auf allen Seiten für einfache Navigation",
      "Einstellungsseite: Bearbeite deine Präferenzen jederzeit",
      "Was gibt's Neues-Seite: Bleibe über alle Updates informiert",
    ],
  },
  {
    version: "1.1.0",
    date: "2025-12-11",
    title: "Erweiterte Such- und KI-Funktionen",
    description: "Luna kann jetzt im Internet suchen und Songs finden ohne sie direkt abzuspielen.",
    changes: [
      "Internet-Suche: Luna kann jetzt aktuelle Informationen aus dem Web abrufen",
      "Song-Suche: Frage nach Songs und sieh die Ergebnisse, bevor du sie abspielst",
      "Verbessertes KI-Modell: Wechsel zu openai/gpt-oss-120b für bessere Antworten",
    ],
  },
  {
    version: "1.0.0",
    date: "2025-12-10",
    title: "Luna Launch",
    description: "Die erste Version von Luna - dein persönlicher KI-Musikassistent.",
    changes: [
      "Spotify-Integration mit Wiedergabesteuerung",
      "KI-Chat für Musikempfehlungen",
      "Sprachsteuerung für freihändige Bedienung",
      "Anzeige des aktuell gespielten Songs",
    ],
  },
];
