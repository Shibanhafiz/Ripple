"use client";
import { useEffect, useState } from "react";
import { ShieldCheck, CheckCircle2, XCircle, Eye, ClipboardCheck } from "lucide-react";
import { api, endpoints } from "@/lib/api";
import type { Candidate } from "@/types";
import { LoadingState, ErrorState, PageHeader } from "@/components/StateViews";
import StatCardComponent from "@/components/StatCard";
export default function OfficerPage() {
  const [cases, setCases] = useState<Candidate[]>([]);
  const [dash, setDash] = useState<any>(null);
  const [selected, setSelected] = useState<Candidate | null>(null);
  const [notes, setNotes] = useState(""); const [msg, setMsg] = useState(""); const [error, setError] = useState("");
  const load = () => { endpoints.officerCases().then(setCases).catch(e=>setError(e.message)); endpoints.officerDashboard().then(setDash).catch(()=>{}); };
  useEffect(load, []);
  const decide = async (decision: string) => {
    if (!selected) return; setMsg(""); setError("");
    try { await api(`/encroachments/${selected.id}/review`, { method: "PATCH", body: JSON.stringify({ decision, notes }) }); setMsg(`Decision recorded: ${decision.replace("_"," ")}`); setNotes(""); load(); }
    catch (e: any) { setError(e.message); }
  };
  if (error && cases.length === 0) return <ErrorState message={error} />;
  return (<div><PageHeader title="Officer Portal" subtitle="Review candidate encroachment cases and citizen reports" />
    <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 mb-6"><StatCardComponent label="Pending cases" value={dash?.candidate_cases ?? cases.filter(c=>c.review_status==="pending").length} icon={ShieldCheck} tone="amber"/><StatCardComponent label="Citizen reports" value={dash?.reports ?? 0} icon={ClipboardCheck}/><StatCardComponent label="Lakes monitored" value={dash?.lakes_monitored ?? 0} icon={Eye}/><StatCardComponent label="Reviewed" value={cases.filter(c=>c.review_status!=="pending").length} icon={CheckCircle2}/></div>
    <div className="grid lg:grid-cols-3 gap-6">
      <div className="lg:col-span-2">
        <h2 className="font-semibold mb-3">Candidate cases</h2>
        {cases.length===0 ? <LoadingState/> : <div className="card overflow-hidden"><div className="overflow-x-auto"><table className="w-full text-sm"><thead className="bg-gray-50"><tr className="text-left" style={{color:"var(--muted)"}}><th className="p-4">ID</th><th>Lake</th><th>Class</th><th>Confidence</th><th>Status</th><th></th></tr></thead><tbody>{cases.map(c=><tr key={c.id} className={`border-t ${selected?.id===c.id?"bg-brand-50":""}`} style={{borderColor:"var(--border)"}}><td className="p-4">#{c.id}</td><td>Lake #{c.lake_id}</td><td>{c.land_use_class}</td><td>{c.model_confidence?.toFixed(2) ?? "-"}</td><td><span className="badge badge-amber">{c.review_status}</span></td><td><button className="btn btn-ghost py-1 px-2 text-xs" onClick={()=>setSelected(c)}>Review</button></td></tr>)}</tbody></table></div></div>}
      </div>
      <div className="card p-5 h-fit"><h2 className="font-semibold mb-3">Case detail & decision</h2>{selected ? <div className="space-y-3 text-sm">
        <div><b>Candidate #{selected.id}</b> - Lake #{selected.lake_id}</div>
        <div>Class: {selected.land_use_class} | Area: {selected.area_ha ?? "-"} ha</div>
        <div>Model: {selected.model_version || "-"} | Confidence: {selected.model_confidence?.toFixed(2) ?? "-"}</div>
        <div>Supporting indices: {selected.supporting_indices_json ? Object.entries(selected.supporting_indices_json).map(([k,v])=>`${k}=${v}`).join(", ") : "-"}</div>
        <div className="text-xs p-3 rounded" style={{background:"#fbf0d8",color:"#8a6508"}}>ML output is preliminary. It is not legal proof of encroachment. Final determination rests with authorized officers.</div>
        <div><label className="label">Notes</label><textarea className="input h-20" value={notes} onChange={e=>setNotes(e.target.value)} placeholder="Record observations and rationale"/></div>
        <div className="flex flex-wrap gap-2"><button className="btn btn-ghost py-1.5 px-3 text-xs" onClick={()=>decide("under_review")}><Eye size={14}/> Under review</button><button className="btn btn-ghost py-1.5 px-3 text-xs" onClick={()=>decide("requires_field_inspection")}><ClipboardCheck size={14}/> Field inspection</button><button className="btn btn-primary py-1.5 px-3 text-xs" onClick={()=>decide("verified")}><CheckCircle2 size={14}/> Verified</button><button className="btn btn-ghost py-1.5 px-3 text-xs" onClick={()=>decide("rejected")}><XCircle size={14}/> Rejected</button></div>
        {msg && <p className="text-sm" style={{color:"#246c49"}}>{msg}</p>}{error && <p className="text-sm" style={{color:"#9b2c2c"}}>{error}</p>}
        {dash?.recent_reviews?.length > 0 && <div><div className="label mt-4">Recent review history</div><ul className="text-xs space-y-1">{dash.recent_reviews.map((r:any)=><li key={r.id}>Candidate #{r.candidate_id}: {r.decision} ({new Date(r.created_at).toLocaleDateString()})</li>)}</ul></div>}
      </div> : <p className="text-sm" style={{color:"var(--muted)"}}>Select a case to review.</p>}</div>
    </div>
  </div>);
}
