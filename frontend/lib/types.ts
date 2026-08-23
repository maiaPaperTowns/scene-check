// Mirrors backend/app/models/schemas.py. Kept in sync by hand -- if you add
// a field on the backend, add it here too.

export type ProductionType =
  | "Short Film"
  | "Feature"
  | "Documentary"
  | "Student Film"
  | "Commercial"
  | "Other";

export type InteriorExterior = "INT" | "EXT" | "INT/EXT";
export type TimeOfDay = "DAY" | "NIGHT" | "DAWN" | "DUSK" | "CONTINUOUS" | "UNKNOWN";
export type RiskLevel = "LOW" | "MEDIUM" | "HIGH" | "CRITICAL";
export type RiskCategory =
  | "SAFETY"
  | "LOGISTICS"
  | "SCHEDULING"
  | "LOCATION"
  | "ACCESSIBILITY"
  | "UNCERTAINTY";
export type ConfidenceLevel = "Low" | "Medium" | "High";
export type RecommendationCategory =
  | "SAFETY"
  | "LOCATION"
  | "SCHEDULING"
  | "ACCESSIBILITY"
  | "COST"
  | "LOGISTICS"
  | "CAST"
  | "EQUIPMENT"
  | "LEGAL_OR_PERMIT"
  | "CONTINUITY"
  | "OTHER";
export type RecommendationStatus = "PENDING" | "APPROVED" | "MODIFIED" | "REJECTED";
export type AnalysisStatus = "NOT_STARTED" | "RUNNING" | "COMPLETED" | "FAILED";
export type AgentStepStatus = "pending" | "running" | "completed" | "error";
export type ResearchProvider = "parallel" | "parallel_mock_dev_only";

export type AgentStepName =
  | "reading_screenplay"
  | "segmenting_scenes"
  | "extracting_elements"
  | "checking_complexity"
  | "researching_constraints"
  | "identifying_safety"
  | "generating_recommendations"
  | "building_dashboard";

export interface AgentStep {
  step: AgentStepName;
  status: AgentStepStatus;
  label: string;
  started_at: string | null;
  completed_at: string | null;
  duration_ms: number | null;
  error: string | null;
  detail: string | null;
}

export interface AgentRun {
  id: string;
  production_id: string;
  steps: AgentStep[];
  status: AnalysisStatus;
  started_at: string | null;
  completed_at: string | null;
  error: string | null;
}

export interface Production {
  id: string;
  title: string;
  city: string | null;
  production_type: ProductionType;
  production_type_other: string | null;
  created_at: string;
  status: string;
  screenplay_filename: string | null;
  screenplay_text: string | null;
  analysis_status: AnalysisStatus;
  readiness_score: number | null;
  is_demo: boolean;
}

export interface SceneBreakdown {
  scene_number: number;
  cast: string[];
  background_actors: string[];
  props: string[];
  wardrobe: string[];
  vehicles: string[];
  animals: string[];
  makeup_sfx: string[];
  vfx: string[];
  equipment: string[];
  weather_environment: string[];
  stunts_actions: string[];
  crowd_requirements: string | null;
  sound_considerations: string[];
  lighting_considerations: string[];
  production_notes: string | null;
}

export interface RiskFinding {
  id: string;
  scene_number: number;
  category: RiskCategory;
  title: string;
  description: string;
  evidence: string;
  severity: RiskLevel;
  confidence: ConfidenceLevel;
}

export interface ResearchResult {
  id: string;
  scene_number: number;
  query: string;
  title: string;
  url: string;
  domain: string;
  summary: string;
  provider: ResearchProvider;
  created_at: string;
}

export interface RecommendationSource {
  title: string;
  url: string;
  domain: string;
}

export interface Recommendation {
  id: string;
  scene_number: number;
  title: string;
  summary: string;
  reason: string;
  evidence: string;
  category: RecommendationCategory;
  severity: RiskLevel;
  confidence: ConfidenceLevel;
  suggested_action: string;
  sources: RecommendationSource[];
  status: RecommendationStatus;
  human_comment: string | null;
  original_recommendation: string | null;
  final_decision: string | null;
  decided_at: string | null;
}

export interface Scene {
  id: string;
  production_id: string;
  scene_number: number;
  heading: string;
  interior_exterior: InteriorExterior;
  location: string;
  time_of_day: TimeOfDay;
  raw_text: string;
  characters: string[];
  breakdown: SceneBreakdown | null;
  risk_level: RiskLevel;
  complexity_score: number;
  findings: RiskFinding[];
  research: ResearchResult[];
  recommendations: Recommendation[];
}

export interface ProductionSummary {
  cast_count: number;
  location_count: number;
  prop_count: number;
  scene_count: number;
  high_risk_scene_count: number;
  recommendations_pending: number;
  scheduling_concerns: number;
  safety_concerns: number;
  accessibility_concerns: number;
}

export interface ReadinessDeduction {
  reason: string;
  points: number;
}

export interface ReadinessBreakdown {
  score: number;
  starting_score: number;
  deductions: ReadinessDeduction[];
}

export interface ProductionDetail {
  production: Production;
  summary: ProductionSummary;
  readiness: ReadinessBreakdown;
  scenes: Scene[];
}

export interface FinalPlan {
  production: Production;
  readiness: ReadinessBreakdown;
  generated_at: string;
  scene_breakdown: Scene[];
  cast: string[];
  locations: string[];
  props: string[];
  equipment: string[];
  safety_considerations: RiskFinding[];
  accessibility_considerations: RiskFinding[];
  scheduling_considerations: RiskFinding[];
  external_context: ResearchResult[];
  approved_recommendations: Recommendation[];
  modified_decisions: Recommendation[];
  unresolved_risks: RiskFinding[];
  rejected_suggestions: Recommendation[];
}
