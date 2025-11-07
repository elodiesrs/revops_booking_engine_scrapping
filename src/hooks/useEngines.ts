import { useState } from "react";
import { BookingEngine } from "@/types/booking-engine";
import { bookingEngines } from "@/data/booking-engines-full";

export function useEngines() {
  const [engines, setEngines] = useState<BookingEngine[]>(bookingEngines);

  const toggleEngine = (engineId: string) => {
    setEngines((prev) =>
      prev.map((e) => (e.id === engineId ? { ...e, enabled: !e.enabled } : e))
    );
  };

  const saveEngine = (savedEngine: BookingEngine) => {
    setEngines((prev) => {
      const existing = prev.find((e) => e.id === savedEngine.id);
      if (existing) {
        return prev.map((e) => (e.id === savedEngine.id ? savedEngine : e));
      }
      return [...prev, savedEngine];
    });
  };

  return {
    engines,
    toggleEngine,
    saveEngine,
  };
}
