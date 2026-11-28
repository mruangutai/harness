# Security distillation

**Two craft lessons applied; no diff reviewed and no suite run.**

- **C1 — applied as P-17:** Name who can spoof the display, what changes, and whether a downstream verifier grants authority on that evidence. Here the Main-controlled title/tab change neither signed anything nor conferred Main identity (`review-harness-security-reviewer-c1.md`, `review-harness-security-reviewer-c2.md`).
- **C2 — applied as O-06:** A combined fixture let each independent guard deletion pass. The fix changed behavioral tests, so this was a substantive coverage gap, not a proved bypass. A record-only correction is form (c1 M3 and c2 SC-03 in the validation digests).
- **C3 — rejected:** An ancestry check is a useful preflight but does not identify the correct feature-only or replayed fix range. Existing O-07 requires a fresh pinned path census, and the dispatch issue is already recorded as Q-RANGE in c2.

Craft counts: Patterns 15→15, Gotchas 15→15, Outcomes 10→10, Open 0→0. Repository expertise unchanged.

Tool receipt: `expertise-receipt-cb4068631f24665458f9f10821a677a14cf58cb2c853a0960dc15ddaac3c2a37.json` (this notes directory).

Open questions: none for distillation; the existing operator scope ruling is not revisited here.
