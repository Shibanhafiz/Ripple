"use client";
import { useEffect, useState } from "react";
import { Settings as SettingsIcon } from "lucide-react";
import { endpoints } from "@/lib/api";
import type { ModelStatus } from "@/types";
import { PageHeader } from "@/components/StateViews";
export default function SettingsPage() {
  const [ml, setMl] = useState<ModelStatus | null>(null);
  useEffect(()=>{ endpoints.mlStatus().then(setMl).catch(()=>{}); },[]);
  return (<div><PageHeader title="Settings" subtitle="Platform configuration and model state" />
    <div className="grid md:grid-cols-2 gap-6">
      <div className="card p-6"><h2 className="font-semibold flex items-center gap-2 mb-4"><SettingsIcon size={18}/> Application</h2><dl className="text-sm space-y-3">
        <Row label="API endpoint" value={process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000"}/>
        <Row label="Region" value="Karnataka, India"/>
        <Row label="Primary imagery" value="Sentinel-2 (CDSE / STAC)"/>
        <Row label="Projected CRS" value="EPSG:32643 (UTM 43N)"/>
        <Row label="Data mode" value="Demonstration data with clear labels"/>
      </dl></div>
      <div className="card p-6"><h2 className="font-semibold mb-4">Machine learning model state</h2>{ml ? <dl className="text-sm space-y-3"><Row label="Status" value={ml.status}/><Row label="Version" value={ml.version || "-"}/><Row label="Trained" value={ml.trained ? "yes" : "no"}/><div><div className="label">Message</div><p className="text-sm">{ml.message}</p></div></dl> : <p className="text-sm" style={{color:"var(--muted)"}}>Loading model status...</p>}
        <p className="text-xs mt-4" style={{color:"var(--muted)"}}>Model status distinguishes trained, untrained and experimental states. Retraining is performed by authorized officers via the API once a valid labeled dataset is supplied.</p></div>
    </div>
  </div>);
}
function Row({ label, value }: { label: string; value: string }) { return <div className="flex justify-between gap-4"><dt style={{color:"var(--muted)"}}>{label}</dt><dd className="font-medium text-right">{value}</dd></div>; }
