"use client";

import { useState, use } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { nis2Questions } from "@/lib/scoring/questionnaires";
import type { QuestionnaireQuestion } from "@/types";

export default function AssessmentPage({ params }: { params: Promise<{ token: string }> }) {
  const { token } = use(params);
  const [currentStep, setCurrentStep] = useState(0);
  const [responses, setResponses] = useState<Record<string, string | boolean>>({});
  const [submitted, setSubmitted] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const questions = nis2Questions;
  const totalSteps = questions.length;

  function handleAnswer(questionId: string, answer: string | boolean) {
    setResponses({ ...responses, [questionId]: answer });
  }

  function handleNext() {
    if (currentStep < totalSteps - 1) {
      setCurrentStep(currentStep + 1);
    }
  }

  function handlePrev() {
    if (currentStep > 0) {
      setCurrentStep(currentStep - 1);
    }
  }

  async function handleSubmit() {
    setSubmitting(true);
    setError(null);
    try {
      const formattedResponses = questions.map((q) => ({
        questionId: q.id,
        answer: responses[q.id] ?? null,
      }));

      const res = await fetch("/api/assess", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ token, responses: formattedResponses }),
      });

      if (res.ok) {
        setSubmitted(true);
      } else {
        const data = await res.json();
        setError(data.error || "Failed to submit assessment");
      }
    } catch {
      setError("Network error. Please try again.");
    } finally {
      setSubmitting(false);
    }
  }

  if (submitted) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50 p-4">
        <Card className="max-w-lg w-full">
          <CardContent className="py-16 text-center">
            <div className="text-5xl mb-4">✅</div>
            <h2 className="text-2xl font-bold mb-2">Assessment Complete</h2>
            <p className="text-gray-600 mb-4">
              Thank you for completing this vendor security assessment.
              Your responses have been recorded and the requesting company will be notified.
            </p>
            <p className="text-sm text-gray-400">
              You can close this window.
            </p>
          </CardContent>
        </Card>
      </div>
    );
  }

  const currentQuestion = questions[currentStep];

  return (
    <div className="min-h-screen bg-gray-50 py-8 px-4">
      <div className="max-w-2xl mx-auto">
        {/* Header */}
        <div className="text-center mb-8">
          <div className="flex items-center justify-center space-x-2 mb-2">
            <span className="text-2xl">🔒</span>
            <span className="font-bold text-xl">Vault</span>
          </div>
          <h1 className="text-lg font-semibold text-gray-900">Vendor Security Assessment</h1>
          <p className="text-sm text-gray-500 mt-1">NIS2 Supply Chain Security Questionnaire</p>
        </div>

        {/* Progress */}
        <div className="mb-6">
          <div className="flex justify-between text-sm text-gray-500 mb-2">
            <span>Question {currentStep + 1} of {totalSteps}</span>
            <span>{Math.round(((currentStep + 1) / totalSteps) * 100)}% complete</span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div
              className="bg-yellow-500 h-2 rounded-full transition-all"
              style={{ width: `${((currentStep + 1) / totalSteps) * 100}%` }}
            ></div>
          </div>
        </div>

        {/* Question Card */}
        <Card>
          <CardHeader>
            <div className="text-xs font-medium text-yellow-600 uppercase tracking-wide mb-1">
              {currentQuestion.category}
            </div>
            <CardTitle className="text-lg">{currentQuestion.text}</CardTitle>
            {currentQuestion.description && (
              <p className="text-sm text-gray-500 mt-2">{currentQuestion.description}</p>
            )}
          </CardHeader>
          <CardContent>
            <QuestionInput
              question={currentQuestion}
              value={responses[currentQuestion.id]}
              onChange={(val) => handleAnswer(currentQuestion.id, val)}
            />

            {/* Notes */}
            <div className="mt-6">
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Additional notes (optional)
              </label>
              <Textarea
                placeholder="Any additional context or clarification..."
                rows={2}
              />
            </div>
          </CardContent>
        </Card>

        {/* Navigation */}
        <div className="flex justify-between mt-6">
          <Button
            variant="outline"
            onClick={handlePrev}
            disabled={currentStep === 0}
          >
            ← Previous
          </Button>
          {currentStep === totalSteps - 1 ? (
            <Button onClick={handleSubmit} disabled={submitting}>
              {submitting ? "Submitting..." : "Submit Assessment ✓"}
            </Button>
          ) : (
            <Button onClick={handleNext}>
              Next →
            </Button>
          )}
        </div>

        {error && (
          <div className="mt-4 p-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-700">
            {error}
          </div>
        )}
      </div>
    </div>
  );
}

function QuestionInput({
  question,
  value,
  onChange,
}: {
  question: QuestionnaireQuestion;
  value: string | boolean | undefined;
  onChange: (val: string | boolean) => void;
}) {
  switch (question.type) {
    case "yes_no":
      return (
        <div className="flex gap-4">
          <button
            className={`flex-1 py-3 px-4 border rounded-lg text-sm font-medium transition-colors ${
              value === true
                ? "border-green-500 bg-green-50 text-green-700"
                : "border-gray-200 hover:border-gray-300"
            }`}
            onClick={() => onChange(true)}
            type="button"
          >
            ✓ Yes
          </button>
          <button
            className={`flex-1 py-3 px-4 border rounded-lg text-sm font-medium transition-colors ${
              value === false
                ? "border-red-500 bg-red-50 text-red-700"
                : "border-gray-200 hover:border-gray-300"
            }`}
            onClick={() => onChange(false)}
            type="button"
          >
            ✗ No
          </button>
        </div>
      );

    case "multiple_choice":
      return (
        <div className="space-y-2">
          {question.options?.map((option) => (
            <button
              key={option}
              className={`w-full text-left py-3 px-4 border rounded-lg text-sm transition-colors ${
                value === option
                  ? "border-yellow-500 bg-yellow-50 text-yellow-800"
                  : "border-gray-200 hover:border-gray-300"
              }`}
              onClick={() => onChange(option)}
              type="button"
            >
              {option}
            </button>
          ))}
        </div>
      );

    case "text":
      return (
        <Input
          value={(value as string) || ""}
          onChange={(e) => onChange(e.target.value)}
          placeholder="Your answer..."
        />
      );

    case "scale":
      return (
        <div className="flex gap-2">
          {[1, 2, 3, 4, 5].map((n) => (
            <button
              key={n}
              className={`flex-1 py-3 border rounded-lg text-sm font-medium transition-colors ${
                value === String(n)
                  ? "border-yellow-500 bg-yellow-50 text-yellow-800"
                  : "border-gray-200 hover:border-gray-300"
              }`}
              onClick={() => onChange(String(n))}
              type="button"
            >
              {n}
            </button>
          ))}
        </div>
      );

    default:
      return null;
  }
}
