import { useState } from "react";
import { useNavigate } from "react-router-dom";
import { useAppState } from "../state";
import { compilePolicy } from "../api";
import PolicyForm from "../components/PolicyForm";
import ErrorBanner from "../components/ErrorBanner";

export default function Policy() {
  const { currentPolicy, setPolicy } = useAppState();
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const navigate = useNavigate();

  async function handleCompile(rawText) {
    setIsLoading(true);
    setError(null);
    try {
      const data = await compilePolicy(rawText);
      setPolicy({ rules: data.compiled_rules, skipped: data.skipped, engine: data.engine, raw_input: data.raw_input });
    } catch (err) {
      setPolicy(null);
      setError(err.message);
    } finally {
      setIsLoading(false);
    }
  }

  return (
    <>
      <ErrorBanner>{error}</ErrorBanner>
      <PolicyForm onCompile={handleCompile} policy={currentPolicy} isLoading={isLoading} onContinue={() => navigate("/upload")} />
    </>
  );
}
