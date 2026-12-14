"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { Search, ArrowLeft, ArrowRight } from "lucide-react";
import { endpoints } from "@/lib/api";
import type { LakeListItem } from "@/types";
import { LoadingState, EmptyState, ErrorState, PageHeader } from "@/components/StateViews";

export default function LakesPage() {
  const [items, setItems] = useState<LakeListItem[]>([]);
  const [total, setTotal] = useState(0);
  const [page, setPage] = useState(1);
  const [q, setQ] = useState("");
  const [district, setDistrict] = useState("");
  const [status, setStatus] = useState("");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  useEffect(() => { setLoading(true); setError("");
    const p = new URLSearchParams({ page: String(page), page_size: "10" });
    if (q) p.set("q", q); if (district) p.set("district", district); if (status) p.set("status", status);
    endpoints.lakes("?" + p.toString()).then(r => { setItems(r.items); setTotal(r.total); setLoading(false); }).catch(e => { setError(e.message); setLoading(false); });
  }, [page, q, district, status]);
  const pages = Math.max(1, Math.ceil(total / 10));
  return (<div>
    <PageHeader title="Lake Directory" subtitle="Search and filter registered lakes across Karnataka" />
    <div className="card p-4 mb-5 flex flex-wrap gap-3">
      <div className="flex-1 min-w-[200px]"><input className="input" placeholder="Search by name or district..." value={q} onChange={e=>{setQ(e.target.value); setPage(1);}} /></div>
      <select className="input max-w-[200px]" value={district} onChange={e=>{setDistrict(e.target.value); setPage(1);}}><option value="">All districts</option><option>Bengaluru Urban</option><option>Bengaluru Rural</option></select>
      <select className="input max-w-[180px]" value={status} onChange={e=>{setStatus(e.target.value); setPage(1);}}><option value="">All statuses</option><option value="registered">Registered</option><option value="analyzed">Analyzed</option></select>
    </div>
    {error && <ErrorState message={error} />}
    {loading ? <LoadingState /> : items.length === 0 ? <EmptyState title="No lakes found" body="Try adjusting your search or filters." /> :
      <div className="card overflow-hidden"><div className="overflow-x-auto"><table className="w-full text-sm"><thead className="bg-gray-50"><tr className="text-left" style={{color:"var(--muted)"}}>
        <th className="p-4 font-semibold">Lake</th><th>District / Taluk</th><th>Status</th><th>Baseline (ha)</th><th>Latest (ha)</th><th>Net change (ha)</th><th>Alerts</th><th></th>
      </tr></thead><tbody>{items.map(l => <tr key={l.id} className="border-t hover:bg-gray-50" style={{borderColor:"var(--border)"}}>
        <td className="p-4"><div className="font-semibold">{l.name}</div><div className="text-xs" style={{color:"var(--muted)"}}>{l.location || "-"}</div><div className="mt-1"><span className={`badge ${l.is_demo?"badge-amber":"badge-green"}`}>{l.is_demo?"DEMO":"REAL S2"}</span></div></td>
        <td>{l.district || "-"}<div className="text-xs" style={{color:"var(--muted)"}}>{l.taluk || "-"}</div></td>
        <td><span className={`badge ${l.status==="analyzed"?"badge-green":"badge-gray"}`}>{l.status}</span></td>
        <td>{l.baseline_water_area_ha ?? "-"}</td><td>{l.latest_water_area_ha ?? "-"}</td>
        <td style={{color: (l.net_change_ha??0) < 0 ? "#9b2c2c" : "inherit"}}>{l.net_change_ha != null ? l.net_change_ha.toFixed(2) : "-"}</td>
        <td>{l.candidate_alerts > 0 ? <span className="badge badge-amber">{l.candidate_alerts}</span> : "-"}</td>
        <td><Link href={`/lakes/${l.id}`} className="btn btn-ghost py-1.5 px-3">View</Link></td>
      </tr>)}</tbody></table></div>
      <div className="p-4 flex items-center justify-between border-t" style={{borderColor:"var(--border)"}}>
        <span className="text-sm" style={{color:"var(--muted)"}}>{total} lakes | Page {page} of {pages}</span>
        <div className="flex gap-2"><button className="btn btn-ghost py-1.5 px-3" disabled={page===1} onClick={()=>setPage(p=>p-1)}><ArrowLeft size={16}/> Prev</button><button className="btn btn-ghost py-1.5 px-3" disabled={page===pages} onClick={()=>setPage(p=>p+1)}>Next <ArrowRight size={16}/></button></div>
      </div>
    </div>}
  </div>);
}
