"use client";
import dynamic from "next/dynamic";
const Inner = dynamic(() => import("./LakeMapInner"), { ssr: false, loading: () => <div className="card p-10 text-center" style={{color:"var(--muted)"}}>Loading map...</div> });
export type { MapLayer } from "./LakeMapInner";
export default function LakeMap(props: React.ComponentProps<typeof Inner>) { return <Inner {...props} />; }
