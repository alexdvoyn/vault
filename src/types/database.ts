// Database types for LemonVault Vendor

export type VendorTier = "critical" | "high" | "medium" | "low";
export type VendorStatus =
  | "pending_assessment"
  | "assessed"
  | "approved"
  | "requires_review"
  | "rejected";
export type QuestionnaireStatus =
  | "draft"
  | "sent"
  | "in_progress"
  | "completed"
  | "expired";

export interface Workspace {
  id: string;
  name: string;
  slug: string;
  owner_id: string;
  plan: "free" | "starter" | "professional" | "enterprise";
  stripe_customer_id: string | null;
  stripe_subscription_id: string | null;
  created_at: string;
  updated_at: string;
}

export interface User {
  id: string;
  email: string;
  full_name: string;
  avatar_url: string | null;
  workspace_id: string;
  role: "owner" | "admin" | "member" | "viewer";
  created_at: string;
}

export interface Vendor {
  id: string;
  workspace_id: string;
  name: string;
  description: string | null;
  category: string;
  tier: VendorTier;
  status: VendorStatus;
  contact_name: string | null;
  contact_email: string | null;
  website: string | null;
  country: string | null;
  risk_score: number | null;
  last_assessed_at: string | null;
  next_review_at: string | null;
  notes: string | null;
  created_at: string;
  updated_at: string;
}

export interface Questionnaire {
  id: string;
  workspace_id: string;
  title: string;
  description: string | null;
  framework: "nis2" | "dora" | "gdpr" | "custom";
  questions: QuestionnaireQuestion[];
  created_at: string;
  updated_at: string;
}

export interface QuestionnaireQuestion {
  id: string;
  text: string;
  description: string | null;
  category: string;
  type: "yes_no" | "multiple_choice" | "text" | "scale";
  options?: string[];
  weight: number;
  required: boolean;
}

export interface Assessment {
  id: string;
  workspace_id: string;
  vendor_id: string;
  questionnaire_id: string;
  status: QuestionnaireStatus;
  token: string;
  responses: AssessmentResponse[];
  score: number | null;
  sent_at: string | null;
  completed_at: string | null;
  expires_at: string;
  created_at: string;
}

export interface AssessmentResponse {
  question_id: string;
  answer: string | boolean | number;
  notes: string | null;
}

export interface Evidence {
  id: string;
  workspace_id: string;
  vendor_id: string;
  name: string;
  description: string | null;
  file_url: string;
  file_type: string;
  file_size: number;
  category: string;
  expires_at: string | null;
  uploaded_by: string;
  created_at: string;
}

export interface ActivityLog {
  id: string;
  workspace_id: string;
  user_id: string;
  user_name: string;
  action: string;
  entity_type: "vendor" | "assessment" | "evidence" | "team" | "settings";
  entity_id: string;
  details: Record<string, unknown> | null;
  created_at: string;
}

export interface ReviewSchedule {
  id: string;
  workspace_id: string;
  vendor_id: string;
  frequency_days: number;
  next_review_at: string;
  last_reminder_sent_at: string | null;
  assigned_to: string | null;
  created_at: string;
}
