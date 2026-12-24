import { useEffect, useState } from 'react'
import { NavLink } from 'react-router-dom'
import { getHealth } from '../api'

const NAV_ITEMS = [
  {
    to: '/policy',
    label: 'Policy',
    icon: (
      <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
        <rect x="2" y="2" width="8" height="1.5" rx="0.75" fill="currentColor" opacity="0.6"/>
        <rect x="2" y="5.25" width="12" height="1.5" rx="0.75" fill="currentColor"/>
        <rect x="2" y="8.5" width="12" height="1.5" rx="0.75" fill="currentColor"/>
        <rect x="2" y="11.75" width="8" height="1.5" rx="0.75" fill="currentColor" opacity="0.6"/>
      </svg>
    ),
  },
  {
    to: '/upload',
    label: 'Upload',
    icon: (
      <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
        <path d="M8 2L8 10M8 2L5 5M8 2L11 5" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round"/>
        <path d="M2 11V13C2 13.5523 2.44772 14 3 14H13C13.5523 14 14 13.5523 14 13V11" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round"/>
      </svg>
    ),
  },
  {
    to: '/results',
    label: 'Results',
    icon: (
      <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
        <rect x="2" y="9" width="3" height="5" rx="0.5" fill="currentColor" opacity="0.5"/>
        <rect x="6.5" y="6" width="3" height="8" rx="0.5" fill="currentColor" opacity="0.75"/>
        <rect x="11" y="2" width="3" height="12" rx="0.5" fill="currentColor"/>
      </svg>
    ),
  },
  {
    to: '/audit',
    label: 'Audit',
    icon: (
      <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
        <path d="M2 4C2 3.44772 2.44772 3 3 3H13C13.5523 3 14 3.44772 14 4V5.5C14 6.05228 13.5523 6.5 13 6.5H3C2.44772 6.5 2 6.05228 2 5.5V4Z" stroke="currentColor" strokeWidth="1.25"/>
        <path d="M4 6.5V13M12 6.5V13" stroke="currentColor" strokeWidth="1.25" strokeLinecap="round"/>
        <path d="M2 9.5H14" stroke="currentColor" strokeWidth="1.25"/>
        <path d="M2 13H14" stroke="currentColor" strokeWidth="1.25"/>
      </svg>
    ),
  },
]

const STATUS = {
  checking: ['bg-gray-500', 'Checking…'],
  ai: ['bg-green-500', 'AI reader on'],
  basic: ['bg-yellow-400', 'Sample mode, AI off'],
  offline: ['bg-red-500', 'Server offline'],
}

export default function Sidebar() {
  const [status, setStatus] = useState('checking')
  useEffect(() => {
    getHealth().then((h) => setStatus(h.ai ? 'ai' : 'basic')).catch(() => setStatus('offline'))
  }, [])
  const [dot, label] = STATUS[status]

  return (
    <aside className="sticky md:fixed top-0 left-0 w-full md:w-60 md:h-screen bg-[#070d1a] border-b md:border-b-0 md:border-r border-white/[0.06] flex flex-col z-[100] md:overflow-y-auto font-mono">
      {/* Logo */}
      <div className="px-4 pt-3 md:px-6 md:pt-7 md:pb-5 md:border-b border-white/[0.06] md:mb-2 flex items-center justify-between md:block">
        <span className="hidden md:inline-block text-[10px] font-medium tracking-[0.12em] uppercase text-indigo-500 bg-indigo-500/10 px-2 py-0.5 rounded mb-2.5">
          INSTITUTIONAL
        </span>
        <span className="block font-['Anta',sans-serif] text-2xl text-indigo-500 tracking-wide leading-snug">
          VetoProxy
        </span>
        <span className="hidden md:block text-[11px] text-gray-500 italic leading-relaxed mt-2 pt-2 border-t border-white/[0.04]">
          Investment decisions<br />governed by you
        </span>
      </div>

      {/* Nav */}
      <nav aria-label="Steps" className="md:flex-1 px-2 md:px-3 py-2 flex md:block overflow-x-auto">
        <div className="hidden md:block text-[10px] font-medium tracking-[0.12em] uppercase text-gray-500 px-3 pt-2 pb-1 mb-1">
          Navigation
        </div>
        {NAV_ITEMS.map((item) => (
          <NavLink
            key={item.to}
            to={item.to}
            className={({ isActive }) =>
              `flex flex-1 md:flex-none items-center justify-center md:justify-start gap-2 px-2 md:px-3 py-3 md:py-2.5 rounded-md mb-0.5 no-underline text-[13px] transition-all duration-150 border-l-0 md:border-l-[3px] ${
                isActive
                  ? 'font-semibold text-gray-50 bg-indigo-500/10 border-indigo-500'
                  : 'font-normal text-gray-400 hover:text-gray-200 bg-transparent border-transparent'
              }`
            }
          >
            <span className="hidden sm:block opacity-85 shrink-0">{item.icon}</span>
            {item.label}
          </NavLink>
        ))}
      </nav>

      {/* Footer */}
      <div className="hidden md:block px-6 py-4 border-t border-white/[0.06]">
        <div className="flex items-center gap-2 text-[11px] text-gray-400" role="status">
          <div className={`w-1.5 h-1.5 rounded-full shrink-0 ${dot}`} />
          <span>{label}</span>
        </div>
        <a className="block mt-2 text-[11px] text-gray-500" href="https://github.com/jahirxpikachuu/vetoproxy">Code on GitHub</a>
      </div>
    </aside>
  )
}
