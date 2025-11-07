import { ArrowRight, CheckCircle2, Loader2, Upload, AlertCircle } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Textarea } from "@/components/ui/textarea";
import { useState, useEffect, useRef } from "react";
import { parseUrls } from "@/utils/url";

interface UrlInputProps {
  value: string;
  onChange: (value: string) => void;
  onAnalyze: () => void;
  urlCount: number;
}

export function UrlInput({ value, onChange, onAnalyze, urlCount }: UrlInputProps) {
  const [isValidating, setIsValidating] = useState(false);
  const [showValid, setShowValid] = useState(false);
  const [invalidUrls, setInvalidUrls] = useState<string[]>([]);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  useEffect(() => {
    if (value.trim()) {
      setIsValidating(true);
      setShowValid(false);
      
      const timer = setTimeout(() => {
        setIsValidating(false);
        const lines = value.split("\n").map((u) => u.trim()).filter((u) => u.length > 0);
        const validUrls = parseUrls(value);
        const invalid = lines.filter((line) => !validUrls.includes(line));
        setInvalidUrls(invalid);
        
        if (urlCount > 0) {
          setShowValid(true);
        }
      }, 500);
      
      return () => clearTimeout(timer);
    } else {
      setIsValidating(false);
      setShowValid(false);
      setInvalidUrls([]);
    }
  }, [value, urlCount]);

  // Auto-resize textarea
  useEffect(() => {
    if (textareaRef.current) {
      textareaRef.current.style.height = 'auto';
      const lineHeight = 24; // Approximate line height
      const maxLines = 10;
      const newHeight = Math.min(textareaRef.current.scrollHeight, lineHeight * maxLines);
      textareaRef.current.style.height = `${newHeight}px`;
    }
  }, [value]);

  const handleFileUpload = (event: React.ChangeEvent<HTMLInputElement>) => {
    const file = event.target.files?.[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = (e) => {
      const text = e.target?.result as string;
      // Parse CSV - simple implementation that handles comma or newline separated URLs
      const urls = text
        .split(/[,\n]/)
        .map((url) => url.trim())
        .filter((url) => url.length > 0)
        .join("\n");
      onChange(urls);
    };
    reader.readAsText(file);
    
    // Reset input so same file can be uploaded again
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  return (
    <div className="space-y-4">
      <div className="relative">
        <Textarea
          ref={textareaRef}
          value={value}
          onChange={(e) => onChange(e.target.value)}
          placeholder="Paste your hotel URLs here (one per line)..."
          className="min-h-[120px] max-h-[240px] resize-none rounded-2xl bg-card border-border text-base p-6 pr-16 shadow-sm transition-all duration-300 focus-visible:outline-none focus-visible:ring-0 focus-visible:border-primary focus-visible:shadow-[0_0_20px_hsl(var(--primary)/0.25),0_0_40px_hsl(var(--primary)/0.15)] overflow-y-auto"
        />
        
        {(isValidating || showValid) && (
          <div className="absolute top-4 right-4 flex items-center gap-2 px-3 py-1.5 rounded-full bg-primary/10 border border-primary/20 shadow-sm transition-all duration-300">
            {isValidating ? (
              <>
                <Loader2 className="h-3.5 w-3.5 animate-spin text-muted-foreground" />
                <span className="text-xs font-medium text-muted-foreground">Validating...</span>
              </>
            ) : showValid && urlCount > 0 ? (
              <>
                <CheckCircle2 className="h-3.5 w-3.5 text-primary" />
                <span className="text-xs font-medium text-primary">
                  {urlCount} valid {urlCount === 1 ? "URL" : "URLs"}
                </span>
              </>
            ) : null}
          </div>
        )}
        
        <Button
          onClick={onAnalyze}
          disabled={urlCount === 0}
          className="absolute bottom-4 right-4 h-12 w-12 rounded-full bg-primary hover:bg-primary/90 disabled:opacity-50 shadow-md p-0 transition-all duration-300"
        >
          <ArrowRight className="h-5 w-5" />
        </Button>
      </div>

      {/* Invalid URLs display */}
      {invalidUrls.length > 0 && !isValidating && (
        <div className="flex flex-wrap gap-2 p-4 rounded-xl bg-destructive/5 border border-destructive/20">
          <div className="w-full flex items-center gap-2 mb-1">
            <AlertCircle className="h-4 w-4 text-destructive" />
            <span className="text-sm font-medium text-destructive">
              {invalidUrls.length} invalid {invalidUrls.length === 1 ? "URL" : "URLs"}
            </span>
          </div>
          {invalidUrls.map((url, index) => (
            <div
              key={index}
              className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-destructive/10 border border-destructive/30 text-xs text-destructive font-medium"
            >
              {url}
            </div>
          ))}
        </div>
      )}

      {/* CSV Upload button */}
      <div className="flex justify-start">
        <input
          ref={fileInputRef}
          type="file"
          accept=".csv,.txt"
          onChange={handleFileUpload}
          className="hidden"
        />
        <Button
          variant="outline"
          onClick={() => fileInputRef.current?.click()}
          className="gap-2 rounded-xl"
        >
          <Upload className="h-4 w-4" />
          Upload CSV file
        </Button>
      </div>
    </div>
  );
}
