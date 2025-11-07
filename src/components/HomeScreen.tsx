import { Settings, Building2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { UrlInput } from "./UrlInput";
import { InteractiveGridPattern } from "@/components/ui/interactive-grid-pattern";
import { cn } from "@/lib/utils";
interface HomeScreenProps {
  urlInput: string;
  onUrlInputChange: (value: string) => void;
  onAnalyze: () => void;
  onSettingsClick: () => void;
  urlCount: number;
}
export function HomeScreen({
  urlInput,
  onUrlInputChange,
  onAnalyze,
  onSettingsClick,
  urlCount
}: HomeScreenProps) {
  return <div className="relative min-h-screen flex flex-col">
      <InteractiveGridPattern
        className={cn(
          "[mask-image:radial-gradient(500px_circle_at_center,white,transparent)]",
          "opacity-40 rotate-12"
        )}
        width={40}
        height={40}
        squares={[30, 30]}
      />
      
      <div className="absolute top-6 left-6 z-20">
        <Button variant="ghost" size="icon" onClick={onSettingsClick} className="h-10 w-10 rounded-full hover:bg-muted">
          <Settings className="h-5 w-5" />
        </Button>
      </div>

      <div className="relative z-10 flex-1 flex items-center justify-center px-4 py-12">
        <div className="w-full max-w-3xl">
          <div className="text-center mb-8 animate-fade-in">
            <div className="flex justify-center mb-4">
              <div className="gap-2 px-3 py-1.5 text-sm font-medium gradient-border bg-background/80 backdrop-blur-sm rounded-full inline-flex items-center">
                <Building2 className="h-4 w-4" />
                HiJiffy
              </div>
            </div>
            <h1 className="text-4xl font-semibold mb-3 text-foreground">
              Booking Engine Detector
            </h1>
            <p className="text-lg text-muted-foreground">
              Analyze hotel websites to identify their booking engines
            </p>
          </div>

          <UrlInput value={urlInput} onChange={onUrlInputChange} onAnalyze={onAnalyze} urlCount={urlCount} />
        </div>
      </div>
    </div>;
}