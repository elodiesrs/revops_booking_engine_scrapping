import { CheckCircle2, XCircle, Loader2 } from "lucide-react";
import { AnalysisResult, ProcessingStep } from "@/types/booking-engine";
import { ProcessingSteps } from "./ProcessingSteps";

interface ProcessedUrlItemProps {
  result: AnalysisResult;
  index: number;
  isActive: boolean;
  isLast: boolean;
}

export function ProcessedUrlItem({
  result,
  index,
  isActive,
  isLast,
}: ProcessedUrlItemProps) {
  return (
    <div id={`url-${index}`} className="animate-fade-in scroll-mt-8">
      <div className="flex items-start justify-between gap-4 py-3">
        <div className="flex-1 min-w-0">
          <p className="text-base font-medium truncate" title={result.url}>
            {result.url}
          </p>

          {isActive && result.status === "processing" && (
            <ProcessingSteps
              currentStep={result.processingStep as ProcessingStep}
            />
          )}

          {result.status === "success" && (
            <div className="mt-2 text-sm text-muted-foreground">
              {result.engine ? (
                <span className="text-success font-medium">{result.engine}</span>
              ) : (
                <span>No engine detected</span>
              )}
            </div>
          )}

          {result.status === "error" && (
            <p className="mt-2 text-sm text-destructive">{result.error}</p>
          )}
        </div>

        <div>
          {result.status === "success" && (
            <CheckCircle2 className="h-5 w-5 text-success" />
          )}
          {result.status === "error" && (
            <XCircle className="h-5 w-5 text-destructive" />
          )}
          {result.status === "processing" && (
            <Loader2 className="h-5 w-5 animate-spin text-primary" />
          )}
        </div>
      </div>

      {!isLast && <div className="border-b border-border/50 mt-3" />}
    </div>
  );
}
