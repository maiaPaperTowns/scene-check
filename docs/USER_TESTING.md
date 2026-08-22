# User Testing Protocol

A lightweight usability protocol for 3-5 filmmakers, film students, or
production coordinators. Goal: check whether the human-centered design
principles actually land with real users, not just look good in a demo.

## Setup

- Run SceneCheck locally (`make dev` or `docker compose up`) with real
  Gemini + Parallel credentials configured, or point testers at a deployed
  URL.
- Let them use the demo screenplay -- don't require them to bring their own
  script for this round.
- Sit with each tester individually (or screen-share remotely), ~15-20
  minutes per session. Ask them to think aloud.
- Take notes yourself; don't rely on the tester to self-report accurately
  after the fact.

## Tasks

Give these one at a time, without extra hints unless the tester is fully
stuck (note when you had to help):

1. Upload (or load the demo) screenplay and get to the dashboard.
2. Find the highest-risk scene in the production.
3. Explain, in their own words, *why* that scene is flagged.
4. Modify one AI recommendation to say something different, and save it.
5. Find an external source SceneCheck used for research on some scene.
6. Generate/open the final production plan.

## Questions (ask after the tasks, not before)

- What do you think the readiness score means? (Don't explain it first --
  see if the in-UI tooltip was enough.)
- Could you always tell what the AI was currently doing? When, if ever,
  were you unsure?
- Did you understand why the flagged scene was flagged? What made that
  clear or unclear?
- Did you feel in control of the AI's recommendations, or did it feel like
  it was deciding things for you?
- What information felt missing that you expected to see?
- What was confusing, if anything?
- (Optional) Would you trust this enough to use it on a real production
  you're prepping? Why or why not?

## Metrics to record per tester

| Metric | How to capture |
|---|---|
| Task completion (Y/N) per task 1-6 | Observed |
| Time on task | Stopwatch per task |
| Misclicks / wrong turns | Tally while observing |
| Needed a hint? | Y/N + what the hint was |
| Qualitative confidence | Their own 1-5 rating: "How confident are you that you understood what SceneCheck found?" |
| SUS (optional) | Standard 10-item System Usability Scale, if you want a comparable score across testers |

## Reporting

After all sessions, summarize:

- Completion rate per task across testers
- Common points of confusion (verbatim quotes are more useful than
  paraphrases)
- Whether the readiness score and "Why is this flagged?" explanations were
  understood without prompting
- Concrete UI/copy changes to make before the next round

**Findings go here once real sessions have been run -- do not fill this in
with hypothetical results.**

### Session log (fill in after each real session)

| Date | Tester background | Completion (6/6?) | Notable quotes | Follow-up needed |
|---|---|---|---|---|
| _[pending]_ | | | | |
