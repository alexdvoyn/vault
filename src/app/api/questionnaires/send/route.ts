import { createServerSupabaseClient } from "@/lib/supabase/server";
import { NextResponse } from "next/server";
import { sendAssessmentEmail } from "@/lib/email/send";
import { generateToken } from "@/lib/utils";

export async function POST(request: Request) {
  const supabase = await createServerSupabaseClient();
  const { data: { user } } = await supabase.auth.getUser();

  if (!user) {
    return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
  }

  const body = await request.json();
  const { vendor_id, questionnaire_id } = body;

  if (!vendor_id || !questionnaire_id) {
    return NextResponse.json(
      { error: "vendor_id and questionnaire_id are required" },
      { status: 400 }
    );
  }

  // Get vendor details
  const { data: vendor, error: vendorError } = await supabase
    .from("vendors")
    .select("*")
    .eq("id", vendor_id)
    .single();

  if (vendorError || !vendor) {
    return NextResponse.json({ error: "Vendor not found" }, { status: 404 });
  }

  if (!vendor.contact_email) {
    return NextResponse.json(
      { error: "Vendor has no contact email" },
      { status: 400 }
    );
  }

  // Create assessment with magic token
  const token = generateToken();
  const expiresAt = new Date();
  expiresAt.setDate(expiresAt.getDate() + 30); // 30 day expiry

  const { data: assessment, error: assessmentError } = await supabase
    .from("assessments")
    .insert({
      workspace_id: user.user_metadata?.workspace_id,
      vendor_id,
      questionnaire_id,
      status: "sent",
      token,
      responses: [],
      expires_at: expiresAt.toISOString(),
      sent_at: new Date().toISOString(),
    })
    .select()
    .single();

  if (assessmentError) {
    return NextResponse.json({ error: assessmentError.message }, { status: 500 });
  }

  // Send email to vendor
  const appUrl = process.env.NEXT_PUBLIC_APP_URL;
  if (!appUrl) {
    console.error("NEXT_PUBLIC_APP_URL is not set — cannot generate assessment link");
    return NextResponse.json({ error: "Server misconfiguration" }, { status: 500 });
  }
  const assessmentUrl = `${appUrl}/assess/${token}`;

  try {
    await sendAssessmentEmail({
      to: vendor.contact_email,
      vendorName: vendor.name,
      companyName: user.user_metadata?.company_name || "A company",
      assessmentUrl,
      expiresAt: expiresAt.toISOString(),
    });
  } catch (emailError) {
    // Assessment is created even if email fails — log the error
    console.error("Failed to send assessment email:", emailError);
  }

  // Update vendor status
  await supabase
    .from("vendors")
    .update({ status: "pending_assessment", updated_at: new Date().toISOString() })
    .eq("id", vendor_id);

  return NextResponse.json(assessment, { status: 201 });
}
