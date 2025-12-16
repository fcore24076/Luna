import { Settings, Sparkles, Home, LogOut, Shield, Disc3, Brain } from "lucide-react";

export interface MenuItem {
  id: string;
  label: string;
  path: string;
  icon: typeof Settings;
  isLogout?: boolean;
}

export const menuItems: MenuItem[] = [
  {
    id: "home",
    label: "Start",
    path: "/",
    icon: Home,
  },
  {
    id: "player",
    label: "Vinyl-Player",
    path: "/player",
    icon: Disc3,
  },
  {
    id: "settings",
    label: "Einstellungen",
    path: "/settings",
    icon: Settings,
  },
  {
    id: "memory",
    label: "Erinnerungen",
    path: "/memory",
    icon: Brain,
  },
  {
    id: "whats-new",
    label: "Was gibt's Neues?",
    path: "/whats-new",
    icon: Sparkles,
  },
  {
    id: "datenschutz",
    label: "Datenschutz",
    path: "/datenschutz",
    icon: Shield,
  },
  {
    id: "logout",
    label: "Abmelden",
    path: "/logout",
    icon: LogOut,
    isLogout: true,
  },
];
