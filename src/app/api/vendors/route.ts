import { createServerSupabaseClient } from "@/lib/supabase/server";
import { NextResponse } from "next/server";

export async function GET() {
  const supabase = await createServerSupabaseClient();
  const { data: { user } } = await supabase.auth.getUser();

  if (!user) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const { data: vendors, error } = await supabase
    .from("vendors")
    .select("*")
    .eq("workspace_id", user.user_metadata?.workspace_id)
    .order("created_at", { ascending: false });

  if (error) {
    return NextResponse.json({ error: error.message }, { status: 500 });
  }

  return NextResponse.json(vendors);
}

export async function POST(request: Request) {
  const supabase = await createServerSupabaseClient();
  const { data: { user } } = await supabase.auth.getUser();

  if (!user) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const body = await request.json();
  const { name, description, category, tier, contact_name, contact_email, website, country, notes } = body;

  if (!name || !category || !tier) {
    return NextResponse.json(
      { error: "Name, category, and tier are required" },
      { status: 400 }
    );
  }

  const { data: vendor, error } = await supabase
    .from("vendors")
    .insert({
      workspace_id: user.user_metadata?.workspace_id,
      name,
      description,
      category,
      tier,
      status: "pending_assessment",
      contact_name,
      contact_email,
      website,
      country,
      notes,
    })
    .select()
    .single();

  if (error) {
    return NextResponse.json({ error: error.message }, { status: 500 });
  }

  return NextResponse.json(vendor, { status: 201 });
}
