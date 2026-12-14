"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { Waves, ArrowRight } from "lucide-react";
import { endpoints } from "@/lib/api";
import type { LakeListItem } from "@/types";
import { LoadingState, EmptyState, ErrorState, PageHeader } from "@/components/StateViews";
export default function MonitoringPage() {
  const [items, setItems] = useState<LakeListItem[]>([]);
  const [loading, setLoading] = useState(true); const [error, setError] = useState("");
  useEffect(()=>{ endpoints.lakes("?page_size=50").then(r=>{setItems(r.items);setLoading(false);}).catch(e=>{setError(e.message);setLoading(false);}); },[]);
  return (<div><PageHeader title="Lake Monitoring" subtitle="Observations, measurements and change detection per lake" />
    {error && <ErrorState message={error}/>} {loading ? <LoadingState/> : items.length===0 ? <EmptyState title="No lakes to monitor"/> :
    <div className="grid md:grid-cols-2 xl:grid-cols-3 gap-4">{items.map(l => <Link key={l.id} href={`/lakes/${l.id}`} className="card p-5 hover:shadow-sm transition-shadow">
      <div className="flex items-center gap-3 mb-3"><span className="p-2 rounded-lg bg-brand-50 text-brand-700"><Waves size={18}/></span><div className="font-semibold">{l.name}</div></div>
      <div className="text-sm space-y-1" style={{color:"var(--muted)"}}><div>{l.district || "-"} | {l.taluk || "-"}</div><div>Baseline: {l.baseline_water_area_ha ?? "-"} ha | Latest: {l.latest_water_area_ha ?? "-"} ha</div><div>Net change: {l.net_change_ha != null ? l.net_change_ha.toFixed(2) : "-"} ha</div></div>
      <div className="mt-4 flex items-center justify-between"><span className={`badge ${l.status==="analyzed"?"badge-green":"badge-gray"}`}>{l.status}</span><span className="inline-flex items-center gap-1 text-sm" style={{color:"#246c49"}}>Open <ArrowRight size={14}/></span></div>
    </Link>)}</div>}
  </div>);
}
