export default function ErrorBanner({ children }) {
  if (!children) return null;
  return (
    <div role="alert" className="max-w-2xl bg-red-500/[0.08] border border-red-500/30 rounded-lg px-4 py-3.5 mb-6 text-red-300 text-sm">
      {children}
    </div>
  );
}
