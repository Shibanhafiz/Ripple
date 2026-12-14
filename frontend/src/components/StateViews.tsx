export function LoadingState({ label="Loading data..." }: { label?: string }) {
  return <div className="card p-10 text-center" style={{color:"var(--muted)"}}><div className="animate-pulse">{label}</div></div>;
}
export function EmptyState({ title="No data available", body }: { title?: string; body?: string }) {
  return <div className="card p-10 text-center"><div className="font-semibold mb-1">{title}</div>{body && <div className="text-sm" style={{color:"var(--muted)"}}>{body}</div>}</div>;
}
export function ErrorState({ message }: { message: string }) {
  return <div className="card p-6" style={{borderColor:"#f0c2c2", background:"#fff7f7"}}><div className="font-semibold mb-1" style={{color:"#9b2c2c"}}>Unable to load data</div><div className="text-sm" style={{color:"#9b2c2c"}}>{message}</div></div>;
}
export function PageHeader({ title, subtitle, action }: { title: string; subtitle?: string; action?: React.ReactNode }) {
  return <div className="flex flex-wrap items-end justify-between gap-4 mb-6"><div><h1 className="text-2xl font-bold tracking-tight">{title}</h1>{subtitle && <p className="text-sm mt-1" style={{color:"var(--muted)"}}>{subtitle}</p>}</div>{action}</div>;
}
