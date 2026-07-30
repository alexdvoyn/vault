import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export default function TeamPage() {
  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Team</h1>
          <p className="text-gray-500 text-sm mt-1">
            Manage team members and permissions
          </p>
        </div>
        <Button>+ Invite Member</Button>
      </div>

      {/* Current Members */}
      <Card className="mb-8">
        <CardHeader>
          <CardTitle className="text-lg">Team Members</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="divide-y">
            <div className="flex items-center justify-between py-4">
              <div className="flex items-center space-x-4">
                <div className="w-10 h-10 bg-yellow-500 rounded-full flex items-center justify-center text-black font-bold">
                  A
                </div>
                <div>
                  <p className="font-medium">You (Owner)</p>
                  <p className="text-sm text-gray-500">Full access to all features</p>
                </div>
              </div>
              <span className="text-sm bg-yellow-100 text-yellow-800 px-3 py-1 rounded-full font-medium">
                Owner
              </span>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Invite Form */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">Invite Team Members</CardTitle>
        </CardHeader>
        <CardContent>
          <p className="text-sm text-gray-600 mb-4">
            Invite colleagues to help manage vendor risk. Assign roles to control what they can access.
          </p>
          <div className="grid md:grid-cols-3 gap-4">
            <div className="p-4 border rounded-lg">
              <h4 className="font-medium mb-1">Admin</h4>
              <p className="text-xs text-gray-500">Full access except billing and team management</p>
            </div>
            <div className="p-4 border rounded-lg">
              <h4 className="font-medium mb-1">Member</h4>
              <p className="text-xs text-gray-500">Can manage vendors and assessments</p>
            </div>
            <div className="p-4 border rounded-lg">
              <h4 className="font-medium mb-1">Viewer</h4>
              <p className="text-xs text-gray-500">Read-only access to dashboard and reports</p>
            </div>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
