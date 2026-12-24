import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAppState } from "../state";
import { getProposals, runVote } from "../api";
import UploadForm from "../components/UploadForm";
import ErrorBanner from "../components/ErrorBanner";

const DECISION = { YES: "FOR", NO: "AGAINST", REVIEW: "FLAGGED" };

export default function Upload() {
  const { currentPolicy, setResults, chain, setChain } = useAppState();
  const [loadingStep, setLoadingStep] = useState(0);
  const [error, setError] = useState(null);
  const navigate = useNavigate();

  async function handleAnalyze(payload) {
    setError(null);
    setLoadingStep(1);
    try {
      const filing = await getProposals(payload);
      setLoadingStep(2);
      const voted = await runVote({ proposals: filing.proposals, rules: currentPolicy.rules, company: filing.company, chain });
      setChain(voted.chain);
      setResults({
        company: filing.company,
        source: filing.source,
        url: filing.url,
        filed: filing.filed,
        partial: !!filing.partial,
        ticker: payload.type === "ticker" ? payload.ticker : filing.source,
        votes: voted.decisions.map((d, i) => ({
          id: i,
          label: d.proposal,
          type: d.type,
          fact: d.reason,
          description: d.description,
          rule: d.rule_triggered,
          decision: DECISION[d.vote],
          confidence: d.confidence,
        })),
      });
      navigate("/results");
    } catch (err) {
      setLoadingStep(0);
      setError(err.message);
    }
  }

  return (
    <>
      {!currentPolicy && (
        <div className="max-w-xl bg-yellow-400/[0.08] border border-yellow-400/30 rounded-lg px-5 py-4 mb-6">
          <div className="text-yellow-300 font-semibold text-sm mb-1.5">Write your policy first</div>
          <p className="text-gray-400 text-sm mb-4">VetoProxy needs at least one rule before it can vote on a ballot.</p>
          <button onClick={() => navigate("/policy")} className="bg-indigo-500 hover:bg-indigo-600 text-white rounded px-4 py-2.5 text-sm font-bold">
            Write a policy
          </button>
        </div>
      )}
      <ErrorBanner>{error}</ErrorBanner>
      <UploadForm onAnalyze={handleAnalyze} hasPolicy={!!currentPolicy} loadingStep={loadingStep} />
    </>
  );
}
