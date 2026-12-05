import { TerritoryGeoJSONCollection, RegionMeta } from '../types';

export const FALLBACK_META: RegionMeta = {
  "total_territoires": 24,
  "moyenne_activite_regionale": 38.6,
  "moyenne_alerte_regionale": 49.2,
  "moyenne_urbain": 59.6,
  "moyenne_rural": 35.3,
  "fracture_territoriale_pts": 24.3,
  "pole_leader_nom": "Arrondissement de Tanger-Médina",
  "pole_leader_score": 81.9,
  "avertissement_biais_moyenne": "Attention: La moyenne régionale globale (38.6 pts) masque une fracture de 24.3 points entre les communes urbaines littorales (59.6 pts) et l'arrière-pays rural rifain (35.3 pts).",
  "model_metrics": {
    "global": {
      "r2": 0.9635,
      "rmse": 2.929,
      "mae": 1.783
    },
    "urbain": {
      "n_samples": 20,
      "cv_folds": 5,
      "r2": 0.8281,
      "rmse": 5.809,
      "mae": 3.531
    },
    "rural": {
      "n_samples": 129,
      "cv_folds": 5,
      "r2": 0.9711,
      "rmse": 2.163,
      "mae": 1.512
    }
  }
};

export const FALLBACK_GEOJSON: TerritoryGeoJSONCollection = {
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "id": "10510101",
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [
            [
              -3.792,
              35.28
            ],
            [
              -3.792,
              35.2759
            ],
            [
              -3.7958,
              35.273
            ],
            [
              -3.9457,
              35.2142
            ],
            [
              -4.0158,
              35.2664
            ],
            [
              -4.0216,
              35.28
            ],
            [
              -3.792,
              35.28
            ]
          ]
        ]
      },
      "properties": {
        "code": "10510101",
        "code_geo": "10510101",
        "nom": "Commune d'Al Hoceima",
        "province": "Al Hoceima",
        "strate": "urbain",
        "population": 50225,
        "luminosite_nocturne": 29.0,
        "densite_poi": 62.7,
        "offres_emploi_freq": 43.2,
        "indice_mobilite": 79.7,
        "temps_acces_ville_min": 4.0,
        "score_hcp_reference": 41.6,
        "description": "Commune d'Al Hoceima (Al Hoceima  strate urbain). Population RGPH 2024 : 50 225 hab. (croissance -1.21%/an). Entropie OSM H'=1.18 | Cluster LISA : High-High (Hotspot) | Statut : Boom non détecté.",
        "indice_activite_temps_reel": 55.3,
        "score_alerte_inegalite": 5.0,
        "statut_alerte": "Stable",
        "shannon_entropy": 1.1797,
        "divergence_score": 13.7,
        "statut_divergence": "Boom non détecté",
        "moran_local_i": 0.4031,
        "moran_cluster": "High-High (Hotspot)"
      }
    },
    {
      "type": "Feature",
      "id": "10510107",
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [
            [
              -4.3798,
              34.9435
            ],
            [
              -4.293,
              34.9034
            ],
            [
              -4.2614,
              34.9378
            ],
            [
              -4.3067,
              35.0172
            ],
            [
              -4.3494,
              35.0124
            ],
            [
              -4.3798,
              34.9435
            ]
          ]
        ]
      },
      "properties": {
        "code": "10510107",
        "code_geo": "10510107",
        "nom": "Commune de Targuist",
        "province": "Al Hoceima",
        "strate": "urbain",
        "population": 14638,
        "luminosite_nocturne": 22.5,
        "densite_poi": 63.3,
        "offres_emploi_freq": 50.4,
        "indice_mobilite": 33.9,
        "temps_acces_ville_min": 85.0,
        "score_hcp_reference": 55.0,
        "description": "Commune de Targuist (Al Hoceima  strate urbain). Population RGPH 2024 : 14 638 hab. (croissance +0.90%/an). Entropie OSM H'=1.19 | Cluster LISA : High-Low | Statut : Alerte décrochage.",
        "indice_activite_temps_reel": 40.5,
        "score_alerte_inegalite": 46.5,
        "statut_alerte": "Vigilance",
        "shannon_entropy": 1.1853,
        "divergence_score": -14.5,
        "statut_divergence": "Alerte décrochage",
        "moran_local_i": -0.1062,
        "moran_cluster": "High-Low"
      }
    },
    {
      "type": "Feature",
      "id": "11510101",
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [
            [
              -5.2721,
              35.1141
            ],
            [
              -5.3261,
              35.1855
            ],
            [
              -5.2684,
              35.232
            ],
            [
              -5.208,
              35.1793
            ],
            [
              -5.2721,
              35.1141
            ]
          ]
        ]
      },
      "properties": {
        "code": "11510101",
        "code_geo": "11510101",
        "nom": "Commune de Chefchaouen",
        "province": "Chefchaouen",
        "strate": "urbain",
        "population": 46168,
        "luminosite_nocturne": 34.0,
        "densite_poi": 96.0,
        "offres_emploi_freq": 62.1,
        "indice_mobilite": 46.1,
        "temps_acces_ville_min": 81.4,
        "score_hcp_reference": 53.3,
        "description": "Commune de Chefchaouen (Chefchaouen  strate urbain). Population RGPH 2024 : 46 168 hab. (croissance +0.76%/an). Entropie OSM H'=1.11 | Cluster LISA : High-Low | Statut : Aligné.",
        "indice_activite_temps_reel": 52.3,
        "score_alerte_inegalite": 17.4,
        "statut_alerte": "Stable",
        "shannon_entropy": 1.1132,
        "divergence_score": -1.0,
        "statut_divergence": "Aligné",
        "moran_local_i": -0.5162,
        "moran_cluster": "High-Low"
      }
    },
    {
      "type": "Feature",
      "id": "11510501",
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [
            [
              -5.1554,
              35.0052
            ],
            [
              -5.2596,
              35.0646
            ],
            [
              -5.1522,
              35.107
            ],
            [
              -5.1235,
              35.0697
            ],
            [
              -5.1554,
              35.0052
            ]
          ]
        ]
      },
      "properties": {
        "code": "11510501",
        "code_geo": "11510501",
        "nom": "Commune de Bab Taza",
        "province": "Chefchaouen",
        "strate": "rural",
        "population": 29895,
        "luminosite_nocturne": 19.4,
        "densite_poi": 80.0,
        "offres_emploi_freq": 43.8,
        "indice_mobilite": 18.8,
        "temps_acces_ville_min": 100.0,
        "score_hcp_reference": 35.4,
        "description": "Commune de Bab Taza (Chefchaouen  strate rural). Population RGPH 2024 : 29 895 hab. (croissance +0.40%/an). Entropie OSM H'=1.15 | Cluster LISA : Low-Low (Coldspot) | Statut : Aligné.",
        "indice_activite_temps_reel": 32.5,
        "score_alerte_inegalite": 70.6,
        "statut_alerte": "Critique",
        "shannon_entropy": 1.1469,
        "divergence_score": -2.9,
        "statut_divergence": "Aligné",
        "moran_local_i": 0.2193,
        "moran_cluster": "Low-Low (Coldspot)"
      }
    },
    {
      "type": "Feature",
      "id": "11510917",
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [
            [
              -4.62,
              35.328
            ],
            [
              -4.62,
              35.1052
            ],
            [
              -4.6282,
              35.0944
            ],
            [
              -4.7255,
              35.1868
            ],
            [
              -4.6523,
              35.328
            ],
            [
              -4.62,
              35.328
            ]
          ]
        ]
      },
      "properties": {
        "code": "11510917",
        "code_geo": "11510917",
        "nom": "Commune de M'tioua",
        "province": "Chefchaouen",
        "strate": "rural",
        "population": 10336,
        "luminosite_nocturne": 9.5,
        "densite_poi": 80.9,
        "offres_emploi_freq": 20.5,
        "indice_mobilite": 20.0,
        "temps_acces_ville_min": 100.0,
        "score_hcp_reference": 25.4,
        "description": "Commune de M'tioua (Chefchaouen  strate rural). Population RGPH 2024 : 10 336 hab. (croissance -2.12%/an). Entropie OSM H'=1.14 | Cluster LISA : Low-Low (Coldspot) | Statut : Aligné.",
        "indice_activite_temps_reel": 28.0,
        "score_alerte_inegalite": 72.1,
        "statut_alerte": "Critique",
        "shannon_entropy": 1.1362,
        "divergence_score": 2.6,
        "statut_divergence": "Aligné",
        "moran_local_i": 0.5037,
        "moran_cluster": "Low-Low (Coldspot)"
      }
    },
    {
      "type": "Feature",
      "id": "12270305",
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [
            [
              -5.4446,
              35.63
            ],
            [
              -5.4214,
              35.6495
            ],
            [
              -5.5508,
              35.7112
            ],
            [
              -5.5816,
              35.6307
            ],
            [
              -5.5801,
              35.63
            ],
            [
              -5.4446,
              35.63
            ]
          ]
        ]
      },
      "properties": {
        "code": "12270305",
        "code_geo": "12270305",
        "nom": "Commune d'Anjra",
        "province": "Fahs-Anjra",
        "strate": "rural",
        "population": 17251,
        "luminosite_nocturne": 53.2,
        "densite_poi": 71.9,
        "offres_emploi_freq": 38.5,
        "indice_mobilite": 44.9,
        "temps_acces_ville_min": 38.1,
        "score_hcp_reference": 42.3,
        "description": "Commune d'Anjra (Fahs-Anjra  strate rural). Population RGPH 2024 : 17 251 hab. (croissance +0.70%/an). Entropie OSM H'=1.26 | Cluster LISA : High-High (Hotspot) | Statut : Boom non détecté.",
        "indice_activite_temps_reel": 55.9,
        "score_alerte_inegalite": 19.0,
        "statut_alerte": "Stable",
        "shannon_entropy": 1.2584,
        "divergence_score": 13.6,
        "statut_divergence": "Boom non détecté",
        "moran_local_i": 1.2574,
        "moran_cluster": "High-High (Hotspot)"
      }
    },
    {
      "type": "Feature",
      "id": "12270313",
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [
            [
              -5.5417,
              35.8372
            ],
            [
              -5.615,
              35.9
            ],
            [
              -5.4576,
              35.9
            ],
            [
              -5.4514,
              35.8676
            ],
            [
              -5.4535,
              35.8661
            ],
            [
              -5.5417,
              35.8372
            ]
          ]
        ]
      },
      "properties": {
        "code": "12270313",
        "code_geo": "12270313",
        "nom": "Commune de Ksar El Majaz",
        "province": "Fahs-Anjra",
        "strate": "rural",
        "population": 12703,
        "luminosite_nocturne": 81.2,
        "densite_poi": 79.5,
        "offres_emploi_freq": 56.9,
        "indice_mobilite": 61.9,
        "temps_acces_ville_min": 18.0,
        "score_hcp_reference": 71.1,
        "description": "Commune de Ksar El Majaz (Fahs-Anjra  strate rural). Population RGPH 2024 : 12 703 hab. (croissance +2.18%/an). Entropie OSM H'=1.32 | Cluster LISA : High-High (Hotspot) | Statut : Boom non détecté.",
        "indice_activite_temps_reel": 78.7,
        "score_alerte_inegalite": 9.0,
        "statut_alerte": "Stable",
        "shannon_entropy": 1.3219,
        "divergence_score": 7.6,
        "statut_divergence": "Boom non détecté",
        "moran_local_i": 3.9338,
        "moran_cluster": "High-High (Hotspot)"
      }
    },
    {
      "type": "Feature",
      "id": "12270501",
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [
            [
              -5.5252,
              35.7643
            ],
            [
              -5.5417,
              35.8372
            ],
            [
              -5.615,
              35.9
            ],
            [
              -5.68,
              35.9
            ],
            [
              -5.68,
              35.8068
            ],
            [
              -5.6748,
              35.7824
            ],
            [
              -5.5526,
              35.7399
            ],
            [
              -5.5252,
              35.7643
            ]
          ]
        ]
      },
      "properties": {
        "code": "12270501",
        "code_geo": "12270501",
        "nom": "Commune d'Al Bahraoyine",
        "province": "Fahs-Anjra",
        "strate": "rural",
        "population": 15491,
        "luminosite_nocturne": 94.9,
        "densite_poi": 79.7,
        "offres_emploi_freq": 63.9,
        "indice_mobilite": 53.6,
        "temps_acces_ville_min": 29.4,
        "score_hcp_reference": 73.9,
        "description": "Commune d'Al Bahraoyine (Fahs-Anjra  strate rural). Population RGPH 2024 : 15 491 hab. (croissance +6.23%/an). Entropie OSM H'=1.32 | Cluster LISA : High-High (Hotspot) | Statut : Aligné.",
        "indice_activite_temps_reel": 77.4,
        "score_alerte_inegalite": 14.7,
        "statut_alerte": "Stable",
        "shannon_entropy": 1.3199,
        "divergence_score": 3.5,
        "statut_divergence": "Aligné",
        "moran_local_i": 4.1847,
        "moran_cluster": "High-High (Hotspot)"
      }
    },
    {
      "type": "Feature",
      "id": "13310101",
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [
            [
              -5.8477,
              35.032
            ],
            [
              -5.9534,
              35.0407
            ],
            [
              -6.003,
              34.96
            ],
            [
              -5.8103,
              34.96
            ],
            [
              -5.8076,
              34.965
            ],
            [
              -5.8477,
              35.032
            ]
          ]
        ]
      },
      "properties": {
        "code": "13310101",
        "code_geo": "13310101",
        "nom": "Commune de Ksar El Kebir",
        "province": "Larache",
        "strate": "urbain",
        "population": 124701,
        "luminosite_nocturne": 39.2,
        "densite_poi": 65.0,
        "offres_emploi_freq": 49.8,
        "indice_mobilite": 66.4,
        "temps_acces_ville_min": 39.7,
        "score_hcp_reference": 41.7,
        "description": "Commune de Ksar El Kebir (Larache  strate urbain). Population RGPH 2024 : 124 701 hab. (croissance -0.15%/an). Entropie OSM H'=1.11 | Cluster LISA : High-High (Hotspot) | Statut : Boom non détecté.",
        "indice_activite_temps_reel": 52.9,
        "score_alerte_inegalite": 7.9,
        "statut_alerte": "Stable",
        "shannon_entropy": 1.1094,
        "divergence_score": 11.2,
        "statut_divergence": "Boom non détecté",
        "moran_local_i": 0.012,
        "moran_cluster": "High-High (Hotspot)"
      }
    },
    {
      "type": "Feature",
      "id": "13310103",
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [
            [
              -6.1544,
              35.2642
            ],
            [
              -6.22,
              35.2711
            ],
            [
              -6.22,
              35.1051
            ],
            [
              -6.117,
              35.1325
            ],
            [
              -6.1544,
              35.2642
            ]
          ]
        ]
      },
      "properties": {
        "code": "13310103",
        "code_geo": "13310103",
        "nom": "Commune de Larache",
        "province": "Larache",
        "strate": "urbain",
        "population": 133731,
        "luminosite_nocturne": 42.4,
        "densite_poi": 65.0,
        "offres_emploi_freq": 59.1,
        "indice_mobilite": 80.5,
        "temps_acces_ville_min": 4.0,
        "score_hcp_reference": 49.9,
        "description": "Commune de Larache (Larache  strate urbain). Population RGPH 2024 : 133 731 hab. (croissance +0.68%/an). Entropie OSM H'=1.11 | Cluster LISA : High-High (Hotspot) | Statut : Boom non détecté.",
        "indice_activite_temps_reel": 61.3,
        "score_alerte_inegalite": 5.0,
        "statut_alerte": "Stable",
        "shannon_entropy": 1.1104,
        "divergence_score": 11.4,
        "statut_divergence": "Boom non détecté",
        "moran_local_i": 0.6924,
        "moran_cluster": "High-High (Hotspot)"
      }
    },
    {
      "type": "Feature",
      "id": "13310705",
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [
            [
              -6.0131,
              35.1345
            ],
            [
              -6.0626,
              35.0011
            ],
            [
              -6.1127,
              35.1323
            ],
            [
              -6.0598,
              35.1574
            ],
            [
              -6.0131,
              35.1345
            ]
          ]
        ]
      },
      "properties": {
        "code": "13310705",
        "code_geo": "13310705",
        "nom": "Commune de Laouamra",
        "province": "Larache",
        "strate": "rural",
        "population": 48253,
        "luminosite_nocturne": 24.7,
        "densite_poi": 50.4,
        "offres_emploi_freq": 47.1,
        "indice_mobilite": 38.8,
        "temps_acces_ville_min": 34.9,
        "score_hcp_reference": 39.9,
        "description": "Commune de Laouamra (Larache  strate rural). Population RGPH 2024 : 48 253 hab. (croissance +1.74%/an). Entropie OSM H'=1.00 | Cluster LISA : High-High (Hotspot) | Statut : Boom non détecté.",
        "indice_activite_temps_reel": 47.5,
        "score_alerte_inegalite": 21.6,
        "statut_alerte": "Stable",
        "shannon_entropy": 0.9991,
        "divergence_score": 7.6,
        "statut_divergence": "Boom non détecté",
        "moran_local_i": 0.2553,
        "moran_cluster": "High-High (Hotspot)"
      }
    },
    {
      "type": "Feature",
      "id": "14050109",
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [
            [
              -5.5978,
              34.8504
            ],
            [
              -5.6119,
              34.7501
            ],
            [
              -5.5763,
              34.7347
            ],
            [
              -5.5572,
              34.7467
            ],
            [
              -5.5504,
              34.852
            ],
            [
              -5.5695,
              34.863
            ],
            [
              -5.5978,
              34.8504
            ]
          ]
        ]
      },
      "properties": {
        "code": "14050109",
        "code_geo": "14050109",
        "nom": "Commune de Ouezzane",
        "province": "Ouezzane",
        "strate": "urbain",
        "population": 57737,
        "luminosite_nocturne": 14.3,
        "densite_poi": 17.1,
        "offres_emploi_freq": 40.5,
        "indice_mobilite": 43.9,
        "temps_acces_ville_min": 100.0,
        "score_hcp_reference": 45.5,
        "description": "Commune de Ouezzane (Ouezzane  strate urbain). Population RGPH 2024 : 57 737 hab. (croissance -0.32%/an). Entropie OSM H'=1.12 | Cluster LISA : Low-Low (Coldspot) | Statut : Alerte décrochage.",
        "indice_activite_temps_reel": 28.4,
        "score_alerte_inegalite": 67.0,
        "statut_alerte": "Critique",
        "shannon_entropy": 1.1238,
        "divergence_score": -17.1,
        "statut_divergence": "Alerte décrochage",
        "moran_local_i": 0.8822,
        "moran_cluster": "Low-Low (Coldspot)"
      }
    },
    {
      "type": "Feature",
      "id": "14051317",
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [
            [
              -5.3341,
              34.8432
            ],
            [
              -5.3492,
              34.7474
            ],
            [
              -5.22,
              34.7577
            ],
            [
              -5.22,
              34.7761
            ],
            [
              -5.2709,
              34.8427
            ],
            [
              -5.3341,
              34.8432
            ]
          ]
        ]
      },
      "properties": {
        "code": "14051317",
        "code_geo": "14051317",
        "nom": "Commune de Teroual",
        "province": "Ouezzane",
        "strate": "rural",
        "population": 11673,
        "luminosite_nocturne": 8.1,
        "densite_poi": 5.7,
        "offres_emploi_freq": 16.5,
        "indice_mobilite": 35.0,
        "temps_acces_ville_min": 100.0,
        "score_hcp_reference": 43.3,
        "description": "Commune de Teroual (Ouezzane  strate rural). Population RGPH 2024 : 11 673 hab. (croissance -0.78%/an). Entropie OSM H'=1.09 | Cluster LISA : Low-Low (Coldspot) | Statut : Alerte décrochage.",
        "indice_activite_temps_reel": 20.0,
        "score_alerte_inegalite": 98.0,
        "statut_alerte": "Critique",
        "shannon_entropy": 1.092,
        "divergence_score": -23.3,
        "statut_divergence": "Alerte décrochage",
        "moran_local_i": 1.3377,
        "moran_cluster": "Low-Low (Coldspot)"
      }
    },
    {
      "type": "Feature",
      "id": "15110101",
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [
            [
              -6.08,
              35.42
            ],
            [
              -6.08,
              35.541
            ],
            [
              -5.9488,
              35.4617
            ],
            [
              -6.0289,
              35.42
            ],
            [
              -6.08,
              35.42
            ]
          ]
        ]
      },
      "properties": {
        "code": "15110101",
        "code_geo": "15110101",
        "nom": "Commune d'Assilah",
        "province": "Tanger-Assilah",
        "strate": "urbain",
        "population": 36039,
        "luminosite_nocturne": 38.1,
        "densite_poi": 66.7,
        "offres_emploi_freq": 59.0,
        "indice_mobilite": 60.9,
        "temps_acces_ville_min": 37.4,
        "score_hcp_reference": 58.3,
        "description": "Commune d'Assilah (Tanger-Assilah  strate urbain). Population RGPH 2024 : 36 039 hab. (croissance +1.47%/an). Entropie OSM H'=1.15 | Cluster LISA : High-High (Hotspot) | Statut : Aligné.",
        "indice_activite_temps_reel": 54.6,
        "score_alerte_inegalite": 11.5,
        "statut_alerte": "Stable",
        "shannon_entropy": 1.1474,
        "divergence_score": -3.7,
        "statut_divergence": "Aligné",
        "moran_local_i": 0.2655,
        "moran_cluster": "High-High (Hotspot)"
      }
    },
    {
      "type": "Feature",
      "id": "15110103",
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [
            [
              -5.7698,
              35.7275
            ],
            [
              -5.7957,
              35.77
            ],
            [
              -5.7973,
              35.7694
            ],
            [
              -5.8395,
              35.7167
            ],
            [
              -5.8165,
              35.7037
            ],
            [
              -5.7698,
              35.7275
            ]
          ]
        ]
      },
      "properties": {
        "code": "15110103",
        "code_geo": "15110103",
        "nom": "Arrondissement de Bni Makada",
        "province": "Tanger-Assilah",
        "strate": "urbain",
        "population": 567465,
        "luminosite_nocturne": 98.0,
        "densite_poi": 65.0,
        "offres_emploi_freq": 91.8,
        "indice_mobilite": 87.8,
        "temps_acces_ville_min": 6.4,
        "score_hcp_reference": 77.7,
        "description": "Arrondissement de Bni Makada (Tanger-Assilah  strate urbain). Population RGPH 2024 : 567 465 hab. (croissance +3.92%/an). Entropie OSM H'=1.18 | Cluster LISA : High-High (Hotspot) | Statut : Aligné.",
        "indice_activite_temps_reel": 80.2,
        "score_alerte_inegalite": 5.0,
        "statut_alerte": "Stable",
        "shannon_entropy": 1.176,
        "divergence_score": 2.5,
        "statut_divergence": "Aligné",
        "moran_local_i": 5.6472,
        "moran_cluster": "High-High (Hotspot)"
      }
    },
    {
      "type": "Feature",
      "id": "15110107",
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [
            [
              -5.8994,
              35.8
            ],
            [
              -5.898,
              35.7982
            ],
            [
              -5.7973,
              35.7694
            ],
            [
              -5.7957,
              35.77
            ],
            [
              -5.777,
              35.8
            ],
            [
              -5.8994,
              35.8
            ]
          ]
        ]
      },
      "properties": {
        "code": "15110107",
        "code_geo": "15110107",
        "nom": "Arrondissement de Tanger-Médina",
        "province": "Tanger-Assilah",
        "strate": "urbain",
        "population": 343535,
        "luminosite_nocturne": 91.7,
        "densite_poi": 65.4,
        "offres_emploi_freq": 99.0,
        "indice_mobilite": 98.0,
        "temps_acces_ville_min": 6.1,
        "score_hcp_reference": 94.0,
        "description": "Arrondissement de Tanger-Médina (Tanger-Assilah  strate urbain). Population RGPH 2024 : 343 535 hab. (croissance +3.52%/an). Entropie OSM H'=1.17 | Cluster LISA : High-High (Hotspot) | Statut : Alerte décrochage.",
        "indice_activite_temps_reel": 81.9,
        "score_alerte_inegalite": 14.3,
        "statut_alerte": "Stable",
        "shannon_entropy": 1.1699,
        "divergence_score": -12.1,
        "statut_divergence": "Alerte décrochage",
        "moran_local_i": 5.9349,
        "moran_cluster": "High-High (Hotspot)"
      }
    },
    {
      "type": "Feature",
      "id": "15110109",
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [
            [
              -5.8542,
              35.7207
            ],
            [
              -5.898,
              35.7982
            ],
            [
              -5.8994,
              35.8
            ],
            [
              -5.9862,
              35.8
            ],
            [
              -5.9286,
              35.6178
            ],
            [
              -5.8542,
              35.7207
            ]
          ]
        ]
      },
      "properties": {
        "code": "15110109",
        "code_geo": "15110109",
        "nom": "Commune de Gueznaia",
        "province": "Tanger-Assilah",
        "strate": "urbain",
        "population": 88676,
        "luminosite_nocturne": 85.1,
        "densite_poi": 68.8,
        "offres_emploi_freq": 79.7,
        "indice_mobilite": 77.9,
        "temps_acces_ville_min": 15.7,
        "score_hcp_reference": 81.1,
        "description": "Commune de Gueznaia (Tanger-Assilah  strate urbain). Population RGPH 2024 : 88 676 hab. (croissance +14.15%/an). Entropie OSM H'=1.24 | Cluster LISA : High-High (Hotspot) | Statut : Aligné.",
        "indice_activite_temps_reel": 80.0,
        "score_alerte_inegalite": 5.0,
        "statut_alerte": "Stable",
        "shannon_entropy": 1.2412,
        "divergence_score": -1.1,
        "statut_divergence": "Aligné",
        "moran_local_i": 4.388,
        "moran_cluster": "High-High (Hotspot)"
      }
    },
    {
      "type": "Feature",
      "id": "15110517",
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [
            [
              -5.7772,
              35.5876
            ],
            [
              -5.68,
              35.6058
            ],
            [
              -5.68,
              35.6732
            ],
            [
              -5.6899,
              35.6929
            ],
            [
              -5.7958,
              35.6473
            ],
            [
              -5.8119,
              35.5937
            ],
            [
              -5.7772,
              35.5876
            ]
          ]
        ]
      },
      "properties": {
        "code": "15110517",
        "code_geo": "15110517",
        "nom": "Commune de Laaouama",
        "province": "Tanger-Assilah",
        "strate": "rural",
        "population": 19187,
        "luminosite_nocturne": 59.3,
        "densite_poi": 58.5,
        "offres_emploi_freq": 55.7,
        "indice_mobilite": 49.7,
        "temps_acces_ville_min": 34.3,
        "score_hcp_reference": 68.0,
        "description": "Commune de Laaouama (Tanger-Assilah  strate rural). Population RGPH 2024 : 19 187 hab. (croissance +9.12%/an). Entropie OSM H'=1.09 | Cluster LISA : High-High (Hotspot) | Statut : Aligné.",
        "indice_activite_temps_reel": 64.5,
        "score_alerte_inegalite": 20.3,
        "statut_alerte": "Stable",
        "shannon_entropy": 1.0914,
        "divergence_score": -3.5,
        "statut_divergence": "Aligné",
        "moran_local_i": 1.7208,
        "moran_cluster": "High-High (Hotspot)"
      }
    },
    {
      "type": "Feature",
      "id": "15710107",
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [
            [
              -5.05,
              35.3733
            ],
            [
              -5.1335,
              35.4309
            ],
            [
              -5.0645,
              35.5213
            ],
            [
              -5.05,
              35.5269
            ],
            [
              -5.05,
              35.3733
            ]
          ]
        ]
      },
      "properties": {
        "code": "15710107",
        "code_geo": "15710107",
        "nom": "Commune de Oued Laou",
        "province": "Tétouan",
        "strate": "urbain",
        "population": 11690,
        "luminosite_nocturne": 29.4,
        "densite_poi": 78.8,
        "offres_emploi_freq": 51.6,
        "indice_mobilite": 53.0,
        "temps_acces_ville_min": 39.8,
        "score_hcp_reference": 58.2,
        "description": "Commune de Oued Laou (Tétouan  strate urbain). Population RGPH 2024 : 11 690 hab. (croissance +1.92%/an). Entropie OSM H'=1.21 | Cluster LISA : High-High (Hotspot) | Statut : Aligné.",
        "indice_activite_temps_reel": 52.4,
        "score_alerte_inegalite": 14.2,
        "statut_alerte": "Stable",
        "shannon_entropy": 1.208,
        "divergence_score": -5.8,
        "statut_divergence": "Aligné",
        "moran_local_i": 0.2168,
        "moran_cluster": "High-High (Hotspot)"
      }
    },
    {
      "type": "Feature",
      "id": "15710111",
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [
            [
              -5.4098,
              35.62
            ],
            [
              -5.3402,
              35.62
            ],
            [
              -5.3171,
              35.5838
            ],
            [
              -5.3263,
              35.53
            ],
            [
              -5.3827,
              35.5191
            ],
            [
              -5.4098,
              35.62
            ]
          ]
        ]
      },
      "properties": {
        "code": "15710111",
        "code_geo": "15710111",
        "nom": "Commune de Tétouan",
        "province": "Tétouan",
        "strate": "urbain",
        "population": 422757,
        "luminosite_nocturne": 76.6,
        "densite_poi": 77.1,
        "offres_emploi_freq": 76.7,
        "indice_mobilite": 87.9,
        "temps_acces_ville_min": 4.0,
        "score_hcp_reference": 56.9,
        "description": "Commune de Tétouan (Tétouan  strate urbain). Population RGPH 2024 : 422 757 hab. (croissance +1.05%/an). Entropie OSM H'=1.21 | Cluster LISA : High-High (Hotspot) | Statut : Boom non détecté.",
        "indice_activite_temps_reel": 75.4,
        "score_alerte_inegalite": 5.0,
        "statut_alerte": "Stable",
        "shannon_entropy": 1.2081,
        "divergence_score": 18.5,
        "statut_divergence": "Boom non détecté",
        "moran_local_i": 2.6275,
        "moran_cluster": "High-High (Hotspot)"
      }
    },
    {
      "type": "Feature",
      "id": "15710519",
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [
            [
              -5.2533,
              35.4332
            ],
            [
              -5.2427,
              35.51
            ],
            [
              -5.3162,
              35.5204
            ],
            [
              -5.3176,
              35.4296
            ],
            [
              -5.2533,
              35.4332
            ]
          ]
        ]
      },
      "properties": {
        "code": "15710519",
        "code_geo": "15710519",
        "nom": "Commune de Oulad Ali Mansour",
        "province": "Tétouan",
        "strate": "rural",
        "population": 4683,
        "luminosite_nocturne": 14.3,
        "densite_poi": 65.9,
        "offres_emploi_freq": 15.7,
        "indice_mobilite": 23.6,
        "temps_acces_ville_min": 34.7,
        "score_hcp_reference": 18.6,
        "description": "Commune de Oulad Ali Mansour (Tétouan  strate rural). Population RGPH 2024 : 4 683 hab. (croissance -1.24%/an). Entropie OSM H'=1.05 | Cluster LISA : High-High (Hotspot) | Statut : Boom non détecté.",
        "indice_activite_temps_reel": 40.5,
        "score_alerte_inegalite": 27.9,
        "statut_alerte": "Stable",
        "shannon_entropy": 1.0527,
        "divergence_score": 21.9,
        "statut_divergence": "Boom non détecté",
        "moran_local_i": 0.0609,
        "moran_cluster": "High-High (Hotspot)"
      }
    },
    {
      "type": "Feature",
      "id": "15730101",
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [
            [
              -5.27,
              35.91
            ],
            [
              -5.3303,
              35.91
            ],
            [
              -5.4154,
              35.8405
            ],
            [
              -5.4119,
              35.8316
            ],
            [
              -5.27,
              35.7873
            ],
            [
              -5.27,
              35.91
            ]
          ]
        ]
      },
      "properties": {
        "code": "15730101",
        "code_geo": "15730101",
        "nom": "Commune de Fnideq",
        "province": "M'diq-Fnideq",
        "strate": "urbain",
        "population": 77250,
        "luminosite_nocturne": 50.0,
        "densite_poi": 67.8,
        "offres_emploi_freq": 54.1,
        "indice_mobilite": 68.9,
        "temps_acces_ville_min": 20.1,
        "score_hcp_reference": 44.0,
        "description": "Commune de Fnideq (M'diq-Fnideq  strate urbain). Population RGPH 2024 : 77 250 hab. (croissance -0.02%/an). Entropie OSM H'=1.17 | Cluster LISA : High-High (Hotspot) | Statut : Boom non détecté.",
        "indice_activite_temps_reel": 59.3,
        "score_alerte_inegalite": 5.0,
        "statut_alerte": "Stable",
        "shannon_entropy": 1.1682,
        "divergence_score": 15.3,
        "statut_divergence": "Boom non détecté",
        "moran_local_i": 1.6733,
        "moran_cluster": "High-High (Hotspot)"
      }
    },
    {
      "type": "Feature",
      "id": "15730103",
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [
            [
              -5.27,
              35.6783
            ],
            [
              -5.27,
              35.62
            ],
            [
              -5.3402,
              35.62
            ],
            [
              -5.3454,
              35.6281
            ],
            [
              -5.27,
              35.6783
            ]
          ]
        ]
      },
      "properties": {
        "code": "15730103",
        "code_geo": "15730103",
        "nom": "Commune de Martil",
        "province": "M'diq-Fnideq",
        "strate": "urbain",
        "population": 95896,
        "luminosite_nocturne": 57.0,
        "densite_poi": 68.0,
        "offres_emploi_freq": 86.0,
        "indice_mobilite": 78.2,
        "temps_acces_ville_min": 14.4,
        "score_hcp_reference": 84.4,
        "description": "Commune de Martil (M'diq-Fnideq  strate urbain). Population RGPH 2024 : 95 896 hab. (croissance +4.07%/an). Entropie OSM H'=1.17 | Cluster LISA : High-High (Hotspot) | Statut : Alerte décrochage.",
        "indice_activite_temps_reel": 69.1,
        "score_alerte_inegalite": 19.4,
        "statut_alerte": "Stable",
        "shannon_entropy": 1.1747,
        "divergence_score": -15.3,
        "statut_divergence": "Alerte décrochage",
        "moran_local_i": 2.2343,
        "moran_cluster": "High-High (Hotspot)"
      }
    },
    {
      "type": "Feature",
      "id": "15730105",
      "geometry": {
        "type": "Polygon",
        "coordinates": [
          [
            [
              -5.27,
              35.6783
            ],
            [
              -5.3454,
              35.6281
            ],
            [
              -5.4143,
              35.6543
            ],
            [
              -5.4063,
              35.7068
            ],
            [
              -5.27,
              35.775
            ],
            [
              -5.27,
              35.6783
            ]
          ]
        ]
      },
      "properties": {
        "code": "15730105",
        "code_geo": "15730105",
        "nom": "Commune de M'diq",
        "province": "M'diq-Fnideq",
        "strate": "urbain",
        "population": 67599,
        "luminosite_nocturne": 50.6,
        "densite_poi": 68.0,
        "offres_emploi_freq": 64.3,
        "indice_mobilite": 68.5,
        "temps_acces_ville_min": 18.4,
        "score_hcp_reference": 58.4,
        "description": "Commune de M'diq (M'diq-Fnideq  strate urbain). Population RGPH 2024 : 67 599 hab. (croissance +1.86%/an). Entropie OSM H'=1.17 | Cluster LISA : High-High (Hotspot) | Statut : Aligné.",
        "indice_activite_temps_reel": 61.7,
        "score_alerte_inegalite": 5.0,
        "statut_alerte": "Stable",
        "shannon_entropy": 1.172,
        "divergence_score": 3.3,
        "statut_divergence": "Aligné",
        "moran_local_i": 2.2385,
        "moran_cluster": "High-High (Hotspot)"
      }
    }
  ]
};
