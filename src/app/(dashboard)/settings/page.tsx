"use client";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { createClient } from "@/lib/supabase/client";
import { useRouter } from "next/navigation";

export default function SettingsPage() {
  const router = useRouter();
  const supabase = createClient();

  async function handleLogout() {
    await supabase.auth.signOut();
    router.push("/");
    router.refresh();
  }

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-2xl font-bold text-gray-900">Settings</h1>
        <p className="text-gray-500 text-sm mt-1">
          Manage your workspace settings
        </p>
      </div>

      {/* Workspace Settings */}
      <Card className="mb-6">
        <CardHeader>
          <CardTitle className="text-lg">Workspace</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Company Name
            </label>
            <Input placeholder="Your Company Ltd" />
          </div>
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">
              Default Review Frequency (days)
            </label>
            <Input type="number" defaultValue={365} />
            <p className="text-xs text-gray-500 mt-1">How often vendors should be reassessed</p>
          </div>
          <Button>Save Changes</Button>
        </CardContent>
      </Card>

      {/* Notification Settings */}
      <Card className="mb-6">
        <CardHeader>
          <CardTitle className="text-lg">Notifications</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium text-sm">Review reminders</p>
              <p className="text-xs text-gray-500">Get emailed when vendor reviews are due</p>
            </div>
            <input type="checkbox" defaultChecked className="rounded" />
          </div>
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium text-sm">Assessment completions</p>
              <p className="text-xs text-gray-500">Get notified when a vendor completes an assessment</p>
            </div>
            <input type="checkbox" defaultChecked className="rounded" />
          </div>
          <div className="flex items-center justify-between">
            <div>
              <p className="font-medium text-sm">Evidence expiry warnings</p>
              <p className="text-xs text-gray-500">Get notified 30 days before evidence expires</p>
            </div>
            <input type="checkbox" defaultChecked className="rounded" />
          </div>
          <Button>Save Preferences</Button>
        </CardContent>
      </Card>

      {/* Danger Zone */}
      <Card className="border-red-200">
        <CardHeader>
          <CardTitle className="text-lg text-red-600">Account</CardTitle>
        </CardHeader>
        <CardContent className="space-y-4">
          <Button variant="outline" onClick={handleLogout}>
            Sign Out
          </Button>
        </CardContent>
      </Card>
    </div>
  );
}
