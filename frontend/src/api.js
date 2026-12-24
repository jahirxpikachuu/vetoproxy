// The API lives on the same address as the app (see api/index.py).
async function call(path, options) {
  let res;
  try {
    res = await fetch(path, options);
  } catch {
    throw new Error("Could not reach VetoProxy. Check your connection and try again.");
  }
  const data = await res.json().catch(() => null);
  if (!res.ok || !data) {
    throw new Error(data?.error || "Something went wrong on our side. Try again.");
  }
  return data;
}

const post = (path, body) =>
  call(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });

export const getHealth = () => call("/api/health");
export const compilePolicy = (raw_policy) => post("/api/compile-policy", { raw_policy });
export const runVote = (payload) => post("/api/vote", payload);
export const verifyChain = (chain) => post("/api/verify-chain", { chain });

/** Get the proposals from a sample, a ticker, a PDF or pasted text. */
export function getProposals({ type, ticker, file, text }) {
  if (type === "sample") return call("/api/sample");
  if (type === "ticker") return call(`/api/fetch-proxy?ticker=${encodeURIComponent(ticker)}`);
  if (type === "text") return post("/api/extract-proposals", { filing_text: text });
  const body = new FormData();
  body.append("file", file);
  return call("/api/extract-proposals", { method: "POST", body });
}
