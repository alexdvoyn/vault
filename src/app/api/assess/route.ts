import { createServerSupabaseClient } from "@/lib/supabase/server";
import { NextResponse } from "next/server";
import { calculateRiskScore } from "@/lib/scoring/engine";
import { nis2Questions, doraQuestions } from "@/lib/scoring/questionnaires";

export async function POST(request: Request) {
  const body = await request.json();
  const { token, responses } = body;

  if (!token || !responses) {
    return NextResponse.json(
      { error: "token and responses are required" },
      { status: 400 }
    );
  }

  const supabase = await createServerSupabaseClient();

  // Find assessment by token
  const { data: assessment, error: findError } = await supabase
    .from("assessments")
    .select("*, questionnaires(*)")
    .eq("token", token)
    .single();

  if (findError || !assessment) {
    return NextResponse.json({ error: "Assessment not found" }, { status: 404 });
  }

  // Check expiry
  if (new Date(assessment.expires_at) < new Date()) {
    return NextResponse.json({ error: "Assessment has expired" }, { status: 410 });
  }

  // Check if already completed
  if (assessment.status === "completed") {
    return NextResponse.json({ error: "Assessment already completed" }, { status: 409 });
  }

  // Determine which questions to use for scoring
  const framework = assessment.questionnaires?.framework || "nis2";
  const questions = framework === "dora" ? doraQuestions : nis2Questions;

  // Calculate risk score
  const scoreResult = calculateRiskScore(questions, responses);

  // Update assessment
  const { error: updateError } = await supabase
    .from("assessments")
    .update({
      status: "completed",
      responses,
      score: scoreResult.overall,
      completed_at: new Date().toISOString(),
    })
    .eq("id", assessment.id);

  if (updateError) {
    return NextResponse.json({ error: updateError.message }, { status: 500 });
  }

  // Update vendor risk score and status
  await supabase
    .from("vendors")
    .update({
      risk_score: scoreResult.overall,
      status: scoreResult.recommendation === "approve" ? "approved" :
              scoreResult.recommendation === "reject" ? "rejected" : "requires_review",
      last_assessed_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    })
    .eq("id", assessment.vendor_id);

  return NextResponse.json({
    score: scoreResult.overall,
    categories: scoreResult.categories,
    flags: scoreResult.flags,
    recommendation: scoreResult.recommendation,
  });
}
