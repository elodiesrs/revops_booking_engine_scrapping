import { BookingEngine } from "@/types/booking-engine";
import { Sheet, SheetContent, SheetHeader, SheetTitle } from "@/components/ui/sheet";
import { Button } from "@/components/ui/button";
import { Switch } from "@/components/ui/switch";
import { Plus, Pencil } from "lucide-react";
import { useState } from "react";

interface SettingsDrawerProps {
  open: boolean;
  onOpenChange: (open: boolean) => void;
  engines: BookingEngine[];
  onEngineToggle: (engineId: string) => void;
  onEngineEdit: (engine: BookingEngine) => void;
  onEngineAdd: () => void;
}

export function SettingsDrawer({ 
  open, 
  onOpenChange, 
  engines, 
  onEngineToggle, 
  onEngineEdit,
  onEngineAdd 
}: SettingsDrawerProps) {
  return (
    <Sheet open={open} onOpenChange={onOpenChange}>
      <SheetContent side="left" className="w-[400px] sm:w-[540px] bg-card">
        <SheetHeader>
          <SheetTitle className="text-2xl font-semibold">Manage Booking Engines</SheetTitle>
        </SheetHeader>
        
        <div className="mt-8 space-y-4">
          {engines.map((engine) => (
            <div
              key={engine.id}
              className="flex items-center justify-between p-4 rounded-lg border border-border bg-background hover:bg-muted/50 transition-colors"
            >
              <div className="flex-1">
                <h3 className="font-medium">{engine.name}</h3>
                <p className="text-sm text-muted-foreground mt-1">
                  {engine.confidence} confidence
                </p>
              </div>
              
              <div className="flex items-center gap-3">
                <Button
                  variant="ghost"
                  size="sm"
                  onClick={() => onEngineEdit(engine)}
                  className="h-8 w-8 p-0"
                >
                  <Pencil className="h-4 w-4" />
                </Button>
                <Switch
                  checked={engine.enabled}
                  onCheckedChange={() => onEngineToggle(engine.id)}
                />
              </div>
            </div>
          ))}
          
          <Button
            onClick={onEngineAdd}
            className="w-full mt-6 bg-primary text-primary-foreground hover:bg-primary/90"
            size="lg"
          >
            <Plus className="mr-2 h-4 w-4" />
            Add New Engine
          </Button>
        </div>
      </SheetContent>
    </Sheet>
  );
}
