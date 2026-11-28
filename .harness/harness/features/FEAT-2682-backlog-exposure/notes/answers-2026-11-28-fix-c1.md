# Advisor ruling for FEAT-2682 fix round 1 (2026-11-28)

The operator delegated open questions to the advisor. This file records fable-advisor's ruling on validate run 02's OQ-3 and must-fix 1: an unrated reason that contains ':'.

**Pick: option B.**
- A title that starts with whitespace is refused (exit 2) for every item, rated or unrated. The check runs on the title before it is stripped.
- The briefing and the ship sequence document that an unrated reason may not contain ':'.
- The signed item form `nature:<exposure>:title` is unchanged, so no SC is re-signed.

**Why not the other options.** Option C (a new encoding) re-signs SCs to cover an edge case. Option D (splitting from the right) breaks titles that legitimately contain colons.

**Accepted residual.** `unrated=reason:more`, with no space after the colon, still mis-files. The result is a visible, editable issue, and the receipt key echoes the cut title back to the main session.

**Run 02's other open questions:**
- OQ-1: qa's `cp` slipped past bash-write-guard. Keep the four logs as evidence and file the gap.
- OQ-2: the receipt is corrected in place, in a new section.
