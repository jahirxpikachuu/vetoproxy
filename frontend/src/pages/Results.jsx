import { useNavigate } from "react-router-dom";
import { useAppState } from "../state";
import ResultsTable from "../components/ResultsTable";

// Quotes every cell, and stops spreadsheets from running text that looks like a formula.
const cell = (value) => {
  const text = String(value ?? "");
  return `"${(/^[=+\-@\t\r]/.test(text) ? `'${text}` : text).replace(/"/g, '""')}"`;
};

export default function Results() {
  const { currentResults } = useAppState();
  const navigate = useNavigate();

  function handleDownloadCSV() {
    const rows = [
      ["Proposal", "Type", "Description", "Reason", "Rule applied", "Decision", "Confidence"],
      ...currentResults.votes.map((v) => [v.label, v.type, v.description, v.fact, v.rule, v.decision, v.confidence]),
    ];
    const url = URL.createObjectURL(new Blob(["\ufeff" + rows.map((r) => r.map(cell).join(",")).join("\r\n")], { type: "text/csv;charset=utf-8" }));
    const a = document.createElement("a");
    a.href = url;
    a.download = `${currentResults.ticker.replace(/[^\w-]+/g, "-")}_votes_${new Date().toISOString().slice(0, 10)}.csv`;
    a.click();
    URL.revokeObjectURL(url);
  }

  if (!currentResults) {
    return (
      <div className="bg-gray-900 border border-gray-800 rounded-lg px-6 py-14 text-center max-w-xl">
        <h1 className="text-gray-50 text-base font-semibold mb-2">No votes yet</h1>
        <p className="text-gray-400 text-sm mb-6">Run a ballot through your policy to see the decisions here.</p>
        <button onClick={() => navigate("/upload")} className="bg-indigo-500 hover:bg-indigo-600 text-white rounded px-5 py-2.5 text-sm font-bold">
          Choose a ballot
        </button>
      </div>
    );
  }
  return <ResultsTable results={currentResults} onDownloadCSV={handleDownloadCSV} />;
}
