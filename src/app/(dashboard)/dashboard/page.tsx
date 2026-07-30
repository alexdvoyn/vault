import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import Link from "next/link";

export default function DashboardPage() {
  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
          <p className="text-gray-500 text-sm mt-1">Your vendor risk overview</p>
        </div>
        <Link href="/vendors">
          <Button>+ Add Vendor</Button>
        </Link>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-gray-500">Total Vendors</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold">0</div>
            <p className="text-xs text-gray-500 mt-1">Add your first vendor to get started</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-gray-500">Pending Assessments</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-yellow-600">0</div>
            <p className="text-xs text-gray-500 mt-1">Awaiting vendor response</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-gray-500">Overdue Reviews</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-red-600">0</div>
            <p className="text-xs text-gray-500 mt-1">Vendors needing reassessment</p>
          </CardContent>
        </Card>

        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-gray-500">Average Risk Score</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-3xl font-bold text-green-600">—</div>
            <p className="text-xs text-gray-500 mt-1">Across all assessed vendors</p>
          </CardContent>
        </Card>
      </div>

      {/* Risk Distribution */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Vendor Risk Distribution</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <div className="w-3 h-3 rounded-full bg-red-500"></div>
                  <span className="text-sm">Critical</span>
                </div>
                <span className="text-sm font-medium">0 vendors</span>
              </div>
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <div className="w-3 h-3 rounded-full bg-orange-500"></div>
                  <span className="text-sm">High</span>
                </div>
                <span className="text-sm font-medium">0 vendors</span>
              </div>
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <div className="w-3 h-3 rounded-full bg-yellow-500"></div>
                  <span className="text-sm">Medium</span>
                </div>
                <span className="text-sm font-medium">0 vendors</span>
              </div>
              <div className="flex items-center justify-between">
                <div className="flex items-center space-x-2">
                  <div className="w-3 h-3 rounded-full bg-green-500"></div>
                  <span className="text-sm">Low</span>
                </div>
                <span className="text-sm font-medium">0 vendors</span>
              </div>
            </div>
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <CardTitle className="text-lg">Recent Activity</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-center py-8 text-gray-400">
              <p className="text-sm">No activity yet.</p>
              <p className="text-xs mt-1">Activity will appear here as you manage vendors.</p>
            </div>
          </CardContent>
        </Card>
      </div>

      {/* Getting Started */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">🚀 Getting Started</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="grid md:grid-cols-3 gap-6">
            <div className="flex items-start space-x-3">
              <div className="w-8 h-8 bg-yellow-100 rounded-full flex items-center justify-center text-sm font-bold text-yellow-800 shrink-0">1</div>
              <div>
                <h4 className="font-medium text-sm">Add your vendors</h4>
                <p className="text-xs text-gray-500 mt-1">Register your third-party vendors and categorize them by risk tier.</p>
                <Link href="/vendors" className="text-xs text-yellow-600 hover:text-yellow-700 font-medium mt-2 inline-block">
                  Add vendor →
                </Link>
              </div>
            </div>
            <div className="flex items-start space-x-3">
              <div className="w-8 h-8 bg-yellow-100 rounded-full flex items-center justify-center text-sm font-bold text-yellow-800 shrink-0">2</div>
              <div>
                <h4 className="font-medium text-sm">Send assessments</h4>
                <p className="text-xs text-gray-500 mt-1">Send NIS2/DORA questionnaires to vendors via email. They complete via magic link.</p>
                <Link href="/questionnaires" className="text-xs text-yellow-600 hover:text-yellow-700 font-medium mt-2 inline-block">
                  View templates →
                </Link>
              </div>
            </div>
            <div className="flex items-start space-x-3">
              <div className="w-8 h-8 bg-yellow-100 rounded-full flex items-center justify-center text-sm font-bold text-yellow-800 shrink-0">3</div>
              <div>
                <h4 className="font-medium text-sm">Generate reports</h4>
                <p className="text-xs text-gray-500 mt-1">Export audit-ready PDF reports showing your vendor risk posture.</p>
                <Link href="/reports" className="text-xs text-yellow-600 hover:text-yellow-700 font-medium mt-2 inline-block">
                  View reports →
                </Link>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
