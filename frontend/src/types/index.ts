export interface LakeListItem {
  id: number; name: string; district: string | null; taluk: string | null; location: string | null;
  status: string; baseline_water_area_ha: number | null; latest_water_area_ha: number | null;
  net_change_ha: number | null; candidate_alerts: number; is_demo: boolean;
}
export interface Lake { id: number; name: string; district: string | null; taluk: string | null; location: string | null; status: string; is_demo: boolean; created_at: string; }
export interface Observation { id: number; scene_id: string | null; acquisition_date: string | null; satellite: string | null; cloud_percentage: number | null; water_area_ha: number | null; data_quality: string | null; processing_status: string; is_demo: boolean; }
export interface ChangeFeature { id: number; change_type: string; area_ha: number | null; t1_date: string | null; t2_date: string | null; }
export interface ChangeSummary { historical_water_area_ha: number | null; recent_water_area_ha: number | null; persistent_water_ha: number | null; gross_water_loss_ha: number | null; gross_water_gain_ha: number | null; net_change_ha: number | null; }
export interface Candidate { id: number; lake_id: number; land_use_class: string; model_confidence: number | null; candidate_score: number | null; area_ha: number | null; t1_date: string | null; t2_date: string | null; model_version: string | null; detection_method: string | null; supporting_indices_json: Record<string, any> | null; review_status: string; officer_notes: string | null; created_at: string; }
export interface Overview { total_lakes: number; analyzed_lakes: number; pending_lakes: number; lakes_with_water_loss: number; candidate_alerts: number; recent_activity: { id: number; lake_id: number; satellite: string | null; acquisition_date: string | null; status: string }[]; }
export interface ModelStatus { trained: boolean; version: string | null; status: string; message: string; }
export interface Report { id: number; lake_id: number | null; title: string | null; description: string | null; status: string; created_at: string; }
