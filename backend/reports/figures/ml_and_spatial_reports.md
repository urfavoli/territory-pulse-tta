# Rapports ML, Validation Spatiale & Économétrie — TerritoryPulse TTA (149 Communes)

**Reproductibilité :** `RANDOM_SEED = 42` | **Forêt :** 200 arbres | **LISA :** 999 permutations Monte-Carlo + BH FDR

## 1. Double Validation Croisée : KFold Standard vs GroupKFold Spatial (`code_prov`)

| Strate | n | KFold R² | KFold RMSE | KFold MAE | GroupKFold Spatial (folds) | Spatial R² | Spatial RMSE | Spatial MAE |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Urbain** | 20 | 0.8251 | 5.86 | 3.673 | 7 prov. | **0.7086** | 7.564 | 5.559 |
| **Rural** | 129 | 0.9656 | 2.358 | 1.62 | 8 prov. | **0.817** | 5.441 | 4.397 |
| **Global TTA** | 149 | 0.9599 | 3.07 | 1.896 | 8 prov. | **0.8583** | 5.772 | 4.553 |

## 2. Permutation Feature Importance (Urbain vs Rural)

| Variable | Perm. Urbain (ΔR² ± σ) | Perm. Rural (ΔR² ± σ) | MDI Urbain | MDI Rural |
| :--- | :---: | :---: | :---: | :---: |
| `luminosite_nocturne` | 0.7573 ± 0.1622 | 0.1744 ± 0.0262 | 0.5987 | 0.1821 |
| `densite_poi` | 0.0024 ± 0.0009 | 0.0850 ± 0.0072 | 0.0095 | 0.0596 |
| `offres_emploi_freq` | 0.1153 ± 0.0356 | 0.0157 ± 0.0014 | 0.2083 | 0.0270 |
| `indice_mobilite` | 0.0735 ± 0.0190 | 0.0219 ± 0.0026 | 0.1296 | 0.0223 |
| `temps_acces_ville_min` | 0.0256 ± 0.0066 | 0.8645 ± 0.1050 | 0.0539 | 0.7089 |

## 3. Étude d'Ablation (Modèle Complet vs Sans OSM vs Sans VIIRS)

| Scénario | Features | Global KFold R² | Global KFold RMSE | Spatial GroupKFold R² | Spatial GroupKFold RMSE |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Modèle complet (5 signaux)** | 5 | 0.9599 | 3.07 | **0.8583** | 5.772 |
| **Sans OSM (sans densite_poi)** | 4 | 0.951 | 3.393 | **0.8707** | 5.512 |
| **Sans VIIRS (sans luminosite_nocturne)** | 4 | 0.942 | 3.693 | **0.8457** | 6.021 |

## 4. Top 10 Communes Prioritaires pour l'Investissement Public (`indice_levier_investissement`)

| Rang | Code | Commune | Province | Strate | Levier (/100) | Divergence (Δ) | Entropie H' | Cluster LISA |
| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- |
| 1 | `15110505` | Commune de Sebt Azzinate | Tanger-Assilah | rural | **96.0** | -18.30 | 0.78 | Non significatif |
| 2 | `14051317` | Commune de Teroual | Ouezzane | rural | **82.0** | -23.20 | 1.10 | Low-Low (Coldspot) |
| 3 | `14051309` | Commune d'Ounnana | Ouezzane | rural | **80.7** | -22.80 | 1.10 | Low-Low (Coldspot) |
| 4 | `10511303` | Commune d'Ait Youssef Ou Ali | Al Hoceima | rural | **75.9** | -22.30 | 1.17 | Low-Low (Coldspot) |
| 5 | `14051313` | Commune de Sidi Bousber | Ouezzane | rural | **75.4** | -21.00 | 1.09 | Low-Low (Coldspot) |
| 6 | `14050707` | Commune de Mzefroune | Ouezzane | rural | **75.0** | -20.60 | 1.07 | Low-Low (Coldspot) |
| 7 | `14051303` | Commune de Lamjaara | Ouezzane | rural | **74.3** | -20.90 | 1.11 | Low-Low (Coldspot) |
| 8 | `14050715` | Commune de Sidi Redouane | Ouezzane | rural | **72.6** | -20.30 | 1.10 | Low-Low (Coldspot) |
| 9 | `10511115` | Commune d'Izemmouren | Al Hoceima | rural | **71.1** | -20.50 | 1.15 | Non significatif |
| 10 | `15730103` | Commune de Martil | M'diq-Fnideq | urbain | **70.1** | -15.30 | 1.17 | High-High (Hotspot) |

## 5. Répartition LISA (Moran Local, k=6, 999 permutations, p < 0.05)

- **Communes significatives après correction FDR (Benjamini-Hochberg, q < 0.05) :** 57 / 149
- **Outliers structurels IsolationForest (contamination=10%) :** 15 / 149

| Cluster LISA | Effectif | Activité Moy. | Attractivité HCP Moy. | Moran I Moy. | p-value Moy. |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Non significatif** | 72 | 39.0792 | 34.6944 | 0.1867 | 0.1865 |
| **Low-Low (Coldspot)** | 48 | 24.3458 | 32.4854 | 0.8954 | 0.0159 |
| **High-High (Hotspot)** | 28 | 61.7036 | 58.5 | 2.3926 | 0.0066 |
| **High-Low (Pôle Isolé)** | 1 | 40.5 | 55.0 | -0.1059 | 0.007 |