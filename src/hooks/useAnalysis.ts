import { useState, useCallback } from "react";
import { AnalysisResult, BookingEngine } from "@/types/booking-engine";
import { toast } from "sonner";
import { analyzeUrls, AnalysisProgress } from "@/services/api";

export function useAnalysis(engines: BookingEngine[]) {
  const [results, setResults] = useState<AnalysisResult[]>([]);
  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [currentIndex, setCurrentIndex] = useState(0);

  const startAnalysis = useCallback(async (urls: string[]) => {
    if (urls.length === 0) {
      toast.error("Please enter at least one URL");
      return;
    }

    setIsAnalyzing(true);
    setCurrentIndex(0);

    const initialResults: AnalysisResult[] = urls.map((url) => ({
      url,
      engine: null,
      method: null,
      confidence: 0,
      status: "pending",
    }));

    setResults(initialResults);

    try {
      const enabledEngineIds = engines
        .filter((e) => e.enabled)
        .map((e) => e.id);

      console.log(`[Analysis] Starting analysis for ${urls.length} URLs via API`);

      // Call API with progress callback
      await analyzeUrls(
        {
          urls,
          enabledEngines: enabledEngineIds,
        },
        (progressUpdates: AnalysisProgress[]) => {
          // Update results based on progress
          setResults((prev) =>
            prev.map((result) => {
              const update = progressUpdates.find((p) => p.url === result.url);
              if (!update) return result;

              // Map progress status to result status
              let status: AnalysisResult["status"];
              switch (update.status) {
                case "pending":
                  status = "pending";
                  break;
                case "analyzing":
                  status = "processing";
                  break;
                case "completed":
                  status = "success";
                  break;
                case "error":
                  status = "error";
                  break;
                default:
                  status = "pending";
              }

              // If completed, use the result data
              if (update.status === "completed" && update.result) {
                return {
                  url: result.url,
                  engine: update.result.engine,
                  method: update.result.method,
                  confidence: Math.round(update.result.confidence * 100), // Convert 0-1 to 0-100
                  status: "success",
                };
              }

              // If error, set error status
              if (update.status === "error") {
                return {
                  ...result,
                  status: "error",
                  error: update.error || "Failed to analyze URL",
                };
              }

              // Otherwise just update status
              return {
                ...result,
                status,
              };
            })
          );

          // Update current index based on which URL is being analyzed
          const analyzingIndex = progressUpdates.findIndex(
            (p) => p.status === "analyzing"
          );
          if (analyzingIndex !== -1) {
            setCurrentIndex(analyzingIndex);
          }
        }
      );

      console.log(`[Analysis] Completed successfully`);
      toast.success("Analysis complete!");
    } catch (err) {
      console.error("[Analysis] Error:", err);
      toast.error("Analysis failed. Please try again.");
    } finally {
      setIsAnalyzing(false);
    }
  }, [engines]);

  const resetAnalysis = useCallback(() => {
    setResults([]);
    setIsAnalyzing(false);
    setCurrentIndex(0);
  }, []);

  return {
    results,
    isAnalyzing,
    currentIndex,
    startAnalysis,
    resetAnalysis,
  };
}