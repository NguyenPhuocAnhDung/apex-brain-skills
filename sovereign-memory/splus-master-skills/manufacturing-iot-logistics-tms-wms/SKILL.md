---
name: manufacturing-iot-logistics-tms-wms
description: "Smart Manufacturing (BOM/MRP/MES/OEE/IoT Predictive Maintenance), 3PL Logistics (WMS/TMS/COD/Incoterms 2020), and Vietnam B2B Logistics Ops/POD/Reconciliation & Sponsor R&D Gates S+ skill."
---

# Manufacturing, Industry 4.0 IoT, WMS & TMS Logistics (S+ Master Skill)

## When to Use
- Designing or optimizing production planning (BOM/MRP), shop-floor execution (MES/OEE), IoT machine telemetry, or quality SPC.
- Architecting Warehouse Management (WMS), Fleet/Transport Management (TMS), 3PL fulfillment, or import/export customs & landed cost workflows.

## 1. Smart Manufacturing (BOM / MRP / MES / OEE)
- **Multi-Level BOM & Routing**: Model `Finished Good -> Sub-Assemblies -> Raw Materials` with scrap/yield factors, unit-of-measure conversions, work-center setup/run times, and engineering change orders (ECO) with effective dates.
- **MRP Netting Formula**: `Net Requirement = Gross Demand (Sales + Forecast) + Safety Stock - (OnHand + Scheduled Receipts - Allocated)`. Group into planned work orders or POs respecting batch/MOQ.
- **OEE (Overall Equipment Effectiveness)**:
  - `OEE = Availability × Performance × Quality`
  - `Availability = Run Time / Planned Production Time`
  - `Performance = (Ideal Cycle Time × Total Count) / Run Time`
  - `Quality = Good Count / Total Count`
  - Target world-class `>= 85%`; log every downtime event with standardized reason codes (Setup, Breakdown, Starvation, Material Defect).
- **IoT / Edge Telemetry & Predictive Maintenance**: Ingest machine vibration/temp/current over MQTT/OPC-UA → compute rolling anomaly thresholds → trigger CMMS preventive work order *before* unplanned line stoppage.

## 2. Warehouse Management (WMS)
- **Location & Slotting Taxonomy**: `Warehouse -> Zone (Ambient/Cold/Hazmat/Quarantine) -> Aisle -> Rack -> Bin`. Place high-velocity `A` SKUs near pack stations (ABC velocity slotting).
- **Picking Strategies**: Discrete (large orders), Batch/Cluster (many small e-commerce orders), Wave (cut-off carrier dispatch windows), Zone (large warehouses).
- **Lot, Serial & FEFO Traceability**: Enforce `FEFO` (First-Expired, First-Out) for perishables/pharma/cosmetics and full `Lot/Serial -> PO/WorkOrder -> Customer Shipment` trace for 1-click recall.
- **Cycle Counting**: Count `A` SKUs monthly, `B` quarterly, `C` semi-annually instead of halting operations for annual full shutdown counts.

## 3. Transport, Fleet (TMS) & Cross-Border Freight
- **Last-Mile & VRP Routing**: Optimize multi-stop routes under time windows, vehicle weight/volume capacity, cold-chain constraints, and driver shift limits; capture e-POD (photo/signature/GPS) + COD collection reconciliation.
- **Cross-Border Freight & Customs**: Track HS Codes, Certificate of Origin (C/O), **Incoterms 2020** (`EXW`, `FOB`, `CIF`, `DDP`) responsibility transfer, and allocate **Landed Cost** (`FOB + Freight + Insurance + Duties + Brokerage`) back onto SKU inventory valuation.

## 4. Vietnam B2B Logistics Ground Truth & Custom-Build Gates (`last_verified: 2026-12-04`)
- **Zalo-First / Zero-App-Install Reality**: Vietnam SME fleets, chành xe, and subcontractor drivers reject heavy TMS mobile apps (4G/battery cost, surveillance fear, 10+ input fields). Design driver/field capture as a 3-button Zalo Mini App or mobile web link (`Accept Trip -> Arrived -> Photo POD/Advance`) tied to trip payout release.
- **Dual-POD & Job-ID Cost-Leakage Control**: B2B shippers/factories withhold freight payment without original stamped paper POD (*mộc đỏ*). Track BOTH `ePOD` (instant photo/GPS) AND `Original Paper POD Return SLA` (`Driver -> Branch -> Hub -> Customer Accounting`) plus auto-generated Indemnity Letters on loss. Bind every advance (*chi hộ*), waiting time (*lưu ca*), and surcharge to a unique `Job ID` on the day incurred and enforce `24–48h` customer confirmation lock (never wait for month-end Excel consolidation where `5–7 day` billing windows cause disputes and stretch DSO to `60–90 days`).
- **Competitive Moat Guard (2025–2026)**: Do NOT build generic B2C COD (`SPX/J&T`), heavy Enterprise TMS/FMS (`Smartlog/Abivin/GoFreight`), or standalone OCR-to-ECUS5 tools (Thái Sơn already embeds `ECUS.AI` inside `ECUS5-VNACCS`). Target SME wedges: automated contract-rate vs monthly freight-statement audit (`D×R×C` volumetric weight, KCN/overtime/remote surcharges), `MISA/FAST` export, and `Debit Note <-> eDO <-> Dem/Det` countdown approval.
- **VN Driver Hours Law Update (effective `01/07/2026`)**: The hard `10h/day & 48h/week` cap from the 2024 Road Traffic Safety Law (enforced Jan 2025) was **abolished effective `01/07/2026`** (reverted to Labor Code limits), while the **`<= 4 hours` continuous driving limit** remains mandatory (with force-majeure exceptions). Always re-verify live transport decrees before hardcoding dispatch rules.
- **B2B Custom Logistics Sponsor & R&D Pre-Build Gate**: `90–95%` of VN logistics SMEs lack internal R&D/BA teams; digitizing undocumented Zalo/Excel chaos causes *Garbage In, Garbage Out* and post-go-live abandonment. NEVER write code until the sponsoring enterprise commits an Ops/BA owner (`>= 4–8h/week`) and signs off a **Business Blueprint Pack** (rate cards & surcharge rules, SOP + top 10 field exceptions, 30–50 anonymized real POD/Debit Note/Excel samples, credit/payout rules, and `0-API Day 1` accounting boundary). If no SOP exists, mandate a 2-week Discovery & Shadowing Phase 0 first.

## Red Flags
- Running MRP on inaccurate BOM scrap rates or uncounted phantom inventory (`Inventory Accuracy < 98%`).
- Calculating OEE with artificial "zero planned time" exclusions that hide chronic changeover losses.
- Failing to allocate freight/duties into SKU landed cost, overstating gross margin on imported goods.
- Starting custom B2B logistics software without a sponsor-owned SOP, real sample documents, and a designated Ops/BA decision-maker (guaranteed scope creep and post-go-live abandonment).
- Hardcoding obsolete 2025 `10h/day` or `48h/week` Vietnam driver caps after the `01/07/2026` statutory repeal.
