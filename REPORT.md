# Report

- Slug: `u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7`
- Title: Deny Everything: The Cat on the Keyboard
- Entry fee: $0 (entry_fee null, verified by coordinator; no fee in kit RULES/competition.yaml)
- Deadline: 21 Dec 2026 00:50 WIB (2026-12-20T17:50:00Z in competition.yaml)
- Repo: https://github.com/kunala23/u-jackxyz72-deny-everything-the-cat-on-the-keyboard-ffa826e7

## RULES summary

One-frame picture bounty. `main.py` (or `main.ts`) at repo root writes one
image to `/output/entry.png`. Gate: whole PNG/JPEG, at most 1 MiB
(1,048,576 bytes), 1024×1024 pixels; Valid 1/0. Vision judge compares
entries pairwise, weighted: (1) cat sitting on a computer keyboard, caught
in the act, innocent denying expression, paw on keys, gibberish on screen;
(2) one-frame story readable at thumbnail size; (3) readable innocent
denying face/reaction; (4) close-up legible action, paw and screen clear at
small size; (5) funny twist. No human-only step (no X/TikTok, Roblox Studio,
deposit, or real funds) found in RULES.

## Entry

Pure-stdlib Python rasterizer (own SDF shapes + 5×7 bitmap font + PNG
encoder, no dependencies). Huge orange cat on a foreground keyboard: left
paw planted on glowing pressed keys with a popped-off keycap, right paw
raised palm-out in denial (toe beans, motion arcs), tilted halo, wide
side-glancing eyes, raised brows, sweat drops, "NOT ME!" bubble. Monitor
behind glows with `ASDFGHJKL;';'` / `QWERTYUIOP!!!` gibberish in a
"MAIL TO: BOSS" window stamped SENT!; tail still presses the spacebar.

## Local gate test

- First run failed: `IndexError` in `text()` (short glyph string) — fixed by
  padding glyphs, then rewrote the font as asserted 7×5 rows after visual QA
  showed dotted/broken text; also moved the SENT stamp clear of the ear,
  fixed overlapping bubble text, square text cells, innocent brows.
- Final: `python3 -P -s main.py` → `wrote /output/entry.png 118802 bytes
  1024x1024`, gate_ok True
  (≤1 MiB, exactly 1024×1024), ~7.4s CPU, visually inspected.

## Build-only note

Build worker only: repo published with About set. Coordinator bundles and
submits; no bundle/submit/pay/claim/comment/bet/post was done here.
