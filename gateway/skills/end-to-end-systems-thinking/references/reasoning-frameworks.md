# Reasoning Frameworks

## 1. First Principles Decomposition
- Strip away "industry hype" and list physical/mathematical constraints: IOPS, network RTT, memory bandwidth, token/context limits, consistency requirements.

## 2. Theory of Constraints (Bottleneck First)
- Optimizing any component other than the system bottleneck yields zero end-to-end speedup. Measure where latency, cost, or error budget is actually spent before refactoring.

## 3. Pre-Mortem Analysis
- Assume the system failed catastrophically 6 months after launch. Work backward: What broke? (e.g., schema migration locked a 100M-row table, retry storm DDoS'd our own DB, prompt injection leaked tool output).

## 4. Second-Order Effects
- Ask "And then what?" for every design choice:
  - Adding a microservice -> adds network serialization, distributed tracing, version skew, and partial failure states.
  - Adding an LLM hop -> adds 500ms-3s tail latency, non-determinism, and eval maintenance cost.
