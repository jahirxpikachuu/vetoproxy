import { useState } from 'react'

const TYPE_BADGE = {
  executive_pay: { className: 'bg-indigo-500/15 text-indigo-400', label: 'Exec Pay' },
  compensation:  { className: 'bg-indigo-500/15 text-indigo-400', label: 'Compensation' },
  board:         { className: 'bg-blue-500/15 text-blue-400',     label: 'Board' },
  esg:           { className: 'bg-green-500/15 text-green-400',   label: 'ESG' },
  climate:       { className: 'bg-green-500/15 text-green-400',   label: 'Climate' },
  auditor:       { className: 'bg-gray-500/15 text-gray-400',     label: 'Auditor' },
  general:       { className: 'bg-gray-500/15 text-gray-400',     label: 'General' },
  other:         { className: 'bg-gray-500/15 text-gray-400',     label: 'Other' },
  merger:        { className: 'bg-red-500/15 text-red-400',       label: 'Merger' },
}

const EXAMPLE = `Vote against executive pay raises above 10%.
Vote against board members serving on more than 4 boards.
Support shareholder proposals related to climate disclosure.`

function PulseDot() {
  return (
    <span className="inline-flex gap-1 items-center mr-2">
      {[0, 150, 300].map((delay) => (
        <span
          key={delay}
          className="w-1.5 h-1.5 rounded-full bg-white/80 inline-block animate-pulse"
          style={{ animationDelay: `${delay}ms` }}
        />
      ))}
    </span>
  )
}

function TypeBadge({ type }) {
  const cfg = TYPE_BADGE[type] || TYPE_BADGE.other
  return (
    <span className={`text-[11px] font-mono font-medium tracking-wider uppercase px-2 py-0.5 rounded shrink-0 ${cfg.className}`}>
      {cfg.label}
    </span>
  )
}

function RuleCard({ rule, index }) {
  return (
    <div
      className="bg-gray-900 border border-gray-800 rounded-lg p-4 flex items-start gap-3.5 animate-[fadein_350ms_ease_both]"
      style={{ animationDelay: `${index * 60}ms` }}
    >
      <span className="text-green-500 text-base leading-none mt-0.5 shrink-0 font-bold">✓</span>
      <div className="flex-1 min-w-0">
        <div className="text-gray-50 text-sm font-medium leading-relaxed mb-1.5">
          {rule.original || rule.condition}
        </div>
        <div className="font-mono text-xs text-gray-400 bg-white/[0.03] border border-white/[0.05] rounded px-2 py-1 inline-block tracking-wide">
          vote {rule.action}{rule.threshold != null ? ` if ${rule.operator || 'above'} ${rule.threshold}` : ''}
        </div>
      </div>
      <div className="pt-0.5">
        <TypeBadge type={rule.type} />
      </div>
    </div>
  )
}

export default function PolicyForm({ onCompile, policy, isLoading, onContinue }) {
  const [text, setText] = useState(policy?.raw_input ?? '')
  const compiledRules = policy?.rules

  function handleCompile() {
    if (!text.trim() || isLoading) return
    onCompile(text)
  }

  const ruleCount = compiledRules?.length ?? 0
  const showRules = !!compiledRules && !isLoading

  const statusDot = isLoading
    ? 'bg-yellow-400 shadow-[0_0_6px_#eab30888]'
    : compiledRules
    ? 'bg-green-500 shadow-[0_0_6px_#22c55e88]'
    : 'bg-gray-700'

  return (
    <div className="max-w-2xl font-mono">
      {/* Header */}
      <div className="mb-7">
        <div className="text-[11px] tracking-[0.12em] uppercase text-indigo-500 mb-2.5">
          Step 1 of 3
        </div>
        <h1 className="font-['Anta',sans-serif] text-[28px] font-normal text-gray-50 tracking-wide leading-tight mb-2.5">
          Governance Policy
        </h1>
        <p className="text-gray-400 text-sm leading-relaxed max-w-lg">
          Write how you want to vote, in plain English, one rule per line. VetoProxy
          turns it into rules and applies them to every item on a company's ballot.
        </p>
      </div>

      {/* Editor card */}
      <div className="bg-gray-900 border border-gray-800 rounded-lg overflow-hidden mb-4">
        <div className="px-4 py-2.5 border-b border-gray-800 flex items-center gap-2 bg-black/20">
          <span className="text-[11px] text-gray-400 tracking-wider">Your rules</span>
          <span className={`ml-auto w-1.5 h-1.5 rounded-full transition-all duration-300 ${statusDot}`} />
        </div>
        <textarea
          rows={9}
          disabled={isLoading}
          placeholder={EXAMPLE}
          aria-label="Your voting rules"
          maxLength={4000}
          value={text}
          onChange={(e) => setText(e.target.value)}
          className="w-full bg-transparent border-none border-b border-gray-800 text-gray-50 font-sans text-sm leading-[1.7] px-5 py-4 resize-y transition-colors duration-150 focus:outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-500/15 placeholder-gray-500 disabled:opacity-50 disabled:cursor-not-allowed"
        />
        <div className="px-4 py-2 flex items-center justify-between">
          <button type="button" onClick={() => setText(EXAMPLE)} disabled={isLoading} className="text-xs text-indigo-400 hover:text-indigo-300 py-2">
            Use the example rules
          </button>
          <span className={`text-[11px] ${text.length > 0 ? 'text-gray-400' : 'text-gray-500'}`}>
            {text.length} chars
          </span>
        </div>
      </div>

      {/* Compile button */}
      <button
        disabled={isLoading || !text.trim()}
        onClick={handleCompile}
        className={`w-full py-3.5 rounded font-bold text-sm flex items-center justify-center tracking-wide mb-7 transition-all duration-150 active:translate-y-px ${
          isLoading || !text.trim()
            ? 'bg-gray-800 text-gray-400 cursor-not-allowed'
            : 'bg-indigo-500 hover:bg-indigo-600 text-white cursor-pointer'
        }`}
      >
        {isLoading ? <><PulseDot />Compiling…</> : 'Compile policy'}
      </button>

      {/* Success banner + rules */}
      {showRules && (
        <div className="animate-[fadein_400ms_ease_both]">
          <div className="bg-green-500/[0.08] border border-green-500/25 rounded-md px-4 py-3 flex items-center gap-2.5 mb-4">
            <span className="text-green-500 text-base font-bold">✓</span>
            <span className="text-green-400 text-sm font-semibold">
              Policy ready:{' '}
              <span className="text-gray-50">{ruleCount} rule{ruleCount !== 1 ? 's' : ''}</span>
            </span>
          </div>
          <div className="flex flex-col gap-2">
            {compiledRules.map((rule, i) => (
              <RuleCard key={i} rule={rule} index={i} />
            ))}
          </div>
          {policy.skipped?.length > 0 && (
            <div className="mt-3 bg-yellow-400/[0.08] border border-yellow-400/30 rounded-md px-4 py-3 text-sm text-yellow-300">
              Not understood, so not used: {policy.skipped.join(' ')}
            </div>
          )}
          {policy.engine === 'built-in' && (
            <p className="mt-3 text-xs text-gray-400 leading-relaxed">
              Read by the built-in reader, because the AI is off or busy. It handles direct sentences like the example.
            </p>
          )}
          <button onClick={onContinue} className="w-full mt-5 py-3.5 rounded font-bold text-sm bg-indigo-500 hover:bg-indigo-600 text-white">
            Choose a ballot
          </button>
        </div>
      )}
    </div>
  )
}
