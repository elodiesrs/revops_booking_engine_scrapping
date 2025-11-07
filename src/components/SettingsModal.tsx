import { BookingEngine } from "@/types/booking-engine";
import { Dialog, DialogContent, DialogHeader, DialogTitle } from "@/components/ui/dialog";
import { Button } from "@/components/ui/button";
import { Switch } from "@/components/ui/switch";
import { Plus, Pencil } from "lucide-react";
import { useState } from "react";
import { cn } from "@/lib/utils";
interface SettingsModalProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  engines: BookingEngine[];
  onEngineToggle: (engineId: string) => void;
  onEngineEdit: (engine: BookingEngine) => void;
  onEngineAdd: () => void;
}
type SettingsTab = "general" | "engines";
export function SettingsModal({
  open,
  onOpenChange,
  engines,
  onEngineToggle,
  onEngineEdit,
  onEngineAdd
}: SettingsModalProps) {
  const [activeTab, setActiveTab] = useState<SettingsTab>("general");
  const tabs = [{
    id: "general" as SettingsTab,
    label: "General"
  }, {
    id: "engines" as SettingsTab,
    label: "Booking Engines"
  }];
  return <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-4xl h-[600px] p-0 gap-0 overflow-hidden">
        <div className="flex h-full">
          {/* Sidebar */}
          <div className="w-64 border-r border-border bg-muted/30 p-6 flex-shrink-0 overflow-y-auto">
            <DialogHeader className="mb-6 px-0">
              <DialogTitle className="text-xl font-semibold">Settings</DialogTitle>
            </DialogHeader>
            
            <nav className="space-y-1">
              {tabs.map(tab => <button key={tab.id} onClick={() => setActiveTab(tab.id)} className={cn("w-full text-left px-3 py-2 rounded-md text-sm font-medium transition-colors", activeTab === tab.id ? "bg-background text-foreground shadow-sm" : "text-muted-foreground hover:bg-background/50 hover:text-foreground")}>
                  {tab.label}
                </button>)}
            </nav>
          </div>

          <div className="flex-1 flex flex-col">
            <div className="p-6 flex-1 overflow-y-hidden flex flex-col">
            {activeTab === "engines" && <div>
                <h3 className="text-lg font-semibold mb-1">Manage Booking Engines</h3>
                <p className="text-sm text-muted-foreground mb-6">
                  Configure which booking engines to detect and analyze
                </p>

                <button onClick={onEngineAdd} className="group flex items-center gap-2 text-sm font-medium text-primary hover:text-primary/80 transition-colors mb-4">
                  <Plus className="h-4 w-4 transition-transform duration-300 group-hover:-translate-x-1" />
                  <span className="transition-transform duration-300 group-hover:translate-x-1">Add New Engine</span>
                </button>

                <div className="mb-4 p-3 rounded-lg bg-muted/50 border border-border">
                  <p className="text-sm text-muted-foreground">
                    <strong className="text-foreground">{engines.length}</strong> booking engines configured
                  </p>
                </div>

                <div className="space-y-3 max-h-[400px] overflow-y-auto pr-2">
                  {engines.map(engine => <div key={engine.id} className="flex items-center justify-between p-4 rounded-lg border border-border bg-card hover:bg-muted/50 transition-colors">
                      <div className="flex-1">
                        <h4 className="font-medium">{engine.name}</h4>
                        <p className="text-sm text-muted-foreground mt-1">
                          {engine.confidence} confidence • {engine.scriptDomains.length} script domains • {engine.iframeDomains.length} iframe domains
                        </p>
                      </div>
                      
                      <div className="flex items-center gap-3">
                        <Button variant="ghost" size="sm" onClick={() => onEngineEdit(engine)} className="h-8 w-8 p-0">
                          <Pencil className="h-4 w-4" />
                        </Button>
                        <Switch checked={engine.enabled} onCheckedChange={() => onEngineToggle(engine.id)} />
                      </div>
                    </div>)}
                </div>
              </div>}

            {activeTab === "general" && <div>
                <h3 className="text-lg font-semibold mb-1">General Settings</h3>
                <p className="text-sm text-muted-foreground mb-6">
                  Configure general application preferences
                </p>
                <p className="text-muted-foreground">Coming soon...</p>
              </div>}
            </div>
          </div>
        </div>
      </DialogContent>
    </Dialog>;
}