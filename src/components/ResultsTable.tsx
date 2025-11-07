import { AnalysisResult } from "@/types/booking-engine";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { RefreshCw } from "lucide-react";
import { cn } from "@/lib/utils";

interface ResultsTableProps {
  results: AnalysisResult[];
  onRetry?: (url: string) => void;
}

export function ResultsTable({ results, onRetry }: ResultsTableProps) {
  const completedResults = results.filter(r => r.status === "success" || r.status === "error");
  
  if (completedResults.length === 0) return null;

  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 80) return "text-success";
    if (confidence >= 60) return "text-warning";
    return "text-destructive";
  };

  return (
    <div className="mt-8 rounded-lg border border-border bg-card shadow-sm animate-fade-in">
      <div className="p-6">
        <h2 className="text-xl font-semibold mb-4">Final Results</h2>
        
        <div className="overflow-x-auto">
          <Table>
            <TableHeader>
              <TableRow className="hover:bg-transparent">
                <TableHead className="font-semibold">URL</TableHead>
                <TableHead className="font-semibold">Engine</TableHead>
                <TableHead className="font-semibold">Method</TableHead>
                <TableHead className="font-semibold text-right">Confidence</TableHead>
                <TableHead className="w-[100px]"></TableHead>
              </TableRow>
            </TableHeader>
            <TableBody>
              {completedResults.map((result, index) => (
                <TableRow key={index} className="hover:bg-muted/50">
                  <TableCell className="font-medium max-w-[300px] truncate" title={result.url}>
                    {result.url}
                  </TableCell>
                  <TableCell>
                    {result.status === "error" ? (
                      <span className="text-destructive">Error</span>
                    ) : result.engine ? (
                      <span className="font-semibold">{result.engine}</span>
                    ) : (
                      <span className="text-muted-foreground">None detected</span>
                    )}
                  </TableCell>
                  <TableCell>
                    {result.method && (
                      <Badge variant="secondary" className="font-normal">
                        {result.method}
                      </Badge>
                    )}
                  </TableCell>
                  <TableCell className="text-right">
                    {result.confidence > 0 && (
                      <span className={cn("font-semibold", getConfidenceColor(result.confidence))}>
                        {result.confidence}%
                      </span>
                    )}
                  </TableCell>
                  <TableCell>
                    {result.status === "error" && onRetry && (
                      <Button
                        variant="ghost"
                        size="sm"
                        onClick={() => onRetry(result.url)}
                        className="h-8 w-8 p-0"
                      >
                        <RefreshCw className="h-4 w-4" />
                      </Button>
                    )}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </div>
      </div>
    </div>
  );
}
