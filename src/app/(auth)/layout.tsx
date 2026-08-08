export const dynamic = "force-dynamic";

export default function AuthLayout({ children }: { children: React.ReactNode }) {
  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-md w-full space-y-8">
        <div className="text-center">
          <div className="flex items-center justify-center space-x-2 mb-2">
            <span className="text-3xl">🔒</span>
            <span className="font-bold text-2xl">Vault</span>
          </div>
          <p className="text-sm text-gray-500">Vendor Risk Management for EU SMEs</p>
        </div>
        {children}
      </div>
    </div>
  );
}
