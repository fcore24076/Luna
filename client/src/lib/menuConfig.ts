import { Settings, Sparkles, Home } from "lucide-react";

export interface MenuItem {
  id: string;
  label: string;
  path: string;
  icon: typeof Settings;
}

export const menuItems: MenuItem[] = [
  {
    id: "home",
    label: "Start",
    path: "/",
    icon: Home,
  },
  {
    id: "settings",
    label: "Einstellungen",
    path: "/settings",
    icon: Settings,
  },
  {
    id: "whats-new",
    label: "Was gibt's Neues?",
    path: "/whats-new",
    icon: Sparkles,
  },
];
