import Link from "next/link";
import { Button } from "@/components/ui/button";

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-white">
      {/* Navigation */}
      <nav className="border-b">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-2">
              <span className="text-2xl">🍋</span>
              <span className="font-bold text-xl">LemonVault</span>
            </div>
            <div className="hidden md:flex items-center space-x-8">
              <a href="#features" className="text-sm text-gray-600 hover:text-gray-900">Features</a>
              <a href="#pricing" className="text-sm text-gray-600 hover:text-gray-900">Pricing</a>
              <a href="#frameworks" className="text-sm text-gray-600 hover:text-gray-900">Frameworks</a>
              <Link href="/login">
                <Button variant="ghost" size="sm">Log in</Button>
              </Link>
              <Link href="/register">
                <Button size="sm">Start Free Trial</Button>
              </Link>
            </div>
          </div>
        </div>
      </nav>

      {/* Hero */}
      <section className="pt-20 pb-16 px-4">
        <div className="max-w-4xl mx-auto text-center">
          <div className="inline-flex items-center rounded-full bg-yellow-50 px-4 py-1.5 text-sm font-medium text-yellow-800 border border-yellow-200 mb-6">
            🇪🇺 Built for NIS2 & DORA compliance
          </div>
          <h1 className="text-5xl md:text-6xl font-bold tracking-tight text-gray-900 mb-6">
            Vendor risk management
            <br />
            <span className="text-yellow-500">without the enterprise price tag</span>
          </h1>
          <p className="text-xl text-gray-600 max-w-2xl mx-auto mb-8">
            The affordable vendor risk and compliance evidence vault for EU SMEs.
            Be audit-ready in days, not months. No spreadsheets. No €50K platforms.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center">
            <Link href="/register">
              <Button size="lg" className="text-base px-8">
                Start Free — No Credit Card
              </Button>
            </Link>
            <a href="#demo">
              <Button variant="outline" size="lg" className="text-base px-8">
                See How It Works
              </Button>
            </a>
          </div>
          <p className="text-sm text-gray-500 mt-4">
            Free for up to 5 vendors. Paid plans from €99/month.
          </p>
        </div>
      </section>

      {/* Social Proof */}
      <section className="py-12 bg-gray-50 border-y">
        <div className="max-w-7xl mx-auto px-4 text-center">
          <p className="text-sm text-gray-500 mb-6">TRUSTED BY EU SMES FOR COMPLIANCE</p>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8 items-center opacity-60">
            <div className="text-lg font-semibold text-gray-400">NIS2 Ready</div>
            <div className="text-lg font-semibold text-gray-400">DORA Compliant</div>
            <div className="text-lg font-semibold text-gray-400">GDPR Aligned</div>
            <div className="text-lg font-semibold text-gray-400">EU Data Residency</div>
          </div>
        </div>
      </section>

      {/* Features */}
      <section id="features" className="py-20 px-4">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold text-gray-900 mb-4">
              Everything you need to manage vendor risk
            </h2>
            <p className="text-lg text-gray-600 max-w-2xl mx-auto">
              Replace your spreadsheets with a purpose-built vendor risk vault.
              Structured, auditable, and always ready for inspection.
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
            {features.map((feature) => (
              <div key={feature.title} className="p-6 rounded-lg border bg-white">
                <div className="text-3xl mb-4">{feature.icon}</div>
                <h3 className="font-semibold text-lg mb-2">{feature.title}</h3>
                <p className="text-gray-600 text-sm">{feature.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section id="demo" className="py-20 px-4 bg-gray-50">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold text-gray-900 mb-4">
              Audit-ready in 3 simple steps
            </h2>
          </div>

          <div className="grid md:grid-cols-3 gap-8">
            <div className="text-center">
              <div className="w-12 h-12 bg-yellow-100 rounded-full flex items-center justify-center text-xl font-bold text-yellow-800 mx-auto mb-4">1</div>
              <h3 className="font-semibold mb-2">Add your vendors</h3>
              <p className="text-sm text-gray-600">Register vendors, categorize by type, and tier by criticality (critical, high, medium, low).</p>
            </div>
            <div className="text-center">
              <div className="w-12 h-12 bg-yellow-100 rounded-full flex items-center justify-center text-xl font-bold text-yellow-800 mx-auto mb-4">2</div>
              <h3 className="font-semibold mb-2">Send assessments</h3>
              <p className="text-sm text-gray-600">Send pre-built NIS2/DORA questionnaires. Vendors complete via magic link — no login needed.</p>
            </div>
            <div className="text-center">
              <div className="w-12 h-12 bg-yellow-100 rounded-full flex items-center justify-center text-xl font-bold text-yellow-800 mx-auto mb-4">3</div>
              <h3 className="font-semibold mb-2">Export audit report</h3>
              <p className="text-sm text-gray-600">Auto-scored results, evidence vault, and one-click PDF reports ready for your auditor.</p>
            </div>
          </div>
        </div>
      </section>

      {/* Pricing */}
      <section id="pricing" className="py-20 px-4">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <h2 className="text-3xl font-bold text-gray-900 mb-4">
              Simple, transparent pricing
            </h2>
            <p className="text-lg text-gray-600">
              Start free. Scale as you grow. No hidden fees.
            </p>
          </div>

          <div className="grid md:grid-cols-3 gap-8 max-w-5xl mx-auto">
            {/* Starter */}
            <div className="p-8 rounded-lg border bg-white">
              <h3 className="font-semibold text-lg mb-1">Starter</h3>
              <p className="text-sm text-gray-500 mb-4">For small teams getting started</p>
              <div className="mb-6">
                <span className="text-4xl font-bold">€99</span>
                <span className="text-gray-500">/month</span>
              </div>
              <ul className="space-y-3 mb-8 text-sm">
                <li className="flex items-center"><span className="text-green-500 mr-2">✓</span> Up to 20 vendors</li>
                <li className="flex items-center"><span className="text-green-500 mr-2">✓</span> NIS2 questionnaire template</li>
                <li className="flex items-center"><span className="text-green-500 mr-2">✓</span> Audit-ready PDF reports</li>
                <li className="flex items-center"><span className="text-green-500 mr-2">✓</span> Email reminders</li>
                <li className="flex items-center"><span className="text-green-500 mr-2">✓</span> 1 team member</li>
              </ul>
              <Link href="/register">
                <Button variant="outline" className="w-full">Get Started</Button>
              </Link>
            </div>

            {/* Professional */}
            <div className="p-8 rounded-lg border-2 border-yellow-400 bg-white relative">
              <div className="absolute -top-3 left-1/2 -translate-x-1/2 bg-yellow-400 text-black text-xs font-bold px-3 py-1 rounded-full">
                MOST POPULAR
              </div>
              <h3 className="font-semibold text-lg mb-1">Professional</h3>
              <p className="text-sm text-gray-500 mb-4">For growing businesses</p>
              <div className="mb-6">
                <span className="text-4xl font-bold">€199</span>
                <span className="text-gray-500">/month</span>
              </div>
              <ul className="space-y-3 mb-8 text-sm">
                <li className="flex items-center"><span className="text-green-500 mr-2">✓</span> Up to 100 vendors</li>
                <li className="flex items-center"><span className="text-green-500 mr-2">✓</span> NIS2 + DORA questionnaires</li>
                <li className="flex items-center"><span className="text-green-500 mr-2">✓</span> Custom questionnaires</li>
                <li className="flex items-center"><span className="text-green-500 mr-2">✓</span> Evidence vault (10 GB)</li>
                <li className="flex items-center"><span className="text-green-500 mr-2">✓</span> Review scheduling</li>
                <li className="flex items-center"><span className="text-green-500 mr-2">✓</span> Up to 5 team members</li>
                <li className="flex items-center"><span className="text-green-500 mr-2">✓</span> Activity log</li>
              </ul>
              <Link href="/register">
                <Button className="w-full">Start Free Trial</Button>
              </Link>
            </div>

            {/* Enterprise */}
            <div className="p-8 rounded-lg border bg-white">
              <h3 className="font-semibold text-lg mb-1">Enterprise</h3>
              <p className="text-sm text-gray-500 mb-4">For larger organizations</p>
              <div className="mb-6">
                <span className="text-4xl font-bold">€499</span>
                <span className="text-gray-500">/month</span>
              </div>
              <ul className="space-y-3 mb-8 text-sm">
                <li className="flex items-center"><span className="text-green-500 mr-2">✓</span> Unlimited vendors</li>
                <li className="flex items-center"><span className="text-green-500 mr-2">✓</span> All frameworks</li>
                <li className="flex items-center"><span className="text-green-500 mr-2">✓</span> Evidence vault (100 GB)</li>
                <li className="flex items-center"><span className="text-green-500 mr-2">✓</span> Unlimited team members</li>
                <li className="flex items-center"><span className="text-green-500 mr-2">✓</span> Priority support</li>
                <li className="flex items-center"><span className="text-green-500 mr-2">✓</span> Custom branding</li>
                <li className="flex items-center"><span className="text-green-500 mr-2">✓</span> API access</li>
              </ul>
              <Link href="/register">
                <Button variant="outline" className="w-full">Contact Sales</Button>
              </Link>
            </div>
          </div>
        </div>
      </section>

      {/* Login Section */}
      <section id="login" className="py-20 px-4 bg-white border-t">
        <div className="max-w-md mx-auto">
          <div className="text-center mb-8">
            <h2 className="text-3xl font-bold text-gray-900 mb-2">Access Your Account</h2>
            <p className="text-gray-600">Sign in to manage your vendor risk dashboard</p>
          </div>
          <div className="bg-gray-50 rounded-lg border p-8">
            <div className="space-y-4">
              <Link href="/login">
                <Button className="w-full text-base" size="lg">
                  Sign In to Your Account
                </Button>
              </Link>
              <div className="relative">
                <div className="absolute inset-0 flex items-center">
                  <div className="w-full border-t border-gray-300" />
                </div>
                <div className="relative flex justify-center text-sm">
                  <span className="bg-gray-50 px-2 text-gray-500">New to LemonVault?</span>
                </div>
              </div>
              <Link href="/register">
                <Button variant="outline" className="w-full text-base" size="lg">
                  Create Free Account
                </Button>
              </Link>
            </div>
            <p className="text-xs text-gray-500 text-center mt-4">
              Free for up to 5 vendors. No credit card required.
            </p>
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-20 px-4 bg-gray-900 text-white">
        <div className="max-w-3xl mx-auto text-center">
          <h2 className="text-3xl font-bold mb-4">
            Stop managing vendor risk in spreadsheets
          </h2>
          <p className="text-lg text-gray-300 mb-8">
            Join EU SMEs who are already audit-ready with LemonVault.
            Start free, upgrade when you need to.
          </p>
          <Link href="/register">
            <Button size="lg" className="text-base px-8">
              Start Your Free Trial →
            </Button>
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-12 px-4 border-t">
        <div className="max-w-7xl mx-auto">
          <div className="grid md:grid-cols-4 gap-8">
            <div>
              <div className="flex items-center space-x-2 mb-4">
                <span className="text-2xl">🍋</span>
                <span className="font-bold">LemonVault</span>
              </div>
              <p className="text-sm text-gray-500">
                Vendor risk management for EU SMEs.
                Built in Dublin, Ireland.
              </p>
            </div>
            <div>
              <h4 className="font-semibold mb-3 text-sm">Product</h4>
              <ul className="space-y-2 text-sm text-gray-500">
                <li><a href="#features" className="hover:text-gray-900">Features</a></li>
                <li><a href="#pricing" className="hover:text-gray-900">Pricing</a></li>
                <li><a href="#frameworks" className="hover:text-gray-900">Frameworks</a></li>
              </ul>
            </div>
            <div>
              <h4 className="font-semibold mb-3 text-sm">Compliance</h4>
              <ul className="space-y-2 text-sm text-gray-500">
                <li><a href="#" className="hover:text-gray-900">NIS2 Guide</a></li>
                <li><a href="#" className="hover:text-gray-900">DORA Guide</a></li>
                <li><a href="#" className="hover:text-gray-900">GDPR & Vendors</a></li>
              </ul>
            </div>
            <div>
              <h4 className="font-semibold mb-3 text-sm">Company</h4>
              <ul className="space-y-2 text-sm text-gray-500">
                <li><a href="#" className="hover:text-gray-900">About</a></li>
                <li><a href="#" className="hover:text-gray-900">Privacy Policy</a></li>
                <li><a href="#" className="hover:text-gray-900">Terms of Service</a></li>
              </ul>
            </div>
          </div>
          <div className="border-t mt-8 pt-8 text-center text-sm text-gray-500">
            © {new Date().getFullYear()} LemonVault. All rights reserved. Built in Dublin 🇮🇪
          </div>
        </div>
      </footer>
    </div>
  );
}

const features = [
  {
    icon: "📋",
    title: "Vendor Register",
    description: "Centralized register of all your third-party vendors with risk tiering, categorization, and status tracking.",
  },
  {
    icon: "📝",
    title: "Pre-built Questionnaires",
    description: "NIS2 and DORA-aligned assessment templates. Send to vendors with one click — they complete via magic link.",
  },
  {
    icon: "⚡",
    title: "Auto Risk Scoring",
    description: "Automatic risk scores calculated from vendor responses. Instant recommendations: approve, review, or reject.",
  },
  {
    icon: "🔒",
    title: "Evidence Vault",
    description: "Secure storage for vendor certificates, contracts, policies, and compliance evidence. Always audit-ready.",
  },
  {
    icon: "📊",
    title: "Compliance Dashboard",
    description: "See your entire vendor risk posture at a glance. Track gaps, overdue reviews, and expiring evidence.",
  },
  {
    icon: "📄",
    title: "Audit-Ready Reports",
    description: "One-click PDF export with full vendor risk register, scores, evidence trail, and assessment history.",
  },
  {
    icon: "🔔",
    title: "Review Reminders",
    description: "Automated email reminders when vendor reviews are due. Never miss a reassessment deadline.",
  },
  {
    icon: "👥",
    title: "Team Collaboration",
    description: "Assign vendors to team members. Role-based access. Full activity log of who did what.",
  },
  {
    icon: "🇪🇺",
    title: "EU Data Residency",
    description: "All data stored in the EU. GDPR compliant. Built specifically for European regulatory requirements.",
  },
];
