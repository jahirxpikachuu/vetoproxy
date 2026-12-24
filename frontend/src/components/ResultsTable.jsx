const DECISION_CONFIG = {
  FOR:     { borderColor: 'border-l-green-500',  rowBg: '',                        pillClass: 'bg-green-500/15 text-green-400 border-green-500/30' },
  AGAINST: { borderColor: 'border-l-red-500',    rowBg: 'bg-red-500/[0.05]',       pillClass: 'bg-red-500/20 text-red-300 border-red-500/30' },
  FLAGGED: { borderColor: 'border-l-yellow-400', rowBg: 'bg-yellow-400/[0.04]',    pillClass: 'bg-yellow-400/15 text-yellow-300 border-yellow-400/30' },
}

const TYPE_LABELS = {
  executive_pay: 'Pay', board: 'Board', climate: 'Climate', esg: 'ESG', merger: 'Merger', auditor: 'Auditor', other: 'Other',
}

const CONFIDENCE = { HIGH: 'High', MEDIUM: 'Medium', REQUIRES_HUMAN_REVIEW: 'Needs a person' }

function DecisionPill({ decision }) {
  const cfg = DECISION_CONFIG[decision] || DECISION_CONFIG.FLAGGED
  return (
    <span className={`inline-block px-2.5 py-0.5 rounded-full text-[11px] font-bold font-mono tracking-wider border whitespace-nowrap ${cfg.pillClass}`}>
      {decision}
    </span>
  )
}

const th = 'px-3.5 py-2.5 text-left text-xs font-semibold text-gray-400 border-b border-gray-800 whitespace-nowrap'
const td = 'px-3.5 py-3.5 text-sm align-top border-b border-white/[0.06]'

export default function ResultsTable({ results, onDownloadCSV }) {
  const { votes, company, source, url, filed, partial } = results
  const count = (decision) => votes.filter((v) => v.decision === decision).length

  return (
    <div className="max-w-5xl">
      <div className="text-[11px] tracking-[0.12em] uppercase text-green-500 mb-2.5">Step 3 of 3</div>
      <div className="flex items-end gap-4 mb-5 flex-wrap">
        <div className="flex-1 min-w-[240px]">
          <h1 className="text-[22px] font-bold text-gray-50 tracking-tight">{company}</h1>
          <p className="text-sm text-gray-400 mt-1">
            {url ? <a className="text-indigo-400 underline" href={url} target="_blank" rel="noopener noreferrer">{source}, filed {filed}</a> : source}
          </p>
        </div>
        <div className="flex items-center gap-4 bg-gray-900 border border-gray-800 rounded-md px-4 py-2.5 text-xs text-gray-400">
          <span><b className="text-sm text-green-400">{count('FOR')}</b> for</span>
          <span><b className="text-sm text-red-300">{count('AGAINST')}</b> against</span>
          <span><b className="text-sm text-yellow-300">{count('FLAGGED')}</b> to review</span>
        </div>
        <button onClick={onDownloadCSV} className="text-sm font-semibold text-gray-300 border border-gray-700 rounded px-4 py-2.5 hover:border-indigo-500 hover:text-indigo-300">
          Download CSV
        </button>
      </div>

      {partial && (
        <p role="note" className="mb-4 bg-yellow-400/[0.08] border border-yellow-400/30 rounded-md px-4 py-3 text-sm text-yellow-300 leading-relaxed">
          This filing is too long for the free AI to read in full, so some items may be missing. Compare the list with the{' '}
          {url ? <a className="underline" href={url} target="_blank" rel="noopener noreferrer">original filing</a> : 'original filing'} before you rely on it.
        </p>
      )}

      <div className="bg-gray-900 border border-gray-800 rounded-lg overflow-x-auto" tabIndex={0} role="region" aria-label="Voting decisions">
        <table className="w-full border-collapse min-w-[760px]">
          <thead>
            <tr className="bg-black/30">
              {['Proposal', 'Type', 'Decision', 'Why', 'Your rule', 'Confidence'].map((label) => <th key={label} className={th}>{label}</th>)}
            </tr>
          </thead>
          <tbody>
            {votes.map((vote) => {
              const cfg = DECISION_CONFIG[vote.decision] || DECISION_CONFIG.FLAGGED
              return (
                <tr key={vote.id} className={cfg.rowBg}>
                  <td className={`${td} border-l-[3px] ${cfg.borderColor} w-[26%]`}>
                    <div className="font-medium text-gray-50 leading-snug">{vote.label}</div>
                    {vote.description && <div className="text-xs text-gray-400 mt-1 leading-relaxed">{vote.description}</div>}
                  </td>
                  <td className={`${td} text-gray-400`}>{TYPE_LABELS[vote.type] || vote.type}</td>
                  <td className={td}><DecisionPill decision={vote.decision} /></td>
                  <td className={`${td} text-gray-300 w-[24%]`}>{vote.fact}</td>
                  <td className={`${td} text-indigo-300 w-[22%]`}>{vote.rule}</td>
                  <td className={`${td} text-gray-400`}>{CONFIDENCE[vote.confidence] || vote.confidence}</td>
                </tr>
              )
            })}
          </tbody>
        </table>
      </div>
      <p className="mt-3 text-xs text-gray-400">These are suggestions from your rules. VetoProxy does not send votes to anyone.</p>
    </div>
  )
}
