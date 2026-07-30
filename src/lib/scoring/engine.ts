import { AssessmentResponse, QuestionnaireQuestion } from "@/types";

export interface ScoreResult {
  overall: number;
  categories: Record<string, number>;
  flags: string[];
  recommendation: "approve" | "review" | "reject";
}

/**
 * Calculate vendor risk score based on questionnaire responses.
 * Score is 0-100 where 100 = lowest risk (best).
 */
export function calculateRiskScore(
  questions: QuestionnaireQuestion[],
  responses: AssessmentResponse[]
): ScoreResult {
  const categoryScores: Record<string, { total: number; max: number }> = {};
  const flags: string[] = [];
  let totalWeightedScore = 0;
  let totalWeight = 0;

  for (const question of questions) {
    const response = responses.find((r) => r.question_id === question.id);
    if (!response) continue;

    const category = question.category;
    if (!categoryScores[category]) {
      categoryScores[category] = { total: 0, max: 0 };
    }

    let questionScore = 0;

    switch (question.type) {
      case "yes_no": {
        // For security questions, "yes" = good (has the control)
        questionScore = response.answer === true || response.answer === "yes" ? 100 : 0;
        if (questionScore === 0 && question.weight >= 8) {
          flags.push(`Critical gap: ${question.text}`);
        }
        break;
      }
      case "scale": {
        // Assume 1-5 scale, normalize to 0-100
        const numAnswer = Number(response.answer);
        questionScore = ((numAnswer - 1) / 4) * 100;
        break;
      }
      case "multiple_choice": {
        // First option = best, last = worst
        const options = question.options || [];
        const idx = options.indexOf(response.answer as string);
        if (idx >= 0 && options.length > 1) {
          questionScore = ((options.length - 1 - idx) / (options.length - 1)) * 100;
        }
        break;
      }
      case "text": {
        // Text responses don't contribute to auto-scoring
        questionScore = 50; // neutral
        break;
      }
    }

    const weightedScore = questionScore * question.weight;
    totalWeightedScore += weightedScore;
    totalWeight += question.weight * 100;

    categoryScores[category].total += weightedScore;
    categoryScores[category].max += question.weight * 100;
  }

  const overall = totalWeight > 0 ? Math.round((totalWeightedScore / totalWeight) * 100) : 0;

  const categories: Record<string, number> = {};
  for (const [cat, scores] of Object.entries(categoryScores)) {
    categories[cat] = scores.max > 0 ? Math.round((scores.total / scores.max) * 100) : 0;
  }

  let recommendation: "approve" | "review" | "reject";
  if (overall >= 70 && flags.length === 0) {
    recommendation = "approve";
  } else if (overall >= 40 || flags.length <= 2) {
    recommendation = "review";
  } else {
    recommendation = "reject";
  }

  return { overall, categories, flags, recommendation };
}
