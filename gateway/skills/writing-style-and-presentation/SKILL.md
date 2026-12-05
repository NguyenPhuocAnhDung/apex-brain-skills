---
name: writing-style-and-presentation
description: >-
  Technical writing, documentation, executive communication, and visual presentation
  skill. Use when drafting reports, proposals, READMEs, RFCs, research summaries,
  Mermaid diagrams, or bilingual Vietnamese/English explanations requiring crisp,
  scannable, human-sounding structure.
---

# Writing Style and Presentation (Tier S+)

Deliver complex technical, scientific, and executive outputs with **zero AI fluff**, immediate decision clarity, and scannable visual structure. See also `./references/style-and-format-profiles.md`.

## 1. BLUF Executive Pyramid Structure

1. **Answer First (1–2 Sentences):** State the verdict, root cause, status, or recommendation upfront before walking through methodology.
2. **Evidence & Tradeoff Body:** Group supporting proof into logical clusters backed by exact file paths (`file://` links), line numbers, symbol names, or dated numbers.
3. **Actionable Close:** End with exact next moves, verification commands, or unresolved user decisions.

## 2. Bilingual Vietnamese / English Precision Rules

- **Match User Language Naturally:** Write crisp, modern Vietnamese technical prose when asked in Vietnamese, or sharp concise English otherwise.
- **Keep Canonical Technical Identifiers Exact:** Preserve symbol names, flags, API paths, and well-known technical terms (`p95 latency`, `walk-forward CV`, `Zero-Trust`, `unit economics`, `HIPAA`) instead of forced awkward word-for-word translations.
- **Strict Honesty Discipline (No Hype, No Guesswork):**
  - Never state unverified outputs, unrun tests, or guessed metrics as fact.
  - Label inferred points explicitly; never pad gaps with confident-sounding fluff.

## 3. Humanizer Discipline (Zero AI Slop)

- **Cut Empty Openers:** Delete filler like *"Certainly! In today's rapidly evolving landscape..."*, *"Here is a comprehensive overview..."*.
- **Ban Hollow Adjectives:** Replace vague praise (*"robust, seamless, game-changing, state-of-the-art, holistic"*) with verifiable facts, counts, latencies, or failure guards.
- **Concise Bold Lead-ins:** Use `- **Decision:** ...` bullets and clean Markdown tables rather than 10-line unbroken walls of text.

## 4. Visual & Mermaid Diagram Selection Matrix

| Information Pattern | Best Format | Guardrail |
| :--- | :--- | :--- |
| Multi-option comparison (`>= 2` paths) | Markdown Table | Include decisive metric columns (`Cost`, `Latency`, `Risk`, `Verdict`) |
| Architecture / data flow (`> 3` components) | `flowchart TD/LR` | Quote labels with brackets/parens (`id["Label (Detail)"]`); no HTML tags |
| API handshake / multi-agent turns | `sequenceDiagram` | Keep steps ordered chronologically without clutter |
| Schema / entity relations | `erDiagram` | Show exact primary/foreign keys |
| Critical warning or blocking gate | GitHub Alert (`> [!WARNING]` / `> [!IMPORTANT]`) | Never nest or stack alerts back-to-back |

## 5. Pre-Send Presentation Checklist

- [ ] Verdict / direct answer appears in the first 2 lines.
- [ ] Every file referenced uses clickable `[basename](file:///abs/path)` format.
- [ ] Only directly verified facts, numbers, and post-edit test outputs are reported.
- [ ] Zero generic AI transition fluff or inflated claims.
