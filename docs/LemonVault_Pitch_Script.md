# LemonVault — Pitch Presentation Script

## Presenter Guide for Enterprise Ireland Pre-Seed Fund Application

**Total Duration:** 12–15 minutes (adjust pacing per section)

---

## Slide 1 — Title (30 seconds)

> "Good [morning/afternoon]. My name is Alex Dvoynin, and I'm the founder and CEO of LemonVault."
>
> "LemonVault is building the first on-premises AI compliance platform that gives regulated businesses a continuous, evidence-verified compliance posture score — every single day."
>
> "Today I'm going to show you why this matters, how we've built it, and why we believe this is a €2–4 billion market opportunity that we're uniquely positioned to capture."

---

## Slide 2 — The Problem (90 seconds)

> "Let me start with the problem. Compliance in regulated financial services is fundamentally broken."
>
> "First — evidence is scattered everywhere. Policies in SharePoint, audit trails in email, controls tracked in spreadsheets. When a regulator shows up for an examination, compliance teams spend 2,000 to 10,000 person-hours just gathering evidence."
>
> "Second — posture is measured quarterly at best. Between reviews, control drift goes completely undetected. Firms only discover gaps when the examiner finds them first."
>
> "Third — cloud AI is off-limits. Regulated institutions cannot send sensitive compliance documents to third-party SaaS APIs. Data sovereignty requirements from GDPR, CBI, and Schrems II block this entirely."
>
> "And fourth — the legacy tools? ServiceNow, Archer, MetricStream — they cost half a million euros, take 6 to 18 months to deploy, and give you static checklists. No AI. No intelligence. No continuous posture."

---

## Slide 3 — The Scale of the Problem (60 seconds)

> "Let me put numbers to this pain."
>
> "The EU spends over €100 billion per year on compliance. Regulatory fines regularly exceed €10 million. GRC tools take 6 to 18 months to implement."
>
> "Each regulatory examination requires thousands of person-hours. Over 65% of existing RegTech is cloud-only — which means it's simply unusable for banks and payment firms with data sovereignty requirements."
>
> "And here's the critical gap — there are zero on-premises AI compliance tools available on the market today. That's the gap LemonVault fills."

---

## Slide 4 — Our Solution (90 seconds)

> "LemonVault is the first on-premises AI platform that gives regulated businesses continuous compliance posture scoring."
>
> "We have six core capabilities:"
>
> "PostureIQ — continuous AI-driven scoring across every control in every framework, updated in real-time."
>
> "DriftGuard — real-time drift detection that alerts you the moment scores decrease or evidence expires."
>
> "EvidenceChain — a tamper-evident, SHA-256 hash-chained evidence trail that's cryptographically verifiable."
>
> "Evidence Packs — one-click, audit-ready evidence generation with source-level citations."
>
> "ExamReady — an AI examination simulator so you can stress-test your evidence before the real examiner arrives."
>
> "And critically — everything runs 100% on-premises. Local LLMs via Ollama. Zero data ever leaves the customer's infrastructure."

---

## Slide 5 — Why Now (60 seconds)

> "The timing here is critical. Four forces are converging:"
>
> "One — regulatory intensity is accelerating. DORA came into force in January 2025. CBI expectations are tightening. MiCA is live. Firms are overwhelmed."
>
> "Two — AI is finally ready for on-premises deployment. Open-source models like Llama 3 and Mistral now run on standard hardware."
>
> "Three — data sovereignty is non-negotiable post-Schrems II. Regulated firms simply cannot send sensitive data to the cloud."
>
> "And four — legacy GRC tools are failing. They're expensive, slow, and provide zero AI-driven analysis."
>
> "The result: there is no on-premises AI compliance platform on the market. We are first to market."

---

## Slide 6 — How It Works (60 seconds)

> "The platform works in three simple steps."
>
> "Step one — Index. We ingest all your policies, procedures, and evidence files. Everything stays local. We index using AI embeddings for intelligent retrieval."
>
> "Step two — Assess. The AI evaluates every control against your evidence base. Per-control scores, findings, gaps, and recommendations are generated automatically."
>
> "Step three — Monitor. Track posture changes continuously. Get alerts when controls degrade, evidence expires, or new gaps emerge."
>
> "Under the hood, this is a FastAPI backend with FAISS vector search, local LLM inference via Ollama, and a SHA-256 hash-chained audit trail. It's Docker-deployable and air-gap capable."

---

## Slide 7 — Competitive Advantage (60 seconds)

> "Let me show you where we sit versus the alternatives."
>
> "Compared to legacy GRC tools — they have no continuous scoring, no drift detection, no AI analysis. They're manual and periodic."
>
> "Compared to cloud AI compliance tools — they can offer some AI analysis, but they send data to the cloud. For regulated institutions, that's a deal-breaker."
>
> "LemonVault is the only solution that offers continuous AI-driven posture scoring, deployed entirely on-premises, with a tamper-evident audit chain. No one else does this."

---

## Slide 8 — Market Opportunity (60 seconds)

> "The global RegTech market is $19 to $25 billion today, growing at 18 to 21% annually. By 2034, it's projected to reach over $100 billion."
>
> "Financial services represents 45–48% of that market. Europe is 28–32%."
>
> "But here's the key insight — over 65% of existing RegTech is cloud-only. That leaves a massive underserved segment of institutions that require data sovereignty."
>
> "We're targeting this gap specifically: on-premises AI compliance for regulated financial services. That's a €2 to €4 billion addressable segment, growing at 18% annually."

