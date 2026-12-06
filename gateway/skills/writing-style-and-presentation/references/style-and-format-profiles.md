# Writing Style & Presentation Profiles (Vietnamese & English)

Reference for `writing-style-and-presentation`.

---

## 1. Genre & Tone Matrix

| Genre / Đề tài | Structure Pattern | Tone / Văn phong | Key Formatting Rules |
| :--- | :--- | :--- | :--- |
| **Executive Memo / Business Proposal** | **BLUF**: Recommendation -> ROI/Impact -> Options & Cost -> Risks -> Next Action | Crisp, decisive, outcome-focused, zero jargon fluff | Max 1-line summary bullets; bold metrics/ROI; decision table |
| **Academic / Scientific Research** | **IMRaD**: Abstract -> Gap & Hypothesis -> Methodology -> Results -> Limitations & Discussion | Objective, hedged accurately ("suggests", "under condition X"), traceable | Cite exact sources/metrics; separate observed facts from inference; reproducible tables |
| **Technical RFC / Architecture Spec** | Context & SLOs -> Options Trade-off -> Chosen Design -> Pre-Mortem & Rollout | Direct, falsifiable, engineer-to-engineer | Mermaid data/control flows; explicit NFR numbers; ADR decision table |
| **Product / Marketing / UX Copy** | Hook (User Pain) -> Concrete Benefit -> Proof -> Clear CTA | Natural, conversational, benefit-led, human rhythm | Short punchy sentences; active verbs; zero corporate buzzwords |
| **User Guide / SOP / Documentation** | Prerequisites -> Numbered Steps -> Verification -> Troubleshooting | Clear, imperative, predictable | Copy-pasteable commands; expected output shown after critical steps |
| **Slide Deck / Presentation (`pptx`)** | 1 Idea per Slide -> Visual Anchor -> 3–5 Scannable Bullets (<= 10 words each) | Visual-first, high-contrast, speaker-notes carry prose | Never paste prose paragraphs onto slides; alternate text slides with diagrams/charts |

---

## 2. Vietnamese Naturalness Checklist (Chống văn phong "dịch máy / AI")
- **Dùng chủ ngữ & động từ chủ động rõ ràng** (*"Hệ thống xử lý..."* thay vì *"Việc xử lý được thực hiện bởi..."*).
- **Tránh mở bài sáo rỗng**: Bỏ ngay *"Trong kỷ nguyên số hóa ngày nay..."*, *"Không thể phủ nhận tầm quan trọng của..."*, *"Với sự phát triển vượt bậc..."*. Vào thẳng vấn đề ngay câu đầu.
- **Giữ thuật ngữ kỹ thuật chuẩn**: Giữ nguyên từ chuyên ngành phổ biến khi dịch ra mất nghĩa (*cache, throughput, latency, pipeline, schema, fallback, microservice*), không dịch gượng ép.
- **Tránh lặp cặp từ trang trọng thừa**: Không nhồi liên tiếp *"toàn diện, chuyên sâu, tối ưu và vượt trội"* — thay bằng con số cụ thể (*"giảm độ trễ p95 từ 420ms xuống 18ms"*).

## 3. English Naturalness Checklist
- Cut throat-clearing openers (*"It is worth noting that"*, *"In conclusion"*).
- Prefer concrete verbs (*"cuts", "blocks", "routes"*) over nominalizations (*"facilitates the reduction of"*).
- Vary sentence length: mix sharp 6-word statements with detailed 20-word explanations so prose reads like a thoughtful human expert.

## 4. Word (`.docx`) & Formal Manuscript Clean Black-on-White Profile
Enforce across ALL generated `.docx` files and formal drafts unless the user explicitly overrides:
- **Zero Horizontal Divider Bars**: Do not emit `w:pBdr` bottom borders on titles, headings, or headers, and do not insert horizontal separator lines/bars (`---` or colored rules).
- **100% Pure White Tables & Callouts**: Zero `w:shd` background fills on header rows, alternating rows, or callout boxes; use uniform thin black (`#000000`, `sz="4"`) borders on all sides (`top`, `bottom`, `left`, `right`, `insideH`, `insideV`).
- **100% Pure Black Typography (`#000000`)**: Set `RGBColor(0x00, 0x00, 0x00)` on every run (cover, headings, body, inline code/terms, table headers/cells, callout boxes, headers, footers). Distinguish hierarchy strictly via font size, **bold**, *italic*, and spacing.
