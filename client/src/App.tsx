import { Switch, Route } from "wouter";
import { queryClient } from "./lib/queryClient";
import { QueryClientProvider } from "@tanstack/react-query";
import { Toaster } from "@/components/ui/toaster";
import { TooltipProvider } from "@/components/ui/tooltip";
import NotFound from "@/pages/not-found";
import Home from "@/pages/home";
import Setup from "@/pages/setup";
import Settings from "@/pages/settings";
import Memory from "@/pages/memory";
import WhatsNew from "@/pages/whats-new";
import Datenschutz from "@/pages/datenschutz";
import Player from "@/pages/player";
import { CookieBanner } from "@/components/cookie-banner";

function Router() {
  return (
    <Switch>
      <Route path="/" component={Home} />
      <Route path="/setup" component={Setup} />
      <Route path="/player" component={Player} />
      <Route path="/settings" component={Settings} />
      <Route path="/memory" component={Memory} />
      <Route path="/whats-new" component={WhatsNew} />
      <Route path="/datenschutz" component={Datenschutz} />
      <Route component={NotFound} />
    </Switch>
  );
}

function App() {
  return (
    <QueryClientProvider client={queryClient}>
      <TooltipProvider>
        <Toaster />
        <Router />
        <CookieBanner />
      </TooltipProvider>
    </QueryClientProvider>
  );
}

export default App;
