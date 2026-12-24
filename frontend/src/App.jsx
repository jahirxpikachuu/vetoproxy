import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { AppStateProvider } from "./state";
import Sidebar from "./components/Sidebar";
import Policy from "./pages/policy.jsx";
import Upload from "./pages/Upload.jsx";
import Results from "./pages/Results.jsx";
import Audit from "./pages/Audit.jsx";

export default function App() {
  return (
    <AppStateProvider>
      <BrowserRouter>
        <div className="min-h-screen bg-[#0a0f1e]">
          <Sidebar />
          <main className="px-4 py-6 md:ml-60 md:px-12 md:py-10">
            <Routes>
              <Route path="/" element={<Navigate to="/policy" replace />} />
              <Route path="/policy"  element={<Policy />} />
              <Route path="/upload"  element={<Upload />} />
              <Route path="/results" element={<Results />} />
              <Route path="/audit"   element={<Audit />} />
              <Route path="*" element={<Navigate to="/policy" replace />} />
            </Routes>
          </main>
        </div>
      </BrowserRouter>
    </AppStateProvider>
  );
}
