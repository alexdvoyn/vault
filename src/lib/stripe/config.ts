import Stripe from "stripe";

let _stripe: Stripe | null = null;

export function getStripe(): Stripe {
  if (!_stripe) {
    const secretKey = process.env.STRIPE_SECRET_KEY;
    if (!secretKey) {
      throw new Error("STRIPE_SECRET_KEY environment variable is not set");
    }
    _stripe = new Stripe(secretKey, {
      apiVersion: "2026-07-29.dahlia",
    });
  }
  return _stripe;
}

export const stripe: Stripe = new Proxy({} as Stripe, {
  get(_, prop, receiver) {
    const instance = getStripe();
    const value = Reflect.get(instance, prop, receiver);
    if (typeof value === "function") {
      return value.bind(instance);
    }
    return value;
  },
});

function getPriceId(envVar: string): string {
  const value = process.env[envVar];
  if (!value) {
    console.warn(`${envVar} is not set — billing checkout will fail for this plan`);
    return "";
  }
  return value;
}

export const PLANS = {
  starter: {
    name: "Starter",
    price: 99,
    priceId: getPriceId("STRIPE_STARTER_PRICE_ID"),
    features: [
      "Up to 20 vendors",
      "NIS2 questionnaire template",
      "Audit-ready PDF reports",
      "Email reminders",
      "1 team member",
    ],
    vendorLimit: 20,
    teamLimit: 1,
  },
  professional: {
    name: "Professional",
    price: 199,
    priceId: getPriceId("STRIPE_PROFESSIONAL_PRICE_ID"),
    features: [
      "Up to 100 vendors",
      "NIS2 + DORA questionnaires",
      "Custom questionnaires",
      "Audit-ready PDF reports",
      "Evidence vault (10 GB)",
      "Review scheduling",
      "Up to 5 team members",
      "Activity log",
    ],
    vendorLimit: 100,
    teamLimit: 5,
  },
  enterprise: {
    name: "Enterprise",
    price: 499,
    priceId: getPriceId("STRIPE_ENTERPRISE_PRICE_ID"),
    features: [
      "Unlimited vendors",
      "All questionnaire frameworks",
      "Custom questionnaires",
      "Audit-ready PDF reports",
      "Evidence vault (100 GB)",
      "Review scheduling",
      "Unlimited team members",
      "Activity log",
      "Priority support",
      "Custom branding",
      "API access",
    ],
    vendorLimit: Infinity,
    teamLimit: Infinity,
  },
} as const;

export type PlanKey = keyof typeof PLANS;
