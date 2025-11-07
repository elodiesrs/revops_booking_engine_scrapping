import { useState, useEffect } from "react";
import { BookingEngine } from "@/types/booking-engine";
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { X, Plus } from "lucide-react";
import { useToast } from "@/hooks/use-toast";

interface EngineFormProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  engine?: BookingEngine;
  onSave: (engine: BookingEngine) => void;
}

export function EngineForm({ open, onOpenChange, engine, onSave }: EngineFormProps) {
  const { toast } = useToast();
  const [name, setName] = useState("");
  const [scriptDomains, setScriptDomains] = useState<string[]>([""]);
  const [iframeDomains, setIframeDomains] = useState<string[]>([""]);
  const [confidence, setConfidence] = useState<BookingEngine["confidence"]>("Medium");

  // Mettre à jour les états quand l'engine change
  useEffect(() => {
    if (engine) {
      setName(engine.name);
      setScriptDomains(engine.scriptDomains.length > 0 ? engine.scriptDomains : [""]);
      setIframeDomains(engine.iframeDomains.length > 0 ? engine.iframeDomains : [""]);
      setConfidence(engine.confidence);
    } else {
      setName("");
      setScriptDomains([""]);
      setIframeDomains([""]);
      setConfidence("Medium");
    }
  }, [engine, open]);

  const handleAddScriptDomain = () => {
    setScriptDomains([...scriptDomains, ""]);
  };

  const handleRemoveScriptDomain = (index: number) => {
    setScriptDomains(scriptDomains.filter((_, i) => i !== index));
  };

  const handleUpdateScriptDomain = (index: number, value: string) => {
    const updated = [...scriptDomains];
    updated[index] = value;
    setScriptDomains(updated);
  };

  const handleAddIframeDomain = () => {
    setIframeDomains([...iframeDomains, ""]);
  };

  const handleRemoveIframeDomain = (index: number) => {
    setIframeDomains(iframeDomains.filter((_, i) => i !== index));
  };

  const handleUpdateIframeDomain = (index: number, value: string) => {
    const updated = [...iframeDomains];
    updated[index] = value;
    setIframeDomains(updated);
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();

    if (!name.trim()) {
      toast({
        title: "Error",
        description: "Engine name is required",
        variant: "destructive",
      });
      return;
    }

    const filteredScriptDomains = scriptDomains.filter((d) => d.trim() !== "");
    const filteredIframeDomains = iframeDomains.filter((d) => d.trim() !== "");

    if (filteredScriptDomains.length === 0 && filteredIframeDomains.length === 0) {
      toast({
        title: "Error",
        description: "At least one script or iframe domain is required",
        variant: "destructive",
      });
      return;
    }

    const newEngine: BookingEngine = {
      id: engine?.id || name.toLowerCase().replace(/\s+/g, "-"),
      name: name.trim(),
      scriptDomains: filteredScriptDomains,
      iframeDomains: filteredIframeDomains,
      confidence,
      enabled: engine?.enabled ?? true,
    };

    onSave(newEngine);
    onOpenChange(false);
    
    toast({
      title: "Success",
      description: `Engine ${engine ? "updated" : "created"} successfully`,
    });
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-2xl max-h-[80vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle>{engine ? "Edit Engine" : "Add New Engine"}</DialogTitle>
        </DialogHeader>

        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="space-y-2">
            <Label htmlFor="name">Engine Name *</Label>
            <Input
              id="name"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="e.g., D-Edge"
              required
            />
          </div>

          <div className="space-y-2">
            <Label htmlFor="confidence">Confidence Level</Label>
            <Select value={confidence} onValueChange={(v) => setConfidence(v as BookingEngine["confidence"])}>
              <SelectTrigger>
                <SelectValue />
              </SelectTrigger>
              <SelectContent>
                <SelectItem value="Very High">Very High</SelectItem>
                <SelectItem value="High">High</SelectItem>
                <SelectItem value="Medium">Medium</SelectItem>
                <SelectItem value="Low">Low</SelectItem>
              </SelectContent>
            </Select>
          </div>

          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <Label>Script Domains</Label>
              <Button
                type="button"
                variant="ghost"
                size="sm"
                onClick={handleAddScriptDomain}
                className="h-8 text-sm"
              >
                <Plus className="h-4 w-4 mr-1" />
                Add
              </Button>
            </div>
            <div className="space-y-2">
              {scriptDomains.map((domain, index) => (
                <div key={index} className="flex gap-2">
                  <Input
                    value={domain}
                    onChange={(e) => handleUpdateScriptDomain(index, e.target.value)}
                    placeholder="e.g., d-edge.com"
                  />
                  {scriptDomains.length > 1 && (
                    <Button
                      type="button"
                      variant="ghost"
                      size="icon"
                      onClick={() => handleRemoveScriptDomain(index)}
                    >
                      <X className="h-4 w-4" />
                    </Button>
                  )}
                </div>
              ))}
            </div>
          </div>

          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <Label>Iframe Domains</Label>
              <Button
                type="button"
                variant="ghost"
                size="sm"
                onClick={handleAddIframeDomain}
                className="h-8 text-sm"
              >
                <Plus className="h-4 w-4 mr-1" />
                Add
              </Button>
            </div>
            <div className="space-y-2">
              {iframeDomains.map((domain, index) => (
                <div key={index} className="flex gap-2">
                  <Input
                    value={domain}
                    onChange={(e) => handleUpdateIframeDomain(index, e.target.value)}
                    placeholder="e.g., secure.d-edge.com"
                  />
                  {iframeDomains.length > 1 && (
                    <Button
                      type="button"
                      variant="ghost"
                      size="icon"
                      onClick={() => handleRemoveIframeDomain(index)}
                    >
                      <X className="h-4 w-4" />
                    </Button>
                  )}
                </div>
              ))}
            </div>
          </div>

          <div className="flex justify-end gap-3 pt-4">
            <Button type="button" variant="outline" onClick={() => onOpenChange(false)}>
              Cancel
            </Button>
            <Button type="submit">
              {engine ? "Update" : "Create"} Engine
            </Button>
          </div>
        </form>
      </DialogContent>
    </Dialog>
  );
}
