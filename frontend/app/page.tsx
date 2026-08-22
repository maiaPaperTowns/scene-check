"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { ArrowRight, FileText, Search, ShieldAlert, Users, ClipboardCheck, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { useToast } from "@/components/ui/toast";
import { createProduction, useDemoScreenplay } from "@/lib/api";
import { TopNav } from "@/components/scenecheck/top-nav";

const FLOW = [
  { label: "Screenplay", icon: FileText },
  { label: "Scene Analysis", icon: ClipboardCheck },
  { label: "Production Research", icon: Search },
  { label: "Risk Check", icon: ShieldAlert },
  { label: "Human Review", icon: Users },
  { label: "Production Plan", icon: FileText },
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
        <section className="mx-auto max-w-4xl px-6 pb-16 pt-20 text-center sm:pt-28">
          <p className="label-eyebrow">Human-centered agentic pre-production</p>
          <h1 className="mt-4 font-display text-4xl leading-[1.1] text-ink-950 sm:text-6xl">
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

        <section className="border-y border-ink-100 bg-paper-dim py-10">
          <div className="mx-auto max-w-5xl px-6">
            <div className="flex flex-wrap items-center justify-center gap-x-2 gap-y-4">
              {FLOW.map((step, i) => (
                <div key={step.label} className="flex items-center gap-2">
                  <div className="flex flex-col items-center gap-1.5 text-center">
                    <div className="flex h-10 w-10 items-center justify-center rounded-full border border-ink-200 bg-white">
                      <step.icon className="h-4 w-4 text-ink-700" />
                    </div>
                    <span className="max-w-[6.5rem] text-xs text-ink-600">{step.label}</span>
                  </div>
                  {i < FLOW.length - 1 && (
                    <ArrowRight className="h-4 w-4 shrink-0 text-ink-300" />
                  )}
                </div>
              ))}
            </div>
          </div>
        </section>

        <section className="mx-auto max-w-5xl px-6 py-16">
          <div className="grid gap-8 sm:grid-cols-3">
            <div>
              <p className="label-eyebrow">AI detects, AI reasons</p>
              <p className="mt-2 text-sm text-ink-600">
                Every scene is analyzed for cast, props, wardrobe, vehicles,
                animals, equipment, and environment -- extracted from your
                actual screenplay text, not guessed.
              </p>
            </div>
            <div>
              <p className="label-eyebrow">AI researches, AI recommends</p>
              <p className="mt-2 text-sm text-ink-600">
                SceneCheck runs real external research via Parallel Search for
                scenes that need it -- permits, safety guidance, and location
                restrictions -- and cites its sources.
              </p>
            </div>
            <div>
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
