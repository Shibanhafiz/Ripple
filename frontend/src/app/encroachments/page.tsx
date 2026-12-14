"use client";
import { useEffect, useState } from "react";
import { ScanSearch } from "lucide-react";
import { endpoints } from "@/lib/api";
import type { Candidate, LakeListItem } from "@/types";
import { LoadingState, EmptyState, ErrorState, PageHeader } from "@/components/StateViews";
import LakeMap, { MapLayer } from "@/components/LakeMap";
export default function EncroachmentsPage() {
  const [items, setItems] = useState<Candidate[]>([]);
  const [lakes, setLakes] = useState<LakeListItem[]>([]);
  const [candGeo, setCandGeo] = useState<any>(null);
  const [lakeId, setLakeId] = useState(""); const [status, setStatus] = useState(""); const [minConf, setMinConf] = useState("");
  const [selected, setSelected] = useState<Candidate | null>(null);
  const [loading, setLoading] = useState(true); const [error, setError] = useState("");
  useEffect(()=>{ endpoints.lakes("?page_size=100").then(r=>setLakes(r.items)).catch(()=>{}); endpoints.candidatesGeojson().then(setCandGeo).catch(()=>{}); },[]);
  useEffect(()=>{ setLoading(true);
    const p = new URLSearchParams(); if (lakeId) p.set("lake_id",lakeId); if (status) p.set("review_status",status); if (minConf) p.set("min_confidence",minConf);
    endpoints.candidates(p.toString() ? "?"+p.toString() : "").then(r=>{setItems(r); setLoading(false);}).catch(e=>{setError(e.message);setLoading(false);});
  },[lakeId,status,minConf]);
  const layers: MapLayer[] = candGeo ? [{ name: "Candidates", color: "#c0392b", geojson: candGeo }] : [];
  return (<div><PageHeader title="Encroachment Detection" subtitle="Candidate land-use changes inside historical water extent" />
    <div className="grid lg:grid-cols-3 gap-6">
      <div className="lg:col-span-2">
        <div className="card p-4 mb-4 flex flex-wrap gap-3"><select className="input max-w-[220px]" value={lakeId} onChange={e=>setLakeId(e.target.value)}><option value="">All lakes</option>{lakes.map(l=><option key={l.id} value={l.id}>{l.name}</option>)}</select>
          <select className="input max-w-[180px]" value={status} onChange={e=>setStatus(e.target.value)}><option value="">All statuses</option><option value="pending">Pending</option><option value="under_review">Under review</option><option value="verified">Verified</option><option value="rejected">Rejected</option></select>
          <select className="input max-w-[180px]" value={minConf} onChange={e=>setMinConf(e.target.value)}><option value="">Any confidence</option><option value="0.5">Confidence &ge; 0.5</option><option value="0.7">Confidence &ge; 0.7</option></select></div>
        {error && <ErrorState message={error}/>} {loading ? <LoadingState/> : items.length===0 ? <EmptyState title="No candidates"/> :
        <div className="card overflow-hidden"><div className="overflow-x-auto"><table className="w-full text-sm"><thead className="bg-gray-50"><tr className="text-left" style={{color:"var(--muted)"}}><th className="p-4">Lake</th><th>Date</th><th>Class</th><th>Area</th><th>Conf.</th><th>Status</th></tr></thead><tbody>{items.map(c=><tr key={c.id} onClick={()=>setSelected(c)} className={`border-t cursor-pointer hover:bg-gray-50 ${selected?.id===c.id?"bg-brand-50":""}`} style={{borderColor:"var(--border)"}}><td className="p-4">Lake #{c.lake_id}</td><td>{c.t2_date?new Date(c.t2_date).toLocaleDateString():"-"}</td><td>{c.land_use_class}</td><td>{c.area_ha ?? "-"}</td><td>{c.model_confidence!=null?c.model_confidence.toFixed(2):"-"}</td><td><span className="badge badge-amber">{c.review_status}</span></td></tr>)}</tbody></table></div></div>}
        <div className="card p-5 mt-4"><h2 className="font-semibold mb-3">Candidate polygons</h2><LakeMap layers={layers} height={340} /></div>
      </div>
      <div><div className="card p-5"><h2 className="font-semibold mb-3 flex items-center gap-2"><ScanSearch size={18}/> Evidence</h2>{selected ? <div className="text-sm space-y-2"><div><b>Candidate #{selected.id}</b> - Lake #{selected.lake_id}</div><div>Class: {selected.land_use_class}</div><div>Area: {selected.area_ha ?? "-"} ha</div><div>Confidence: {selected.model_confidence?.toFixed(2) ?? "-"}</div><div>Model: {selected.model_version || "-"}</div><div>Method: {selected.detection_method || "-"}</div><div>Supporting indices: {selected.supporting_indices_json ? Object.entries(selected.supporting_indices_json).map(([k,v])=>`${k}=${v}`).join(", ") : "-"}</div><p className="text-xs pt-2" style={{color:"var(--muted)"}}>Preliminary indicator requiring officer verification. NDBI is a screening feature only, not proof of construction.</p></div> : <p className="text-sm" style={{color:"var(--muted)"}}>Select a candidate to view evidence.</p>}</div></div>
    </div>
  </div>);
}
