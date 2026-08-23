"use client";

import { useRef, useState } from "react";
import { useRouter } from "next/navigation";
import { UploadCloud, FileText, Loader2 } from "lucide-react";
import { Button } from "@/components/ui/button";
import { useToast } from "@/components/ui/toast";
import { TopNav } from "@/components/scenecheck/top-nav";
import { createProduction, uploadScreenplay, useDemoScreenplay } from "@/lib/api";
import { ApiError } from "@/lib/api";
import type { ProductionType } from "@/lib/types";

const PRODUCTION_TYPES: ProductionType[] = [
  "Short Film",
  "Feature",
  "Documentary",
  "Student Film",
  "Commercial",
  "Other",
];

export default function NewProductionPage() {
  const router = useRouter();
  const toast = useToast();
  const fileInputRef = useRef<HTMLInputElement>(null);

  const [title, setTitle] = useState("");
  const [city, setCity] = useState("");
  const [productionType, setProductionType] = useState<ProductionType>("Short Film");
  const [productionTypeOther, setProductionTypeOther] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [dragActive, setDragActive] = useState(false);
  const [submitting, setSubmitting] = useState(false);

  const isOther = productionType === "Other";
  const canSubmit =
    title.trim().length > 0 && (!isOther || productionTypeOther.trim().length > 0) && !submitting;

  async function handleSubmit(useDemo: boolean) {
    if (!title.trim()) {
      toast.push("Give your production a title first.", "error");
      return;
    }
    if (isOther && !productionTypeOther.trim()) {
      toast.push("Tell us what kind of production this is.", "error");
      return;
    }
    if (!useDemo && !file) {
      toast.push("Upload a screenplay, or choose Use Demo Screenplay.", "error");
      return;
    }
    setSubmitting(true);
    try {
      const production = await createProduction({
        title: title.trim(),
        city: city.trim() || undefined,
        production_type: productionType,
        production_type_other: isOther ? productionTypeOther.trim() : undefined,
      });

      if (useDemo) {
        await useDemoScreenplay(production.id);
      } else if (file) {
        await uploadScreenplay(production.id, file);
      }

      toast.push("Screenplay received. Starting analysis...", "success");
      router.push(`/productions/${production.id}/analysis`);
    } catch (err) {
      const message = err instanceof ApiError ? err.message : "Something went wrong.";
      toast.push(message, "error");
      setSubmitting(false);
    }
  }

  function onFileSelected(f: File | null) {
    if (!f) return;
    const okExt = /\.(txt|fountain|pdf)$/i.test(f.name);
    if (!okExt) {
      toast.push("SceneCheck's MVP supports .txt, .fountain, and .pdf screenplays.", "error");
      return;
    }
    if (f.size > 8 * 1024 * 1024) {
      toast.push("File exceeds the 8MB limit.", "error");
      return;
    }
    setFile(f);
  }

  return (
    <div className="min-h-screen">
      <TopNav />
      <main className="mx-auto max-w-2xl px-6 py-12">
        <p className="label-eyebrow">Step 1 of 2</p>
        <h1 className="mt-2 font-display text-3xl font-extrabold text-ink-950">Create your production</h1>
        <p className="mt-2 text-ink-600">
          Tell SceneCheck a little about the shoot, then upload your
          screenplay -- or use the included demo screenplay.
        </p>

        <div className="surface mt-8 flex flex-col gap-5 p-6">
          <div>
            <label htmlFor="title" className="block text-sm font-medium text-ink-800">
              Production title
            </label>
            <input
              id="title"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="e.g. The Last Delivery"
              className="mt-1.5 w-full rounded-2xl border border-ink-200 px-3 py-2 text-sm focus:border-amber-400"
            />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label htmlFor="city" className="block text-sm font-medium text-ink-800">
                Location / city <span className="font-normal text-ink-400">(optional)</span>
              </label>
              <input
                id="city"
                value={city}
                onChange={(e) => setCity(e.target.value)}
                placeholder="e.g. Chicago"
                className="mt-1.5 w-full rounded-2xl border border-ink-200 px-3 py-2 text-sm focus:border-amber-400"
              />
            </div>
            <div>
              <label htmlFor="type" className="block text-sm font-medium text-ink-800">
                Production type
              </label>
              <select
                id="type"
                value={productionType}
                onChange={(e) => setProductionType(e.target.value as ProductionType)}
                className="mt-1.5 w-full rounded-2xl border border-ink-200 bg-white px-3 py-2 text-sm focus:border-amber-400"
              >
                {PRODUCTION_TYPES.map((t) => (
                  <option key={t} value={t}>
                    {t}
                  </option>
                ))}
              </select>
              {isOther && (
                <input
                  value={productionTypeOther}
                  onChange={(e) => setProductionTypeOther(e.target.value)}
                  placeholder="e.g. Music Video"
                  aria-label="Describe the production type"
                  autoFocus
                  className="mt-1.5 w-full rounded-2xl border border-ink-200 px-3 py-2 text-sm focus:border-amber-400"
                />
              )}
            </div>
          </div>

          <div>
            <label className="block text-sm font-medium text-ink-800">Screenplay</label>
            <div
              onDragOver={(e) => {
                e.preventDefault();
                setDragActive(true);
              }}
              onDragLeave={() => setDragActive(false)}
              onDrop={(e) => {
                e.preventDefault();
                setDragActive(false);
                onFileSelected(e.dataTransfer.files?.[0] ?? null);
              }}
              onClick={() => fileInputRef.current?.click()}
              role="button"
              tabIndex={0}
              onKeyDown={(e) => e.key === "Enter" && fileInputRef.current?.click()}
              className={`mt-1.5 flex cursor-pointer flex-col items-center gap-2 rounded-3xl border-2 border-dashed p-8 text-center transition-colors ${
                dragActive ? "border-amber-400 bg-amber-50" : "border-ink-200 hover:border-ink-400"
              }`}
            >
              {file ? (
                <>
                  <FileText className="h-6 w-6 text-amber-600" />
                  <p className="text-sm font-medium text-ink-800">{file.name}</p>
                  <p className="text-xs text-ink-400">{(file.size / 1024).toFixed(0)} KB</p>
                </>
              ) : (
                <>
                  <UploadCloud className="h-6 w-6 text-ink-400" />
                  <p className="text-sm text-ink-600">
                    Drag & drop, or click to choose a file
                  </p>
                  <p className="text-xs text-ink-400">.txt, .fountain, or text-based .pdf -- up to 8MB</p>
                </>
              )}
            </div>
            <input
              ref={fileInputRef}
              type="file"
              accept=".txt,.fountain,.pdf"
              className="hidden"
              onChange={(e) => onFileSelected(e.target.files?.[0] ?? null)}
            />
          </div>

          <div className="flex flex-col gap-2 border-t border-ink-100 pt-5 sm:flex-row sm:justify-between">
            <Button variant="ghost" onClick={() => handleSubmit(true)} disabled={submitting || !title.trim()}>
              {submitting ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
              Use Demo Screenplay instead
            </Button>
            <Button onClick={() => handleSubmit(false)} disabled={!canSubmit || !file}>
              {submitting ? <Loader2 className="h-4 w-4 animate-spin" /> : null}
              Upload & Analyze
            </Button>
          </div>
        </div>
      </main>
    </div>
  );
}
