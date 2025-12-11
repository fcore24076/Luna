import { Sparkles, Calendar, CheckCircle2 } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { HamburgerMenu } from "@/components/hamburger-menu";
import { changelog } from "@/lib/changelog";

export default function WhatsNew() {
  return (
    <div className="min-h-screen bg-background flex flex-col">
      <header className="flex items-center gap-2 p-4 border-b shrink-0">
        <HamburgerMenu />
        <Sparkles className="w-5 h-5 text-primary" />
        <h1 className="font-semibold text-lg" data-testid="text-whats-new-title">Was gibt's Neues?</h1>
      </header>

      <main className="flex-1 p-4 max-w-2xl mx-auto w-full">
        <div className="space-y-6">
          {changelog.map((entry, index) => (
            <Card key={entry.version} data-testid={`changelog-entry-${index}`}>
              <CardHeader>
                <div className="flex items-center gap-2 flex-wrap">
                  <Badge variant="secondary" className="text-xs">
                    v{entry.version}
                  </Badge>
                  <span className="text-sm text-muted-foreground flex items-center gap-1">
                    <Calendar className="w-3 h-3" />
                    {entry.date}
                  </span>
                </div>
                <CardTitle className="text-xl">{entry.title}</CardTitle>
                <CardDescription>{entry.description}</CardDescription>
              </CardHeader>
              <CardContent>
                <ul className="space-y-2">
                  {entry.changes.map((change, changeIndex) => (
                    <li key={changeIndex} className="flex items-start gap-2 text-sm">
                      <CheckCircle2 className="w-4 h-4 text-primary shrink-0 mt-0.5" />
                      <span>{change}</span>
                    </li>
                  ))}
                </ul>
              </CardContent>
            </Card>
          ))}
        </div>
      </main>
    </div>
  );
}
