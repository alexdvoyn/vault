import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";

const templates = [
  {
    id: "nis2",
    name: "NIS2 Vendor Security Assessment",
    framework: "NIS2",
    description: "18 questions covering NIS2 Article 21 supply chain security requirements. Covers information security, incident management, business continuity, access control, and data protection.",
    questions: 18,
    estimatedTime: "10-15 min",
    categories: ["Information Security", "Incident Management", "Business Continuity", "Supply Chain", "Access Control", "Data Protection", "Vulnerability Management", "Training"],
  },
  {
    id: "dora",
    name: "DORA ICT Third-Party Risk Assessment",
    framework: "DORA",
    description: "10 questions aligned with DORA Articles 28-30 for ICT third-party service providers. Covers operational resilience, incident reporting, contractual arrangements, and exit strategies.",
    questions: 10,
    estimatedTime: "8-12 min",
    categories: ["ICT Service Classification", "Operational Resilience", "Incident Reporting", "Contractual Arrangements", "Exit Strategy", "Concentration Risk", "Subcontracting"],
  },
];

export default function QuestionnairesPage() {
  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Questionnaires</h1>
          <p className="text-gray-500 text-sm mt-1">
            Pre-built assessment templates for EU compliance frameworks
          </p>
        </div>
        <Button variant="outline">+ Create Custom</Button>
      </div>

      {/* Template Cards */}
      <div className="grid gap-6">
        {templates.map((template) => (
          <Card key={template.id}>
            <CardHeader>
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-3">
                  <CardTitle className="text-lg">{template.name}</CardTitle>
                  <Badge variant="secondary">{template.framework}</Badge>
                </div>
                <Button size="sm">Send to Vendor</Button>
              </div>
            </CardHeader>
            <CardContent>
              <p className="text-sm text-gray-600 mb-4">{template.description}</p>
              <div className="flex items-center space-x-6 text-sm text-gray-500">
                <span>📝 {template.questions} questions</span>
                <span>⏱️ {template.estimatedTime}</span>
              </div>
              <div className="flex flex-wrap gap-2 mt-4">
                {template.categories.map((cat) => (
                  <span key={cat} className="text-xs bg-gray-100 text-gray-600 px-2 py-1 rounded">
                    {cat}
                  </span>
                ))}
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      {/* Sent Assessments */}
      <div className="mt-12">
        <h2 className="text-lg font-semibold mb-4">Sent Assessments</h2>
        <Card>
          <CardContent className="py-12 text-center">
            <div className="text-4xl mb-4">📨</div>
            <h3 className="font-semibold mb-2">No assessments sent yet</h3>
            <p className="text-gray-500 text-sm max-w-md mx-auto">
              Select a questionnaire template above and send it to a vendor.
              They&apos;ll receive a magic link to complete the assessment — no login needed.
            </p>
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
