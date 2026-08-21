import { LandingPageClient } from "@/components/landing-page-client";
import { createServerSupabaseClient } from "@/lib/supabase/server";
import { redirect } from "next/navigation";

export default async function LandingPage() {
  try {
    const supabase = await createServerSupabaseClient();
    const { data: { user } } = await supabase.auth.getUser();

    if (user) {
      redirect("/dashboard");
    }
  } catch {
    // If Supabase is not configured, show landing page without auth check
  }

  return <LandingPageClient />;
}
