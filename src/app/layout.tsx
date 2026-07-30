import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "LemonVault Vendor — Third-Party Risk & Vendor Due Diligence",
  description:
    "The affordable vendor risk and compliance evidence vault for EU SMEs. Be NIS2 & DORA audit-ready in days, not months.",
  keywords: [
    "vendor risk management",
    "NIS2 compliance",
    "DORA compliance",
    "third-party risk",
    "vendor due diligence",
    "EU SME compliance",
    "supply chain security",
  ],
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body className="font-sans antialiased">{children}</body>
    </html>
  );
}
