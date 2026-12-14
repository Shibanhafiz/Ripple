import { LucideIcon } from "lucide-react";
export default function StatCard({ label, value, icon: Icon, hint, tone="green" }: { label: string; value: number | string; icon: LucideIcon; hint?: string; tone?: "green"|"amber"|"slate" }) {
  const colors = { green:"bg-brand-50 text-brand-700", amber:"bg-amber-50 text-amber-700", slate:"bg-slate-100 text-slate-700" };
  return (<div className="card p-5 flex items-start gap-4">
    <span className={`p-3 rounded-lg ${colors[tone]}`}><Icon size={22}/></span>
    <div><div className="text-2xl font-bold tabular-nums">{value}</div><div className="text-sm font-medium" style={{color:"var(--ink)"}}>{label}</div>{hint && <div className="text-xs mt-1" style={{color:"var(--muted)"}}>{hint}</div>}</div>
  </div>);
}
