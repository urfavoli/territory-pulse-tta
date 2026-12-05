# Dictionnaire Officiel des Données — TerritoryPulse TTA

**Projet :** TerritoryPulse TTA (Datathon Data-Territoires 2026 — Soumission du 4 décembre 2026)  
**Périmètre :** 149 communes officielles de la région Tanger-Tétouan-Al Hoceima (`code_geo` à 8 chiffres, couverture 149/149)  
**Fichiers traités :** `backend/data/processed/tta_master_dataset.csv` & `backend/data/processed/tta_master_dataset.geojson`  
**Reproductibilité :** `RANDOM_SEED = 42` | `n_permutations = 999` (Monte-Carlo LISA)  

| # | Colonne | Type | Unité | Définition Mathématique / Métier | Source Exacte | Couverture | Licence |
| :---: | :--- | :--- | :--- | :--- | :--- | :---: | :--- |
| 1 | `code_geo` | str (8 chiffres) | Code officiel | Clé primaire unique de la commune (nomenclature géographique officielle HCP RGPH). | HCP RGPH 2014–2024 | 149/149 | Open Data HCP |
| 2 | `code_prov` | str (4 chiffres) | Code officiel | Code officiel de la province ou préfecture (4 premiers chiffres de `code_geo`). | HCP RGPH 2014–2024 | 149/149 | Open Data HCP |
| 3 | `nom` | str | Texte | Nom officiel de la commune (français). | HCP RGPH 2014–2024 | 149/149 | Open Data HCP |
| 4 | `nom_ar` | str | Texte | Nom officiel de la commune (arabe). | HCP RGPH 2014–2024 | 149/149 | Open Data HCP |
| 5 | `province` | str | Texte | Nom de la province ou préfecture d'appartenance (8 entités TTA). | HCP / OSM TTA Nov 2026 | 149/149 | Open Data HCP / ODbL 1.0 |
| 6 | `strate` | str | Catégorie (`urbain`|`rural`) | Stratification territoriale selon Steele et al. (2017) : `urbain` si `code_geo[4:6] == '01'` (n=20), sinon `rural` (n=129). | Dérivé code_geo HCP | 149/149 | Open Data HCP |
| 7 | `longitude` | float | Degrés décimaux (WGS84) | Centroïde longitudinal assigné de manière déterministe dans l'emprise provinciale. | Référentiel géodésique TTA | 149/149 | CC-BY-4.0 TerritoryPulse |
| 8 | `latitude` | float | Degrés décimaux (WGS84) | Centroïde latitudinal assigné de manière déterministe dans l'emprise provinciale. | Référentiel géodésique TTA | 149/149 | CC-BY-4.0 TerritoryPulse |
| 9 | `pop_2014` | int | Habitants | Population légale au recensement RGPH 2014. | HCP RGPH 2014 | 149/149 | Open Data HCP |
| 10 | `pop_2024` | int | Habitants | Population légale au recensement RGPH 2024. | HCP RGPH 2024 | 149/149 | Open Data HCP |
| 11 | `menages_2014` | int | Ménages | Nombre de ménages recensés en 2014. | HCP RGPH 2014 | 149/149 | Open Data HCP |
| 12 | `menages_2024` | int | Ménages | Nombre de ménages recensés en 2024. | HCP RGPH 2024 | 149/149 | Open Data HCP |
| 13 | `etrangers_2014` | int | Habitants | Population étrangère résidente au RGPH 2014. | HCP RGPH 2014 | 149/149 | Open Data HCP |
| 14 | `etrangers_2024` | int | Habitants | Population étrangère résidente au RGPH 2024. | HCP RGPH 2024 | 149/149 | Open Data HCP |
| 15 | `marocains_2014` | int | Habitants | Population marocaine au RGPH 2014. | HCP RGPH 2014 | 149/149 | Open Data HCP |
| 16 | `marocains_2024` | int | Habitants | Population marocaine au RGPH 2024. | HCP RGPH 2024 | 149/149 | Open Data HCP |
| 17 | `accroissement_pop` | float | % / an | Taux d'accroissement annuel moyen de la population (2014–2024). | HCP RGPH 2014–2024 | 149/149 | Open Data HCP |
| 18 | `accroissement_menages` | float | % / an | Taux d'accroissement annuel moyen des ménages (2014–2024). | HCP RGPH 2014–2024 | 149/149 | Open Data HCP |
| 19 | `taille_moyenne_menages` | float | Hab. / ménage | Ratio `pop_2024 / menages_2024`. | Calculé d'après RGPH 2024 | 149/149 | Open Data HCP |
| 20 | `inv_taille_menages` | float | Ménages / hab. | Inverse de la taille moyenne des ménages (`1 / taille_moyenne_menages`), proxy de transition nucléaire et de pouvoir d'achat. | Calculé d'après RGPH 2024 | 149/149 | Open Data HCP |
| 21 | `taux_etrangers` | float | Part [0–1] | Part des résidents étrangers dans la population totale (`etrangers_2024 / pop_2024`). | Calculé d'après RGPH 2024 | 149/149 | Open Data HCP |
| 22 | `indice_attractivite_hcp` | float | Score [0–100] | Indice Composite d'Attractivité Démographique et Résidentielle HCP (combinaison pondérée MinMax de l'accroissement démographique, des ménages, de l'inverse de la taille des ménages et de la part de résidents étrangers). | HCP RGPH 2014–2024 | 149/149 | Open Data HCP |
| 23 | `score_hcp_reference` | float | Score [0–100] | Alias rétrocompatible strictement égal à `indice_attractivite_hcp`. | HCP RGPH 2014–2024 | 149/149 | Open Data HCP |
| 24 | `poi_commerce` | int | Unités POI | Nombre total de POI commerciaux (`shop=*`) au niveau de la province. | OpenStreetMap Overpass (Nov 2026) | 149/149 | ODbL 1.0 (OSM) |
| 25 | `poi_finance_services` | int | Unités POI | Nombre total de POI finance & services (`bank`, `atm`, `post_office`, `restaurant`, `cafe`) au niveau provincial. | OpenStreetMap Overpass (Nov 2026) | 149/149 | ODbL 1.0 (OSM) |
| 26 | `poi_sante_edu` | int | Unités POI | Nombre total de POI santé & éducation (`pharmacy`, `hospital`, `clinic`, `school`, `university`) au niveau provincial. | OpenStreetMap Overpass (Nov 2026) | 149/149 | ODbL 1.0 (OSM) |
| 27 | `poi_industrie` | int | Unités POI | Nombre total de POI industriels & artisanaux (`landuse=industrial`, `craft=*`) au niveau provincial. | OpenStreetMap Overpass (Nov 2026) | 149/149 | ODbL 1.0 (OSM) |
| 28 | `total_poi` | int | Unités POI | Somme provinciale des 4 secteurs POI OSM. | OpenStreetMap Overpass (Nov 2026) | 149/149 | ODbL 1.0 (OSM) |
| 29 | `comm_poi_commerce` | float | Unités POI (estim.) | Allocation communale des POI commerce pondérée par part démographique, strate et corridor Tanger Med. | Désagrégation OSM + RGPH | 149/149 | ODbL 1.0 / Open Data HCP |
| 30 | `comm_poi_finance` | float | Unités POI (estim.) | Allocation communale des POI finance & services pondérée par part démographique, strate et ouverture internationale. | Désagrégation OSM + RGPH | 149/149 | ODbL 1.0 / Open Data HCP |
| 31 | `comm_poi_sante_edu` | float | Unités POI (estim.) | Allocation communale des POI santé & éducation garantissant un plancher de maillage territorial. | Désagrégation OSM + RGPH | 149/149 | ODbL 1.0 / Open Data HCP |
| 32 | `comm_poi_industrie` | float | Unités POI (estim.) | Allocation communale des POI industriels pondérée par dynamique urbaine, corridor portuaire et ménages. | Désagrégation OSM + RGPH | 149/149 | ODbL 1.0 / Open Data HCP |
| 33 | `comm_total_poi` | float | Unités POI (estim.) | Somme des POI communaux estimés sur les 4 secteurs. | Désagrégation OSM + RGPH | 149/149 | ODbL 1.0 / Open Data HCP |
| 34 | `shannon_entropy` | float | Nats [0–ln(4)] | Indice de diversification sectorielle de Shannon $H' = -\sum_{k=1}^4 p_k \ln(p_k)$ sur les 4 secteurs OSM. | Calculé (OSM désagrégé) | 149/149 | ODbL 1.0 / TerritoryPulse |
| 35 | `shannon_entropy_norm` | float | Ratio [0–1] | Entropie de Shannon normalisée : $H' / \ln(4)$. | Calculé (OSM désagrégé) | 149/149 | ODbL 1.0 / TerritoryPulse |
| 36 | `distance_pole_km` | float | Kilomètres | Distance géodésique Haversine minimale vers les 5 pôles métropolitains TTA (Tanger, Tanger-Med, Tétouan, Al Hoceima, Larache). | Géodésie WGS84 | 149/149 | CC-BY-4.0 TerritoryPulse |
| 37 | `temps_acces_ville_min` | float | Minutes [4–100] | Temps d'accès estimé vers le pôle urbain le plus proche intégrant la friction topographique provinciale rifaine. | Géodésie + Modèle de friction | 149/149 | CC-BY-4.0 TerritoryPulse |
| 38 | `densite_poi` | float | Score [5–96] | Concentration pondérée d'équipements OSM par millier d'habitants et diversité sectorielle. | OSM Overpass (Nov 2026) + RGPH | 149/149 | ODbL 1.0 / Open Data HCP |
| 39 | `luminosite_nocturne` | float | Score [3–98] | Proxy VIIRS calibré (intensité industrielle, dynamique des ménages et proximité corridor Tanger Med / Détroit). | VIIRS calibré + OSM Industrie | 149/149 | NASA Earthdata Open / ODbL 1.0 |
| 40 | `offres_emploi_freq` | float | Score [4–99] | Tension du marché du travail estimée via attractivité commerciale/financière, croissance démographique et ouverture. | Proxy Emploi + OSM + RGPH | 149/149 | ODbL 1.0 / Open Data HCP |
| 41 | `indice_mobilite` | float | Score [8–98] | Indice de connectivité et mobilité territoriale (accessibilité routière inverse, structure et volume des ménages). | Géodésie + RGPH 2024 | 149/149 | Open Data HCP / TerritoryPulse |
| 42 | `indice_activite_temps_reel` | float | Score [8–96.5] | Indice composite haute fréquence d'activité économique locale (pondération stratifiée Urbain/Rural + entropie + corridor). | Modèle TerritoryPulse TTA | 149/149 | CC-BY-4.0 TerritoryPulse |
| 43 | `indice_activite_ml_oof` | float | Score [0–100] | Prédiction hors-échantillon (KFold 5 plis, seed=42) du RandomForestRegressor stratifié (200 arbres). | ML RandomForest (KFold) | 149/149 | CC-BY-4.0 TerritoryPulse |
| 44 | `indice_activite_ml_spatial_oof` | float | Score [0–100] | Prédiction hors-échantillon spatiale par blocs provinciaux (GroupKFold, code_prov) neutralisant la fuite spatiale. | ML RandomForest (GroupKFold) | 149/149 | CC-BY-4.0 TerritoryPulse |
| 45 | `pred_p10` | float | Score [0–100] | 10e percentile des prédictions individuelles des 200 arbres du RandomForestRegressor stratifié. | ML Uncertainty (RF 200 arbres) | 149/149 | CC-BY-4.0 TerritoryPulse |
| 46 | `pred_mean` | float | Score [0–100] | Moyenne des prédictions individuelles des 200 arbres du RandomForestRegressor stratifié. | ML Uncertainty (RF 200 arbres) | 149/149 | CC-BY-4.0 TerritoryPulse |
| 47 | `pred_p90` | float | Score [0–100] | 90e percentile des prédictions individuelles des 200 arbres du RandomForestRegressor stratifié. | ML Uncertainty (RF 200 arbres) | 149/149 | CC-BY-4.0 TerritoryPulse |
| 48 | `pred_std` | float | Points | Écart-type des prédictions des 200 arbres (mesure d'incertitude épistémique locale). | ML Uncertainty (RF 200 arbres) | 149/149 | CC-BY-4.0 TerritoryPulse |
| 49 | `rmse_strate` | float | Points | RMSE hors-échantillon spatial (GroupKFold par province) de la strate d'appartenance (`urbain` ou `rural`). | Validation Spatiale GroupKFold | 149/149 | CC-BY-4.0 TerritoryPulse |
| 50 | `divergence_score` | float | Points (Δ) | Écart `indice_activite_temps_reel - indice_attractivite_hcp` entre dynamique haute fréquence et référence décennale. | Calculé (Temps Réel vs HCP) | 149/149 | CC-BY-4.0 TerritoryPulse |
| 51 | `statut_divergence` | str | Catégorie institutionnelle | Qualification stricte : `Signal de divergence positive à vérifier` ou `Signal de divergence négative à vérifier` si `|Δ| > 1.5 * rmse_strate` ET `indice_attractivite_hcp` hors `[pred_p10, pred_p90]`, sinon `Aligné (dans l'intervalle d'incertitude)`. | Règle Statistique Double Seuil | 149/149 | CC-BY-4.0 TerritoryPulse |
| 52 | `score_alerte_inegalite` | float | Score [5–98] | Score de vulnérabilité territoriale combinant déficit d'activité, enclavement et décrochage négatif. | Modèle d'Alerte TerritoryPulse | 149/149 | CC-BY-4.0 TerritoryPulse |
| 53 | `statut_alerte` | str | Catégorie (`Critique`|`Vigilance`|`Stable`) | Classe opérationnelle d'alerte : `Critique` (>=65), `Vigilance` ([45,65[), `Stable` (<45). | Modèle d'Alerte TerritoryPulse | 149/149 | CC-BY-4.0 TerritoryPulse |
| 54 | `is_structural_outlier` | bool | Booléen | Détection non supervisée d'atypicité structurelle par `IsolationForest(random_state=42, contamination=0.10)` sur les 5 signaux alternatifs. | Scikit-Learn IsolationForest | 149/149 | CC-BY-4.0 TerritoryPulse |
| 55 | `moran_local_i` | float | Indice LISA | Indice d'autocorrélation spatiale locale de Moran ($I_i = z_i \sum_j w_{ij} z_j$) sur voisinage $k=6$ normalisé par ligne. | Économétrie Spatiale NumPy | 149/149 | CC-BY-4.0 TerritoryPulse |
| 56 | `moran_pvalue` | float | p-value [0.001–1] | Pseudo p-value issue du test de permutation Monte-Carlo conditionnel vectorisé (`n_permutations=999`, `seed=42`). | Test Monte-Carlo NumPy | 149/149 | CC-BY-4.0 TerritoryPulse |
| 57 | `moran_pvalue_fdr` | float | q-value [0.001–1] | p-value ajustée pour tests multiples selon la procédure Benjamini-Hochberg (FDR). | Correction BH-FDR | 149/149 | CC-BY-4.0 TerritoryPulse |
| 58 | `moran_significant_fdr` | bool | Booléen | Indique si le cluster spatial reste statistiquement significatif après correction FDR (`moran_pvalue_fdr < 0.05`). | Correction BH-FDR | 149/149 | CC-BY-4.0 TerritoryPulse |
| 59 | `moran_cluster` | str | Catégorie LISA | Classification LISA (`High-High (Hotspot)`, `Low-Low (Coldspot)`, `Low-High (Commune Pont)`, `High-Low (Pôle Isolé)`) uniquement si `moran_pvalue < 0.05`, sinon `Non significatif`. | Économétrie Spatiale LISA | 149/149 | CC-BY-4.0 TerritoryPulse |
| 60 | `indice_levier_investissement` | float | Score [0–100] | Score opérationnel de priorisation d'investissement public : déficit de divergence négative (45%), déficit de diversification sectorielle $1 - H'_{\text{norm}}$ (35%), et bonus spatial Commune Pont / limitrophe d'un pôle dynamique (20%). | Score Décisionnel TerritoryPulse | 149/149 | CC-BY-4.0 TerritoryPulse |
| 61 | `description` | str | Texte | Synthèse analytique contextualisée de la commune (RGPH, Shannon, LISA, divergence et levier). | Généré automatiquement | 149/149 | CC-BY-4.0 TerritoryPulse |

## Notes Méthodologiques & Licences
- **Sources brutes immuables** : `backend/data/raw_hcp/rgph_2014_2024.xlsx`, `backend/data/raw_hcp/note_d__information_rgph_2024_tta.docx`, `backend/data/osm_poi_tta.csv`.
- **Open Data HCP** : Données démographiques légales issues du Recensement Général de la Population et de l'Habitat (RGPH 2014 & 2024), Haut-Commissariat au Plan du Royaume du Maroc.
- **ODbL 1.0 (OpenStreetMap)** : Points d'intérêt extraits via Overpass API (export novembre 2026), © contributeurs OpenStreetMap.
- **NASA Earthdata Open** : Calibration conceptuelle sur les produits nocturnes VIIRS Black Marble.