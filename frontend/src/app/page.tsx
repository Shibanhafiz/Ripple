"use client";
import { useEffect, useState } from "react";
import Link from "next/link";
import { Database, CheckCircle2, Clock, AlertTriangle, ScanSearch, ArrowRight } from "lucide-react";
import { endpoints } from "@/lib/api";
import type { Overview, LakeListItem, Candidate, Report } from "@/types";
import StatCard from "@/components/StatCard";
import { LoadingState, ErrorState, PageHeader } from "@/components/StateViews";
import LakeMap, { MapLayer } from "@/components/LakeMap";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer } from "recharts";

export default function OverviewPage() {
  const [data, setData] = useState<Overview | null>(null);
  const [lakes, setLakes] = useState<LakeListItem[]>([]);
  const [candidates, setCandidates] = useState<Candidate[]>([]);
  const [reports, setReports] = useState<Report[]>([]);
  const [layers, setLayers] = useState<MapLayer[]>([]);
  const [error, setError] = useState("");
  useEffect(() => {
    Promise.allSettled([endpoints.overview(), endpoints.lakes("?page_size=50"), endpoints.candidates(), endpoints.reports()]).then(([o,l,c,r]) => {
      if (o.status === "fulfilled") setData(o.value); else setError(o.reason.message);
      if (l.status === "fulfilled") setLakes(l.value.items);
      if (c.status === "fulfilled") setCandidates(c.value);
      if (r.status === "fulfilled") setReports(r.value);
    });
  }, []);
  useEffect(() => {
    Promise.all(lakes.slice(0,8).map(l => endpoints.geojson(l.id).then(g => ({ name: l.name, geojson: g, color: "#2f855a" } as MapLayer)).catch(() => null))).then(res => setLayers(res.filter(Boolean) as MapLayer[]));
  }, [lakes]);
  if (error) return <ErrorState message={error} />;
  if (!data) return <LoadingState />;
  const chart = [
    { name: "Registered", value: data.total_lakes },
    { name: "Analyzed", value: data.analyzed_lakes },
    { name: "Pending", value: data.pending_lakes },
    { name: "Water loss", value: data.lakes_with_water_loss },
  ];
  return (<div>
    <PageHeader title="Overview" subtitle="Basin-scale status across monitored lakes in Karnataka" action={<Link href="/lakes" className="btn btn-primary">Open Lake Directory <ArrowRight size={16}/></Link>} />
    <div className="grid grid-cols-2 lg:grid-cols-5 gap-4 mb-6">
      <StatCard label="Registered lakes" value={data.total_lakes} icon={Database} />
      <StatCard label="Completed analysis" value={data.analyzed_lakes} icon={CheckCircle2} />
      <StatCard label="Pending analysis" value={data.pending_lakes} icon={Clock} tone="slate" />
      <StatCard label="Lakes with water loss" value={data.lakes_with_water_loss} icon={AlertTriangle} tone="amber" />
      <StatCard label="Candidate alerts" value={data.candidate_alerts} icon={ScanSearch} tone="amber" />
    </div>
    <div className="grid lg:grid-cols-3 gap-6 mb-6">
      <div className="card p-5 lg:col-span-2"><h2 className="font-semibold mb-1">Lake monitoring map</h2><p className="text-xs mb-3" style={{color:"var(--muted)"}}>Official boundaries shown where available. All displayed records are demonstration data.</p><LakeMap layers={layers} height={380} /></div>
      <div className="card p-5"><h2 className="font-semibold mb-4">Monitoring summary</h2><ResponsiveContainer width="100%" height={220}><BarChart data={chart}><XAxis dataKey="name" tick={{fontSize:11}}/><YAxis allowDecimals={false}/><Tooltip/><Bar dataKey="value" fill="#2f855a" radius={[4,4,0,0]}/></BarChart></ResponsiveContainer>
        <p className="text-xs mt-3" style={{color:"var(--muted)"}}>All metrics are served by the backend. No demonstration number is presented as a real statistic.</p>
      </div>
    </div>
    <div className="grid lg:grid-cols-2 gap-6">
      <div className="card p-5"><h2 className="font-semibold mb-3">Recent monitoring activity</h2>{data.recent_activity.length === 0 ? <p className="text-sm" style={{color:"var(--muted)"}}>No activity yet.</p> : <ul className="divide-y">{data.recent_activity.map(a => <li key={a.id} className="py-2 text-sm flex justify-between gap-2"><span>Lake #{a.lake_id} - {a.satellite || "unknown source"}</span><span style={{color:"var(--muted)"}}>{a.acquisition_date ? new Date(a.acquisition_date).toLocaleDateString() : "-"}</span></li>)}</ul>}</div>
      <div className="card p-5"><h2 className="font-semibold mb-3">Recent reports</h2>{reports.length === 0 ? <p className="text-sm" style={{color:"var(--muted)"}}>No citizen reports yet.</p> : <ul className="divide-y">{reports.slice(0,5).map(r => <li key={r.id} className="py-2 text-sm flex justify-between gap-2"><span>{r.title || `Report #${r.id}`}</span><span className="badge badge-gray">{r.status}</span></li>)}</ul>}</div>
    </div>
    <div className="mt-6 card p-5"><h2 className="font-semibold mb-3">Latest candidate detections</h2>{candidates.length === 0 ? <p className="text-sm" style={{color:"var(--muted)"}}>No candidates recorded.</p> : <div className="overflow-x-auto"><table className="w-full text-sm"><thead><tr className="text-left" style={{color:"var(--muted)"}}><th className="py-2">Lake</th><th>Class</th><th>Area (ha)</th><th>Confidence</th><th>Status</th></tr></thead><tbody>{candidates.slice(0,5).map(c => <tr key={c.id} className="border-t" style={{borderColor:"var(--border)"}}><td className="py-2">Lake #{c.lake_id}</td><td>{c.land_use_class}</td><td>{c.area_ha ?? "-"}</td><td>{c.model_confidence != null ? c.model_confidence.toFixed(2) : "-"}</td><td><span className="badge badge-amber">{c.review_status}</span></td></tr>)}</tbody></table></div>}
      <p className="text-xs mt-3" style={{color:"var(--muted)"}}>Candidates are preliminary indicators requiring officer verification. ML confidence is not legal proof.</p>
    </div>
  </div>);
}
