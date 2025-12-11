import { Card, CardContent } from "@/components/ui/card";
import { Sparkles } from "lucide-react";

export default function ComingSoon() {
  return (
    <div className="min-h-screen bg-background flex flex-col items-center justify-center p-6" data-testid="page-coming-soon">
      <Card className="w-full max-w-md" data-testid="card-coming-soon">
        <CardContent className="flex flex-col items-center justify-center p-12 gap-6">
          <div className="w-24 h-24 rounded-full bg-primary/10 flex items-center justify-center">
            <Sparkles className="w-12 h-12 text-primary" />
          </div>
          <div className="text-center space-y-3">
            <h1 className="text-3xl font-bold" data-testid="text-coming-soon-title">
              Bald verfügbar
            </h1>
            <p className="text-lg text-muted-foreground" data-testid="text-coming-soon-subtitle">
              Etwas Großes kommt...
            </p>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
