# 3-Minute Demo Script

Uses the included demo screenplay (`samples/demo_screenplay.fountain`, "The
Last Delivery"), which is written specifically to trigger a high-risk night
traffic scene, a critical-risk rooftop scene, an accessibility-relevant
crowd scene, and a public-location permit trigger -- so every core feature
shows up without any manual setup.

Practice this once end to end before recording -- the analysis step's actual
duration depends on Gemini/Parallel latency, so the pacing below assumes a
run you've already timed. If analysis is slow on the day, cut from the
landing page straight to a dashboard you analyzed a few minutes earlier and
narrate over it, then do one live scene interaction.

---

**0:00 - 0:20 -- The problem**

> "Turning a screenplay into a production plan means reading every scene by
> hand and pulling out cast, props, locations, safety concerns, permits --
> and it's easy to miss something. SceneCheck is an agentic AI pipeline
> that does that extraction and research, but it never makes the final
> call -- the filmmaker does. Let me show you."

(On screen: landing page, hero line visible: "Turn your screenplay into a
production-ready plan.")

**0:20 - 0:35 -- Upload**

Click **Try Demo Screenplay**. Narrate while it creates the production:

> "This loads a real short-film screenplay -- a Chicago-set drama with a
> night traffic scene, a rooftop scene, and a public riverfront scene, on
> purpose, so we can see the full range of what SceneCheck catches."

**0:35 - 0:55 -- Live agent workflow**

Land on `/productions/[id]/analysis`.

> "This isn't a fake loading bar -- these are real backend steps streaming
> over Server-Sent Events: segmenting scenes, extracting the production
> breakdown, checking complexity, then -- this is the Parallel step --
> researching production constraints for scenes that actually need it, not
> every scene."

Point at step 5 ("Researching production constraints") when it's running.

**0:55 - 1:20 -- Dashboard**

Auto-redirects to `/productions/[id]`.

> "This is the readiness estimate -- not a magic score, it's a transparent
> formula based on unresolved risk and pending reviews, explained right
> here." (click the info icon briefly) "Below it: cast, locations, props,
> scenes, high-risk scenes, and what's still awaiting review. And the scene
> list -- filterable by risk, time of day, interior/exterior, whether
> research was triggered."

**1:20 - 1:50 -- Open a high-risk scene**

Click into the rooftop scene (Critical Risk).

> "Script evidence, full production breakdown, and risk findings -- this
> one's flagged because the scene explicitly says there's no railing on one
> edge, eight stories up. That's not a generic warning, it's grounded in
> the actual scene text."

**1:50 - 2:10 -- Parallel research**

Scroll to "External research."

> "Because this scene tripped a high-risk + rooftop trigger, SceneCheck ran
> a real Parallel Search call -- here's the source, with a link straight to
> it. If a scene doesn't need outside context, this section just says so --
> we don't burn a search call on every scene."

**2:10 - 2:35 -- Why, Modify, Approve**

On a recommendation card: click **Why is this flagged?**

> "Every recommendation shows its evidence, its reasoning, its sources, and
> an AI confidence estimate -- never asserted as certain."

Click **Modify**, edit the suggested action, save.

> "The filmmaker can rewrite the recommendation entirely -- and SceneCheck
> keeps both versions: what the AI suggested, and what the human actually
> decided."

Go back, **Approve** a second recommendation.

**2:35 - 2:50 -- Readiness updates + final plan**

> "Watch the readiness score -- it just moved, because that risk is now
> resolved." (navigate to `/productions/[id]/plan`) "And this is the final
> production plan -- cast, locations, props, safety and accessibility
> considerations, and a clear separation between AI analysis, approved
> recommendations, your modified decisions, and anything still unresolved."

**2:50 - 3:00 -- Architecture + pitch**

> "Under the hood: five deterministic agent stages, Gemini on Vertex AI for
> extraction and reasoning, Parallel for real external research, and every
> significant AI output ending in a human decision, not an autonomous one.
> SceneCheck doesn't generate your film -- it makes sure nothing important
> gets missed before you make it."

---

## Backup beats if something's running slow

- If analysis hasn't finished by ~0:55, cut to a previously-completed
  production's dashboard and say so plainly ("here's one I ran earlier so
  we don't wait on it live").
- If Parallel is rate-limited or briefly down, the UI already handles this
  gracefully -- show the "external research is temporarily unavailable"
  state and note that scene analysis still completed.
