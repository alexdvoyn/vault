# LemonVault — Investor Memorandum

## Prepared for HBAN (Halo Business Angel Network)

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
10. [Go-to-Market Strategy](#10--go-to-market-strategy)
11. [Current Traction & Product Readiness](#11--current-traction--product-readiness)
12. [Financial Projections](#12--financial-projections)
13. [Risk Factors & Mitigations](#13--risk-factors--mitigations)
14. [Investment Terms & Use of Proceeds](#14--investment-terms--use-of-proceeds)
15. [Appendices](#15--appendices)

---

## 1 · Executive Summary

LemonVault is the first on-premises AI platform that provides regulated financial institutions with **continuous, evidence-verified compliance posture scoring**. Unlike legacy GRC tools that produce point-in-time snapshots, LemonVault continuously assesses compliance posture against regulatory frameworks, detects control drift in real time, tracks evidence freshness, and produces audit-ready evidence packs — all without sending a single byte of data to the cloud.

**We are seeking angel investment through HBAN** to fund go-to-market execution, first enterprise pilot deployments, and security certifications that will unlock enterprise sales.

### Key Highlights

| | |
|---|---|
| **Product** | Fully operational AI compliance platform with continuous posture scoring, drift detection, and tamper-evident audit trails |
| **Market** | Global RegTech market valued at $19–25 B (2025), growing at 18–21% CAGR to $105–144 B by 2034 |
| **Differentiation** | On-premises, zero-cloud-exposure AI — addresses the #1 barrier to AI adoption in regulated financial services |
| **Beachhead** | Ireland- and EU-regulated financial services firms subject to DORA, AML/CDD, and CBI supervision |
| **Business Model** | Recurring SaaS-style licensing with high gross margins (75–85%) and strong expansion economics |
| **Stage** | Product built. Seeking first paying customers and angel investment to fund go-to-market |
| **Ask** | €250,000 angel round via HBAN |

---

## 2 · Company Overview

### Mission

To give every regulated business a continuous, evidence-verified understanding of their compliance posture — so they know where they stand every day, not just when auditors arrive.

### Company Facts

| Detail | Value |
|---|---|
| **Company Name** | LemonVault |
| **Stage** | Pre-revenue / angel |
| **Product Status** | Fully functional platform — production-ready |
| **Contact** | hello@lemonvault.io |
| **Website** | lemonvault.io |
| **Primary Market** | Regulated financial services (banks, payment institutions, e-money firms, investment companies) |
| **Initial Geography** | Ireland and EU — expanding to US and global |

### Core IP and Trademarks

- **PostureIQ™** — Continuous AI-driven compliance posture scoring
- **DriftGuard™** — Real-time control drift detection and alerting
- **EvidenceChain™** — Tamper-evident, SHA-256 hash-chained evidence trail
- **RegRadar™** — Regulatory change impact mapping
- **ExamReady™** — AI regulatory examination simulator

---

## 3 · Problem Statement

### The Compliance Burden in Financial Services

Compliance teams at regulated financial institutions operate under extraordinary pressure:

1. **Manual evidence collection** — Policies, audit results, training records, and risk assessments are spread across file shares, email, ticketing systems, and legacy databases. Gathering evidence for a single regulatory examination can consume thousands of person-hours.

2. **Point-in-time assessments** — Traditional GRC tools evaluate compliance posture quarterly or annually. Between assessments, control drift goes undetected. When evidence expires, no one is alerted until the next review cycle.

3. **Cloud data sovereignty concerns** — While cloud-based AI compliance tools exist, regulated institutions face material restrictions on sending sensitive compliance data, customer information, and internal audit artifacts to third-party cloud environments. GDPR, CBI expectations, and data sovereignty requirements often prohibit or severely constrain cloud AI adoption.

4. **Examiner expectations are rising** — Regulators (CBI, ECB, EBA, OCC) increasingly expect continuous compliance monitoring and real-time evidence availability — not binders produced weeks after a request.

5. **Regulatory complexity is growing** — DORA, MiCA, PSD2, AML 6th Directive, and evolving CBI expectations create an ever-expanding matrix of controls that must be monitored continuously.

### Quantifying the Problem

| Metric | Estimate |
|---|---|
| Annual compliance cost (mid-size regulated firm) | €5–20 M |
| Hours spent per regulatory examination | 2,000–10,000 person-hours |
| Cost of remediation per material finding | €500 K–5 M |
| Regulatory fine risk (AML alone, EU) | €10 M+ |
| Average GRC tool implementation time | 6–18 months |
| Manual compliance processes that could be automated | 40–60% |

**European financial institutions collectively spend over €100 B per year on compliance. The tools they use today are manual, periodic, and cloud-dependent. There is a massive opportunity for an AI-native, on-premises solution.**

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
- **API-first architecture** — Full REST API (FastAPI) enables integration with existing customer systems, SIEM platforms, and dashboards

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
| Europe share | ~28–32% | Grand View Research |

### Target Segments

| Segment | Characteristics | LemonVault Fit |
|---|---|---|
| **Banks (€1 B+ assets)** | Complex regulatory landscape, data sovereignty requirements, large compliance teams | Primary target — PostureIQ replaces manual assessment |
| **Payment & E-Money Institutions** | DORA, AML/CDD, PSD2 compliance requirements | Strong fit — purpose-built DORA and AML frameworks |
| **Investment Firms & Fund Services** | MiFID II, UCITS, AIFMD, and cross-jurisdictional requirements | Roadmap target — framework extensibility |
| **Insurance Companies** | Solvency II, IDD, and operational resilience requirements | Addressable with custom frameworks |

### The On-Premises AI Gap

Over 65% of current RegTech deployments are cloud-based. However, the largest and most regulated institutions — those with the highest compliance budgets — are the **least able** to adopt cloud-based AI for compliance. This creates a significant underserved market:

- **Institutions with €1 B+ in assets** that require data sovereignty
- **Entities under CBI, ECB, or EBA direct supervision** where cloud AI raises supervisory concerns
- **GDPR-sensitive environments** where compliance data cannot be processed by third-party cloud providers
- **Air-gapped or restricted network environments** (critical infrastructure, defense)

### Irish and EU Market Opportunity

Ireland is a uniquely attractive beachhead:

- **Over 400 regulated financial services firms** supervised by the Central Bank of Ireland
- **Major international banks, payment institutions, and fund administrators** headquartered or operating in Ireland
- **DORA mandatory from January 2025** — creating immediate demand for ICT risk compliance tooling
- **AML/CDD under intensified CBI scrutiny** — firms need continuous evidence of compliance, not periodic reviews
- **Ireland is Europe's fintech hub** — direct access to the EU single market

**Estimated addressable market for on-premises compliance AI in Europe: €2–4 B annually and growing.**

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
| **Framework Licensing** | Additional regulatory framework packs | Very high (90%+) |

### Unit Economics (Target at Scale)

| Metric | Target |
|---|---|
| Annual Contract Value (Enterprise) | €100–500 K |
| Customer Acquisition Cost | <6 months ACV |
| Net Revenue Retention | >120% |
| Gross Margin | 75–85% |
| Payback Period | <12 months |

### Revenue Expansion Levers

1. **Framework expansion** — Each new regulatory framework (MiCA, GDPR, PSD2, SOX) creates upsell opportunity within existing accounts
2. **Department rollout** — Initial pilot in one compliance function → expansion to risk, audit, legal
3. **Seat expansion** — As continuous compliance becomes embedded in operations, user count grows naturally
4. **Multi-entity** — Matter-scoped architecture supports compliance management across subsidiaries and acquired entities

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

| Capability | LemonVault | ServiceNow GRC | Archer (RSA) | OneTrust | Workiva |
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

1. **Only on-premises AI compliance platform** — no competitor offers continuous AI-driven posture scoring without cloud data exposure
2. **Speed to value** — 2-week pilot setup vs. 6–18 months for legacy GRC platforms
3. **Drift detection** — no competitor offers real-time, automated control drift detection with evidence freshness tracking
4. **Cost** — fraction of the cost of legacy GRC implementations (€1.5 K/month pilot vs. €500 K+ GRC deployment)
5. **Cryptographic audit integrity** — SHA-256 hash-chained audit trail exceeds the integrity guarantees of any competitor

---

## 10 · Go-to-Market Strategy

### Beachhead Market

Ireland-regulated financial services firms — banks, payment institutions, e-money firms, and fund administrators subject to CBI supervision and DORA/AML requirements.

### Why Ireland First

- Dense concentration of regulated firms (400+ CBI-supervised entities)
- DORA compliance urgency (mandatory from January 2025)
- Strong fintech and financial services ecosystem
- Gateway to EU single market
- Home market advantage — direct relationships and market knowledge

### Target Customer Profile

| Attribute | Ideal Customer |
|---|---|
| **Type** | Bank, payment institution, e-money firm, investment company, fund administrator |
| **Regulation** | CBI-supervised; subject to DORA, AML/CDD, GDPR |
| **Size** | 50–5,000 employees; €1 B+ assets under management/administration |
| **Compliance team** | 5–50 compliance professionals |
| **Pain** | Manual compliance processes, upcoming DORA deadline, CBI examination preparation |
| **Tech maturity** | Willing to deploy on-premises software; has IT infrastructure team |

### Sales Motion

- **Pilot-to-expand** — Start with a focused pilot (1 framework, 1 department, €1,500/month) and expand based on demonstrated value
- **Enterprise direct sales** — Targeted outreach to Chief Compliance Officers, Heads of Risk, and Heads of Internal Audit
- **Conference and event presence** — Irish compliance and fintech events (Compliance Ireland, Dublin Tech Summit, RegTech conferences)
- **Consulting partnerships** — Partner with compliance consultancies and Big 4 advisory practices who need a technology platform for their clients
- **HBAN network** — Leverage HBAN investor network for introductions to regulated firms

### Sales Pipeline Development

| Channel | Role | Timeline |
|---|---|---|
| Direct enterprise outreach | Primary revenue driver | Immediate |
| HBAN investor network introductions | Warm introductions to prospects | Immediate |
| Compliance consultancy partnerships | Referral and implementation partner | Months 3–6 |
| Industry conferences | Brand awareness and lead generation | Ongoing |
| Content marketing (compliance guides, DORA readiness) | Inbound lead generation | Months 1–6 |

---

## 11 · Current Traction & Product Readiness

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
| Test suite | ✅ 74+ automated tests passing |

### Technology Validation

- **Local LLM inference** confirmed working across Llama 3, Mistral, and Phi-3 models
- **FAISS vector store** delivering sub-second semantic retrieval on compliance document corpora
- **Audit chain integrity** verified through automated hash chain verification
- **Cross-platform deployment** tested on macOS with Linux support

---

## 12 · Financial Projections

### Revenue Projections (Illustrative)

| Year | Customers | Avg. ACV | ARR | Key Activity |
|---|---|---|---|---|
| Year 1 | 3–5 | €50 K | €150–250 K | Pilot deployments in Ireland |
| Year 2 | 10–15 | €120 K | €1.2–1.8 M | Expansion revenue + new logos across EU |
| Year 3 | 25–35 | €200 K | €5–7 M | Enterprise scale + multi-framework portfolio |

### Key Assumptions

- Year 1 focuses on pilot deployments with Ireland-regulated firms
- Net revenue retention of 120%+ driven by framework and department expansion
- Average enterprise ACV grows as institutions adopt more frameworks and scale users
- Professional services revenue (not shown separately) adds 15–20% to ARR figures

### Path to Profitability

- **Gross margin** target: 75–85% (software licensing is the primary revenue stream)
- **Operating breakeven** targeted at Year 3 (~€5 M ARR)
- **Capital efficiency** driven by on-premises deployment model (no cloud infrastructure costs to scale)

### Return Potential for Angel Investors

| Scenario | Year 3 ARR | Implied Valuation (10x ARR) | Return Multiple |
|---|---|---|---|
| Base case | €5 M | €50 M | 20x+ |
| Upside case | €7 M | €70 M | 28x+ |
| Conservative case | €3 M | €30 M | 12x+ |

*Multiples are illustrative. RegTech companies typically trade at 8–15x ARR at Series A/B.*

---

## 13 · Risk Factors & Mitigations

| Risk | Severity | Mitigation |
|---|---|---|
| **Enterprise sales cycle length** | Medium | Pilot-to-expand model reduces initial commitment (€1,500/month); 2-week setup removes implementation risk |
| **Regulatory framework changes** | Low | Framework definitions are JSON-based and updatable without code changes; RegRadar™ maps impact of changes automatically |
| **Local LLM accuracy** | Medium | Assessment confidence scores flag low-quality outputs; multi-model support allows optimization; human-in-the-loop review for critical controls |
| **Competition from large GRC vendors** | Medium | Incumbents lack on-premises AI capabilities and would need 12–24 months to build; LemonVault has first-mover advantage in this niche |
| **Cloud AI accuracy improvements** | Low | LemonVault's value proposition is data sovereignty + continuous monitoring, not just AI accuracy; customers who need on-prem will always need on-prem |
| **Key person risk** | Medium | Platform architecture is well-documented; core engine is modular and maintainable; investment funds team expansion |
| **Model dependency (Ollama)** | Low | Ollama is open-source; architecture supports any compatible inference server; models are interchangeable |
| **Scalability (single-node FAISS)** | Medium | Clear upgrade path to pgvector or ChromaDB for multi-node deployments; no architectural refactor required |
| **First-time founder** | Medium | Deep domain knowledge in compliance technology; working product demonstrates execution ability; HBAN mentorship and network mitigates gaps |

---

## 14 · Investment Terms & Use of Proceeds

### The Ask

**€250,000 angel investment** via HBAN to fund LemonVault's go-to-market execution and first enterprise deployments.

### Use of Proceeds

| Category | Allocation | Amount | Purpose |
|---|---|---|---|
| **Engineering & Product** | 45% | €112,500 | Additional engineering capacity; build MiCA, GDPR, PSD2 frameworks; harden platform for enterprise deployment |
| **Go-to-Market & Sales** | 30% | €75,000 | Enterprise sales hire; compliance conference presence; pilot outreach to CBI-regulated firms |
| **Compliance & Certifications** | 15% | €37,500 | Initiate SOC 2 Type II certification; ISO 27001 preparation |
| **Operations** | 10% | €25,000 | Legal (terms of service, DPA, SaaS agreements), finance, and operational infrastructure |

### Key Milestones Funded by This Round

| Milestone | Timeline | Success Metric |
|---|---|---|
| First paying pilot customer | Month 3 | Signed contract, deployment live |
| 3 paying customers | Month 6 | €4,500+/month recurring revenue |
| 2 additional frameworks live (MiCA, GDPR) | Month 6 | Frameworks modeled and deployed |
| SOC 2 Type II certification initiated | Month 6 | Auditor engaged, readiness assessment complete |
| €180 K+ ARR run rate | Month 12 | Recurring revenue on track for Year 1 target |
| 10+ qualified enterprise pipeline | Month 12 | Engaged prospects with identified budget and timeline |
| Seed round readiness | Month 12–15 | Metrics, traction, and pipeline to support €1–2 M seed raise |

### What HBAN Investors Get

| Benefit | Description |
|---|---|
| **Equity participation** | Early-stage entry point in a first-mover RegTech AI company targeting a €100 B+ market |
| **HBAN syndicate terms** | Standard HBAN angel investment terms |
| **Board/advisory representation** | Investor input into strategy, go-to-market, and customer development |
| **Network leverage** | LemonVault benefits from HBAN's network of financial services contacts for customer introductions |
| **Follow-on opportunity** | Priority access to seed round participation as traction develops |

### Funding Trajectory

This angel round is designed to achieve the traction and metrics required to raise a **€1–2 M seed round** within 12–15 months, which would fund:

- Full enterprise sales team buildout
- Expansion to UK and broader EU markets
- Additional framework portfolio (Basel, SOX, Solvency II)
- Multi-node enterprise deployment capabilities

---

## 15 · Appendices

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

*This Investor Memorandum is confidential and has been prepared for HBAN (Halo Business Angel Network) and its members as part of the HBAN investment application process. This document does not constitute an offer to sell or a solicitation of an offer to buy any securities. The financial projections contained herein are illustrative and based on assumptions that may not be realized. Past performance is not indicative of future results. All trademarks referenced herein are the property of their respective owners.*
