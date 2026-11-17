export interface TerritoryProperties {
  id?: number;
  code: string;
  nom: string;
  province: string;
  strate: 'urbain' | 'rural';
  population: number;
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

export interface RegionMeta {
  total_territoires: number;
  moyenne_activite_regionale: number;
  moyenne_alerte_regionale: number;
  moyenne_urbain: number;
  moyenne_rural: number;
  fracture_territoriale_pts: number;
  avertissement_biais_moyenne: string;
}

export interface SimulationResult {
  territoire_code: string;
  territoire_nom: string;
  province?: string;
  strate?: string;
  baseline: {
    features: Record<string, number>;
    scores: {
      indice_activite_temps_reel: number;
      score_alerte_inegalite: number;
    };
  };
  simulation: {
    features: Record<string, number>;
    scores: {
      indice_activite_temps_reel: number;
      score_alerte_inegalite: number;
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
