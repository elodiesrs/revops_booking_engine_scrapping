import { useState } from "react";
import { HomeScreen } from "@/components/HomeScreen";
import { AnalysisScreen } from "@/components/AnalysisScreen";
import { SettingsModal } from "@/components/SettingsModal";
import { EngineForm } from "@/components/EngineForm";
import { useAnalysis } from "@/hooks/useAnalysis";
import { useEngines } from "@/hooks/useEngines";
import { exportToCSV } from "@/utils/export";
import { parseUrls } from "@/utils/url";
import { BookingEngine } from "@/types/booking-engine";

const Index = () => {
  const [urlInput, setUrlInput] = useState("");
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [engineFormOpen, setEngineFormOpen] = useState(false);
  const [editingEngine, setEditingEngine] = useState<BookingEngine | undefined>();
  const [showAnalysisScreen, setShowAnalysisScreen] = useState(false);
  const [urlsCollapsed, setUrlsCollapsed] = useState(false);

  const { engines, toggleEngine, saveEngine } = useEngines();
  const { results, isAnalyzing, currentIndex, startAnalysis, resetAnalysis } = useAnalysis(engines);

  const urls = parseUrls(urlInput);

  const handleAnalyze = async () => {
    setShowAnalysisScreen(true);
    await startAnalysis(urls);
    setUrlsCollapsed(true);
  };

  const handleBackToHome = () => {
    setShowAnalysisScreen(false);
    resetAnalysis();
    setUrlsCollapsed(false);
  };

  const handleEngineAdd = () => {
    setEditingEngine(undefined);
    setEngineFormOpen(true);
  };

  const handleEngineEdit = (engine: BookingEngine) => {
    setEditingEngine(engine);
    setEngineFormOpen(true);
  };

  const handleExport = () => {
    exportToCSV(results);
  };

  if (!showAnalysisScreen) {
    return (
      <>
        <HomeScreen
          urlInput={urlInput}
          onUrlInputChange={setUrlInput}
          onAnalyze={handleAnalyze}
          onSettingsClick={() => setSettingsOpen(true)}
          urlCount={urls.length}
        />

        <SettingsModal
          open={settingsOpen}
          onOpenChange={setSettingsOpen}
          engines={engines}
          onEngineToggle={toggleEngine}
          onEngineEdit={handleEngineEdit}
          onEngineAdd={handleEngineAdd}
        />

        <EngineForm
          open={engineFormOpen}
          onOpenChange={setEngineFormOpen}
          engine={editingEngine}
          onSave={saveEngine}
        />
      </>
    );
  }

  return (
    <AnalysisScreen
      results={results}
      isAnalyzing={isAnalyzing}
      currentIndex={currentIndex}
      urlsCollapsed={urlsCollapsed}
      onUrlsCollapsedChange={setUrlsCollapsed}
      onBack={handleBackToHome}
      onExport={handleExport}
    />
  );
};

export default Index;
