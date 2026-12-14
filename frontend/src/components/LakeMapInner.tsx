"use client";
import { MapContainer, TileLayer, GeoJSON, CircleMarker, Popup, useMapEvents } from "react-leaflet";
import L from "leaflet";
import "leaflet/dist/leaflet.css";

export interface MapLayer { name: string; geojson: any; color: string; }

function MapEvents({ onClick }: { onClick: (lat: number, lng: number) => void }) {
  useMapEvents({ click: (e) => onClick(e.latlng.lat, e.latlng.lng) });
  return null;
}

export default function LakeMapInner({ center = [13.0, 77.6] as [number, number], zoom = 8, layers = [] as MapLayer[], pin = null as [number, number] | null, onMapClick = undefined as ((lat: number, lng: number) => void) | undefined, height = 420 }: {
  center?: [number, number]; zoom?: number; layers?: MapLayer[]; pin?: [number, number] | null; onMapClick?: (lat: number, lng: number) => void; height?: number;
}) {
  return (<div style={{ height, width: "100%", borderRadius: 12, overflow: "hidden", border: "1px solid var(--border)" }}>
    <MapContainer center={center} zoom={zoom} scrollWheelZoom style={{ height: "100%", width: "100%" }}>
      <TileLayer attribution="&copy; OpenStreetMap" url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png" />
      {onMapClick && <MapEvents onClick={onMapClick} />}
      {layers.filter(l => l.geojson).map((l, i) => (
        <GeoJSON key={l.name + i} data={l.geojson} style={{ color: l.color, weight: 2, fillColor: l.color, fillOpacity: 0.25 }}
          onEachFeature={(feature: any, layer: L.Layer) => {
            const p = feature.properties || {};
            const txt = Object.entries(p).filter(([,v]) => v !== null && v !== undefined).map(([k,v]) => `${k}: ${v}`).join("<br/>");
            if (txt) layer.bindPopup(txt);
          }} />
      ))}
      {pin && <CircleMarker center={pin} radius={9} pathOptions={{ color: "#1e563c", fillColor: "#2f855a", fillOpacity: 0.8 }}><Popup>Reported location (citizen pin - not an official boundary)</Popup></CircleMarker>}
    </MapContainer>
  </div>);
}
