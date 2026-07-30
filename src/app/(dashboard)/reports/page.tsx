import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export default function ReportsPage() {
  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Reports</h1>
          <p className="text-gray-500 text-sm mt-1">
            Generate audit-ready compliance reports
          </p>
        </div>
        <Button>Generate Report</Button>
      </div>

      {/* Report Types */}
      <div className="grid md:grid-cols-2 gap-6 mb-8">
        <Card className="hover:shadow-md transition-shadow cursor-pointer">
          <CardHeader>
            <CardTitle className="text-lg flex items-center space-x-2">
              <span>📊</span>
              <span>Vendor Risk Register</span>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-gray-600 mb-4">
              Complete vendor risk register with all vendors, their risk tiers, scores, assessment status, and review schedules. PDF format, ready for your auditor.
            </p>
            <Button variant="outline" size="sm">Generate PDF</Button>
          </CardContent>
        </Card>

        <Card className="hover:shadow-md transition-shadow cursor-pointer">
          <CardHeader>
            <CardTitle className="text-lg flex items-center space-x-2">
              <span>📋</span>
              <span>Assessment Summary</span>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-gray-600 mb-4">
              Detailed assessment results for a specific vendor, including responses, risk score breakdown, flags, and recommendations.
            </p>
            <Button variant="outline" size="sm">Select Vendor</Button>
          </CardContent>
        </Card>

        <Card className="hover:shadow-md transition-shadow cursor-pointer">
          <CardHeader>
            <CardTitle className="text-lg flex items-center space-x-2">
              <span>🔒</span>
              <span>Evidence Inventory</span>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-gray-600 mb-4">
              Full inventory of all vendor evidence stored in the vault — certificates, contracts, and policies with expiry tracking.
            </p>
            <Button variant="outline" size="sm">Generate PDF</Button>
          </CardContent>
        </Card>

        <Card className="hover:shadow-md transition-shadow cursor-pointer">
          <CardHeader>
            <CardTitle className="text-lg flex items-center space-x-2">
              <span>⚠️</span>
              <span>Gap Analysis Report</span>
            </CardTitle>
          </CardHeader>
          <CardContent>
            <p className="text-sm text-gray-600 mb-4">
              Identify gaps in your vendor risk management — unassessed vendors, overdue reviews, expired evidence, and critical findings.
            </p>
            <Button variant="outline" size="sm">Generate PDF</Button>
          </CardContent>
        </Card>
      </div>

      {/* Recent Reports */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Generated Reports</CardTitle>
        </CardHeader>
        <CardContent className="py-12 text-center">
          <div className="text-4xl mb-4">📄</div>
          <h3 className="font-semibold mb-2">No reports generated yet</h3>
          <p className="text-gray-500 text-sm max-w-md mx-auto">
            Generate your first audit-ready report above. Reports are saved here for future reference and can be downloaded anytime.
          </p>
        </CardContent>
      </Card>
    </div>
  );
}
