"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowLeft, Download, RefreshCw } from "lucide-react";
import { endpoints } from "@/lib/api";
import type { Lake, Observation, ChangeFeature, Candidate } from "@/types";
import { LoadingState, ErrorState, PageHeader } from "@/components/StateViews";
import LakeMap, { MapLayer } from "@/components/LakeMap";
import { LineChart, Line, XAxis, YAxis, Tooltip, ResponsiveContainer, CartesianGrid } from "recharts";

const LAYER_DEFS = [
  { key: "boundary", label: "Lake boundary", color: "#4b5563" },
  { key: "t1_water", label: "Historical water (T1)", color: "#2563eb" },
  { key: "t2_water", label: "Recent water (T2)", color: "#0891b2" },
  { key: "loss", label: "Water loss", color: "#dc2626" },
  { key: "gain", label: "Water gain", color: "#16a34a" },
  { key: "persistent", label: "Persistent water", color: "#7c3aed" },
];

function centerOf(gj: any): { center: [number, number]; zoom: number } {
  if (!gj?.features?.length) return { center: [13.0, 77.6], zoom: 8 };
  let minX = 180, maxX = -180, minY = 90, maxY = -90;
  const walk = (c: any) => {
    if (typeof c[0] === "number") {
      minX = Math.min(minX, c[0]); maxX = Math.max(maxX, c[0]);
      minY = Math.min(minY, c[1]); maxY = Math.max(maxY, c[1]);
    } else c.forEach(walk);
  };
  gj.features.forEach((f: any) => walk(f.geometry?.coordinates || []));
  if (minX > maxX) return { center: [13.0, 77.6], zoom: 8 };
  const span = Math.max(maxX - minX, maxY - minY);
  const zoom = span < 0.03 ? 14 : span < 0.1 ? 12 : span < 0.5 ? 10 : 8;
  return { center: [(minY + maxY) / 2, (minX + maxX) / 2], zoom };
}

