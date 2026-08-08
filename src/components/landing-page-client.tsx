"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { createClient } from "@/lib/supabase/client";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";

const features = [
  {
    icon: "📋",
    title: "Vendor Register",
    description:
      "Centralized register of all your third-party vendors with risk tiering, categorization, and status tracking.",
  },
  {
    icon: "📝",
    title: "Pre-built Questionnaires",
    description:
      "NIS2 and DORA-aligned assessment templates. Send to vendors with one click — they complete via magic link.",
  },
  {
    icon: "⚡",
    title: "Auto Risk Scoring",
    description:
      "Automatic risk scores calculated from vendor responses. Instant recommendations: approve, review, or reject.",
  },
  {
    icon: "🔒",
    title: "Evidence Vault",
    description:
      "Secure storage for vendor certificates, contracts, policies, and compliance evidence. Always audit-ready.",
  },
  {
    icon: "📊",
    title: "Compliance Dashboard",
    description:
      "See your entire vendor risk posture at a glance. Track gaps, overdue reviews, and expiring evidence.",
  },
  {
    icon: "📄",
    title: "Audit-Ready Reports",
    description:
      "One-click PDF export with full vendor risk register, scores, evidence trail, and assessment history.",
  },
  {
    icon: "🔔",
    title: "Review Reminders",
    description:
      "Automated email reminders when vendor reviews are due. Never miss a reassessment deadline.",
  },
  {
    icon: "👥",
    title: "Team Collaboration",
    description:
      "Assign vendors to team members. Role-based access. Full activity log of who did what.",
  },
  {
    icon: "🇪🇺",
    title: "EU Data Residency",
    description:
      "All data stored in the EU. GDPR compliant. Built specifically for European regulatory requirements.",
  },
];

