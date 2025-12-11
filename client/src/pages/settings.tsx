import { useQuery, useMutation } from "@tanstack/react-query";
import { ArrowLeft, Save, Loader2 } from "lucide-react";
import { Link } from "wouter";
import { useForm } from "react-hook-form";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { useToast } from "@/hooks/use-toast";
import { queryClient, apiRequest } from "@/lib/queryClient";
import { HamburgerMenu } from "@/components/hamburger-menu";

interface UserPreferences {
  userId: string;
  nickname: string | null;
  favoriteGenres: string[] | null;
  favoriteArtists: string[] | null;
  musicMood: string | null;
  setupCompleted: string | null;
}

interface FormData {
  nickname: string;
  favoriteGenres: string;
  favoriteArtists: string;
  musicMood: string;
}

export default function Settings() {
  const { toast } = useToast();
  
  const { data: preferences, isLoading } = useQuery<UserPreferences>({
    queryKey: ["/api/user/preferences"],
  });

  const { register, handleSubmit, formState: { isDirty } } = useForm<FormData>({
    values: {
      nickname: preferences?.nickname || "",
      favoriteGenres: preferences?.favoriteGenres?.join(", ") || "",
      favoriteArtists: preferences?.favoriteArtists?.join(", ") || "",
      musicMood: preferences?.musicMood || "",
    },
  });

  const saveMutation = useMutation({
    mutationFn: async (data: FormData) => {
      return apiRequest("POST", "/api/user/preferences", {
        nickname: data.nickname || null,
        favoriteGenres: data.favoriteGenres ? data.favoriteGenres.split(",").map(s => s.trim()).filter(Boolean) : null,
        favoriteArtists: data.favoriteArtists ? data.favoriteArtists.split(",").map(s => s.trim()).filter(Boolean) : null,
        musicMood: data.musicMood || null,
      });
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["/api/user/preferences"] });
      toast({
        title: "Gespeichert",
        description: "Deine Einstellungen wurden aktualisiert.",
      });
    },
    onError: () => {
      toast({
        title: "Fehler",
        description: "Einstellungen konnten nicht gespeichert werden.",
        variant: "destructive",
      });
    },
  });

  const onSubmit = (data: FormData) => {
    saveMutation.mutate(data);
  };

  return (
    <div className="min-h-screen bg-background flex flex-col">
      <header className="flex items-center gap-2 p-4 border-b shrink-0">
        <HamburgerMenu />
        <h1 className="font-semibold text-lg" data-testid="text-settings-title">Einstellungen</h1>
      </header>

      <main className="flex-1 p-4 max-w-2xl mx-auto w-full">
        {isLoading ? (
          <div className="flex items-center justify-center h-64">
            <Loader2 className="w-8 h-8 animate-spin text-muted-foreground" />
          </div>
        ) : (
          <form onSubmit={handleSubmit(onSubmit)} className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Persönliche Daten</CardTitle>
                <CardDescription>
                  Diese Informationen helfen Luna, dich besser kennenzulernen.
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <Label htmlFor="nickname">Spitzname</Label>
                  <Input
                    id="nickname"
                    placeholder="Wie soll Luna dich nennen?"
                    {...register("nickname")}
                    data-testid="input-nickname"
                  />
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle>Musikvorlieben</CardTitle>
                <CardDescription>
                  Erzähl Luna von deinem Musikgeschmack.
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="space-y-2">
                  <Label htmlFor="favoriteGenres">Lieblingsgenres</Label>
                  <Input
                    id="favoriteGenres"
                    placeholder="z.B. Pop, Rock, Hip-Hop"
                    {...register("favoriteGenres")}
                    data-testid="input-genres"
                  />
                  <p className="text-xs text-muted-foreground">Trenne mehrere Genres mit Kommas</p>
                </div>

                <div className="space-y-2">
                  <Label htmlFor="favoriteArtists">Lieblingskünstler</Label>
                  <Input
                    id="favoriteArtists"
                    placeholder="z.B. Taylor Swift, The Weeknd"
                    {...register("favoriteArtists")}
                    data-testid="input-artists"
                  />
                  <p className="text-xs text-muted-foreground">Trenne mehrere Künstler mit Kommas</p>
                </div>

                <div className="space-y-2">
                  <Label htmlFor="musicMood">Typische Musikstimmung</Label>
                  <Input
                    id="musicMood"
                    placeholder="z.B. entspannt, energiegeladen, melancholisch"
                    {...register("musicMood")}
                    data-testid="input-mood"
                  />
                </div>
              </CardContent>
            </Card>

            <Button
              type="submit"
              className="w-full"
              disabled={!isDirty || saveMutation.isPending}
              data-testid="button-save-settings"
            >
              {saveMutation.isPending ? (
                <Loader2 className="w-4 h-4 mr-2 animate-spin" />
              ) : (
                <Save className="w-4 h-4 mr-2" />
              )}
              Speichern
            </Button>
          </form>
        )}
      </main>
    </div>
  );
}
