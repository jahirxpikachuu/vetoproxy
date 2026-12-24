import { useState } from "react";
import { useAppState } from "../state";
import { verifyChain } from "../api";
import AuditLog from "../components/AuditLog";
import ErrorBanner from "../components/ErrorBanner";

const DECISION = { YES: "FOR", NO: "AGAINST", REVIEW: "FLAGGED" };

function toCard(b, i) {
  return {
    block_number: i,
    timestamp: new Date(b.timestamp).toISOString(),
    previous_hash: b.previous_hash,
    hash: b.hash,
    data: { ticker: b.data?.company, decision: DECISION[b.data?.vote], rule_matched: b.data?.rule_triggered, proposal: b.data?.proposal },
  };
}

export default function Audit() {
  const { chain, setChain } = useAppState();
  const [verifyResult, setVerifyResult] = useState(null);
  const [isVerifying, setIsVerifying] = useState(false);
  const [error, setError] = useState(null);
  const [original, setOriginal] = useState(null);

  async function handleVerify() {
    setIsVerifying(true);
    setError(null);
    try {
      setVerifyResult(await verifyChain(chain));
    } catch (err) {
      setError(err.message);
    } finally {
      setIsVerifying(false);
    }
  }

  // Changes one recorded vote without updating its hash, to show that the check notices.
  function handleTamper() {
    setVerifyResult(null);
    if (original) {
      setChain(original);
      setOriginal(null);
      return;
    }
    setOriginal(chain);
    setChain(chain.map((b, i) => (i === 1 ? { ...b, data: { ...b.data, vote: b.data.vote === "YES" ? "NO" : "YES" } } : b)));
  }

  function handleClear() {
    if (!window.confirm("Delete every recorded vote in this browser? This cannot be undone.")) return;
    setChain([]);
    setOriginal(null);
    setVerifyResult(null);
  }

  let cards = [];
  try {
    cards = chain.map(toCard);
  } catch {
    cards = [];
  }

  return (
    <>
      <ErrorBanner>{error || (chain.length > 0 && !cards.length ? "This ledger is damaged and cannot be shown. Clear it to start again." : null)}</ErrorBanner>
      <AuditLog
        blocks={cards}
        verifyResult={verifyResult}
        onVerify={handleVerify}
        isVerifying={isVerifying}
        onTamper={handleTamper}
        isTampered={!!original}
        onClear={chain.length ? handleClear : null}
      />
    </>
  );
}