export function LandingPageClient() {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);
  const [authMode, setAuthMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [companyName, setCompanyName] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);
  const router = useRouter();

  async function handleAuth(e: React.FormEvent) {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setSuccessMessage(null);

    const supabase = createClient();

    if (authMode === "login") {
      const { error } = await supabase.auth.signInWithPassword({
        email,
        password,
      });
      if (error) {
        setError(error.message);
        setLoading(false);
        return;
      }
      router.push("/dashboard");
      router.refresh();
      setLoading(false);
    } else {
      const { error } = await supabase.auth.signUp({
        email,
        password,
        options: {
          data: {
            full_name: fullName,
            company_name: companyName,
          },
        },
      });
      if (error) {
        setError(error.message);
        setLoading(false);
        return;
      }
      setSuccessMessage(
        "Account created! Check your email to confirm, then sign in."
      );
      setAuthMode("login");
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen bg-white">
      {/* Navigation */}
      <nav className="fixed top-0 left-0 right-0 z-50 bg-white/80 backdrop-blur-lg border-b border-gray-100">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center space-x-2">
              <span className="text-2xl">🔒</span>
              <span className="font-bold text-xl tracking-tight">Vault</span>
            </div>
            <div className="hidden md:flex items-center space-x-8">
              <a
                href="#features"
                className="text-sm text-gray-600 hover:text-gray-900 transition-colors"
              >
                Features
              </a>
              <a
                href="#how-it-works"
                className="text-sm text-gray-600 hover:text-gray-900 transition-colors"
              >
                How It Works
              </a>
              <a
                href="#pricing"
                className="text-sm text-gray-600 hover:text-gray-900 transition-colors"
              >
                Pricing
              </a>
              <a
                href="#get-started"
                className="text-sm text-gray-600 hover:text-gray-900 transition-colors"
              >
                Log In
              </a>
              <a href="#get-started">
                <Button size="sm" className="shadow-md hover:shadow-lg transition-shadow">
                  Start Free Trial
                </Button>
              </a>
            </div>
            {/* Mobile menu button */}
            <button
              className="md:hidden p-2 rounded-md hover:bg-gray-100 transition-colors"
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              aria-label="Toggle menu"
            >
              <svg
                className="w-6 h-6"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                {mobileMenuOpen ? (
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M6 18L18 6M6 6l12 12"
                  />
                ) : (
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M4 6h16M4 12h16M4 18h16"
                  />
                )}
              </svg>
            </button>
          </div>
        </div>
        {/* Mobile menu */}
        {mobileMenuOpen && (
          <div className="md:hidden bg-white border-t animate-fade-in">
            <div className="px-4 py-4 space-y-3">
              <a
                href="#features"
                className="block text-sm text-gray-600 hover:text-gray-900 py-2"
                onClick={() => setMobileMenuOpen(false)}
              >
                Features
              </a>
              <a
                href="#how-it-works"
                className="block text-sm text-gray-600 hover:text-gray-900 py-2"
                onClick={() => setMobileMenuOpen(false)}
              >
                How It Works
              </a>
              <a
                href="#pricing"
                className="block text-sm text-gray-600 hover:text-gray-900 py-2"
                onClick={() => setMobileMenuOpen(false)}
              >
                Pricing
              </a>
              <a
                href="#get-started"
                className="block text-sm text-gray-600 hover:text-gray-900 py-2"
                onClick={() => setMobileMenuOpen(false)}
              >
                Log In
              </a>
              <a href="#get-started" onClick={() => setMobileMenuOpen(false)}>
                <Button size="sm" className="w-full mt-2">
                  Start Free Trial
                </Button>
              </a>
            </div>
          </div>
        )}
      </nav>

      {/* Hero */}
      <section className="pt-32 pb-20 px-4 gradient-mesh relative overflow-hidden">
        <div className="absolute inset-0 overflow-hidden pointer-events-none">
          <div className="absolute -top-40 -right-40 w-80 h-80 bg-yellow-200/20 rounded-full blur-3xl animate-float" />
          <div className="absolute -bottom-40 -left-40 w-80 h-80 bg-yellow-300/10 rounded-full blur-3xl animate-float animation-delay-500" />
        </div>
        <div className="max-w-5xl mx-auto text-center relative">
          <div className="animate-fade-in-up">
            <div className="inline-flex items-center rounded-full bg-yellow-50 px-5 py-2 text-sm font-medium text-yellow-800 border border-yellow-200 mb-8 shadow-sm">
              🇪🇺 Built for NIS2 &amp; DORA compliance
            </div>
          </div>
          <h1 className="text-5xl sm:text-6xl md:text-7xl font-extrabold tracking-tight text-gray-900 mb-8 animate-fade-in-up animation-delay-100">
            Vendor risk management
            <br />
            <span className="bg-gradient-to-r from-yellow-400 via-yellow-500 to-amber-500 bg-clip-text text-transparent">
              without the enterprise price tag
            </span>
          </h1>
          <p className="text-lg sm:text-xl text-gray-600 max-w-2xl mx-auto mb-10 animate-fade-in-up animation-delay-200 leading-relaxed">
            The affordable vendor risk and compliance evidence vault for EU SMEs.
            Be audit-ready in days, not months. No spreadsheets. No €50K
            platforms.
          </p>
          <div className="flex flex-col sm:flex-row gap-4 justify-center animate-fade-in-up animation-delay-300">
            <a href="#get-started">
              <Button
                size="lg"
                className="text-base px-8 shadow-lg hover:shadow-xl transition-all duration-300 animate-pulse-glow"
              >
                Start Free — No Credit Card
              </Button>
            </a>
            <a href="#how-it-works">
              <Button
                variant="outline"
                size="lg"
                className="text-base px-8 hover:bg-gray-50 transition-all duration-300"
              >
                See How It Works
              </Button>
            </a>
          </div>
          <p className="text-sm text-gray-500 mt-6 animate-fade-in animation-delay-500">
            Free for up to 5 vendors · Paid plans from €99/month
          </p>
        </div>
      </section>

      {/* Social Proof */}
      <section className="py-12 bg-gray-50/80 border-y border-gray-100">
        <div className="max-w-7xl mx-auto px-4 text-center">
          <p className="text-xs font-semibold tracking-widest text-gray-400 mb-8 uppercase">
            Trusted by EU SMEs for compliance
          </p>
          <div className="grid grid-cols-2 md:grid-cols-4 gap-8 items-center">
            {["NIS2 Ready", "DORA Compliant", "GDPR Aligned", "EU Data Residency"].map(
              (label) => (
                <div
                  key={label}
                  className="text-base font-semibold text-gray-300 transition-colors hover:text-yellow-500"
                >
                  {label}
                </div>
              )
            )}
          </div>
        </div>
      </section>

      {/* Features */}
      <section id="features" className="py-24 px-4">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <p className="text-sm font-semibold text-yellow-600 uppercase tracking-widest mb-3">
              Features
            </p>
            <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
              Everything you need to manage vendor risk
            </h2>
            <p className="text-lg text-gray-600 max-w-2xl mx-auto">
              Replace your spreadsheets with a purpose-built vendor risk vault.
              Structured, auditable, and always ready for inspection.
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {features.map((feature, i) => (
              <div
                key={feature.title}
                className={`group p-6 rounded-2xl border border-gray-100 bg-white hover:border-yellow-200 hover:shadow-lg transition-all duration-300 cursor-default animate-fade-in-up ${["animation-delay-100", "animation-delay-200", "animation-delay-300"][i % 3]}`}
              >
                <div className="text-3xl mb-4 group-hover:scale-110 transition-transform duration-300 inline-block">
                  {feature.icon}
                </div>
                <h3 className="font-semibold text-lg mb-2 text-gray-900">
                  {feature.title}
                </h3>
                <p className="text-gray-500 text-sm leading-relaxed">
                  {feature.description}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="py-24 px-4 bg-gray-50">
        <div className="max-w-5xl mx-auto">
          <div className="text-center mb-16">
            <p className="text-sm font-semibold text-yellow-600 uppercase tracking-widest mb-3">
              How It Works
            </p>
            <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
              Audit-ready in 3 simple steps
            </h2>
          </div>

          <div className="grid md:grid-cols-3 gap-8 relative">
            {/* Connector line (desktop) */}
            <div className="hidden md:block absolute top-10 left-[20%] right-[20%] h-0.5 bg-gradient-to-r from-yellow-200 via-yellow-400 to-yellow-200" />

            {[
              {
                step: "1",
                title: "Add your vendors",
                desc: "Register vendors, categorize by type, and tier by criticality (critical, high, medium, low).",
              },
              {
                step: "2",
                title: "Send assessments",
                desc: "Send pre-built NIS2/DORA questionnaires. Vendors complete via magic link — no login needed.",
              },
              {
                step: "3",
                title: "Export audit report",
                desc: "Auto-scored results, evidence vault, and one-click PDF reports ready for your auditor.",
              },
            ].map((item) => (
              <div key={item.step} className="text-center relative">
                <div className="w-14 h-14 bg-white border-2 border-yellow-400 rounded-full flex items-center justify-center text-xl font-bold text-yellow-700 mx-auto mb-5 shadow-md relative z-10">
                  {item.step}
                </div>
                <h3 className="font-semibold text-lg mb-2">{item.title}</h3>
                <p className="text-sm text-gray-600 leading-relaxed">
                  {item.desc}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Pricing */}
      <section id="pricing" className="py-24 px-4">
        <div className="max-w-7xl mx-auto">
          <div className="text-center mb-16">
            <p className="text-sm font-semibold text-yellow-600 uppercase tracking-widest mb-3">
              Pricing
            </p>
            <h2 className="text-3xl sm:text-4xl font-bold text-gray-900 mb-4">
              Simple, transparent pricing
            </h2>
            <p className="text-lg text-gray-600">
              Start free. Scale as you grow. No hidden fees.
            </p>
          </div>

          <div className="grid md:grid-cols-3 gap-8 max-w-5xl mx-auto">
            {/* Starter */}
            <div className="p-8 rounded-2xl border border-gray-100 bg-white hover:shadow-lg transition-all duration-300">
              <h3 className="font-semibold text-lg mb-1">Starter</h3>
              <p className="text-sm text-gray-500 mb-4">
                For small teams getting started
              </p>
              <div className="mb-6">
                <span className="text-4xl font-bold">€99</span>
                <span className="text-gray-400">/month</span>
              </div>
              <ul className="space-y-3 mb-8 text-sm">
                {[
                  "Up to 20 vendors",
                  "NIS2 questionnaire template",
                  "Audit-ready PDF reports",
                  "Email reminders",
                  "1 team member",
                ].map((item) => (
                  <li key={item} className="flex items-center">
                    <span className="text-green-500 mr-2.5 text-base">✓</span>
                    {item}
                  </li>
                ))}
              </ul>
              <a href="#get-started">
                <Button variant="outline" className="w-full rounded-xl">
                  Get Started
                </Button>
              </a>
            </div>

            {/* Professional */}
            <div className="p-8 rounded-2xl border-2 border-yellow-400 bg-white relative shadow-lg hover:shadow-xl transition-all duration-300 scale-[1.02]">
              <div className="absolute -top-3.5 left-1/2 -translate-x-1/2 bg-gradient-to-r from-yellow-400 to-amber-400 text-black text-xs font-bold px-4 py-1.5 rounded-full shadow-sm">
                MOST POPULAR
              </div>
              <h3 className="font-semibold text-lg mb-1">Professional</h3>
              <p className="text-sm text-gray-500 mb-4">
                For growing businesses
              </p>
              <div className="mb-6">
                <span className="text-4xl font-bold">€199</span>
                <span className="text-gray-400">/month</span>
              </div>
              <ul className="space-y-3 mb-8 text-sm">
                {[
                  "Up to 100 vendors",
                  "NIS2 + DORA questionnaires",
                  "Custom questionnaires",
                  "Evidence vault (10 GB)",
                  "Review scheduling",
                  "Up to 5 team members",
                  "Activity log",
                ].map((item) => (
                  <li key={item} className="flex items-center">
                    <span className="text-green-500 mr-2.5 text-base">✓</span>
                    {item}
                  </li>
                ))}
              </ul>
              <a href="#get-started">
                <Button className="w-full rounded-xl shadow-md">
                  Start Free Trial
                </Button>
              </a>
            </div>

            {/* Enterprise */}
            <div className="p-8 rounded-2xl border border-gray-100 bg-white hover:shadow-lg transition-all duration-300">
              <h3 className="font-semibold text-lg mb-1">Enterprise</h3>
              <p className="text-sm text-gray-500 mb-4">
                For larger organizations
              </p>
              <div className="mb-6">
                <span className="text-4xl font-bold">€499</span>
                <span className="text-gray-400">/month</span>
              </div>
              <ul className="space-y-3 mb-8 text-sm">
                {[
                  "Unlimited vendors",
                  "All frameworks",
                  "Evidence vault (100 GB)",
                  "Unlimited team members",
                  "Priority support",
                  "Custom branding",
                  "API access",
                ].map((item) => (
                  <li key={item} className="flex items-center">
                    <span className="text-green-500 mr-2.5 text-base">✓</span>
                    {item}
                  </li>
                ))}
              </ul>
              <a href="#get-started">
                <Button variant="outline" className="w-full rounded-xl">
                  Contact Sales
                </Button>
              </a>
            </div>
          </div>
        </div>
      </section>

      {/* Login / Register Section */}
      <section
        id="get-started"
        className="py-24 px-4 bg-gradient-to-br from-gray-900 via-gray-900 to-gray-800 relative overflow-hidden"
      >
        <div className="absolute inset-0 overflow-hidden pointer-events-none">
          <div className="absolute top-0 left-1/4 w-96 h-96 bg-yellow-400/5 rounded-full blur-3xl" />
          <div className="absolute bottom-0 right-1/4 w-96 h-96 bg-yellow-400/5 rounded-full blur-3xl" />
        </div>
        <div className="max-w-6xl mx-auto relative">
          <div className="grid lg:grid-cols-2 gap-16 items-center">
            {/* Left side: messaging */}
            <div className="text-white">
              <h2 className="text-3xl sm:text-4xl font-bold mb-6">
                {authMode === "login"
                  ? "Welcome back"
                  : "Get started for free"}
              </h2>
              <p className="text-gray-300 text-lg mb-8 leading-relaxed">
                {authMode === "login"
                  ? "Sign in to access your vendor risk dashboard, manage assessments, and stay audit-ready."
                  : "Create your account and start managing vendor risk in minutes. No credit card required."}
              </p>
              <div className="space-y-4">
                {[
                  "Free for up to 5 vendors",
                  "Pre-built NIS2 & DORA questionnaires",
                  "One-click audit-ready PDF reports",
                  "EU data residency guaranteed",
                ].map((item) => (
                  <div key={item} className="flex items-center space-x-3">
                    <div className="w-5 h-5 rounded-full bg-yellow-400/20 flex items-center justify-center flex-shrink-0">
                      <span className="text-yellow-400 text-xs">✓</span>
                    </div>
                    <span className="text-gray-300 text-sm">{item}</span>
                  </div>
                ))}
              </div>
            </div>

            {/* Right side: auth form */}
            <div className="animate-slide-in-right">
              <div className="bg-white rounded-2xl shadow-2xl p-8 sm:p-10">
                {/* Tab toggle */}
                <div className="flex bg-gray-100 rounded-xl p-1 mb-8">
                  <button
                    onClick={() => {
                      setAuthMode("login");
                      setError(null);
                    }}
                    className={`flex-1 py-2.5 text-sm font-medium rounded-lg transition-all duration-200 ${
                      authMode === "login"
                        ? "bg-white shadow-sm text-gray-900"
                        : "text-gray-500 hover:text-gray-700"
                    }`}
                  >
                    Sign In
                  </button>
                  <button
                    onClick={() => {
                      setAuthMode("register");
                      setError(null);
                    }}
                    className={`flex-1 py-2.5 text-sm font-medium rounded-lg transition-all duration-200 ${
                      authMode === "register"
                        ? "bg-white shadow-sm text-gray-900"
                        : "text-gray-500 hover:text-gray-700"
                    }`}
                  >
                    Create Account
                  </button>
                </div>

                {successMessage && (
                  <div className="bg-green-50 border border-green-200 text-green-700 text-sm rounded-xl p-3 mb-4">
                    {successMessage}
                  </div>
                )}

                {error && (
                  <div className="bg-red-50 border border-red-200 text-red-700 text-sm rounded-xl p-3 mb-4">
                    {error}
                  </div>
                )}

                <form onSubmit={handleAuth} className="space-y-4">
                  {authMode === "register" && (
                    <>
                      <div>
                        <label
                          htmlFor="landing-name"
                          className="block text-sm font-medium text-gray-700 mb-1.5"
                        >
                          Full name
                        </label>
                        <Input
                          id="landing-name"
                          type="text"
                          value={fullName}
                          onChange={(e) => setFullName(e.target.value)}
                          placeholder="Your full name"
                          className="rounded-xl"
                          required
                        />
                      </div>
                      <div>
                        <label
                          htmlFor="landing-company"
                          className="block text-sm font-medium text-gray-700 mb-1.5"
                        >
                          Company name
                        </label>
                        <Input
                          id="landing-company"
                          type="text"
                          value={companyName}
                          onChange={(e) => setCompanyName(e.target.value)}
                          placeholder="Your Company Ltd"
                          className="rounded-xl"
                          required
                        />
                      </div>
                    </>
                  )}
                  <div>
                    <label
                      htmlFor="landing-email"
                      className="block text-sm font-medium text-gray-700 mb-1.5"
                    >
                      {authMode === "register" ? "Work email" : "Email address"}
                    </label>
                    <Input
                      id="landing-email"
                      type="email"
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      placeholder="you@company.com"
                      className="rounded-xl"
                      required
                    />
                  </div>
                  <div>
                    <label
                      htmlFor="landing-password"
                      className="block text-sm font-medium text-gray-700 mb-1.5"
                    >
                      Password
                    </label>
                    <Input
                      id="landing-password"
                      type="password"
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                      placeholder={
                        authMode === "register"
                          ? "Min 8 characters"
                          : "••••••••"
                      }
                      minLength={authMode === "register" ? 8 : undefined}
                      className="rounded-xl"
                      required
                    />
                  </div>
                  <Button
                    type="submit"
                    className="w-full rounded-xl h-11 text-base shadow-md hover:shadow-lg transition-all duration-200"
                    disabled={loading}
                  >
                    {loading
                      ? authMode === "login"
                        ? "Signing in..."
                        : "Creating account..."
                      : authMode === "login"
                        ? "Sign In"
                        : "Start Free Trial"}
                  </Button>
                </form>

                <p className="text-xs text-gray-400 text-center mt-5">
                  {authMode === "register"
                    ? "Free for up to 5 vendors. No credit card required."
                    : "Don't have an account yet? Switch to Create Account above."}
                </p>

                {/* Link to dedicated auth pages */}
                <div className="mt-4 text-center">
                  <Link
                    href={authMode === "login" ? "/login" : "/register"}
                    className="text-xs text-yellow-600 hover:text-yellow-700 transition-colors"
                  >
                    Open full {authMode === "login" ? "sign in" : "registration"} page →
                  </Link>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-16 px-4 bg-white border-t border-gray-100">
        <div className="max-w-7xl mx-auto">
          <div className="grid md:grid-cols-4 gap-10">
            <div>
              <div className="flex items-center space-x-2 mb-4">
                <span className="text-2xl">🔒</span>
                <span className="font-bold text-lg">Vault</span>
              </div>
              <p className="text-sm text-gray-500 leading-relaxed">
                Vendor risk management for EU SMEs. Built in Dublin, Ireland.
                🇮🇪
              </p>
            </div>
            <div>
              <h4 className="font-semibold mb-4 text-sm text-gray-900">
                Product
              </h4>
              <ul className="space-y-2.5 text-sm text-gray-500">
                <li>
                  <a
                    href="#features"
                    className="hover:text-gray-900 transition-colors"
                  >
                    Features
                  </a>
                </li>
                <li>
                  <a
                    href="#pricing"
                    className="hover:text-gray-900 transition-colors"
                  >
                    Pricing
                  </a>
                </li>
                <li>
                  <a
                    href="#how-it-works"
                    className="hover:text-gray-900 transition-colors"
                  >
                    How It Works
                  </a>
                </li>
              </ul>
            </div>
            <div>
              <h4 className="font-semibold mb-4 text-sm text-gray-900">
                Compliance
              </h4>
              <ul className="space-y-2.5 text-sm text-gray-500">
                <li>
                  <a href="#" className="hover:text-gray-900 transition-colors">
                    NIS2 Guide
                  </a>
                </li>
                <li>
                  <a href="#" className="hover:text-gray-900 transition-colors">
                    DORA Guide
                  </a>
                </li>
                <li>
                  <a href="#" className="hover:text-gray-900 transition-colors">
                    GDPR &amp; Vendors
                  </a>
                </li>
              </ul>
            </div>
            <div>
              <h4 className="font-semibold mb-4 text-sm text-gray-900">
                Company
              </h4>
              <ul className="space-y-2.5 text-sm text-gray-500">
                <li>
                  <a href="#" className="hover:text-gray-900 transition-colors">
                    About
                  </a>
                </li>
                <li>
                  <a href="#" className="hover:text-gray-900 transition-colors">
                    Privacy Policy
                  </a>
                </li>
                <li>
                  <a href="#" className="hover:text-gray-900 transition-colors">
                    Terms of Service
                  </a>
                </li>
              </ul>
            </div>
          </div>
          <div className="border-t border-gray-100 mt-12 pt-8 text-center text-sm text-gray-400">
            © {new Date().getFullYear()} Vault. All rights reserved. Built in
            Dublin 🇮🇪
          </div>
        </div>
      </footer>
    </div>
  );
}
