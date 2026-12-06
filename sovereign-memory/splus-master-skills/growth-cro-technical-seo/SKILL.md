---
name: growth-cro-technical-seo
description: "Growth Engineering, Conversion Rate Optimization (CRO), Technical SEO & GEO skill. Covers North Star & Growth Loops, Technical SEO/Core Web Vitals/Schema/AI GEO, statistical A/B testing rigor (MDE, SRM, guardrails), and attribution/MER."
---

# Growth Engineering, CRO & Technical SEO / GEO (S+ Master Skill)

## When to Use
- Architecting sustainable acquisition loops, landing page CRO, A/B experiment pipelines, or pricing/onboarding activation lifts.
- Auditing or building Technical SEO, Programmatic SEO, Schema/Entity Graph, and Generative Engine Optimization (GEO / AI Search visibility).

## Core Growth & SEO Playbooks

### 1. North Star Metric & Compounding Growth Loops
Replace disconnected channel checklists with **compounding loops**:
- **Viral / Product-Led Loop**: User action creates shareable artifact/invite → Recipient views value → Sign-up & activation → Next cycle.
- **Content / Programmatic SEO Loop**: Structured proprietary data or user-generated workflows → Indexable high-intent pages → Organic capture → Conversion.
- **Paid-to-Payback Loop**: Ad spend → Fast payback (`<90–180 days`) → Reinvest gross profit into next cohort.
- Decompose **Activation**: Define the exact *Aha! Moment* (e.g., `First verified action within 24h`) and measure `Time-to-Value (TTV)`.

### 2. Technical SEO & GEO (AI Search Optimization)
- **Crawl & Index Hygiene**: Clean `robots.txt`, XML sitemaps (<50k URLs/file), canonical self-referencing tags, zero orphan money pages, `301` redirect chains collapsed, `noindex` on thin faceted/search pages.
- **Core Web Vitals**: `LCP <= 2.5s`, `INP <= 200ms`, `CLS <= 0.1`. Preload hero media, inline critical CSS, eliminate layout shifts.
- **Structured Data & Entity Graph**: Valid JSON-LD (`Organization`, `Product`, `SoftwareApplication`, `FAQPage`, `HowTo`, `Article`, `BreadcrumbList`) matching visible DOM content.
- **GEO (AI Citation Readiness)**: Structure authoritative pages with clear BLUF definitions, verifiable statistics with primary citations, comparison tables, and clean semantic HTML so LLMs/AI engines extract exact facts without hallucination.
- **Programmatic SEO Guardrails**: Never ship thin templated doorway pages. Every programmatic page MUST provide unique data, interactive calculation, or differentiated synthesis.

### 3. CRO & Experimentation Rigor
1. **Funnel Audit**: Pinpoint largest absolute drop-off weighted by traffic volume (`Impression -> Landing -> Signup -> Activation -> Paid -> Retained`).
2. **Hypothesis Formula**: *"If we [specific change] for [segment], then [primary metric] will improve by [X%] because [behavioral mechanism]."*
3. **Prioritization (ICE / PIE)**: Score `(Impact × Confidence) / Effort` (or `(Potential + Importance + Ease) / 3`).
4. **Statistical Validity Rules**:
   - Pre-calculate **Sample Size** using baseline conversion rate, **Minimum Detectable Effect (MDE)**, `alpha = 0.05`, `power = 0.80` before launch. Never peek-and-stop early.
   - Check **Sample Ratio Mismatch (SRM)** (`chi-square p < 0.001` invalidates randomization).
   - Pair every primary metric with **Guardrail Metrics** (e.g., Trial-to-Paid, Refund Rate, Latency, Unsubscribe Rate) so short-term clickbait doesn't destroy long-term LTV.

### 4. Attribution & Marketing Efficiency
Triangulate 3 views (never trust platform self-reported ROAS alone):
- **MER (Marketing Efficiency Ratio)**: `Total Revenue / Total Marketing Spend`.
- **Incremental Lift / Geo-Holdout Tests** for major paid channels.
- **Self-Reported Attribution + Multi-Touch**: Capture dark-social discovery ("How did you hear about us?") alongside UTM/event data.

## Red Flags
- Running 10 micro-copy tests on 200 visitors/week (underpowered noise).
- Shipping programmatic SEO pages with <30% unique value (index bloat / helpful-content penalty).
- Optimizing signup rate while ignoring D7/D30 activation & churn.
