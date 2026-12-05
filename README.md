# TerritoryPulse TTA — Datathon Data-Territoires 2026

**Système Décisionnel d'Évaluation Haute Fréquence, d'Économétrie Spatiale & de Priorisation d'Investissement Public**  
*Région Tanger-Tétouan-Al Hoceima (TTA) — 149 Communes Officielles (`code_geo` à 8 chiffres) & 8 Provinces — Soumission du 4 décembre 2026*

---

## 1. Objectif & Problématique Territoriale

**TerritoryPulse TTA** détecte les signaux de divergence entre la dynamique économique haute fréquence des territoires et la référence démographique décennale du Haut-Commissariat au Plan (HCP), tout en neutralisant le **« Biais de la Moyenne »** entre :
1. **L'Axe Atlantique & Détroit (20 communes urbaines) :** pôles métropolitains, portuaires et industriels (Tanger-Assilah, M'diq-Fnideq, Tétouan, Larache, Al Hoceima).
2. **L'Arrière-pays Rifain & Pré-Rifain (129 communes rurales) :** communes soumises à un enclavement topographique fort (Chefchaouen, Ouezzane, Al Hoceima rural, Tétouan intérieur).

Le système produit :
- Un diagnostic stratifié Urbain/Rural avec intervalles d'incertitude `[pred_p10, pred_p90]` (200 arbres `RandomForestRegressor`).
- Une cartographie économétrique LISA rigoureuse (`moran_pvalue` Monte-Carlo 999 permutations + correction FDR Benjamini-Hochberg).
- Un score opérationnel de priorisation des investissements publics : `indice_levier_investissement` (0–100).
- Une **démo autonome hors-ligne zéro-dépendance** (`demo_offline.html`) ouvrable directement dans tout navigateur.

---

## 2. Structure du Projet

```text
nexora/
├── demo_offline.html                              # Démo HTML/SVG/JS 100% autonome (zéro serveur, zéro npm)
├── README.md                                      # Documentation méthodologique et reproductibilité
└── backend/
    ├── build_master_dataset.py                    # Pipeline ETL, LISA Monte-Carlo/FDR, incertitude & dictionnaire
    ├── ml_engine.py                               # Double RF stratifié, KFold vs GroupKFold, ablation & 3 SVGs
    ├── seed_data.py                               # Chargement SQLite (territory_pulse.db)
    ├── main.py                                    # API FastAPI (/territories, /metrics, /simulate, /kpis, /refresh-schedule)
    ├── territory_pulse.db                         # Base SQLite locale (149 communes)
    ├── data/
    │   ├── raw_hcp/                               # Sources brutes immuables (RGPH 2014-2024 .xlsx & note .docx)
    │   ├── osm_poi_tta.csv                        # Extraction brute OpenStreetMap Overpass (8 provinces, Nov 2026)
    │   ├── processed/
    │   │   ├── tta_master_dataset.csv             # Dataset maître nettoyé (149 communes, clé code_geo)
    │   │   └── tta_master_dataset.geojson         # Polygones Voronoi WGS84 enrichis
    │   ├── tta_master_dataset.csv                 # Copie synchronisée rétrocompatible
    │   ├── territories.geojson                    # Copie synchronisée rétrocompatible
    │   └── DATA_DICTIONARY.md                     # Dictionnaire officiel auto-généré (61 colonnes)
    └── reports/figures/
        ├── ml_and_spatial_reports.json            # Synthèse complète ML, ablation, LISA et Top 10 priorité
        ├── ml_and_spatial_reports.md              # Rapport Markdown d'audit
        ├── fig1_feature_importance_ablation.svg   # Permutation importance + étude d'ablation
        ├── fig2_divergence_uncertainty.svg        # Divergence Δ avec intervalles [p10, p90] et seuil 1.5*RMSE
        └── fig3_lisa_clusters_map.svg             # Carte choroplèthe LISA (p < 0.05 & FDR)
```

---

## 3. Exécution en 3 Commandes Exactes (Environnement Hors-Ligne Strict)

Aucune installation (`pip install`, `npm install`, `pnpm install`) n'est requise. Depuis la racine `nexora/` :

