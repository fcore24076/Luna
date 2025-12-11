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
    title: "Einheitliches Luna-Design",
    description: "Alle Seiten erstrahlen jetzt im eleganten Luna-Style mit lila Gradient-Hintergrund.",
    changes: [
      "Setup-Flow: Komplett neues Design im Luna-Chat-Style",
      "Einstellungen: Neue Glasmorphismus-Optik mit dunklem Theme",
      "Was gibt's Neues: Modernes Changelog-Design im Luna-Style",
      "Hamburger-Menü: Verbessertes Design mit Luna-Avatar",
      "Konsistentes Erscheinungsbild auf allen Seiten",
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
