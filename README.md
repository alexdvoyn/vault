# 🍋 LemonVault Vendor

**Third-Party Risk & Vendor Due Diligence for EU SMEs**

> The affordable vendor risk and compliance evidence vault for EU SMEs. Be NIS2 & DORA audit-ready in days, not months.

---

## What is LemonVault Vendor?

LemonVault Vendor helps EU small and medium businesses manage third-party vendor risk — replacing spreadsheets with a structured, audit-ready compliance vault.

### Core Features

- **📋 Vendor Register** — Centralized register with risk tiering (Critical/High/Medium/Low)
- **📝 Pre-built Questionnaires** — NIS2 and DORA-aligned assessment templates
- **⚡ Auto Risk Scoring** — Automatic vendor scoring based on assessment responses
- **🔒 Evidence Vault** — Secure storage for certificates, contracts, and policies
- **📊 Compliance Dashboard** — See vendor risk posture at a glance
- **📄 Audit-Ready Reports** — One-click PDF export for auditors
- **🔔 Review Reminders** — Automated email reminders for vendor reassessments
- **👥 Team Collaboration** — Role-based access with activity logging
- **🇪🇺 EU Data Residency** — All data stored in the EU, GDPR compliant

### How It Works

1. **Add your vendors** — Register third-party suppliers, categorize, and tier by criticality
2. **Send assessments** — Pre-built NIS2/DORA questionnaires sent via magic link (no login needed for vendors)
3. **Export audit reports** — Auto-scored results with one-click PDF reports ready for your auditor

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 14+ (App Router) + TypeScript |
| Styling | Tailwind CSS + shadcn/ui components |
| Backend | Next.js API Routes |
| Database | PostgreSQL (Supabase) |
| Auth | Supabase Auth |
| File Storage | Supabase Storage |
| Email | Resend |
| Payments | Stripe |
| PDF Export | @react-pdf/renderer |
| Hosting | Vercel |

---

## Getting Started

### Prerequisites

- Node.js 18+
- npm
- A [Supabase](https://supabase.com) account (free tier works)
- A [Stripe](https://stripe.com) account (for payments)
- A [Resend](https://resend.com) account (for transactional email)

### Setup

1. **Clone the repository**

```bash
git clone https://github.com/alexdvoyn/vault.git
cd vault
```

2. **Install dependencies**

```bash
npm install
```

3. **Set up environment variables**

```bash
cp .env.example .env.local
```

Fill in your Supabase, Stripe, and Resend credentials in `.env.local`.

4. **Set up the database**

Go to your Supabase project → SQL Editor → Run the contents of `supabase/schema.sql`.

5. **Start the development server**

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

---

## Project Structure

```
src/
├── app/
│   ├── (auth)/          # Login & register pages
│   ├── (dashboard)/     # Authenticated app pages
│   │   ├── dashboard/   # Main dashboard
│   │   ├── vendors/     # Vendor register
│   │   ├── questionnaires/ # Assessment templates
│   │   ├── evidence/    # Evidence vault
│   │   ├── reports/     # PDF report generation
│   │   ├── team/        # Team management
│   │   ├── billing/     # Subscription management
│   │   └── settings/    # Workspace settings
│   ├── (public)/        # Public pages (vendor assessment form)
│   │   └── assess/[token]/ # Magic link assessment
│   └── api/             # API routes
│       ├── auth/        # Auth callbacks
│       ├── vendors/     # Vendor CRUD
│       ├── questionnaires/ # Assessment management
│       ├── assess/      # Vendor self-service submission
│       ├── evidence/    # File upload
│       └── webhooks/    # Stripe webhooks
├── components/
│   └── ui/              # Reusable UI components
├── lib/
│   ├── supabase/        # Supabase client configuration
│   ├── stripe/          # Stripe configuration & plans
│   ├── email/           # Email templates (Resend)
│   └── scoring/         # Risk scoring engine & questionnaires
├── types/               # TypeScript type definitions
└── proxy.ts            # Auth proxy (request routing & session refresh)
```

---

## Compliance Frameworks

### NIS2 (Network and Information Security Directive 2)
- 18 questions covering Article 21 supply chain security requirements
- Categories: Information Security, Incident Management, Business Continuity, Supply Chain, Access Control, Data Protection, Vulnerability Management, Training

### DORA (Digital Operational Resilience Act)
- 10 questions aligned with Articles 28-30 for ICT third-party service providers
- Categories: ICT Service Classification, Operational Resilience, Incident Reporting, Contractual Arrangements, Exit Strategy, Concentration Risk, Subcontracting

---

## Pricing

| Plan | Price | Vendors | Features |
|------|-------|---------|----------|
| Free | €0 | Up to 5 | Basic vendor register |
| Starter | €99/mo | Up to 20 | + NIS2 template, PDF reports, reminders |
| Professional | €199/mo | Up to 100 | + DORA, custom questionnaires, evidence vault, team |
| Enterprise | €499/mo | Unlimited | + All frameworks, API, custom branding, priority support |

---

## Deployment

### Deploy to Vercel

1. Push to GitHub
2. Import project in [Vercel](https://vercel.com)
3. Add environment variables
4. Deploy

### Database (Supabase)

1. Create a new Supabase project
2. Run `supabase/schema.sql` in the SQL Editor
3. Copy your project URL and anon key to `.env.local`

---

## Contributing

This is a private product. Contact the LemonVault team for collaboration inquiries.

---

## License

Proprietary. All rights reserved.

---

Built in Dublin 🇮🇪 by the LemonVault team.