```powershell
# 1. Construire le dataset maître (149 communes), le GeoJSON et DATA_DICTIONARY.md
backend\.venv\Scripts\python.exe backend\build_master_dataset.py

# 2. Entraîner les modèles stratifiés (KFold & GroupKFold spatial), exporter rapports, 3 SVGs et demo_offline.html
backend\.venv\Scripts\python.exe backend\ml_engine.py

# 3. Régénérer la base SQLite locale backend/territory_pulse.db
backend\.venv\Scripts\python.exe backend\seed_data.py
```

*(Optionnel)* Lancer l'API FastAPI locale :
```powershell
backend\.venv\Scripts\uvicorn.exe --app-dir backend main:app --host 127.0.0.1 --port 8000
```
Ou ouvrir directement **`demo_offline.html`** dans n'importe quel navigateur sans serveur.

---

## 4. Reproductibilité (`RANDOM_SEED = 42`) & Résultats Clés

- **Graine déterministe globale (`seed = 42`)** fixée sur : `numpy.random`, `RandomForestRegressor` (200 arbres, strates `urbain` n=20 et `rural` n=129), `KFold(n_splits=5, shuffle=True, random_state=42)`, `GroupKFold` spatial par `code_prov`, `permutation_importance(n_repeats=20, random_state=42)`, `IsolationForest(random_state=42, contamination=0.10)` et les `999` permutations Monte-Carlo LISA (`np.random.default_rng(42)`).
- **Double validation croisée :**
  - **KFold (5 plis) :** Global $R^2 = 0.9599$ (`RMSE = 3.07`) | Urbain $R^2 = 0.8251$ (`RMSE = 5.86`) | Rural $R^2 = 0.9656$ (`RMSE = 2.358`).
  - **GroupKFold Spatial (`code_prov`, 8 blocs) :** Global $R^2 = 0.8583$ (`RMSE = 5.772`) | Urbain $R^2 = 0.7086$ (`RMSE = 7.564`, 7 provinces) | Rural $R^2 = 0.8170$ (`RMSE = 5.441`, 8 provinces).
- **Qualification stricte de divergence :** une commune n'est classée en `Signal de divergence positive à vérifier` (32 communes) ou `Signal de divergence négative à vérifier` (29 communes) que si $|\Delta| > 1.5 \times \text{RMSE}_{\text{strate}}$ **et** si `indice_attractivite_hcp` est hors de `[pred_p10, pred_p90]`. Les 88 autres communes sont `Aligné (dans l'intervalle d'incertitude)`.
- **LISA ($k=6$ normalisé en ligne, $p < 0.05$ + correction FDR Benjamini-Hochberg) :** 48 `Low-Low (Coldspot)`, 28 `High-High (Hotspot)`, 1 `High-Low (Pôle Isolé)`, 72 `Non significatif` (dont 57 communes confirmées après FDR $q < 0.05$).

---

## 5. Licences & Limites Méthodologiques

### Licences des Données
- **RGPH 2014 & 2024 (HCP) :** Open Data Haut-Commissariat au Plan du Royaume du Maroc (`backend/data/raw_hcp/`).
- **OpenStreetMap (Overpass API, Nov 2026) :** Open Database License (**ODbL 1.0**), © contributeurs OpenStreetMap.
- **Calibration VIIRS Black Marble :** NASA Earthdata Open.
- **Code & Méthodologie TerritoryPulse TTA :** CC-BY-4.0 / MIT.

### Limites Méthodologiques Explicites
1. **Nature associative du simulateur (`POST /api/simulate`) :** le Random Forest capture des corrélations non linéaires observées entre signaux ; les scénarios simulés constituent une **analyse de sensibilité exploratoire** et **non une estimation d'impact causal** (aucune identification contrefactuelle ou quasi-expérimentale).
2. **Granularité provinciale des POI OSM :** `osm_poi_tta.csv` est agrégé par province puis désagrégé par commune via des poids démographiques et corridor ; l'étude d'ablation confirme que la validation spatiale `GroupKFold` pénalise les signaux à composante provinciale.
3. **Maillage cartographique Voronoi :** les polygones GeoJSON sont des cellules de Voronoi bornées sur l'emprise provinciale à partir de centroïdes géodésiques (à des fins de visualisation décisionnelle hors-ligne) et ne remplacent pas les limites administratives cadastrales officielles.
4. **Proxys haute fréquence :** `luminosite_nocturne` et `offres_emploi_freq` sont des proxys calibrés sur la structure territoriale TTA ; le endpoint `GET /api/refresh-schedule` documente le protocole de branchement sur flux mensuels/hebdomadaires en production.
