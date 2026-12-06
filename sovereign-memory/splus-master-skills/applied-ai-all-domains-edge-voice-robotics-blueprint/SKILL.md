---
name: applied-ai-all-domains-edge-voice-robotics-blueprint
description: >-
  Applied AI Across All Real-World Domains & Specialized Runtimes (S+ Master Skill #34).
  Covers ROI-gated AI paradigm selection, Real-Time Voice/Audio (<500ms VAD+ASR+TTS via
  Pipecat/LiveKit/Gemini Live), Edge/Mobile On-Device AI (ONNX/LiteRT/CoreML/ExecuTorch/WebGPU),
  Industrial Vision/Video GenAI, Robotics/VLA/ROS2 safety envelopes, and 10-industry AI playbooks.
---

# Applied AI Across All Domains, Voice, Edge & Robotics (S+ Skill #34)

Never force an expensive generative LLM agent onto a problem better solved by deterministic rules, `Kumo-Tabular`/`LightGBM`, `GIFT-Eval` time-series models, or edge computer vision. Pick the exact winning AI paradigm per domain and latency/cost ceiling.

## 1. Applied AI Paradigm Selector (Hard Anti-Hype ROI Gate)

Evaluate strictly top-down; **adopt the lowest rung that achieves target KPI**:
1. **Deterministic Rules / SQL / OR-Tools:** Exact accounting, tax, routing constraints, compliance thresholds (`100%` reproducible, `< 5ms`, zero hallucination).
2. **Tabular ML & Foundation Models (`Kumo-Tabular` / `Inpriora` / `CatBoost` / `LightGBM`):** Fraud, churn, credit underwriting, lead scoring, pricing elasticity (`TabArena` check: block non-commercial weights like `Causilo 1.5` in commercial production!).
3. **Time-Series Forecasting (`Moirai` / `Chronos-3` / `TimesFM` / `LightGBM` lags):** Demand planning, energy load, predictive maintenance (`as-of` joins, purge/embargo CV).
4. **Classical / Real-Time Vision & Audio (`YOLO` / `RT-DETR` / `Whisper` / `Pyannote`):** Factory defect detection, OCR, speaker diarization, sub-100ms camera streams.
5. **Hybrid RAG / Structured Extraction:** Enterprise Q&A, contract redlining, medical literature synthesis (`0` unsupported claims, tenant ACL pre-filters).
6. **Multi-Agent / Realtime Multimodal:** Cross-system orchestration, voice concierges, adaptive copilots (requires human escalation & cost caps).

## 2. Real-Time Voice, Speech & Streaming Multimodal AI

Voice agents fail whenever end-to-end turn latency exceeds human tolerance:
- **Latency Budget (`<= 500ms` E2E Turn-Taking):** `VAD (< 30ms) + Streaming ASR (< 150ms) + LLM TTFT (< 200ms) + Streaming TTS First Chunk (< 120ms)`.
- **Verified Stacks:** `Pipecat`, `LiveKit Agents`, `Gemini Live API` (native bidirectional audio/video), `Whisper` / `GigaAM-v4` / `FastConformer` for ASR, and streaming neural TTS.
- **Production Mandatory Guards:** Acoustic echo cancellation (`AEC`), barge-in interruption handling (`cancel TTS audio immediately on user speech`), ambient-noise WER curve (`0dB..20dB`), and silent fallback to text/DTMF on network jitter.

## 3. Edge, Mobile & On-Device AI Engineering

Deploy on-device when privacy, zero API cost, offline reliability, or `< 20ms` latency dominates:
- **Runtimes:** `ONNX Runtime` (cross-platform), `LiteRT` (Android/Google Tensor), `CoreML` (iOS/macOS Apple Neural Engine), `ExecuTorch` (mobile PyTorch), `llama.cpp` / `GGUF`, and `WebGPU / WebLLM` (zero-backend browser inference).
- **Quantization & Resource Gate:** Compare `PTQ` vs `QAT` on device telemetry; block release if task accuracy drops `> 1%`, peak RAM exceeds `40%` of target device budget, or sustained thermal throttling degrades FPS.

## 4. Production Vision, Generative Media & Robotics / Embodied AI

- **Industrial Vision & Medical Imaging:** Lock entity/camera/patient-disjoint validation; audit night/rain/glare/device-shift worst slices; measure `mAP`, `ECE`, and `FPS` on real edge NPU/GPU hardware.
- **Generative Image/Video/Audio Governance:** Check watermark/provenance (`C2PA`), commercial copyright/model-weight licenses, and human-in-the-loop review before publishing external marketing/product assets.
- **Robotics, VLA & Industrial IoT (`ROS2` / `Isaac`):**
  - **Hard Safety VETO:** NEVER connect probabilistic LLM/VLA outputs directly to motor actuators without a **deterministic low-level safety envelope, velocity/torque clamps, watchdog heartbeat, and physical hardware E-stop**.
  - Validate sim-to-real transfer with domain randomization across lighting, friction, and sensor latency before real-world trials.

## 5. Industry Blueprint Matrix

Load [references/applied-ai-industry-matrix.md](references/applied-ai-industry-matrix.md) for concrete Applied AI architectures across 10 major real-world sectors.
