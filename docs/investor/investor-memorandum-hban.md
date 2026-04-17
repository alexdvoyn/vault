# LemonVault — Investor Memorandum

## Prepared for Huntington Bancshares Incorporated (HBAN)

**Confidential — April 2026**

---

## Table of Contents

1. [Executive Summary](#1--executive-summary)
2. [Company Overview](#2--company-overview)
3. [Problem Statement](#3--problem-statement)
4. [Solution — LemonVault Platform](#4--solution--lemonvault-platform)
5. [Technology & Architecture](#5--technology--architecture)
6. [Product Capabilities — Deep Dive](#6--product-capabilities--deep-dive)
7. [Market Opportunity](#7--market-opportunity)
8. [Business Model & Pricing](#8--business-model--pricing)
9. [Competitive Landscape](#9--competitive-landscape)
10. [Strategic Rationale — HBAN Alignment](#10--strategic-rationale--hban-alignment)
11. [Go-to-Market Strategy](#11--go-to-market-strategy)
12. [Current Traction & Product Readiness](#12--current-traction--product-readiness)
13. [Financial Projections](#13--financial-projections)
14. [Risk Factors & Mitigations](#14--risk-factors--mitigations)
15. [Investment Terms & Use of Proceeds](#15--investment-terms--use-of-proceeds)
16. [Appendices](#16--appendices)

---

## 1 · Executive Summary

LemonVault is the first on-premises AI platform that provides regulated financial institutions with **continuous, evidence-verified compliance posture scoring**. Unlike legacy GRC tools that produce point-in-time snapshots, LemonVault continuously assesses compliance posture against regulatory frameworks, detects control drift in real time, tracks evidence freshness, and produces audit-ready evidence packs — all without sending a single byte of data to the cloud.

**We are seeking a strategic partnership and investment from Huntington Bancshares Incorporated** to deploy LemonVault as a compliance intelligence layer within Huntington's infrastructure, co-develop US banking regulation frameworks, and scale across the combined Huntington–Cadence–Veritex entity.

### Key Highlights

- **Product:** Fully operational AI compliance platform with continuous posture scoring, drift detection, and tamper-evident audit trails
- **Market:** Global RegTech market valued at $19–25 B (2025), growing at 18–21% CAGR to $105–144 B by 2034
- **Differentiation:** On-premises, zero-cloud-exposure AI — addresses the #1 barrier to AI adoption in regulated banking
- **Strategic Fit:** Directly supports HBAN's Cadence/Veritex integration, Alloy Partners venture studio thesis, and $200 M cost synergy targets
- **Business Model:** Recurring SaaS-style licensing with enterprise expansion revenue

---

## 2 · Company Overview

### Mission

To give every regulated business a continuous, evidence-verified understanding of their compliance posture — so they know where they stand every day, not just when auditors arrive.

### Company Facts

| Detail | Value |
|---|---|
| **Company Name** | LemonVault |
| **Stage** | Early-stage / venture |
| **Product Status** | Fully functional platform — production-ready |
| **Contact** | hello@lemonvault.io |
| **Website** | lemonvault.io |
| **Primary Market** | Regulated financial services (banks, payment institutions, investment firms, e-money institutions) |
| **Geography** | EU and US-regulated institutions (initial focus), global applicability |

### Core IP and Trademarks

- **PostureIQ™** — Continuous AI-driven compliance posture scoring
- **DriftGuard™** — Real-time control drift detection and alerting
- **EvidenceChain™** — Tamper-evident, SHA-256 hash-chained evidence trail
- **RegRadar™** — Regulatory change impact mapping
- **ExamReady™** — AI regulatory examination simulator

---

## 3 · Problem Statement

### The Compliance Burden in Banking

Compliance teams at large financial institutions operate under extraordinary pressure:

1. **Manual evidence collection** — Policies, audit results, training records, and risk assessments are spread across file shares, email, ticketing systems, and legacy databases. Gathering evidence for a single regulatory examination can consume thousands of person-hours.

2. **Point-in-time assessments** — Traditional GRC tools evaluate compliance posture quarterly or annually. Between assessments, control drift goes undetected. When evidence expires, no one is alerted until the next review cycle.

3. **M&A integration complexity** — Each acquisition (e.g., Cadence Bank, Veritex Holdings) introduces entirely new compliance surfaces: new frameworks, new policies, new evidence stores, and new control owners. Harmonizing compliance across a combined entity is one of the most expensive and time-consuming elements of post-merger integration.

4. **Cloud data sovereignty concerns** — While cloud-based AI compliance tools exist, regulated institutions face material restrictions on sending sensitive compliance data, customer information, and internal audit artifacts to third-party cloud environments. Data sovereignty requirements, third-party risk policies, and regulatory expectations often prohibit or severely constrain cloud AI adoption.

5. **Examiner expectations are rising** — Regulators (OCC, FDIC, Federal Reserve, CBI, ECB) increasingly expect continuous compliance monitoring and real-time evidence availability — not binders produced weeks after a request.

### Quantifying the Problem for HBAN

| Metric | Estimate |
|---|---|
| Annual compliance FTE cost (large US bank) | $50–120 M |
| Hours spent per regulatory examination | 5,000–15,000 person-hours |
| Cost of remediation per material finding | $1–5 M |
| Integration compliance cost per acquisition | $10–30 M |
| Regulatory fine risk (AML/BSA alone) | $100 M+ |

**For Huntington — simultaneously integrating Cadence ($48 B assets) and Veritex ($12 B assets) into a combined $225 B+ entity — the compliance integration burden is a nine-figure operational challenge.**

---

## 4 · Solution — LemonVault Platform

LemonVault transforms compliance from a periodic, manual exercise into **continuous, AI-driven posture intelligence** — deployed entirely on the institution's own infrastructure.

### Platform Architecture

```
┌───────────────────────────────────────────────────────────────────┐
│                     CUSTOMER INFRASTRUCTURE                      │
│                                                                   │
│  ┌─────────────┐   ┌───────────────────┐   ┌──────────────────┐  │
│  │  Document    │   │   LemonVault      │   │   Outputs        │  │
│  │  Sources     │──▶│   Core Engine     │──▶│                  │  │
│  │             │   │                   │   │  • Posture Score  │  │
│  │  • Policies  │   │  ┌─────────────┐  │   │  • Drift Alerts  │  │
│  │  • Evidence  │   │  │ Local LLM   │  │   │  • Evidence Packs│  │
│  │  • Audits    │   │  │ (Ollama)    │  │   │  • Audit Reports │  │
│  │  • Controls  │   │  └─────────────┘  │   │  • Hash Chain    │  │
│  └─────────────┘   │  ┌─────────────┐  │   └──────────────────┘  │
│                    │  │ FAISS       │  │                          │
│                    │  │ Vector DB   │  │                          │
│                    │  └─────────────┘  │                          │
│                    └───────────────────┘                          │
│                                                                   │
│  JWT/RBAC Authentication · SHA-256 Audit Chain · REST API         │
└───────────────────────────────────────────────────────────────────┘
```

### Key Design Principles

- **Zero cloud exposure** — All AI inference, document indexing, and scoring happens locally using Ollama-compatible local LLMs (Llama 3, Mistral, Phi-3)
- **Tamper-evident audit trail** — Every action is recorded in a SHA-256 hash-chained, append-only JSONL audit log with cryptographic integrity verification
- **Matter-scoped isolation** — Every compliance engagement is isolated in its own matter workspace for clean separation of concerns
- **Framework-agnostic** — Supports any compliance framework expressed as structured controls with evidence guidance
- **API-first architecture** — Full REST API (FastAPI) enables integration with existing bank systems, SIEM platforms, and dashboards

---

## 5 · Technology & Architecture

### Technology Stack

| Component | Technology | Purpose |
|---|---|---|
| Backend API | FastAPI (Python) | REST API with JWT/RBAC authentication |
| AI Engine | Ollama (local LLMs) | AI inference — no cloud dependencies |
| Models | Llama 3, Mistral, Phi-3 | Configurable model selection per deployment |
| Embeddings | nomic-embed-text | Document embedding for semantic search |
| Vector Store | FAISS (Meta) | In-process vector similarity search |
| Document Parsing | Custom parsers | PDF, DOCX, TXT, Markdown with optional OCR |
| Audit Integrity | SHA-256 JSONL chain | Tamper-evident append-only event log |
| Desktop Distribution | Electron + PyInstaller | macOS DMG packaging for easy deployment |
| Frontend | Vite + vanilla JS | Lightweight demo and operational UI |

### Architecture Characteristics

| Characteristic | Description |
|---|---|
| **Deployment** | On-premises, single-node or multi-node (FAISS → pgvector upgrade path) |
| **Authentication** | JWT bearer tokens with role-based access control (admin, user, readonly) |
| **Data Isolation** | Matter-scoped — all document indexing and retrieval is per-matter |
| **Audit Integrity** | Cryptographic hash chain with admin-only verification endpoint |
| **Extensibility** | Plugin-friendly framework definitions (JSON); new frameworks added without code changes |
| **Model Flexibility** | Any Ollama-compatible model — supports air-gapped deployment |

### Security Controls

- **No data egress** — all processing is local; no outbound network calls to cloud AI services
- **JWT + RBAC** — role-based access with configurable token expiry
- **Tamper-evident logging** — SHA-256 hash chaining detects any modification to the audit trail
- **File-level locking** — cross-platform write protection for concurrent audit log access
- **Input validation** — strict schema validation on all API endpoints

---

## 6 · Product Capabilities — Deep Dive

### 6.1 PostureIQ™ — Continuous Compliance Posture Scoring

PostureIQ is the core assessment engine. For each control in a compliance framework, the AI:

1. Retrieves relevant evidence from the indexed document corpus using semantic search (RAG architecture)
2. Evaluates the evidence against the control's description and evidence guidance
3. Produces a structured assessment: **status** (compliant / partial / non-compliant / insufficient evidence), **confidence score**, **finding narrative**, **gaps**, and **recommendations**
4. Computes an aggregate posture score across all controls

Assessment results are produced as `PostureSnapshot` objects containing per-control `PostureScore` records with full audit provenance.

### 6.2 DriftGuard™ — Real-Time Drift Detection

DriftGuard compares sequential posture snapshots to detect:

| Drift Type | Description |
|---|---|
| `score_decrease` | A control's posture score has degraded since last assessment |
| `evidence_expired` | Evidence supporting a control has exceeded its freshness window |
| `new_gap` | A control previously compliant now shows compliance gaps |
| `status_degraded` | A control's status has moved from compliant to partial/non-compliant |

Drift alerts include the specific control, previous and current scores/statuses, and a recommended action. Configurable **evidence freshness rules** allow institutions to define how long different evidence types remain valid (e.g., penetration tests: 365 days, board minutes: 90 days).

### 6.3 EvidenceChain™ — Tamper-Evident Audit Trail

Every action in LemonVault is recorded in an append-only JSONL audit log with:

- RFC 3339 UTC timestamps
- User identity (from JWT claims)
- Action type, associated files, model used, and application version
- **Cryptographic hash chaining** — each entry includes a `prev_hash` and `hash` (SHA-256 over the canonical entry payload)

Administrators can verify the integrity of the entire chain via a dedicated API endpoint. Any tampering is immediately detectable.

### 6.4 RegRadar™ — Regulatory Change Impact Mapping

When regulatory frameworks are updated (new controls, modified requirements, or deprecated provisions), RegRadar maps the changes against the institution's existing posture snapshots to show:

- Which controls are affected by the regulatory change
- What evidence gaps the change introduces
- Recommended remediation actions

### 6.5 ExamReady™ — AI Examination Simulator

ExamReady simulates regulatory examination scenarios by:

- Generating examiner-style questions based on framework controls
- Testing the evidence base's ability to withstand adversarial scrutiny
- Identifying weak spots before a real examination occurs

### 6.6 Evidence Pack Generation

LemonVault generates audit-ready evidence packs with:

- Source-level citations linking findings to specific document sections
- Structured markdown reports for regulatory submission
- Exportable formats compatible with regulatory filing requirements

---

## 7 · Market Opportunity

### Global RegTech Market

| Metric | Value | Source |
|---|---|---|
| Market size (2025) | $19–25 B | Fortune Business Insights, Grand View Research |
| CAGR (2025–2034) | 18–21% | Multiple industry reports |
| Projected size (2034) | $105–144 B | Fortune Business Insights |
| Financial services share | ~45–48% | Grand View Research |
| North America share | ~35–41% | Grand View Research |

### Target Segments

| Segment | Characteristics | LemonVault Fit |
|---|---|---|
| **Tier 1–2 Banks ($10 B+ assets)** | Complex regulatory landscape, data sovereignty requirements, large compliance teams | Primary target — PostureIQ replaces manual assessment |
| **Payment & E-Money Institutions** | DORA, AML/CDD, PSD2 compliance requirements | Strong fit — purpose-built frameworks |
| **Investment Firms & Fund Services** | MiFID II, UCITS, AIFMD, and cross-jurisdictional requirements | Roadmap target — framework extensibility |
| **Insurance Companies** | Solvency II, IDD, and operational resilience requirements | Addressable with custom frameworks |

### The On-Premises AI Gap

Over 65% of current RegTech deployments are cloud-based. However, the largest and most regulated institutions — those with the highest compliance budgets — are the **least able** to adopt cloud-based AI for compliance. This creates a significant underserved market:

- **Institutions with $10 B+ in assets** that require data sovereignty
- **Entities under OCC, Fed, ECB, or CBI direct supervision** where cloud AI raises supervisory concerns
- **Post-M&A environments** where compliance data from multiple entities cannot be co-mingled in third-party clouds
- **Air-gapped or restricted network environments** (defense contractors, critical infrastructure operators)

**Estimated addressable market for on-premises compliance AI: $2–4 B annually and growing.**

---

## 8 · Business Model & Pricing

### Pricing Tiers

| Tier | Monthly Price | Users | Matters | Key Features |
|---|---|---|---|---|
| **Pilot** | €1,500 | Up to 10 | 1 | Onboarding included, 2-week setup |
| **Team** | €2,500 | Up to 25 | Unlimited | Priority support, advanced integrations |
| **Enterprise** | Custom | Unlimited | Unlimited | Multi-department, custom integrations, dedicated support |

### Revenue Streams

| Stream | Description | Margin Profile |
|---|---|---|
| **Subscription Licensing** | Recurring monthly/annual platform licensing | High (80%+) |
| **Professional Services** | Onboarding, framework customization, integration consulting | Medium (50–60%) |
| **Expansion Revenue** | Additional matters, users, frameworks, departments | Very high (90%+) |
| **M&A Integration Services** | Compliance harmonization for acquired entities | Medium-high (60–70%) |

### Unit Economics (Target)

| Metric | Target |
|---|---|
| Annual Contract Value (Enterprise) | €100–500 K |
| Customer Acquisition Cost | <6 months ACV |
| Net Revenue Retention | >120% |
| Gross Margin | 75–85% |
| Payback Period | <12 months |

### Revenue Expansion Levers

1. **Framework expansion** — Each new regulatory framework (SOX, Basel, FFIEC) creates upsell opportunity within existing accounts
2. **Department rollout** — Initial pilot in one compliance function → expansion to risk, audit, legal
3. **M&A multiplier** — Each acquisition by a customer creates demand for additional matter workspaces and integration services
4. **Seat expansion** — As continuous compliance becomes embedded in operations, user count grows naturally

---

## 9 · Competitive Landscape

### Market Positioning

```
                    Cloud-Based                     On-Premises
                ┌──────────────────┬──────────────────────┐
                │                  │                      │
   Continuous   │  (Emerging       │    ★ LemonVault      │
   AI-Driven    │   cloud AI GRC)  │                      │
                │                  │    Only player with   │
                │                  │    continuous posture  │
                │                  │    + on-prem AI        │
                ├──────────────────┼──────────────────────┤
                │                  │                      │
   Periodic /   │  ServiceNow GRC  │    Archer, MetricStream│
   Manual       │  Workiva         │    BWise              │
                │  OneTrust        │                      │
                │                  │                      │
                └──────────────────┴──────────────────────┘
```

### Competitive Comparison

| Capability | LemonVault | ServiceNow GRC | Archer (Archer/RSA) | OneTrust | Workiva |
|---|---|---|---|---|---|
| Continuous AI posture scoring | ✅ | ❌ | ❌ | ⚠️ Limited | ❌ |
| On-premises deployment | ✅ | ❌ | ✅ | ❌ | ❌ |
| Real-time drift detection | ✅ | ❌ | ❌ | ❌ | ❌ |
| Local AI (no cloud data exposure) | ✅ | ❌ | ❌ | ❌ | ❌ |
| Tamper-evident audit chain | ✅ | ⚠️ | ⚠️ | ⚠️ | ⚠️ |
| Evidence freshness tracking | ✅ | ❌ | ❌ | ❌ | ❌ |
| AI exam simulation | ✅ | ❌ | ❌ | ❌ | ❌ |
| Framework extensibility | ✅ | ✅ | ✅ | ✅ | ⚠️ |
| Time to value | Weeks | Months | Months | Months | Months |

### Competitive Advantages

1. **Only on-premises AI compliance platform** — no direct competitor offers continuous AI-driven posture scoring without cloud data exposure
2. **Speed to value** — 2-week pilot setup vs. months for legacy GRC platforms
3. **Drift detection** — no competitor offers real-time, automated control drift detection with evidence freshness tracking
4. **M&A integration utility** — matter-scoped architecture is purpose-built for multi-entity compliance management
5. **Cryptographic audit integrity** — SHA-256 hash-chained audit trail exceeds the integrity guarantees of any competitor

---

## 10 · Strategic Rationale — HBAN Alignment

### Why LemonVault for Huntington

Huntington Bancshares is at an inflection point. The simultaneous integration of Cadence Bank and Veritex Holdings, combined with HBAN's stated commitment to technology-enabled growth and digital innovation, creates a compelling strategic opportunity for LemonVault.

### Alignment Map

| HBAN Strategic Priority | LemonVault Value Proposition | Impact |
|---|---|---|
| **Cadence Bank integration** (closed Feb 2026, $48 B assets) | Multi-matter workspaces allow parallel compliance tracking across legacy Cadence and Huntington control environments | Accelerate compliance harmonization; reduce integration risk |
| **Veritex Holdings integration** (closed Jan 2026, $12 B assets) | Separate matter workspace for Veritex — assess posture independently, then harmonize | Same platform, seamless expansion |
| **$200 M/year cost synergy target (Cadence)** | Automates manual evidence gathering and assessment processes currently performed by compliance FTEs | Direct contribution to cost synergy realization |
| **10–11% core expense growth (2026)** | LemonVault deployment cost is a fraction of equivalent manual FTE spend for continuous compliance monitoring | Higher compliance coverage at lower incremental cost |
| **Alloy Partners venture studio** | LemonVault is a venture-stage compliance AI platform that fits the studio's thesis of building "high-impact solutions in finance and technology" | Natural strategic investment candidate |
| **Huntington Corporate Ventures** | HBAN's internal venture arm has signaled acceleration of fintech venturing activities | LemonVault fills a direct portfolio gap in compliance/regtech AI |
| **Data sovereignty requirements** | Fully on-premises — no compliance data, customer information, or internal audit materials leave Huntington's infrastructure | Eliminates cloud AI third-party risk concerns |
| **Regulatory examiner expectations** | OCC and Federal Reserve increasingly expect continuous monitoring capabilities | LemonVault provides the continuous posture evidence that satisfies modern examination standards |
| **Digital-first banking strategy** | API-first architecture integrates with Huntington's existing technology stack | Embeds into existing workflows, not a bolt-on |

### Proposed Engagement Model

**Phase 1 — Pilot (Months 1–3)**
- Deploy LemonVault in a contained compliance function (e.g., DORA/ICT Risk or AML/CDD)
- 10 users, single matter workspace
- Validate posture scoring accuracy, drift detection utility, and evidence pack quality
- Define success metrics jointly with Huntington compliance leadership

**Phase 2 — Expansion (Months 4–8)**
- Expand to multiple frameworks and matter workspaces
- Onboard Cadence and Veritex compliance data as separate matters
- Co-develop US banking frameworks (FFIEC, OCC guidance, SOX controls)
- Increase to 25+ users across compliance, risk, and internal audit

**Phase 3 — Enterprise Scale (Months 9–12+)**
- Multi-department rollout across the combined entity
- Custom integrations with Huntington's SIEM, GRC, and reporting systems
- Posture dashboard embedded in executive compliance reporting
- Strategic investment formalized through Huntington Corporate Ventures or Alloy Partners

---

## 11 · Go-to-Market Strategy

### Initial Target Customers

1. **Tier 1–2 US and EU banks** undergoing M&A integration or significant regulatory change
2. **Payment and e-money institutions** subject to DORA, AML/CDD, and PSD2
3. **Investment firms and fund service providers** with cross-jurisdictional compliance requirements

### Sales Motion

- **Enterprise direct sales** — targeted outreach to Chief Compliance Officers, Chief Risk Officers, and Heads of Internal Audit at qualified institutions
- **Pilot-to-expand** — start with a focused pilot (1 framework, 1 department) and expand based on demonstrated value
- **Strategic partnerships** — partner with consulting firms (Big 4, specialized compliance consultancies) who deliver GRC advisory and need a technology platform
- **Venture studio partnerships** — collaborate with bank-sponsored innovation programs (e.g., HBAN's Alloy Partners) to co-build and deploy

### Channel Strategy

| Channel | Role | Timeline |
|---|---|---|
| Direct enterprise sales | Primary revenue driver | Now |
| Big 4 consulting partnerships | Referral and implementation partner | Year 1–2 |
| Bank venture studios | Strategic investment + deployment | Now (HBAN first) |
| Industry conferences (RegTech, compliance) | Brand awareness and lead generation | Ongoing |

---

## 12 · Current Traction & Product Readiness

### Product Status

| Component | Status |
|---|---|
| Core AI posture engine | ✅ Operational |
| DORA framework (14 controls) | ✅ Fully modeled |
| AML/CDD framework (10 controls) | ✅ Fully modeled |
| Continuous posture assessment | ✅ Operational — per-control scoring with findings, gaps, recommendations |
| Drift detection & alerting | ✅ Operational — 4 drift types with recommended actions |
| Evidence freshness rules | ✅ Operational — configurable per evidence type and framework |
| Posture history & trending | ✅ Operational — multi-snapshot comparison |
| Posture dashboard API | ✅ Operational — multi-framework overview with trends |
| Evidence pack generation | ✅ Operational — source-cited markdown reports |
| SHA-256 audit chain | ✅ Operational — with integrity verification endpoint |
| JWT/RBAC authentication | ✅ Operational — admin/user/readonly roles |
| Document parsing (PDF, DOCX, TXT, MD) | ✅ Operational — with optional OCR for scanned PDFs |
| Desktop distribution (macOS DMG) | ✅ Operational — Electron + PyInstaller packaging |
| REST API documentation | ✅ Auto-generated OpenAPI/Swagger docs |
| Test suite | ✅ Passing — 74+ automated tests |

### Technology Validation

- **Local LLM inference** confirmed working across Llama 3, Mistral, and Phi-3 models
- **FAISS vector store** delivering sub-second semantic retrieval on compliance document corpora
- **Audit chain integrity** verified through automated hash chain verification
- **Cross-platform deployment** tested on macOS with Linux support

---

## 13 · Financial Projections

### Revenue Projections (Illustrative)

| Year | Customers | Avg. ACV | ARR | Notes |
|---|---|---|---|---|
| Year 1 | 3–5 | €50 K | €150–250 K | Pilot customers, including HBAN |
| Year 2 | 10–15 | €120 K | €1.2–1.8 M | Expansion revenue + new logos |
| Year 3 | 25–35 | €200 K | €5–7 M | Enterprise scale + US framework portfolio |
| Year 4 | 50–70 | €250 K | €12.5–17.5 M | Multi-geography, multi-framework dominance |

### Key Assumptions

- Year 1 focuses on pilot deployments and co-development with strategic partners
- Net revenue retention of 120%+ driven by framework and department expansion
- Average enterprise ACV grows as institutions adopt more frameworks and scale users
- Professional services revenue (not shown separately) adds 15–20% to ARR figures

### Path to Profitability

- **Gross margin** target: 75–85% (software licensing is the primary revenue stream)
- **Operating breakeven** targeted at Year 3 (~€5 M ARR)
- **Capital efficiency** driven by on-premises deployment model (no cloud infrastructure costs at scale)

---

## 14 · Risk Factors & Mitigations

| Risk | Severity | Mitigation |
|---|---|---|
| **Enterprise sales cycle length** | Medium | Pilot-to-expand model reduces initial commitment; HBAN partnership validates product for peer institutions |
| **Regulatory framework changes** | Low | Framework definitions are JSON-based and updatable without code changes; RegRadar™ maps impact of changes |
| **Local LLM accuracy** | Medium | Assessment confidence scores flag low-quality outputs; multi-model support allows optimization; human-in-the-loop review for critical controls |
| **Competition from large GRC vendors** | Medium | Incumbents lack on-premises AI capabilities and would need 12–24 months to build; LemonVault has first-mover advantage |
| **Cloud AI accuracy improvements** | Low | LemonVault's value proposition is data sovereignty + continuous monitoring, not just AI accuracy; customers who need on-prem will always need on-prem |
| **Key person risk** | Medium | Platform architecture is well-documented; core engine is modular and maintainable; investment funds team expansion |
| **Model dependency (Ollama)** | Low | Ollama is open-source; architecture supports any compatible inference server; models are interchangeable |
| **Scalability (single-node FAISS)** | Medium | Clear upgrade path to pgvector or ChromaDB for multi-node deployments; no architectural refactor required |

---

## 15 · Investment Terms & Use of Proceeds

### The Ask

We are seeking a **strategic investment and partnership** from Huntington Bancshares Incorporated. The engagement would include:

1. **Pilot deployment** within Huntington's compliance and risk infrastructure
2. **Co-development partnership** to build US banking regulation frameworks (FFIEC, SOX, OCC guidelines)
3. **Strategic investment** through Huntington Corporate Ventures or the Alloy Partners venture studio
4. **Enterprise licensing agreement** for deployment across the combined Huntington–Cadence–Veritex entity

### Use of Proceeds

| Category | Allocation | Purpose |
|---|---|---|
| **Engineering & Product** | 50% | Expand engineering team; build US banking frameworks; scale infrastructure; enhance AI engine |
| **Go-to-Market & Sales** | 25% | Enterprise sales team; marketing; industry events; partner development |
| **Compliance & Certifications** | 15% | SOC 2 Type II, ISO 27001, and relevant security certifications to support enterprise adoption |
| **Operations & Administration** | 10% | Legal, finance, and operational infrastructure |

### Investor Value Proposition

| Benefit | Description |
|---|---|
| **Strategic deployment** | First institutional deployment — shapes product roadmap to HBAN's needs |
| **Preferred pricing** | Founding customer economics — significant discount to list pricing |
| **Board/advisory representation** | Input into product direction and framework prioritization |
| **Equity participation** | Early-stage valuation — significant upside potential in a $100 B+ addressable market |
| **Competitive advantage** | First large US bank with continuous AI compliance posture intelligence |
| **Integration accelerator** | Compliance harmonization tool for Cadence and Veritex integration — delivers immediate operational value |

---

## 16 · Appendices

### Appendix A — Supported Frameworks (Current)

#### DORA — Digital Operational Resilience Act (14 Controls)

| Control ID | Title | Category | Criticality |
|---|---|---|---|
| DORA-ICT-5.1 | ICT Risk Management Framework | ICT Risk Management | High |
| DORA-ICT-5.2 | ICT Risk Management Governance | ICT Risk Management | High |
| DORA-ICT-6.1 | ICT Systems Identification and Classification | ICT Risk Management | High |
| DORA-ICT-6.2 | ICT Risk Assessment Process | ICT Risk Management | High |
| DORA-ICT-7.1 | ICT Security Policies | ICT Security | High |
| DORA-ICT-7.2 | ICT Security Controls Implementation | ICT Security | High |
| DORA-INC-17.1 | ICT Incident Management Process | Incident Reporting | High |
| DORA-INC-17.2 | ICT Incident Classification | Incident Reporting | High |
| DORA-INC-19.1 | Major ICT Incident Reporting | Incident Reporting | High |
| DORA-TPR-28.1 | Third-Party ICT Risk Policy | Third-Party Risk | High |
| DORA-TPR-28.2 | Register of ICT Third-Party Providers | Third-Party Risk | High |
| DORA-TPR-30.1 | Key Contractual Provisions | Third-Party Risk | High |
| DORA-TEST-24.1 | General ICT Testing Requirements | Resilience Testing | Medium |
| DORA-TEST-25.1 | Threat-Led Penetration Testing | Resilience Testing | High |

#### AML/CDD — Ireland CJA 2010 & CBI Expectations (10 Controls)

| Control ID | Title | Category | Criticality |
|---|---|---|---|
| AML-CDD-1.1 | Customer Identification Programme | Customer Due Diligence | High |
| AML-CDD-1.2 | Beneficial Ownership Identification | Customer Due Diligence | High |
| AML-CDD-2.1 | Customer Risk Assessment | Risk Assessment | High |
| AML-CDD-2.2 | Enhanced Due Diligence for High-Risk Customers | Enhanced Due Diligence | High |
| AML-CDD-3.1 | Ongoing Monitoring | Ongoing Monitoring | High |
| AML-CDD-3.2 | Transaction Monitoring | Ongoing Monitoring | High |
| AML-SAR-4.1 | Suspicious Activity Reporting Procedures | Reporting | High |
| AML-SAR-4.2 | Internal Escalation Process | Reporting | Medium |
| AML-TRAIN-5.1 | Staff AML Training Programme | Training | Medium |
| AML-TRAIN-5.2 | Training Records and Assessment | Training | Medium |

### Appendix B — API Endpoint Summary

| Endpoint | Method | Description |
|---|---|---|
| `/api/posture/assess` | POST | Run full posture assessment for a matter/framework |
| `/api/posture/history` | GET | Retrieve posture snapshot history |
| `/api/posture/drift` | POST | Compare snapshots and detect drift |
| `/api/posture/dashboard` | GET | Multi-framework posture dashboard with trends |
| `/api/posture/freshness-rules` | GET/POST | Manage evidence freshness rules |
| `/api/posture/report` | POST | Export posture snapshot as Markdown report |
| `/api/index/upload` | POST | Upload and index documents |
| `/api/query` | POST | RAG query against indexed documents |
| `/api/evidence/pack` | POST | Generate audit-ready evidence pack |
| `/api/audit/log` | GET | Retrieve audit trail |
| `/api/audit/verify` | GET | Verify audit chain integrity |
| `/api/auth/dev-token` | POST | Generate development JWT token |
| `/api/health` | GET | Health check |

### Appendix C — Deployment Requirements

| Requirement | Specification |
|---|---|
| Operating System | macOS, Linux |
| Python | ≥ 3.11 |
| Node.js | ≥ 18 (for desktop distribution) |
| Ollama | Latest (local LLM inference) |
| RAM | 16 GB+ recommended (for local LLM inference) |
| Storage | 10 GB+ for models and vector store |
| Network | No outbound internet required after initial model download |

---

*This Investor Memorandum is confidential and has been prepared solely for Huntington Bancshares Incorporated and its authorized representatives. This document does not constitute an offer to sell or a solicitation of an offer to buy any securities. The financial projections contained herein are illustrative and based on assumptions that may not be realized. Past performance is not indicative of future results. All trademarks referenced herein are the property of their respective owners.*
