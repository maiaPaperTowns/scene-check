"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { ArrowRight, ArrowUpRight, FileText, Search, ShieldAlert, Users, ClipboardCheck, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { useToast } from "@/components/ui/toast";
import { createProduction, useDemoScreenplay } from "@/lib/api";
import { TopNav } from "@/components/scenecheck/top-nav";

const FLOW = [
  {
    label: "Screenplay",
    icon: FileText,
    gradient: "linear-gradient(135deg, #ffd6e4 0%, #d9c4f7 55%, #c3e2f5 100%)",
  },
  {
    label: "Scene Analysis",
    icon: ClipboardCheck,
    gradient: "linear-gradient(135deg, #ffedad 0%, #ffc79a 100%)",
  },
  {
    label: "Production Research",
    icon: Search,
    gradient: "linear-gradient(135deg, #c3e2f5 0%, #c9b6ee 100%)",
  },
  {
    label: "Risk Check",
    icon: ShieldAlert,
    gradient: "linear-gradient(135deg, #ffc79a 0%, #ffb4c6 100%)",
  },
  {
    label: "Human Review",
    icon: Users,
    gradient: "linear-gradient(135deg, #c3ecd6 0%, #c3e2f5 100%)",
  },
  {
    label: "Production Plan",
    icon: FileText,
    gradient: "linear-gradient(135deg, #d9c4f7 0%, #ffd6e4 100%)",
  },
];

export default function LandingPage() {
  const router = useRouter();
  const toast = useToast();
  const [demoLoading, setDemoLoading] = useState(false);

  async function runDemo() {
    setDemoLoading(true);
    try {
      const production = await createProduction({
        title: "The Last Delivery (Demo)",
        city: "Chicago",
        production_type: "Short Film",
      });
      await useDemoScreenplay(production.id);
      toast.push("Demo screenplay loaded.", "success");
      router.push(`/productions/${production.id}/analysis`);
    } catch {
      toast.push("Couldn't load the demo screenplay. Is the backend running?", "error");
      setDemoLoading(false);
    }
  }

  return (
    <div className="min-h-screen">
      <TopNav />

      <main>
        <section className="mx-auto max-w-4xl px-6 pb-14 pt-16 text-center sm:pt-24">
          <p className="label-eyebrow">Human-centered agentic pre-production</p>
          <h1 className="mt-4 font-display text-4xl font-extrabold leading-[1.08] text-ink-950 sm:text-6xl">
            Turn your screenplay into a production-ready plan.
          </h1>
          <p className="mx-auto mt-6 max-w-2xl text-lg text-ink-600">
            SceneCheck uses agentic AI to uncover the cast, locations, props,
            constraints, risks, and production decisions hiding inside your
            screenplay.
          </p>

          <div className="mt-9 flex flex-col items-center justify-center gap-3 sm:flex-row">
            <Button size="lg" onClick={() => router.push("/productions/new")}>
              Analyze a Screenplay
              <ArrowRight className="h-4 w-4" />
            </Button>
            <Button size="lg" variant="outline" onClick={runDemo} disabled={demoLoading}>
              {demoLoading ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
              Try Demo Screenplay
            </Button>
          </div>
          <p className="mt-4 text-sm text-ink-400">AI recommends. You decide.</p>
        </section>

        <section className="mx-auto max-w-5xl px-6 pb-16">
          <p className="label-eyebrow mb-1 text-center">How it works</p>
          <p className="mb-4 text-center text-sm text-ink-500">
            Every step below happens in one run -- click any tile to start.
          </p>
          <div className="grid grid-cols-2 gap-4 sm:grid-cols-3">
            {FLOW.map((step) => (
              <Link
                key={step.label}
                href="/productions/new"
                className="group relative flex h-40 flex-col justify-between overflow-hidden rounded-3xl border border-white/60 p-4 shadow-glass transition-transform duration-200 hover:-translate-y-0.5 sm:h-48 sm:p-5"
                style={{ backgroundImage: step.gradient }}
              >
                <span className="flex h-9 w-9 items-center justify-center rounded-full bg-white/80 shadow-card backdrop-blur">
                  <step.icon className="h-4 w-4 text-ink-800" />
                </span>
                <div className="flex items-end justify-between">
                  <span className="font-display text-base font-bold text-ink-950 sm:text-lg">
                    {step.label}
                  </span>
                  <span className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-white/80 text-ink-800 shadow-card">
                    <ArrowUpRight className="h-3.5 w-3.5" />
                  </span>
                </div>
              </Link>
            ))}
          </div>
        </section>

        <section className="mx-auto max-w-5xl px-6 pb-20">
          <div className="grid gap-4 sm:grid-cols-3">
            <div className="surface p-6">
              <p className="label-eyebrow">AI detects, AI reasons</p>
              <p className="mt-2 text-sm text-ink-600">
                Every scene is analyzed for cast, props, wardrobe, vehicles,
                animals, equipment, and environment -- extracted from your
                actual screenplay text, not guessed.
              </p>
            </div>
            <div className="surface p-6">
              <p className="label-eyebrow">AI researches, AI recommends</p>
              <p className="mt-2 text-sm text-ink-600">
                SceneCheck runs real external research via Parallel Search for
                scenes that need it -- permits, safety guidance, and location
                restrictions -- and cites its sources.
              </p>
            </div>
            <div className="surface p-6">
              <p className="label-eyebrow">Human decides</p>
              <p className="mt-2 text-sm text-ink-600">
                Every recommendation is Approve / Modify / Reject / Why --
                nothing enters your production plan without your explicit
                decision.
              </p>
            </div>
          </div>
        </section>
      </main>
    </div>
  );
}
