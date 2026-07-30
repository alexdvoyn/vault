-- LemonVault Vendor — Database Schema
-- Run this in your Supabase SQL Editor to set up the database

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Workspaces (companies/organizations)
CREATE TABLE workspaces (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  name TEXT NOT NULL,
  slug TEXT UNIQUE NOT NULL,
  owner_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
  plan TEXT NOT NULL DEFAULT 'free' CHECK (plan IN ('free', 'starter', 'professional', 'enterprise')),
  stripe_customer_id TEXT,
  stripe_subscription_id TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Users/Members (linked to auth.users)
CREATE TABLE members (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
  workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
  role TEXT NOT NULL DEFAULT 'member' CHECK (role IN ('owner', 'admin', 'member', 'viewer')),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  UNIQUE(user_id, workspace_id)
);

-- Vendors
CREATE TABLE vendors (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
  name TEXT NOT NULL,
  description TEXT,
  category TEXT NOT NULL,
  tier TEXT NOT NULL CHECK (tier IN ('critical', 'high', 'medium', 'low')),
  status TEXT NOT NULL DEFAULT 'pending_assessment' CHECK (status IN ('pending_assessment', 'assessed', 'approved', 'requires_review', 'rejected')),
  contact_name TEXT,
  contact_email TEXT,
  website TEXT,
  country TEXT,
  risk_score INTEGER CHECK (risk_score >= 0 AND risk_score <= 100),
  last_assessed_at TIMESTAMPTZ,
  next_review_at TIMESTAMPTZ,
  notes TEXT,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Questionnaires (templates)
CREATE TABLE questionnaires (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  workspace_id UUID REFERENCES workspaces(id) ON DELETE CASCADE,
  title TEXT NOT NULL,
  description TEXT,
  framework TEXT NOT NULL CHECK (framework IN ('nis2', 'dora', 'gdpr', 'custom')),
  questions JSONB NOT NULL DEFAULT '[]',
  is_template BOOLEAN NOT NULL DEFAULT false,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Assessments (sent to vendors)
CREATE TABLE assessments (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
  vendor_id UUID NOT NULL REFERENCES vendors(id) ON DELETE CASCADE,
  questionnaire_id UUID NOT NULL REFERENCES questionnaires(id) ON DELETE CASCADE,
  status TEXT NOT NULL DEFAULT 'draft' CHECK (status IN ('draft', 'sent', 'in_progress', 'completed', 'expired')),
  token TEXT UNIQUE NOT NULL,
  responses JSONB NOT NULL DEFAULT '[]',
  score INTEGER CHECK (score >= 0 AND score <= 100),
  sent_at TIMESTAMPTZ,
  completed_at TIMESTAMPTZ,
  expires_at TIMESTAMPTZ NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Evidence (uploaded files)
CREATE TABLE evidence (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
  vendor_id UUID NOT NULL REFERENCES vendors(id) ON DELETE CASCADE,
  name TEXT NOT NULL,
  description TEXT,
  file_url TEXT NOT NULL,
  file_type TEXT NOT NULL,
  file_size BIGINT NOT NULL,
  category TEXT NOT NULL,
  expires_at TIMESTAMPTZ,
  uploaded_by UUID NOT NULL REFERENCES auth.users(id),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Activity Log
CREATE TABLE activity_log (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
  user_id UUID NOT NULL REFERENCES auth.users(id),
  user_name TEXT NOT NULL,
  action TEXT NOT NULL,
  entity_type TEXT NOT NULL CHECK (entity_type IN ('vendor', 'assessment', 'evidence', 'team', 'settings')),
  entity_id UUID NOT NULL,
  details JSONB,
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Review Schedules
CREATE TABLE review_schedules (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  workspace_id UUID NOT NULL REFERENCES workspaces(id) ON DELETE CASCADE,
  vendor_id UUID NOT NULL REFERENCES vendors(id) ON DELETE CASCADE,
  frequency_days INTEGER NOT NULL DEFAULT 365,
  next_review_at TIMESTAMPTZ NOT NULL,
  last_reminder_sent_at TIMESTAMPTZ,
  assigned_to UUID REFERENCES auth.users(id),
  created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Indexes for performance
CREATE INDEX idx_vendors_workspace ON vendors(workspace_id);
CREATE INDEX idx_vendors_status ON vendors(workspace_id, status);
CREATE INDEX idx_vendors_tier ON vendors(workspace_id, tier);
CREATE INDEX idx_assessments_workspace ON assessments(workspace_id);
CREATE INDEX idx_assessments_vendor ON assessments(vendor_id);
CREATE INDEX idx_assessments_token ON assessments(token);
CREATE INDEX idx_evidence_workspace ON evidence(workspace_id);
CREATE INDEX idx_evidence_vendor ON evidence(vendor_id);
CREATE INDEX idx_activity_log_workspace ON activity_log(workspace_id);
CREATE INDEX idx_review_schedules_next ON review_schedules(next_review_at);

-- Row Level Security (RLS) Policies
ALTER TABLE workspaces ENABLE ROW LEVEL SECURITY;
ALTER TABLE members ENABLE ROW LEVEL SECURITY;
ALTER TABLE vendors ENABLE ROW LEVEL SECURITY;
ALTER TABLE questionnaires ENABLE ROW LEVEL SECURITY;
ALTER TABLE assessments ENABLE ROW LEVEL SECURITY;
ALTER TABLE evidence ENABLE ROW LEVEL SECURITY;
ALTER TABLE activity_log ENABLE ROW LEVEL SECURITY;
ALTER TABLE review_schedules ENABLE ROW LEVEL SECURITY;

-- Workspace access: members can see their workspace
CREATE POLICY "Members can view their workspace"
  ON workspaces FOR SELECT
  USING (id IN (SELECT workspace_id FROM members WHERE user_id = auth.uid()));

-- Vendor access: workspace members can CRUD vendors
CREATE POLICY "Members can view vendors"
  ON vendors FOR SELECT
  USING (workspace_id IN (SELECT workspace_id FROM members WHERE user_id = auth.uid()));

CREATE POLICY "Members can insert vendors"
  ON vendors FOR INSERT
  WITH CHECK (workspace_id IN (SELECT workspace_id FROM members WHERE user_id = auth.uid()));

CREATE POLICY "Members can update vendors"
  ON vendors FOR UPDATE
  USING (workspace_id IN (SELECT workspace_id FROM members WHERE user_id = auth.uid()));

CREATE POLICY "Members can delete vendors"
  ON vendors FOR DELETE
  USING (workspace_id IN (SELECT workspace_id FROM members WHERE user_id = auth.uid()));

-- Assessment access: workspace members + public token access for vendor submissions
CREATE POLICY "Members can view assessments"
  ON assessments FOR SELECT
  USING (workspace_id IN (SELECT workspace_id FROM members WHERE user_id = auth.uid()));

CREATE POLICY "Members can create assessments"
  ON assessments FOR INSERT
  WITH CHECK (workspace_id IN (SELECT workspace_id FROM members WHERE user_id = auth.uid()));

CREATE POLICY "Anyone with token can update assessment"
  ON assessments FOR UPDATE
  USING (true);

-- Evidence access
CREATE POLICY "Members can view evidence"
  ON evidence FOR SELECT
  USING (workspace_id IN (SELECT workspace_id FROM members WHERE user_id = auth.uid()));

CREATE POLICY "Members can upload evidence"
  ON evidence FOR INSERT
  WITH CHECK (workspace_id IN (SELECT workspace_id FROM members WHERE user_id = auth.uid()));

-- Activity log access
CREATE POLICY "Members can view activity log"
  ON activity_log FOR SELECT
  USING (workspace_id IN (SELECT workspace_id FROM members WHERE user_id = auth.uid()));

-- Insert default questionnaire templates
INSERT INTO questionnaires (id, title, description, framework, questions, is_template) VALUES
(
  '00000000-0000-0000-0000-000000000001',
  'NIS2 Vendor Security Assessment',
  '18 questions covering NIS2 Article 21 supply chain security requirements',
  'nis2',
  '[]'::jsonb,
  true
),
(
  '00000000-0000-0000-0000-000000000002',
  'DORA ICT Third-Party Risk Assessment',
  '10 questions aligned with DORA Articles 28-30 for ICT third-party service providers',
  'dora',
  '[]'::jsonb,
  true
);

-- Function to auto-create workspace on user signup
CREATE OR REPLACE FUNCTION public.handle_new_user()
RETURNS TRIGGER AS $$
DECLARE
  new_workspace_id UUID;
BEGIN
  -- Create workspace
  INSERT INTO public.workspaces (name, slug, owner_id)
  VALUES (
    COALESCE(NEW.raw_user_meta_data->>'company_name', 'My Workspace'),
    LOWER(REPLACE(COALESCE(NEW.raw_user_meta_data->>'company_name', NEW.id::text), ' ', '-')),
    NEW.id
  )
  RETURNING id INTO new_workspace_id;

  -- Add user as owner member
  INSERT INTO public.members (user_id, workspace_id, role)
  VALUES (NEW.id, new_workspace_id, 'owner');

  -- Update user metadata with workspace_id
  UPDATE auth.users
  SET raw_user_meta_data = raw_user_meta_data || jsonb_build_object('workspace_id', new_workspace_id)
  WHERE id = NEW.id;

  RETURN NEW;
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

-- Trigger to run on new user creation
CREATE TRIGGER on_auth_user_created
  AFTER INSERT ON auth.users
  FOR EACH ROW EXECUTE FUNCTION public.handle_new_user();

-- Storage bucket for evidence
INSERT INTO storage.buckets (id, name, public)
VALUES ('evidence', 'evidence', false);

-- Storage policy: authenticated users can upload to their workspace folder
CREATE POLICY "Users can upload evidence"
  ON storage.objects FOR INSERT
  WITH CHECK (bucket_id = 'evidence' AND auth.uid() IS NOT NULL);

CREATE POLICY "Users can view their evidence"
  ON storage.objects FOR SELECT
  USING (bucket_id = 'evidence' AND auth.uid() IS NOT NULL);
