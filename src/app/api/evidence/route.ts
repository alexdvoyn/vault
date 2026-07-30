import { createServerSupabaseClient } from "@/lib/supabase/server";
import { NextResponse } from "next/server";

export async function GET(request: Request) {
  const supabase = await createServerSupabaseClient();
  const { data: { user } } = await supabase.auth.getUser();

  if (!user) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const { searchParams } = new URL(request.url);
  const vendorId = searchParams.get("vendor_id");

  let query = supabase
    .from("evidence")
    .select("*")
    .eq("workspace_id", user.user_metadata?.workspace_id)
    .order("created_at", { ascending: false });

  if (vendorId) {
    query = query.eq("vendor_id", vendorId);
  }

  const { data: evidence, error } = await query;

  if (error) {
    return NextResponse.json({ error: error.message }, { status: 500 });
  }

  return NextResponse.json(evidence);
}

export async function POST(request: Request) {
  const supabase = await createServerSupabaseClient();
  const { data: { user } } = await supabase.auth.getUser();

  if (!user) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const formData = await request.formData();
  const file = formData.get("file") as File;
  const vendorId = formData.get("vendor_id") as string;
  const category = formData.get("category") as string;
  const description = formData.get("description") as string;
  const expiresAt = formData.get("expires_at") as string;

  if (!file || !vendorId || !category) {
    return NextResponse.json(
      { error: "file, vendor_id, and category are required" },
      { status: 400 }
    );
  }

  // Upload to Supabase Storage
  const fileExt = file.name.split(".").pop();
  const filePath = `${user.user_metadata?.workspace_id}/${vendorId}/${crypto.randomUUID()}.${fileExt}`;

  const { error: uploadError } = await supabase.storage
    .from("evidence")
    .upload(filePath, file);

  if (uploadError) {
    return NextResponse.json({ error: uploadError.message }, { status: 500 });
  }

  const { data: urlData } = supabase.storage
    .from("evidence")
    .getPublicUrl(filePath);

  // Create evidence record
  const { data: evidence, error: insertError } = await supabase
    .from("evidence")
    .insert({
      workspace_id: user.user_metadata?.workspace_id,
      vendor_id: vendorId,
      name: file.name,
      description,
      file_url: urlData.publicUrl,
      file_type: file.type,
      file_size: file.size,
      category,
      expires_at: expiresAt || null,
      uploaded_by: user.id,
    })
    .select()
    .single();

  if (insertError) {
    return NextResponse.json({ error: insertError.message }, { status: 500 });
  }

  return NextResponse.json(evidence, { status: 201 });
}
