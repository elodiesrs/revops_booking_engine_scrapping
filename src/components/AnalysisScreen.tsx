import { ArrowLeft, Download } from "lucide-react";
import { Button } from "@/components/ui/button";
import { ResultsTable } from "./ResultsTable";
import { ProcessedUrlsList } from "./ProcessedUrlsList";
import { AnalysisResult } from "@/types/booking-engine";
import { InteractiveGridPattern } from "@/components/ui/interactive-grid-pattern";
import { cn } from "@/lib/utils";

interface AnalysisScreenProps {
  results: AnalysisResult[];
  isAnalyzing: boolean;
  currentIndex: number;
  urlsCollapsed: boolean;
  onUrlsCollapsedChange: (collapsed: boolean) => void;
  onBack: () => void;
  onExport: () => void;
}

export function AnalysisScreen({
  results,
  isAnalyzing,
  currentIndex,
  urlsCollapsed,
  onUrlsCollapsedChange,
  onBack,
  onExport,
}: AnalysisScreenProps) {
  const completedCount = results.filter(
    (r) => r.status === "success" || r.status === "error"
  ).length;
  const totalCount = results.length;
  const estimatedTimeRemaining = Math.max(0, (totalCount - completedCount) * 3);

  return (
    <div className="relative min-h-screen flex flex-col">
      <InteractiveGridPattern
        className={cn(
          "[mask-image:radial-gradient(circle_at_bottom,white,transparent_80%)]",
          "opacity-50 bottom-0 top-auto"
        )}
        width={40}
        height={40}
        squares={[30, 30]}
      />
      
      <div className="absolute top-6 left-6 z-20">
        <Button
          variant="ghost"
          size="icon"
          onClick={onBack}
          className="h-10 w-10 rounded-full hover:bg-muted"
        >
          <ArrowLeft className="h-5 w-5" />
        </Button>
      </div>

      <div className="relative z-10 flex-1 px-4 py-12">
        <div className="w-full max-w-4xl mx-auto">
          <div className="mb-8 text-center">
            <h2 className="text-2xl font-semibold mb-2">Analysis Results</h2>
            <div className="text-sm text-muted-foreground">
              {completedCount}/{totalCount} analyzed
              {isAnalyzing && estimatedTimeRemaining > 0 && (
                <span className="ml-2">• ~{estimatedTimeRemaining}s remaining</span>
              )}
            </div>
          </div>

          <ProcessedUrlsList
            results={results}
            currentIndex={currentIndex}
            collapsed={urlsCollapsed}
            onCollapsedChange={onUrlsCollapsedChange}
          />

          <ResultsTable results={results} />

          {completedCount > 0 && (
            <div className="mt-6 flex justify-center">
              <Button
                onClick={onExport}
                variant="outline"
                className="border-border hover:bg-muted"
              >
                <Download className="mr-2 h-4 w-4" />
                Download CSV
              </Button>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