export default function LakeDetailPage({ params }: { params: { id: string } }) {
  const id = Number(params.id);
  const [lake, setLake] = useState<Lake | null>(null);
  const [obs, setObs] = useState<Observation[]>([]);
  const [changes, setChanges] = useState<ChangeFeature[]>([]);
  const [candidates, setCandidates] = useState<Candidate[]>([]);
  const [geojson, setGeojson] = useState<any>(null);
  const [candGeo, setCandGeo] = useState<any>(null);
  const [enabled, setEnabled] = useState<Record<string, boolean>>({ boundary: true, t1_water: true, t2_water: true, loss: true, gain: true, persistent: false });
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);
  const [analyzing, setAnalyzing] = useState(false);
  const [analysisMsg, setAnalysisMsg] = useState("");
  const [period, setPeriod] = useState("annual");

  const load = () => {
    Promise.all([endpoints.lake(id), endpoints.observations(id), endpoints.changes(id), endpoints.geojson(id), endpoints.candidates(`?lake_id=${id}`), endpoints.candidatesGeojson()])
      .then(([l, o, c, g, cn, cg]) => { setLake(l); setObs(o); setChanges(c); setGeojson(g); setCandidates(cn); setCandGeo(cg); setLoading(false); })
      .catch(e => { setError(e.message); setLoading(false); });
  };
  useEffect(load, [id]);

  const runAnalysis = async () => {
    setAnalyzing(true); setAnalysisMsg("");
    try {
      const r = await endpoints.analyze(id, period);
      setAnalysisMsg(r.status === "completed" ? `Real Sentinel-2 analysis complete: T1 ${r.t1_area_ha} ha, T2 ${r.t2_area_ha} ha.` : `Analysis returned ${r.status}: ${r.message || ""}`);
      load();
    } catch (e: any) { setAnalysisMsg(e.message); }
    finally { setAnalyzing(false); }
  };

  if (error) return <ErrorState message={error} />;
  if (loading || !lake) return <LoadingState />;

  const byType = (t: string) => changes.find(c => c.change_type === t);
  const t1 = byType("t1_water")?.area_ha ?? null;
  const t2 = byType("t2_water")?.area_ha ?? null;
  const net = t1 != null && t2 != null ? t2 - t1 : null;
  const { center, zoom } = centerOf(geojson);
  const layers: MapLayer[] = LAYER_DEFS.filter(d => enabled[d.key] && geojson).map(d => ({
    name: d.label, color: d.color,
    geojson: { type: "FeatureCollection", features: (geojson.features || []).filter((f: any) => f.properties?.change_type === d.key) },
  }));
  if (enabled.candidates && candGeo) {
    layers.push({ name: "Candidates", color: "#ea580c", geojson: { type: "FeatureCollection", features: (candGeo.features || []).filter((f: any) => f.properties?.lake_id === id) } });
  }
  const trend = [...obs].reverse().map(o => ({ date: o.acquisition_date ? new Date(o.acquisition_date).toLocaleDateString() : "-", area: o.water_area_ha }));
  const apiUrl = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8010";

  return (<div>
    <div className="mb-4"><Link href="/lakes" className="text-sm inline-flex items-center gap-1" style={{color:"#246c49"}}><ArrowLeft size={16}/> Back to directory</Link></div>
    <PageHeader title={lake.name} subtitle={`${lake.district || "-"} district | ${lake.taluk || "-"} taluk | ${lake.location || "-"}`} action={<div className="flex gap-2 flex-wrap items-center">
      <select className="input w-auto text-sm" value={period} onChange={e=>setPeriod(e.target.value)} title="Comparison period">
        <option value="annual">Multi-year (2019 vs 2024)</option>
        <option value="pre_post_monsoon">Pre / post monsoon (6 months)</option>
        <option value="post_monsoon_yearly">Post-monsoon yearly</option>
        <option value="pre_monsoon_yearly">Pre-monsoon yearly</option>
      </select>
      <button className="btn btn-ghost" onClick={runAnalysis} disabled={analyzing}><RefreshCw size={16}/> {analyzing ? "Analyzing imagery..." : "Analyze with real Sentinel-2"}</button>
      <a className="btn btn-primary" href={`${apiUrl}/reports/lake/${id}/pdf`} target="_blank" rel="noreferrer"><Download size={16}/> Download PDF report</a>
    </div>} />
    {analysisMsg && <div className="card p-3 mb-5 text-sm" style={{background:"#eef7f1",color:"#1e563c"}}>{analysisMsg}</div>}
    <div className="card p-3 mb-5 text-xs leading-relaxed" style={{background:"#fffdf5",color:"#8a6508",borderColor:"#e8d9a8"}}>Monsoon caveat: a pre-monsoon vs post-monsoon (6-month) comparison mixes seasonal filling/drying with land-use change, so water gain or loss from that window is <b>not evidence of encroachment</b>. Compare the same season across years (post-monsoon yearly) to reduce seasonal effects. Even then, ML candidates are preliminary indicators requiring officer verification - they are never confirmed illegal encroachment.</div>
    <div className="grid lg:grid-cols-3 gap-6 mb-6">
      <div className="card p-5 lg:col-span-2">
        <div className="flex items-center justify-between mb-3"><h2 className="font-semibold">Map layers</h2>
          <span className={`badge ${lake.is_demo?"badge-amber":"badge-green"}`}>{lake.is_demo?"DEMO DATA":"REAL SENTINEL-2"}</span></div>
        <div className="flex flex-wrap gap-3 mb-3">{LAYER_DEFS.filter(d => (geojson?.features || []).some((f: any) => f.properties?.change_type === d.key)).map(d => <label key={d.key} className="flex items-center gap-2 text-sm"><input type="checkbox" checked={enabled[d.key]} onChange={e=>setEnabled(s=>({...s,[d.key]:e.target.checked}))} /><span className="w-3 h-3 rounded-sm inline-block" style={{background:d.color}}/>{d.label}</label>)}
          {(candGeo?.features || []).some((f: any) => f.properties?.lake_id === id) && <label className="flex items-center gap-2 text-sm"><input type="checkbox" checked={!!enabled.candidates} onChange={e=>setEnabled(s=>({...s,candidates:e.target.checked}))} /><span className="w-3 h-3 rounded-sm inline-block" style={{background:"#ea580c"}}/>Candidate changes</label>}</div>
        <LakeMap layers={layers} center={center} zoom={zoom} height={440} />
        <p className="text-xs mt-3" style={{color:"var(--muted)"}}>Blue = historical (T1) water, teal = recent (T2) water; red/green show where water was lost or gained. MNDWI uses Sentinel-2 B11 (SWIR1, 20 m native), so effective resolution is 20 m - resampling to 10 m adds no real detail.</p>
      </div>
      <div className="space-y-6">
        <div className="card p-5"><h2 className="font-semibold mb-3">Water extent comparison</h2>
          <div className="grid grid-cols-3 gap-2 text-center mb-3">
            <div className="p-3 rounded" style={{background:"#eef2ff"}}><div className="text-xs" style={{color:"var(--muted)"}}>T1 area</div><div className="text-lg font-bold">{fmt(t1)}</div><div className="text-[10px]">ha</div></div>
            <div className="p-3 rounded" style={{background:"#ecfeff"}}><div className="text-xs" style={{color:"var(--muted)"}}>T2 area</div><div className="text-lg font-bold">{fmt(t2)}</div><div className="text-[10px]">ha</div></div>
            <div className="p-3 rounded" style={{background: (net??0)<0?"#fef2f2":"#f0fdf4"}}><div className="text-xs" style={{color:"var(--muted)"}}>Net change</div><div className="text-lg font-bold" style={{color: (net??0)<0?"#b91c1c":"#15803d"}}>{net!=null?(net>0?"+":"")+net.toFixed(2):"-"}</div><div className="text-[10px]">ha</div></div>
          </div>
          <dl className="text-sm space-y-2"><Info label="Gross water loss" value={fmt(byType("loss")?.area_ha)} suffix=" ha"/><Info label="Gross water gain" value={fmt(byType("gain")?.area_ha)} suffix=" ha"/><Info label="Persistent water" value={fmt(byType("persistent")?.area_ha)} suffix=" ha"/></dl>
        </div>
        <div className="card p-5"><h2 className="font-semibold mb-3">Lake information</h2>
          <dl className="text-sm space-y-2"><Info label="District" value={lake.district}/><Info label="Taluk" value={lake.taluk}/><Info label="Location" value={lake.location}/><Info label="Status" value={lake.status}/><Info label="Boundary source" value={lake.is_demo?"DEMO synthetic boundary":"Derived from observed water extent (not an official statutory boundary)"}/></dl>
        </div>
      </div>
    </div>
    <div className="grid lg:grid-cols-2 gap-6">
      <div className="card p-5"><h2 className="font-semibold mb-3">Water-area trend</h2>{trend.length ? <ResponsiveContainer width="100%" height={260}><LineChart data={trend}><CartesianGrid strokeDasharray="3 3" stroke="#eef1ef"/><XAxis dataKey="date"/><YAxis/><Tooltip/><Line type="monotone" dataKey="area" stroke="#2f855a" strokeWidth={2}/></LineChart></ResponsiveContainer> : <p className="text-sm" style={{color:"var(--muted)"}}>No observations.</p>}</div>
      <div className="card p-5"><h2 className="font-semibold mb-3">Satellite observations</h2><div className="overflow-x-auto"><table className="w-full text-sm"><thead><tr className="text-left" style={{color:"var(--muted)"}}><th className="py-2">Acquired</th><th>Scene</th><th>Cloud</th><th>Area</th><th>Quality</th></tr></thead><tbody>{obs.map(o => <tr key={o.id} className="border-t" style={{borderColor:"var(--border)"}}><td className="py-2">{o.acquisition_date ? new Date(o.acquisition_date).toLocaleDateString() : "-"}</td><td className="text-xs">{o.scene_id}</td><td>{o.cloud_percentage ?? "-"}%</td><td>{fmt(o.water_area_ha)}</td><td>{o.data_quality || "-"}</td></tr>)}</tbody></table></div>
        <p className="text-xs mt-3" style={{color:"var(--muted)"}}>Acquisition dates come from the source scene metadata, never from database insertion time.</p></div>
    </div>
    <div className="card p-5 mt-6"><h2 className="font-semibold mb-3">Candidate land-use changes</h2>{candidates.length === 0 ? <p className="text-sm" style={{color:"var(--muted)"}}>No candidates for this analysis.</p> : <div className="overflow-x-auto"><table className="w-full text-sm"><thead><tr className="text-left" style={{color:"var(--muted)"}}><th className="py-2">Class</th><th>Area (ha)</th><th>Confidence</th><th>Method</th><th>Review</th></tr></thead><tbody>{candidates.map(c => <tr key={c.id} className="border-t" style={{borderColor:"var(--border)"}}><td className="py-2">{c.land_use_class}</td><td>{fmt(c.area_ha)}</td><td>{c.model_confidence != null ? c.model_confidence.toFixed(2) : "-"}</td><td className="text-xs">{c.model_version}</td><td><span className="badge badge-amber">{c.review_status}</span></td></tr>)}</tbody></table></div>}
      <p className="text-xs mt-3" style={{color:"var(--muted)"}}>Candidates are preliminary indicators requiring officer verification. ML confidence is not legal proof.</p></div>
  </div>);
}
function Info({ label, value, suffix="" }: { label: string; value: string | number | null | undefined; suffix?: string }) {
  return <div className="flex justify-between gap-4"><dt style={{color:"var(--muted)"}}>{label}</dt><dd className="font-medium text-right">{value ?? "-"}{value != null ? suffix : ""}</dd></div>;
}
function fmt(v?: number | null) { return v == null ? "-" : v.toFixed(2); }
