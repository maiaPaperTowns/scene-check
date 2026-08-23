import Link from "next/link";

export function TopNav({
  productionTitle,
  productionId,
}: {
  productionTitle?: string;
  productionId?: string;
}) {
  return (
    <div className="sticky top-0 z-40 px-4 pt-4 sm:px-6">
      <header className="mx-auto flex max-w-6xl items-center justify-between gap-3 rounded-full border border-white/60 bg-white/80 px-4 py-2.5 shadow-glass backdrop-blur-xl">
        <Link href="/" className="flex shrink-0 items-center gap-2">
          <span className="brand-orb h-7 w-7 rounded-full shadow-card" aria-hidden="true" />
          <span className="font-display text-lg font-bold text-ink-950">SceneCheck</span>
        </Link>
        {productionTitle && (
          <nav className="hidden min-w-0 flex-1 items-center justify-center gap-2 text-sm text-ink-500 sm:flex">
            <Link
              href={`/productions/${productionId}`}
              className="truncate rounded-full px-3 py-1 hover:bg-ink-50 hover:text-ink-900"
            >
              {productionTitle}
            </Link>
            <span className="text-ink-200">/</span>
            <Link
              href={`/productions/${productionId}/plan`}
              className="rounded-full px-3 py-1 hover:bg-ink-50 hover:text-ink-900"
            >
              Final Plan
            </Link>
          </nav>
        )}
        <span className="hidden shrink-0 rounded-full bg-ink-50 px-3 py-1 text-xs font-mono text-ink-400 sm:inline-block">
          AI recommends. You decide.
        </span>
      </header>
    </div>
  );
}
