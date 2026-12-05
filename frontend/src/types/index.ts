export interface TerritoryProperties {
  id?: number;
  code: string;
  code_geo?: string;
  code_prov?: string;
  nom: string;
  province: string;
  strate: 'urbain' | 'rural';
  population: number;
  menages_2024?: number;
  accroissement_pop?: number;
  luminosite_nocturne: number;
  densite_poi: number;
  offres_emploi_freq: number;
  indice_mobilite: number;
  temps_acces_ville_min: number;
  score_hcp_reference: number;
  description: string;
  indice_activite_temps_reel: number;
  score_alerte_inegalite: number;
  statut_alerte?: 'Critique' | 'Vigilance' | 'Stable';
  shannon_entropy?: number;
  divergence_score?: number;
  statut_divergence?: 'Boom non détecté' | 'Aligné' | 'Alerte décrochage' | string;
  moran_local_i?: number;
  moran_cluster?:
    | 'High-High (Hotspot)'
    | 'Low-Low (Coldspot)'
    | 'Low-High (Commune Pont)'
    | 'High-Low'
    | string;
}

export interface TerritoryGeoJSONFeature {
  type: 'Feature';
  id: string;
  geometry: {
    type: 'Polygon';
    coordinates: number[][][];
  };
  properties: TerritoryProperties;
}

export interface TerritoryGeoJSONCollection {
  type: 'FeatureCollection';
  features: TerritoryGeoJSONFeature[];
}

export interface StrateMetricSummary {
  n_samples?: number;
  cv_folds?: number;
  r2?: number | null;
  rmse?: number | null;
  mae?: number | null;
}

export interface RegionMeta {
  total_territoires: number;
  moyenne_activite_regionale: number;
  moyenne_alerte_regionale: number;
  moyenne_urbain: number;
  moyenne_rural: number;
  fracture_territoriale_pts: number;
  pole_leader_nom?: string;
  pole_leader_score?: number;
  avertissement_biais_moyenne: string;
  model_metrics?: {
    global?: StrateMetricSummary;
    urbain?: StrateMetricSummary;
    rural?: StrateMetricSummary;
  };
}

export interface SimulationResult {
  territoire_code: string;
  territoire_nom: string;
  province?: string;
  strate?: string;
  shannon_entropy?: number;
  moran_cluster?: string;
  score_hcp_reference?: number;
  baseline: {
    features: Record<string, number>;
    scores: {
      indice_activite_temps_reel: number;
      score_alerte_inegalite: number;
      divergence_score?: number;
      statut_divergence?: string;
    };
  };
  simulation: {
    features: Record<string, number>;
    scores: {
      indice_activite_temps_reel: number;
      score_alerte_inegalite: number;
      divergence_score?: number;
      statut_divergence?: string;
    };
    delta_activite: number;
    delta_alerte: number;
  };
  analyse_choc: {
    severite: 'CRITIQUE' | 'ELEVEE' | 'MODEREE';
    recommandation_fonds: string;
    actions_prioritaires: string[];
    justification: string;
  };
}
