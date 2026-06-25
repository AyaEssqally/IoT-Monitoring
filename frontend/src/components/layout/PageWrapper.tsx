import { Sidebar } from "./Sidebar";

export function PageWrapper({ children }: { children: React.ReactNode }) {
  return (
    <div className="min-h-screen bg-slate-950">
      <Sidebar />
      <main className="ml-64 p-8">{children}</main>
    </div>
  );
}
