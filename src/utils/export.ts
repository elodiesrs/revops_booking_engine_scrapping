/**
 * CSV export utilities for analysis results
 */

import { AnalysisResult } from "@/types/booking-engine";
import { toast } from "sonner";

export function exportToCSV(results: AnalysisResult[]) {
  const csv = [
    ["URL", "Engine", "Method", "Confidence"],
    ...results
      .filter((r) => r.status === "success")
      .map((r) => [
        r.url,
        r.engine || "None",
        r.method || "N/A",
        r.confidence.toString() + "%",
      ]),
  ]
    .map((row) => row.join(","))
    .join("\n");

  const blob = new Blob([csv], { type: "text/csv" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = `booking-engines-analysis-${new Date().toISOString().split('T')[0]}.csv`;
  a.click();
  URL.revokeObjectURL(url);

  toast.success("CSV exported successfully");
}
