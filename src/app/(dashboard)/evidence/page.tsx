"use client";

import { useState } from "react";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";

export default function EvidencePage() {
  const [dragActive, setDragActive] = useState(false);

  return (
    <div>
      <div className="flex items-center justify-between mb-8">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Evidence Vault</h1>
          <p className="text-gray-500 text-sm mt-1">
            Store vendor certificates, contracts, and compliance evidence
          </p>
        </div>
        <Button>+ Upload Evidence</Button>
      </div>

      {/* Upload Area */}
      <Card className="mb-8">
        <CardContent className="p-8">
          <div
            className={`border-2 border-dashed rounded-lg p-12 text-center transition-colors ${
              dragActive ? "border-yellow-400 bg-yellow-50" : "border-gray-200"
            }`}
            onDragEnter={() => setDragActive(true)}
            onDragLeave={() => setDragActive(false)}
            onDragOver={(e) => e.preventDefault()}
            onDrop={() => setDragActive(false)}
          >
            <div className="text-4xl mb-4">📁</div>
            <h3 className="font-semibold mb-2">
              {dragActive ? "Drop files here" : "Drag & drop files here"}
            </h3>
            <p className="text-sm text-gray-500 mb-4">
              Upload certificates, contracts, security policies, SOC 2 reports, ISO certifications, and more.
            </p>
            <Button variant="outline" size="sm">
              Browse Files
            </Button>
            <p className="text-xs text-gray-400 mt-4">
              Supported: PDF, DOCX, PNG, JPG · Max 25 MB per file
            </p>
          </div>
        </CardContent>
      </Card>

      {/* Evidence Categories */}
      <div className="grid md:grid-cols-3 gap-6 mb-8">
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-gray-500">Certificates</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">0</div>
            <p className="text-xs text-gray-500">ISO 27001, SOC 2, etc.</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-gray-500">Contracts</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">0</div>
            <p className="text-xs text-gray-500">DPAs, SLAs, MSAs</p>
          </CardContent>
        </Card>
        <Card>
          <CardHeader className="pb-2">
            <CardTitle className="text-sm font-medium text-gray-500">Policies</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="text-2xl font-bold">0</div>
            <p className="text-xs text-gray-500">Security, privacy, BCP</p>
          </CardContent>
        </Card>
      </div>

      {/* Evidence List */}
      <Card>
        <CardHeader>
          <CardTitle className="text-lg">All Evidence</CardTitle>
        </CardHeader>
        <CardContent className="py-12 text-center">
          <div className="text-4xl mb-4">🔒</div>
          <h3 className="font-semibold mb-2">No evidence uploaded yet</h3>
          <p className="text-gray-500 text-sm max-w-md mx-auto">
            Upload vendor compliance evidence — certificates, contracts, policies, and audit reports.
            Track expiry dates and keep everything audit-ready.
          </p>
        </CardContent>
      </Card>
    </div>
  );
}
