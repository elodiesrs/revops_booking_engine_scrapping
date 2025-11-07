import { ChevronDown } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from "@/components/ui/collapsible";
import { ProcessedUrlItem } from "./ProcessedUrlItem";
import { AnalysisResult } from "@/types/booking-engine";
import { cn } from "@/lib/utils";

interface ProcessedUrlsListProps {
  results: AnalysisResult[];
  currentIndex: number;
  collapsed: boolean;
  onCollapsedChange: (collapsed: boolean) => void;
}

export function ProcessedUrlsList({
  results,
  currentIndex,
  collapsed,
  onCollapsedChange,
}: ProcessedUrlsListProps) {
  return (
    <Collapsible
      open={!collapsed}
      onOpenChange={(open) => onCollapsedChange(!open)}
      className="mb-8"
    >
      <div className="flex items-center mb-4">
        <CollapsibleTrigger asChild>
          <Button
            variant="ghost"
            className="flex items-center gap-2 text-sm font-medium hover:bg-muted p-2 -ml-2"
          >
            <ChevronDown
              className={cn(
                "h-4 w-4 transition-transform duration-300 ease-in-out",
                collapsed && "-rotate-90"
              )}
            />
            Processed URLs ({results.length})
          </Button>
        </CollapsibleTrigger>
      </div>

      <CollapsibleContent className="overflow-hidden data-[state=closed]:animate-[accordion-up_0.3s_ease-in-out] data-[state=open]:animate-[accordion-down_0.3s_ease-in-out]">
        <div className="space-y-4">
          {results.map((result, index) => (
            <ProcessedUrlItem
              key={index}
              result={result}
              index={index}
              isActive={index === currentIndex && result.status === "processing"}
              isLast={index === results.length - 1}
            />
          ))}
        </div>
      </CollapsibleContent>
    </Collapsible>
  );
}
