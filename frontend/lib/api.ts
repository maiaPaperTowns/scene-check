import type {
  AgentRun,
  FinalPlan,
  Production,
  ProductionDetail,
  ProductionType,
  Recommendation,
  RecommendationStatus,
  Scene,
} from "./types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    ...init,
    headers: {
      ...(init?.body && !(init.body instanceof FormData)
        ? { "Content-Type": "application/json" }
        : {}),
      ...init?.headers,
    },
    cache: "no-store",
  });
  if (!res.ok) {
    let detail = res.statusText;
    try {
      const body = await res.json();
      detail = body.detail || JSON.stringify(body);
    } catch {
      // ignore
    }
    throw new ApiError(res.status, detail);
  }
  if (res.status === 204) return undefined as T;
  return res.json();
}

export function getApiBase(): string {
  return API_BASE;
}

export function health() {
  return request<{
    status: string;
    gemini_configured: boolean;
    parallel_configured: boolean;
    firestore_configured: boolean;
    dev_use_fixtures: boolean;
  }>("/api/health");
}

export function createProduction(payload: {
  title: string;
  city?: string;
  production_type: ProductionType;
  production_type_other?: string;
}) {
  return request<Production>("/api/productions", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export async function uploadScreenplay(productionId: string, file: File) {
  const form = new FormData();
  form.append("file", file);
  return request<Production>(`/api/productions/${productionId}/screenplay`, {
    method: "POST",
    body: form,
  });
}

export function useDemoScreenplay(productionId: string) {
  return request<Production>(`/api/productions/${productionId}/screenplay/demo`, {
    method: "POST",
  });
}

export function startAnalysis(productionId: string) {
  return request<{ status: string }>(`/api/productions/${productionId}/analyze`, {
    method: "POST",
  });
}

export function getProductionDetail(productionId: string) {
  return request<ProductionDetail>(`/api/productions/${productionId}`);
}

export function getAnalysisStatus(productionId: string) {
  return request<{ analysis_status: string; run: AgentRun | null }>(
    `/api/productions/${productionId}/analysis-status`
  );
}

export function getScenes(productionId: string) {
  return request<Scene[]>(`/api/productions/${productionId}/scenes`);
}

export function getScene(productionId: string, sceneId: string) {
  return request<Scene>(`/api/productions/${productionId}/scenes/${sceneId}`);
}

export function patchRecommendation(
  productionId: string,
  recommendationId: string,
  payload: {
    status: RecommendationStatus;
    human_comment?: string;
    final_decision?: string;
  }
) {
  return request<{ recommendation: Recommendation; readiness: { score: number } }>(
    `/api/productions/${productionId}/recommendations/${recommendationId}`,
    { method: "PATCH", body: JSON.stringify(payload) }
  );
}

export function getFinalPlan(productionId: string) {
  return request<FinalPlan>(`/api/productions/${productionId}/plan`);
}

export function eventsUrl(productionId: string) {
  return `${API_BASE}/api/productions/${productionId}/events`;
}
