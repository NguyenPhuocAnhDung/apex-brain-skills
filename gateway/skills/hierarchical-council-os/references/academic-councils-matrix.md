# Academic Rank Ladder & 30 Specialized Sub-Councils Matrix

When convening Track A (Scientific Research, Q1 Publications, Grants, Theses, R&D), stratify both by **Institutional Rank** and by **Specialized Sub-Council**.

---

## 1. 6-Level Academic Authority & Review Ladder

| Rank | Core Mandate & Authority | Battlefield Scars & Fatal Reject Traps | Hard VETO Threshold |
|---|---|---|---|
| **L1: Full Professor / Council Chair / Q1 Editor-in-Chief** | Paradigm impact, novelty boundary, 5-year field direction | Rejects incremental "+0.3% tweak on stale dataset" or claims already solved in adjacent fields 3 years ago | Novelty collapse vs SOTA or zero clear scientific question |
| **L2: Associate Professor / Principal Investigator (PI)** | Lab capacity, GPU/wet-lab/subject budget, 12–36m execution | Sees unpriced data annotation costs, staffing bottlenecks, impossible recruiting timelines | Resource/timeline mismatch > 2x available runway |
| **L3: PhD Senior Reviewer / Area Chair** | Mathematical soundness, fair baselines, ablations, missing citations | Catches cherry-picked metrics, weak/outdated baselines, missing error bars, overclaimed causality | Unfair baseline comparison or missing core ablation |
| **L4: Methodologist & Biostatistician** | Experimental power, split hygiene, leakage audit, stats | Spots speaker/patient/temporal leakage across train/test splits, p-hacking, underpowered N | Any train-test contamination or unadjusted multiple testing |
| **L5: IRB / Ethics / Reproducibility Chair** | Human consent, PHI/PII, dataset licenses, open-source artifact fidelity | Blocks unlicensed scraping, clinical risk, unlogged hyperparams, irreproducible black-box scripts | Legal/IRB violation or irreproducible headline metric |
| **L6: Grant Panel / Tech-Transfer & Patent Officer** | TRL progression, patent FTO (Freedom-to-Operate), industry translation | Rejects lab demos that fail real-world noisy/edge conditions or infringe existing patents | Clear prior-art patent block or zero clinical/industrial adoption path |

---

## 2. 30 Specialized Sub-Councils (6 Clusters)

Convene the exact matching sub-councils for the problem domain:

### Cluster A: AI, Computing & Systems (7)
1. **AC-01 ML & Foundation Models:** Scaling laws, optimization stability, generalization, compute-efficiency, alignment.
2. **AC-02 Speech, Audio & Multimodal:** ASR/TTS/Lip-reading, speaker-disjoint splits, real-time streaming latency, noise robustness, MOS/WER/CER rigor.
3. **AC-03 Computer Vision & Spatial AI:** Landmark/3D geometry, domain shift, lighting/occlusion robustness, edge FPS/VRAM.
4. **AC-04 NLP, LLMs & Agentic Systems:** Hallucination bounds, tool-use evals, context rot, prompt-injection defense, cost/latency trade.
5. **AC-05 Robotics, Control & Cyber-Physical:** Sim-to-real gap, closed-loop stability margins, hardware safety stops, actuator latency.
6. **AC-06 Distributed Systems & Databases:** CAP/PACELC, tail latency (`p99`), fault-injection/Jepsen, storage engines, consensus.
7. **AC-07 Cybersecurity & Cryptography:** Formal threat models, side-channel resistance, zero-trust proofs, CVE/supply-chain safety.

### Cluster B: Biomedical, Clinical & Life Sciences (6)
8. **AC-08 Clinical Trials & RCT Design:** ICH-GCP, randomization/blinding, intention-to-treat, primary endpoint power, DSMB stopping rules.
9. **AC-09 Genomics & Bioinformatics:** Batch effects, FDR control, multi-omics validation cohorts, clinical variant interpretation.
10. **AC-10 Pharmacology & Toxicology:** PK/PD dosing windows, drug-drug interactions, hERG/hepatotoxicity alerts, adverse-event signals.
11. **AC-11 Medical Imaging & Digital Health:** FDA 510(k)/SaMD, multi-center external validation, alert fatigue, clinician workflow integration.
12. **AC-12 Public Health & Epidemiology:** Confounding/collider bias, causal DAGs, surveillance bias, population generalizability.
13. **AC-13 Neuroscience & Translational Biotech:** Assay reproducibility, biomarker sensitivity/specificity, wet-lab to clinic attrition.

### Cluster C: Physical Sciences, Engineering & Energy (5)
14. **AC-14 Semiconductors, VLSI & Photonics:** PPA (Power-Performance-Area), yield curves, thermal density, process node limits.
15. **AC-15 Materials Science & Nanotech:** Characterization rigor (XRD/SEM/XPS), scalable synthesis vs gram-scale lab hero numbers.
16. **AC-16 Power Systems & Clean Energy:** Grid stability, capacity factor, battery degradation, LCOE vs policy subsidies.
17. **AC-17 Mechanical, Robotics Hardware & Aerospace:** Fatigue life, safety factors, tolerance stackup, wind/thermal testing.
18. **AC-18 Chemical & Process Engineering:** Mass/energy balance, reactor runaway safety, continuous scale-up economics.

### Cluster D: Economics, Finance & Management Science (4)
19. **AC-19 Macroeconomics & Econometrics:** DiD/IV/RDD identification validity, endogeneity, regime breaks, out-of-sample forecast.
20. **AC-20 Quantitative Finance & Risk:** Survivorship/lookahead bias, transaction cost/slippage realism, fat-tail drawdown, Sharpe decay.
21. **AC-21 Corporate Strategy & Org Behavior:** Causal competitive moat, principal-agent misalignment, execution friction.
22. **AC-22 Operations Research & Supply Chain:** Stochastic optimization, bullwhip sensitivity, lead-time tail SLA, inventory cash trap.

### Cluster E: Law, Regulation & Governance (4)
23. **AC-23 Intellectual Property & Patent Law:** Claims novelty, non-obviousness, prior art search, FTO & open-source license contamination.
24. **AC-24 AI, Tech & Data Privacy Law:** GDPR/HIPAA/EU AI Act/local cyber law, cross-border data transfer, liability assignment.
25. **AC-25 Antitrust, Corporate & Financial Regulation:** Market concentration, KYC/AML, securities compliance, systemic risk.
26. **AC-26 Bioethics & Dual-Use Governance:** Informed consent, algorithmic bias audit, bio/cyber dual-use safeguards.

### Cluster F: Social, HCI, Education & Sustainability (4)
27. **AC-27 HCI & Human Factors:** NASA-TLX cognitive load, accessibility (WCAG), longitudinal field usability beyond 10-student lab studies.
28. **AC-28 Learning Sciences & EdTech:** Transfer retention, Hawthorne effect controls, equity & curriculum alignment.
29. **AC-29 Climate & Environmental Modeling:** Lifecycle LCA boundaries, carbon accounting verification, climate downscaling uncertainty.
30. **AC-30 Urban Systems & Smart Infrastructure:** Grid/transit bottleneck coupling, capex maintenance burden, citizen privacy.
