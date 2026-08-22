import Link from "next/link";
import { Clapperboard } from "lucide-react";

export function TopNav({
  productionTitle,
  productionId,
}: {
  productionTitle?: string;
  productionId?: string;
}) {
  return (
    <header className="border-b border-ink-100 bg-paper/90 backdrop-blur">
      <div className="mx-auto flex max-w-6xl items-center justify-between px-4 py-3 sm:px-6">
        <Link href="/" className="flex items-center gap-2">
          <Clapperboard className="h-5 w-5 text-ink-900" />
          <span className="font-display text-lg text-ink-950">SceneCheck</span>
        </Link>
        {productionTitle && (
          <nav className="hidden items-center gap-4 text-sm text-ink-500 sm:flex">
            <Link href={`/productions/${productionId}`} className="hover:text-ink-900">
              {productionTitle}
            </Link>
            <span className="text-ink-200">/</span>
            <Link href={`/productions/${productionId}/plan`} className="hover:text-ink-900">
              Final Plan
            </Link>
          </nav>
        )}
        <span className="text-xs font-mono text-ink-400">AI recommends. You decide.</span>
      </div>
    </header>
  );
}
