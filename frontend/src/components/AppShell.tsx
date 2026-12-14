"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";
import { LayoutDashboard, Database, Waves, ScanSearch, Flag, ShieldCheck, BookOpen, Settings, LogOut, Menu, X, Droplets } from "lucide-react";
import { useAuth } from "@/hooks/useAuth";

const NAV = [
  { href: "/", label: "Overview", icon: LayoutDashboard },
  { href: "/lakes", label: "Lake Directory", icon: Database },
  { href: "/monitoring", label: "Lake Monitoring", icon: Waves },
  { href: "/encroachments", label: "Encroachment Detection", icon: ScanSearch },
  { href: "/reports", label: "Citizen Reports", icon: Flag },
  { href: "/officer", label: "Officer Portal", icon: ShieldCheck },
  { href: "/methodology", label: "Methodology", icon: BookOpen },
  { href: "/settings", label: "Settings", icon: Settings },
];

function LoginGate() {
  const { login, error } = useAuth();
  const [email, setEmail] = useState("officer@ripple.app");
  const [password, setPassword] = useState("officer123");
  const [busy, setBusy] = useState(false);
  return (<div className="min-h-screen flex items-center justify-center p-6" style={{background:"var(--bg)"}}>
    <div className="card w-full max-w-md p-8">
      <div className="flex items-center gap-3 mb-2"><span className="p-2 rounded-lg bg-brand-600 text-white"><Droplets size={22}/></span><h1 className="text-2xl font-bold">Ripple</h1></div>
      <p className="text-sm mb-6" style={{color:"var(--muted)"}}>Lake monitoring and encroachment detection portal.</p>
      <form onSubmit={async (e)=>{e.preventDefault(); setBusy(true); await login(email,password); setBusy(false);}}>
        <label className="label">Email</label>
        <input className="input mb-4" value={email} onChange={e=>setEmail(e.target.value)} type="email" required />
        <label className="label">Password</label>
        <input className="input mb-4" value={password} onChange={e=>setPassword(e.target.value)} type="password" required />
        {error && <p className="text-sm mb-3" style={{color:"#9b2c2c"}}>{error}</p>}
        <button className="btn btn-primary w-full justify-center" disabled={busy}>{busy?"Signing in...":"Sign in"}</button>
      </form>
      <p className="text-xs mt-5 leading-relaxed" style={{color:"var(--muted)"}}>Demo accounts: <b>officer@ripple.app / officer123</b> (officer) and <b>citizen@ripple.app / citizen123</b> (citizen).</p>
    </div>
  </div>);
}

export default function AppShell({ children }: { children: React.ReactNode }) {
  const { isAuthenticated, loading, logout } = useAuth();
  const pathname = usePathname();
  const [open, setOpen] = useState(false);
  if (loading) return <div className="min-h-screen flex items-center justify-center">Loading...</div>;
  if (!isAuthenticated) return <LoginGate />;
  return (<div className="min-h-screen flex">
    {open && <div className="fixed inset-0 bg-black/30 z-20 md:hidden" onClick={()=>setOpen(false)} />}
    <aside className={`fixed md:static inset-y-0 left-0 z-30 w-64 bg-white border-r flex flex-col transition-transform ${open?"translate-x-0":"-translate-x-full md:translate-x-0"}`} style={{borderColor:"var(--border)"}}>
      <div className="h-16 flex items-center gap-3 px-6 border-b" style={{borderColor:"var(--border)"}}>
        <span className="p-2 rounded-lg bg-brand-600 text-white"><Droplets size={20}/></span>
        <div><div className="font-bold leading-tight">Ripple</div><div className="text-[10px]" style={{color:"var(--muted)"}}>Karnataka Lake Monitor</div></div>
        <button className="ml-auto md:hidden" onClick={()=>setOpen(false)}><X size={20}/></button>
      </div>
      <nav className="flex-1 px-3 py-4 space-y-1 overflow-y-auto">
        {NAV.map(n => { const Icon = n.icon; const active = n.href === "/" ? pathname === "/" : pathname.startsWith(n.href);
          return <Link key={n.href} href={n.href} onClick={()=>setOpen(false)} className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium ${active?"bg-brand-50 text-brand-700":"hover:bg-gray-50"}`} style={!active?{color:"var(--muted)"}:{}}><Icon size={18}/>{n.label}</Link>; })}
      </nav>
      <div className="p-4 border-t" style={{borderColor:"var(--border)"}}>
        <button onClick={logout} className="btn btn-ghost w-full justify-center"><LogOut size={16}/> Sign out</button>
      </div>
    </aside>
    <div className="flex-1 min-w-0 flex flex-col">
      <header className="h-16 bg-white border-b flex items-center px-4 md:px-8 gap-4 sticky top-0 z-10" style={{borderColor:"var(--border)"}}>
        <button className="md:hidden" onClick={()=>setOpen(true)}><Menu size={22}/></button>
        <div className="text-sm font-semibold">Environmental Intelligence Platform</div>
        <div className="ml-auto text-xs badge badge-amber">DEMO DATA</div>
      </header>
      <main className="flex-1 p-4 md:p-8">{children}</main>
    </div>
  </div>);
}

