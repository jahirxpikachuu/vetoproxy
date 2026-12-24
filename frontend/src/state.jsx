import { createContext, useContext, useEffect, useState } from "react";

const AppStateContext = createContext(null);
const CHAIN_KEY = "vetoproxy-chain";

function savedChain() {
  try {
    const chain = JSON.parse(localStorage.getItem(CHAIN_KEY));
    return Array.isArray(chain) ? chain : [];
  } catch {
    return [];
  }
}

export function AppStateProvider({ children }) {
  const [currentPolicy, setPolicy] = useState(null);
  const [currentResults, setResults] = useState(null);
  // The audit ledger belongs to this browser. The server keeps no copy.
  const [chain, setChain] = useState(savedChain);

  useEffect(() => {
    try {
      localStorage.setItem(CHAIN_KEY, JSON.stringify(chain));
    } catch {
      // Private windows may refuse storage. The ledger then lasts until the tab closes.
    }
  }, [chain]);

  return (
    <AppStateContext.Provider value={{ currentPolicy, setPolicy, currentResults, setResults, chain, setChain }}>
      {children}
    </AppStateContext.Provider>
  );
}

export const useAppState = () => useContext(AppStateContext);
