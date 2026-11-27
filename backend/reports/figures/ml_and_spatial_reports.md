# Rapports ML & Économétrie Spatiale — TerritoryPulse TTA (149 Communes)

## 1. Validation Croisée K-Fold (RandomForestRegressor Stratifié)

| Strate | Échantillons (n) | Folds | R² (OOF) | RMSE | MAE |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Urbain** | 20 | 5 | **0.8281** | 5.809 | 3.531 |
| **Rural** | 129 | 5 | **0.9711** | 2.163 | 1.512 |
| **Global Régional** | 149 | 5 | **0.9635** | 2.929 | 1.783 |

## 2. Feature Importances Stratifiées (Urbain vs Rural)

| Feature | Importance Urbain | Importance Rural | Écart (Urbain - Rural) |
| :--- | :---: | :---: | :---: |
| `luminosite_nocturne` | 0.5753 | 0.1783 | +0.3970 |
| `densite_poi` | 0.0378 | 0.0618 | -0.0240 |
| `offres_emploi_freq` | 0.1725 | 0.0281 | +0.1444 |
| `indice_mobilite` | 0.1487 | 0.0247 | +0.1240 |
| `temps_acces_ville_min` | 0.0657 | 0.7071 | -0.6414 |

## 3. Divergence Temps Réel vs HCP (Top 5 Boom & Top 5 Décrochage)

### Top 5 Boom Non Détecté (+Δ)
| Code | Commune | Province | Strate | HCP | Temps Réel | Divergence (Δ) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| `15710519` | Commune de Oulad Ali Mansour | Tétouan | rural | 18.6 | 40.5 | **+21.90** |
| `15710111` | Commune de Tétouan | Tétouan | urbain | 56.9 | 75.4 | **+18.50** |
| `15710305` | Commune de Bghaghza | Tétouan | rural | 25.7 | 43.5 | **+17.80** |
| `10510727` | Commune de Zarkt | Al Hoceima | rural | 20.0 | 37.5 | **+17.50** |
| `10510305` | Commune de Bni Gmil Maksouline | Al Hoceima | rural | 15.8 | 33.1 | **+17.30** |

### Top 5 Alerte Décrochage (-Δ)
| Code | Commune | Province | Strate | HCP | Temps Réel | Divergence (Δ) |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: |
| `14051317` | Commune de Teroual | Ouezzane | rural | 43.3 | 20.0 | **-23.30** |
| `14051309` | Commune d'Ounnana | Ouezzane | rural | 41.9 | 19.1 | **-22.80** |
| `10511303` | Commune d'Ait Youssef Ou Ali | Al Hoceima | rural | 51.0 | 28.7 | **-22.30** |
| `14051313` | Commune de Sidi Bousber | Ouezzane | rural | 40.1 | 19.0 | **-21.10** |
| `14051303` | Commune de Lamjaara | Ouezzane | rural | 40.0 | 19.1 | **-20.90** |

## 4. Répartition des Clusters Spatiaux de Moran (LISA)

| Cluster Moran | Effectif (communes) | Activité Moy. | Score HCP Moy. | Moran I Moy. |
| :--- | :---: | :---: | :---: | :---: |
| **Low-Low (Coldspot)** | 75 | 26.471 | 30.328 | 0.669 |
| **High-High (Hotspot)** | 65 | 52.594 | 48.698 | 1.14 |
| **Low-High (Commune Pont)** | 7 | 36.157 | 28.829 | -0.037 |
| **High-Low** | 2 | 46.4 | 54.15 | -0.311 |