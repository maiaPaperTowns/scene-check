import { describe, expect, it } from "vitest";
import { matchesFilter, matchesSearch } from "@/components/scenecheck/scene-filters";
import type { Scene } from "@/lib/types";

function makeScene(overrides: Partial<Scene> = {}): Scene {
  return {
    id: "s1",
    production_id: "p1",
    scene_number: 1,
    heading: "INT. ROOM - DAY",
    interior_exterior: "INT",
    location: "Room",
    time_of_day: "DAY",
    raw_text: "text",
    characters: ["Alice"],
    breakdown: null,
    risk_level: "LOW",
    complexity_score: 2,
    findings: [],
    research: [],
    recommendations: [],
    ...overrides,
  };
}

describe("matchesFilter", () => {
  it("ALL matches everything", () => {
    expect(matchesFilter(makeScene(), "ALL")).toBe(true);
  });

  it("HIGH_RISK matches HIGH and CRITICAL only", () => {
    expect(matchesFilter(makeScene({ risk_level: "HIGH" }), "HIGH_RISK")).toBe(true);
    expect(matchesFilter(makeScene({ risk_level: "CRITICAL" }), "HIGH_RISK")).toBe(true);
    expect(matchesFilter(makeScene({ risk_level: "LOW" }), "HIGH_RISK")).toBe(false);
  });

  it("NEEDS_REVIEW matches scenes with a pending recommendation", () => {
    const scene = makeScene({
      recommendations: [
        {
          id: "r1",
          scene_number: 1,
          title: "t",
          summary: "s",
          reason: "r",
          evidence: "e",
          category: "SAFETY",
          severity: "HIGH",
          confidence: "Medium",
          suggested_action: "a",
          sources: [],
          status: "PENDING",
          human_comment: null,
          original_recommendation: null,
          final_decision: null,
          decided_at: null,
        },
      ],
    });
    expect(matchesFilter(scene, "NEEDS_REVIEW")).toBe(true);
    expect(matchesFilter(makeScene(), "NEEDS_REVIEW")).toBe(false);
  });

  it("NIGHT and EXTERIOR filter on scene fields", () => {
    expect(matchesFilter(makeScene({ time_of_day: "NIGHT" }), "NIGHT")).toBe(true);
    expect(matchesFilter(makeScene({ time_of_day: "DAY" }), "NIGHT")).toBe(false);
    expect(matchesFilter(makeScene({ interior_exterior: "EXT" }), "EXTERIOR")).toBe(true);
    expect(matchesFilter(makeScene({ interior_exterior: "INT" }), "EXTERIOR")).toBe(false);
  });

  it("RESEARCH matches scenes with at least one research result", () => {
    const withResearch = makeScene({
      research: [
        {
          id: "r1",
          scene_number: 1,
          query: "q",
          title: "t",
          url: "https://example.com",
          domain: "example.com",
          summary: "s",
          provider: "parallel",
          created_at: "2026-01-01T00:00:00Z",
        },
      ],
    });
    expect(matchesFilter(withResearch, "RESEARCH")).toBe(true);
    expect(matchesFilter(makeScene(), "RESEARCH")).toBe(false);
  });
});

describe("matchesSearch", () => {
  it("empty query matches everything", () => {
    expect(matchesSearch(makeScene(), "")).toBe(true);
  });

  it("matches on heading, location, and character name case-insensitively", () => {
    const scene = makeScene({ heading: "EXT. CHICAGO STREET - NIGHT", location: "Chicago Street", characters: ["Maya"] });
    expect(matchesSearch(scene, "chicago")).toBe(true);
    expect(matchesSearch(scene, "maya")).toBe(true);
    expect(matchesSearch(scene, "nonexistent")).toBe(false);
  });
});
