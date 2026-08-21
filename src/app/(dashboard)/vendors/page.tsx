"use client";

import { useState, useEffect, useCallback } from "react";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Textarea } from "@/components/ui/textarea";
import { Select } from "@/components/ui/select";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { getTierColor, getStatusColor } from "@/lib/utils";
import type { Vendor, VendorTier } from "@/types";

const tierOptions = [
  { value: "critical", label: "Critical" },
  { value: "high", label: "High" },
  { value: "medium", label: "Medium" },
  { value: "low", label: "Low" },
];

const categoryOptions = [
  { value: "cloud_infrastructure", label: "Cloud Infrastructure" },
  { value: "saas_application", label: "SaaS Application" },
  { value: "data_processor", label: "Data Processor" },
  { value: "it_services", label: "IT Services" },
  { value: "security_services", label: "Security Services" },
  { value: "payment_processor", label: "Payment Processor" },
  { value: "communications", label: "Communications" },
  { value: "consulting", label: "Consulting" },
  { value: "other", label: "Other" },
];

export default function VendorsPage() {
  const [vendors, setVendors] = useState<Vendor[]>([]);
  const [showForm, setShowForm] = useState(false);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [formData, setFormData] = useState({
    name: "",
    description: "",
    category: "saas_application",
    tier: "medium" as VendorTier,
    contact_name: "",
    contact_email: "",
    website: "",
    country: "",
    notes: "",
  });

  const fetchVendors = useCallback(async () => {
    try {
      const res = await fetch("/api/vendors");
      if (res.ok) {
        const data = await res.json();
        setVendors(data);
      }
    } catch {
      // Network error — leave vendors empty
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchVendors();
  }, [fetchVendors]);

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setSubmitting(true);
    try {
      const res = await fetch("/api/vendors", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(formData),
      });
      if (res.ok) {
        const newVendor = await res.json();
        setVendors([newVendor, ...vendors]);
        setShowForm(false);
        setFormData({
          name: "",
          description: "",
          category: "saas_application",
          tier: "medium",
          contact_name: "",
          contact_email: "",
          website: "",
          country: "",
          notes: "",
        });
      }
    } catch {
      setError("Failed to add vendor. Please try again.");
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div>
      {error && (
        <div className="mb-4 p-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-700">
          {error}
        </div>
      )}
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Vendors</h1>
          <p className="text-gray-500 text-sm mt-1">
            Manage your third-party vendor register
          </p>
        </div>
        <Button onClick={() => setShowForm(!showForm)}>
          {showForm ? "Cancel" : "+ Add Vendor"}
        </Button>
      </div>

      {/* Add Vendor Form */}
      {showForm && (
        <Card className="mb-8">
          <CardHeader>
            <CardTitle className="text-lg">Add New Vendor</CardTitle>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="grid md:grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Vendor Name *
                  </label>
                  <Input
                    value={formData.name}
                    onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                    placeholder="e.g., AWS, Stripe, HubSpot"
                    required
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Category *
                  </label>
                  <Select
                    value={formData.category}
                    onChange={(e) => setFormData({ ...formData, category: e.target.value })}
                    options={categoryOptions}
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Risk Tier *
                  </label>
                  <Select
                    value={formData.tier}
                    onChange={(e) => setFormData({ ...formData, tier: e.target.value as VendorTier })}
                    options={tierOptions}
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Country
                  </label>
                  <Input
                    value={formData.country}
                    onChange={(e) => setFormData({ ...formData, country: e.target.value })}
                    placeholder="e.g., Ireland, USA, Germany"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Contact Name
                  </label>
                  <Input
                    value={formData.contact_name}
                    onChange={(e) => setFormData({ ...formData, contact_name: e.target.value })}
                    placeholder="Vendor contact person"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Contact Email
                  </label>
                  <Input
                    type="email"
                    value={formData.contact_email}
                    onChange={(e) => setFormData({ ...formData, contact_email: e.target.value })}
                    placeholder="security@vendor.com"
                  />
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">
                    Website
                  </label>
                  <Input
                    value={formData.website}
                    onChange={(e) => setFormData({ ...formData, website: e.target.value })}
                    placeholder="https://vendor.com"
                  />
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Description
                </label>
                <Textarea
                  value={formData.description}
                  onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                  placeholder="What does this vendor provide? Why is it critical?"
                  rows={3}
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  Notes
                </label>
                <Textarea
                  value={formData.notes}
                  onChange={(e) => setFormData({ ...formData, notes: e.target.value })}
                  placeholder="Internal notes about this vendor"
                  rows={2}
                />
              </div>
              <div className="flex justify-end space-x-3">
                <Button variant="outline" type="button" onClick={() => setShowForm(false)}>
                  Cancel
                </Button>
                <Button type="submit" disabled={submitting}>
                  {submitting ? "Adding..." : "Add Vendor"}
                </Button>
              </div>
            </form>
          </CardContent>
        </Card>
      )}

      {/* Vendors List */}
      {vendors.length === 0 && !showForm ? (
        <Card>
          <CardContent className="py-16 text-center">
            <div className="text-4xl mb-4">🏢</div>
            <h3 className="font-semibold text-lg mb-2">No vendors yet</h3>
            <p className="text-gray-500 text-sm mb-6 max-w-md mx-auto">
              Start building your vendor register by adding your third-party suppliers.
              Categorize them by type and tier them by criticality.
            </p>
            <Button onClick={() => setShowForm(true)}>+ Add Your First Vendor</Button>
          </CardContent>
        </Card>
      ) : (
        <div className="space-y-4">
          {vendors.map((vendor) => (
            <Card key={vendor.id} className="hover:shadow-md transition-shadow">
              <CardContent className="p-6">
                <div className="flex items-center justify-between">
                  <div className="flex items-center space-x-4">
                    <div className="w-10 h-10 bg-gray-100 rounded-lg flex items-center justify-center text-lg">
                      🏢
                    </div>
                    <div>
                      <h3 className="font-semibold">{vendor.name}</h3>
                      <p className="text-sm text-gray-500">
                        {categoryOptions.find(c => c.value === vendor.category)?.label}
                        {vendor.country && ` · ${vendor.country}`}
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center space-x-3">
                    <Badge className={getTierColor(vendor.tier)}>
                      {vendor.tier}
                    </Badge>
                    <Badge className={getStatusColor(vendor.status)}>
                      {vendor.status.replace(/_/g, " ")}
                    </Badge>
                    {vendor.risk_score !== null && (
                      <span className="text-sm font-medium">
                        Score: {vendor.risk_score}/100
                      </span>
                    )}
                  </div>
                </div>
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}