---

## Slide 9 — Business Model (60 seconds)

> "Our business model is straightforward enterprise SaaS — deployed on-premises."
>
> "We have three tiers: Pilot at €1,500 per month for initial deployments, Team at €2,500 per month for scaling within a department, and Enterprise custom pricing for multi-department rollouts."
>
> "Revenue comes from four streams: subscription licensing with 80%+ gross margin, professional services for onboarding, expansion revenue as customers add frameworks and users, and framework pack licensing as an upsell."
>
> "At scale, we're targeting €100K to €500K average contract values, with net revenue retention above 120% and payback under 12 months."

---

## Slide 10 — Traction & Validation (60 seconds)

> "This is not a concept. This is a working product."
>
> "We have a fully functional platform — FastAPI backend, FAISS vector store, local LLM integration. It works today."
>
> "We have two regulatory frameworks live — DORA with 14 controls and AML/CDD with 10 controls, all fully modeled with per-control evidence guidance."
>
> "The posture engine is operational — continuous assessment, drift detection, evidence freshness tracking."
>
> "We have 74+ automated tests passing. We have a desktop distribution via Electron. We have a full REST API with auto-generated OpenAPI documentation."
>
> "We're building in public, we're shipping code every week, and we're ready for customer pilots."

---

## Slide 11 — Management Team (60 seconds)

> "Quickly on the team."
>
> "I'm Alex Dvoynin — second-year Computer Science at TU Dublin, with enterprise sales experience at LG. I built LemonVault end-to-end. My skills span AI, full-stack development, and systems architecture."
>
> "My co-founder is Katherine Runova — psychology graduate from Maynooth University with professional sales experience at Joe Duffy Volkswagen. She brings UX design thinking, understanding of how compliance officers actually interact with complex software, and high-value B2B sales experience."
>
> "We've identified three key hires: a senior engineer, a compliance domain expert, and a customer success role — all planned within the first year. Plus two advisory board members from regulated finance and RegTech."

---

## Slide 12 — Use of Investment (60 seconds)

> "We're applying for up to €100,000 from the Enterprise Ireland Pre-Seed Fund, matched."
>
> "On the technical side — over 12 months we'll build multi-framework support, launch PostureIQ v2 with configurable scoring, integrate automated evidence collection from AWS, Azure, Jira, and GitHub, add real-time alerting, and deliver an enterprise deployment package."
>
> "Commercially — we'll complete 10 discovery calls in Q1, onboard 3 paid pilots at €1,500 per month by month 6, achieve €50K ARR by month 9, validate enterprise pricing, and build a €300K pipeline for the seed raise."
>
> "The split is 40% product development, 25% market discovery, 20% our first hire, and 15% infrastructure and ops."

---

## Slide 13 — Financial Projections (60 seconds)

> "Looking at the three-year picture:"
>
> "Year 1 — we target €200K ARR from 4 to 5 enterprise customers at €40–50K each. 4 jobs in Ireland by year-end."
>
> "Year 2 — €400K in sales, 7 jobs, expanding into international markets."
>
> "Year 3 — €1 million ARR target, which satisfies Enterprise Ireland's eligibility requirement. 10 full-time jobs in Ireland."
>
> "Gross margins are 85%+ because this is pure software — no cloud infrastructure costs on our side. Net revenue retention exceeds 120% through framework expansion and seat growth."

---

## Slide 14 — Future Funding (45 seconds)

> "Our capital strategy is clear."
>
> "Now — the Pre-Seed Fund for product-market fit and first pilots."
>
> "Q4 2026 — a seed round of €500K to €750K to scale engineering and reach our first 10 customers."
>
> "H2 2027 — a Series A of €2 to €3 million for international expansion into the UK, DACH, and Nordics with a full sales team."
>
> "Each round is milestone-gated and de-risks the next."

---

## Slide 15 — Frameworks Supported (30 seconds)

> "On frameworks — we have DORA and AML/CDD live today, fully modeled. GDPR is in development. On the roadmap: MiCA, PSD2, SOX, Basel III/IV. And customers can define custom controls for any framework their institution requires."

---

## Slide 16 — Closing / The Ask (45 seconds)

> "To close — our ask is €100,000 from the Pre-Seed Fund, matched."
>
> "With this, we will achieve product-market fit, land our first enterprise pilots, and validate the path to €1 million ARR within three years."
>
> "We have a working product. We have 74+ automated tests. We have two regulatory frameworks live. We have zero cloud exposure. And we're first to market in on-premises AI compliance."
>
> "Thank you. I'm happy to take any questions."

---

## Tips for Delivery

- **Pace:** Aim for ~1 minute per slide on content slides. Slow down on Problem and Solution.
- **Eye contact:** Don't read from slides. They're visual anchors for the audience, not scripts.
- **Confidence:** You have a working product — lean into that. Most pre-seed pitches are slide decks. You have code.
- **Questions to expect:**
  - "Who are your first target customers specifically?"
  - "What's your go-to-market motion — inbound or outbound?"
  - "How do you compete if ServiceNow adds AI features?"
  - "What's the deployment effort for a customer?"
  - "How do you price the enterprise tier?"
- **Key message to reinforce:** *"There is no on-premises AI compliance platform on the market today. We are first to market, and we have a working product."*
