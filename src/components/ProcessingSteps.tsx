import { CheckCircle2, Loader2 } from "lucide-react";
import { ProcessingStep } from "@/types/booking-engine";
import { cn } from "@/lib/utils";

const PROCESSING_STEPS: ProcessingStep[] = [
  "Fetching page...",
  "Scanning scripts...",
  "Scanning iframes...",
  "Analyzing patterns...",
];

interface ProcessingStepsProps {
  currentStep: ProcessingStep;
}

export function ProcessingSteps({ currentStep }: ProcessingStepsProps) {
  const currentStepIndex = PROCESSING_STEPS.indexOf(currentStep);

  return (
    <div className="mt-3 ml-6 space-y-2">
      {PROCESSING_STEPS.map((step, stepIdx) => (
        <div
          key={step}
          className={cn(
            "flex items-center gap-2 text-sm transition-opacity duration-200",
            stepIdx > currentStepIndex && "opacity-40"
          )}
        >
          {stepIdx < currentStepIndex ? (
            <CheckCircle2 className="h-4 w-4 text-success" />
          ) : stepIdx === currentStepIndex ? (
            <Loader2 className="h-4 w-4 animate-spin text-primary" />
          ) : (
            <div className="h-4 w-4 rounded-full border-2 border-muted" />
          )}
          <span
            className={
              stepIdx === currentStepIndex
                ? "text-foreground"
                : "text-muted-foreground"
            }
          >
            {step}
          </span>
        </div>
      ))}
    </div>
  );
}
