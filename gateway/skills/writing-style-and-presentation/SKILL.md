---
name: writing-style-and-presentation
description: "Multi-topic drafting, tone/style adaptation (văn phong), anti-AI-cliché humanizing, and visual presentation formatting skill. Use for any draft, research paper, business proposal, executive memo, technical RFC, product copy, documentation, or slide/diagram layout in Vietnamese or English."
---

# Writing Style & Presentation (Đa Đề Tài, Đa Văn Phong)

Use this skill whenever writing, editing, structuring, or polishing **any prose, draft, report, research paper, proposal, documentation, or presentation** across Vietnamese or English.

## 4-Step Drafting & Presentation Protocol

1. **Calibrate Audience, Genre & Tone** (see [style-and-format-profiles.md](./references/style-and-format-profiles.md)):
   - Identify **Reader** (C-level executive, engineering team, academic reviewer, customer, general reader), **Goal** (decide, learn, persuade, execute), **Language** (Vietnamese / English / bilingual technical), and **Format** (Markdown report, DOCX, PDF, PPTX slides, HTML/SVG).
   - Lock the matching structural template before drafting (BLUF for business/exec, IMRaD for research, Context-Decision-Tradeoffs for technical RFC).

2. **Design Visual Hierarchy for Scannability**:
   - Lead with the **answer/insight first**; never bury the conclusion under 3 paragraphs of warm-up.
   - Convert dense comparisons into **Markdown tables**, multi-step flows into **Mermaid/SVG diagrams**, and critical caveats into **concise callouts** (`> [!IMPORTANT]`, `> [!WARNING]`).
   - Keep paragraphs short (2–4 sentences), vary sentence rhythm, and use descriptive headings that convey the takeaway (`"ClickHouse cuts p95 to 18ms"` instead of `"Database Performance"`).

3. **Humanize & Strip AI Slop**:
   - Remove hollow AI clichés in English (*"delve", "tapestry", "testament", "game-changer", "in today's fast-paced landscape", "moreover/furthermore" chains*) and in Vietnamese (*"trong bối cảnh hiện nay", "đóng vai trò vô cùng quan trọng", "một cách toàn diện và tối ưu nhất", "không thể phủ nhận rằng"*).
   - Replace vague adjectives with **concrete numbers, mechanisms, or examples**.
   - Avoid artificial triads ("nhanh chóng, hiệu quả và bền vững") when 1–2 precise facts are stronger.

4. **Route to Specialized Vault Tools When Needed**:
   - For deep editorial de-AI polishing: search `humanizer` / `content-humanizer` in `$SKILLS_VAULT_DIR`.
   - For high-craft diagrams (52 types HTML/SVG): search `diagram-design`.
   - For Office / PDF deliverables: search `docx`, `pptx`, `pdf`, `xlsx`.

5. **Mandatory Word (`.docx`) & Formal Draft Standard (Bắt buộc cho mọi bản thảo & file Word)**:
   - **NO horizontal lines / decorative bars (`KHÔNG đường kẻ ngang`)**: NEVER add bottom paragraph borders (`w:pBdr`) under headings, titles, or running headers, and NEVER add decorative horizontal divider lines (`---`, shapes, or colored bars) in Word documents or formal manuscripts.
   - **Pure White Tables & Boxes (`100% nền trắng, không tô màu`)**: ALL tables (including header rows and alternating rows) and ALL callout/summary boxes MUST have pure white / transparent background (zero `w:shd` colored fills), using clean thin black (`#000000`) grid borders only.
   - **Pure Black Text Everywhere (`100% chữ màu đen #000000`)**: ALL text across the entire document (Cover, H1–H3, body, bullets, inline terms, table headers, table cells, callouts, headers, footers) MUST be `#000000` black. Express visual hierarchy strictly through font size, bold, italic, and spacing — zero blue/gray/colored text.
