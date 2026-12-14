"use client";
import { useEffect, useState } from "react";
import { MapPin, Upload, Flag } from "lucide-react";
import { api, endpoints } from "@/lib/api";
import type { LakeListItem, Report } from "@/types";
import { PageHeader, ErrorState } from "@/components/StateViews";
import LakeMap from "@/components/LakeMap";
export default function ReportsPage() {
  const [lakes, setLakes] = useState<LakeListItem[]>([]);
  const [reports, setReports] = useState<Report[]>([]);
  const [lakeId, setLakeId] = useState(""); const [title, setTitle] = useState(""); const [desc, setDesc] = useState("");
  const [pin, setPin] = useState<[number,number] | null>(null); const [files, setFiles] = useState<FileList | null>(null);
  const [msg, setMsg] = useState(""); const [error, setError] = useState(""); const [busy, setBusy] = useState(false);
  useEffect(()=>{ endpoints.lakes("?page_size=100").then(r=>setLakes(r.items)).catch(()=>{}); endpoints.reports().then(setReports).catch(()=>{}); },[]);
  const submit = async (e: React.FormEvent) => {
    e.preventDefault(); setError(""); setMsg("");
    if (!pin) { setError("Please drop a location pin on the map."); return; }
    const fd = new FormData();
    if (lakeId) fd.append("lake_id", lakeId);
    fd.append("latitude", String(pin[0])); fd.append("longitude", String(pin[1]));
    if (title) fd.append("title", title); if (desc) fd.append("description", desc);
    if (files) for (let i=0;i<files.length;i++) fd.append("photos", files[i]);
    setBusy(true);
    try { await api<Report>("/reports", { method: "POST", body: fd }); setMsg("Report submitted successfully."); setTitle(""); setDesc(""); setFiles(null);
      endpoints.reports().then(setReports).catch(()=>{});
    } catch (err: any) { setError(err.message); } finally { setBusy(false); }
  };
  return (<div><PageHeader title="Citizen Reports" subtitle="Report a possible change and track its status" />
    <div className="grid lg:grid-cols-2 gap-6">
      <form className="card p-6 space-y-4" onSubmit={submit}>
        <h2 className="font-semibold flex items-center gap-2"><Flag size={18}/> Submit a report</h2>
        <div><label className="label">Lake (optional)</label><select className="input" value={lakeId} onChange={e=>setLakeId(e.target.value)}><option value="">Select a lake</option>{lakes.map(l=><option key={l.id} value={l.id}>{l.name}</option>)}</select></div>
        <div><label className="label">Title (optional)</label><input className="input" value={title} onChange={e=>setTitle(e.target.value)} placeholder="e.g. Water shrinking near the inlet"/></div>
        <div><label className="label">Description</label><textarea className="input h-24" value={desc} onChange={e=>setDesc(e.target.value)} placeholder="Describe what you observed"/></div>
        <div><label className="label">Location - click on the map to drop a pin</label><LakeMap height={260} pin={pin} onMapClick={(lat,lng)=>setPin([lat,lng])} />
          <p className="text-xs mt-1" style={{color:"var(--muted)"}}>{pin ? `Pin at ${pin[0].toFixed(5)}, ${pin[1].toFixed(5)} (your report location, not an official lake boundary)` : "No pin placed yet."}</p></div>
        <div><label className="label">Supporting photographs</label><input type="file" multiple accept="image/*" className="input" onChange={e=>setFiles(e.target.files)} /></div>
        {error && <p className="text-sm" style={{color:"#9b2c2c"}}>{error}</p>}{msg && <p className="text-sm" style={{color:"#246c49"}}>{msg}</p>}
        <button className="btn btn-primary w-full justify-center" disabled={busy}><Upload size={16}/> {busy?"Submitting...":"Submit report"}</button>
      </form>
      <div className="card p-6"><h2 className="font-semibold mb-4">My reports & status</h2>{reports.length===0 ? <p className="text-sm" style={{color:"var(--muted)"}}>No reports submitted yet.</p> : <ul className="space-y-3">{reports.map(r=><li key={r.id} className="border-b pb-3" style={{borderColor:"var(--border)"}}><div className="flex justify-between gap-2"><span className="font-medium text-sm">{r.title || `Report #${r.id}`}</span><span className="badge badge-gray">{r.status}</span></div><div className="text-xs mt-1" style={{color:"var(--muted)"}}>{new Date(r.created_at).toLocaleString()}</div>{r.description && <div className="text-sm mt-1">{r.description}</div>}</li>)}</ul>}</div>
    </div>
  </div>);
}
