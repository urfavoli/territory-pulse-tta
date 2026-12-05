"""
main.py
FastAPI API pour TerritoryPulse TTA - Datathon Data-Territoires 2026.
Fournit les endpoints territoriaux (149 communes), les métriques ML/spatiales,
le flux GeoJSON, le simulateur associatif avec incertitude [p10, p90] et le
protocole de rafraîchissement quasi temps réel.
100% Offline-First avec SQLite local et Scikit-Learn.
"""

import json
import os
import sys
import sqlite3
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from seed_data import DB_PATH, init_db
from ml_engine import ml_engine, FEATURE_COLS

app = FastAPI(
    title="TerritoryPulse TTA - API Décisionnelle",
    description=(
        "Système d'évaluation haute fréquence, d'économétrie spatiale (LISA + FDR) "
        "et de priorisation d'investissement territorial (149 communes TTA)"
    ),
    version="2.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db_connection():
    if not os.path.exists(DB_PATH):
        init_db(DB_PATH)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


@app.on_event("startup")
def startup_event():
    """Initialise la base SQLite si nécessaire."""
    if not os.path.exists(DB_PATH):
        init_db(DB_PATH)


class SimulationInput(BaseModel):
    territory_code: str = Field(..., example="11510501")
    variations: Dict[str, float] = Field(
        default_factory=dict,
        example={"luminosite_nocturne": -30.0, "offres_emploi_freq": -25.0},
    )


def _normalize_row(row: sqlite3.Row) -> Dict[str, Any]:
    d = dict(row)
    d["is_structural_outlier"] = bool(d.get("is_structural_outlier", 0))
    d["moran_significant_fdr"] = bool(d.get("moran_significant_fdr", 0))
    return d


@app.get("/")
def read_root():
    return {
        "project": "TerritoryPulse TTA",
        "region": "Tanger-Tétouan-Al Hoceima",
        "communes": 149,
        "status": "online (offline-ready)",
        "models": "Double Random Forest Stratifié (200 arbres, seed=42)",
        "endpoints": [
            "/api/territories",
            "/api/metrics",
            "/api/simulate",
            "/api/kpis",
            "/api/refresh-schedule",
        ],
    }


@app.get("/api/territories")
def get_territories(
    province: Optional[str] = Query(None, description="Filtrer par province"),
    strate: Optional[str] = Query(None, description="Filtrer par strate: 'urbain' ou 'rural'"),
):
    """
    Retourne les 149 communes avec géométries GeoJSON, métriques d'incertitude [pred_p10, pred_p90],
    inférence LISA (moran_pvalue, moran_pvalue_fdr), outliers structurels (IsolationForest)
    et indice de priorisation d'investissement public (indice_levier_investissement).
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    query = "SELECT * FROM territories WHERE 1=1"
    params: List[Any] = []
    if province:
        query += " AND province = ?"
        params.append(province)
    if strate:
        query += " AND strate = ?"
        params.append(strate.lower())

    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    features = []
    territories_list = []
    total_activite = 0.0
    total_alerte = 0.0
    scores_urban = []
    scores_rural = []
    max_pole_score = 0.0
    max_pole_nom = "Pôle Tanger-Tétouan"

    for r in rows:
        row_dict = _normalize_row(r)
        geom = json.loads(row_dict.pop("geometry_json"))

        ml_scores = ml_engine.predict_territory(row_dict)
        row_dict["pred_p10"] = float(row_dict.get("pred_p10", ml_scores["pred_p10"]))
        row_dict["pred_mean"] = float(row_dict.get("pred_mean", ml_scores["pred_mean"]))
        row_dict["pred_p90"] = float(row_dict.get("pred_p90", ml_scores["pred_p90"]))
        row_dict["pred_std"] = float(row_dict.get("pred_std", ml_scores["pred_std"]))

        act = float(row_dict["indice_activite_temps_reel"])
        total_activite += act
        total_alerte += float(row_dict["score_alerte_inegalite"])

        if act > max_pole_score:
            max_pole_score = act
            max_pole_nom = row_dict["nom"]

        if row_dict["strate"] == "urbain":
            scores_urban.append(act)
        else:
            scores_rural.append(act)

        territories_list.append(row_dict)
        features.append({
            "type": "Feature",
            "id": row_dict["code"],
            "geometry": geom,
            "properties": row_dict,
        })

    n = max(1, len(territories_list))
    moyenne_regionale = round(total_activite / n, 1)
    moyenne_alerte = round(total_alerte / n, 1)
    moy_urbain = round(sum(scores_urban) / max(1, len(scores_urban)), 1)
    moy_rural = round(sum(scores_rural) / max(1, len(scores_rural)), 1)
    ecart_fracture = round(moy_urbain - moy_rural, 1)

    metrics = ml_engine.get_model_metrics()

    return {
        "meta": {
            "total_territoires": len(territories_list),
            "moyenne_activite_regionale": moyenne_regionale,
            "moyenne_alerte_regionale": moyenne_alerte,
            "moyenne_urbain": moy_urbain,
            "moyenne_rural": moy_rural,
            "fracture_territoriale_pts": ecart_fracture,
            "pole_leader_nom": max_pole_nom,
            "pole_leader_score": round(max_pole_score, 1),
            "avertissement_biais_moyenne": (
                f"Attention: La moyenne régionale globale ({moyenne_regionale} pts) masque une fracture de "
                f"{ecart_fracture} points entre les communes urbaines littorales ({moy_urbain} pts) "
                f"et l'arrière-pays rural rifain ({moy_rural} pts)."
            ),
            "model_metrics": {
                "global": metrics.get("global", {}),
                "urbain": {k: v for k, v in metrics.get("urbain", {}).items() if k not in {"feature_importances", "permutation_importances"}},
                "rural": {k: v for k, v in metrics.get("rural", {}).items() if k not in {"feature_importances", "permutation_importances"}},
            },
        },
        "geojson": {
            "type": "FeatureCollection",
            "features": features,
        },
        "territories": territories_list,
    }


@app.get("/api/metrics")
def get_metrics():
    """
    Retourne les performances complètes KFold vs GroupKFold spatial,
    l'étude d'ablation, la permutation importance, la synthèse LISA (p-value, FDR)
    et le Top 10 des communes prioritaires selon indice_levier_investissement.
    """
    metrics = ml_engine.get_model_metrics()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT code, code_geo, nom, province, strate,
               indice_attractivite_hcp, score_hcp_reference,
               indice_activite_temps_reel, pred_p10, pred_p90,
               divergence_score, statut_divergence, is_structural_outlier,
               shannon_entropy, moran_local_i, moran_pvalue, moran_pvalue_fdr,
               moran_significant_fdr, moran_cluster, indice_levier_investissement
        FROM territories
    """)
    rows = [_normalize_row(r) for r in cursor.fetchall()]
    conn.close()

    top_pos = sorted(rows, key=lambda x: x["divergence_score"], reverse=True)[:5]
    top_neg = sorted(rows, key=lambda x: x["divergence_score"])[:5]
    top_levier = sorted(rows, key=lambda x: x["indice_levier_investissement"], reverse=True)[:10]
    avg_shannon = round(sum(r["shannon_entropy"] for r in rows) / max(1, len(rows)), 4)

    return {
        "model_metrics": metrics,
        "spatial_econometrics": {
            "mean_shannon_entropy": avg_shannon,
            "moran_clusters": metrics.get("moran_clusters", {}),
            "moran_fdr_significant_count": metrics.get("moran_fdr_significant_count", 0),
            "divergence_statuts": metrics.get("divergence_statuts", {}),
            "top_divergence_positive": top_pos,
            "top_divergence_negative": top_neg,
            "top_10_levier_investissement": top_levier,
        },
    }


@app.post("/api/simulate")
def simulate_economic_shock(payload: SimulationInput):
    """
    Simulation de sensibilité associative sur une commune.
    Inclut explicitement l'avertissement méthodologique et l'intervalle [pred_p10, pred_p90] simulé.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT * FROM territories WHERE code = ? OR code_geo = ? OR nom = ?",
        (payload.territory_code, payload.territory_code, payload.territory_code),
    )
    row = cursor.fetchone()
    conn.close()

    if not row:
        raise HTTPException(
            status_code=404,
            detail=f"Territoire introuvable avec l'identifiant '{payload.territory_code}'",
        )

    territory_dict = _normalize_row(row)
    territory_dict.pop("geometry_json", None)

    return ml_engine.simulate_shock(territory_dict, payload.variations)


@app.get("/api/kpis")
def get_kpis():
    """Retourne la synthèse macro exécutive sur les 149 communes TTA."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM territories")
    rows = [_normalize_row(r) for r in cursor.fetchall()]
    conn.close()

    for d in rows:
        d.pop("geometry_json", None)

    top_vulnerables = sorted(rows, key=lambda x: x["score_alerte_inegalite"], reverse=True)[:5]
    top_dynamiques = sorted(rows, key=lambda x: x["indice_activite_temps_reel"], reverse=True)[:5]
    top_pos = sorted(rows, key=lambda x: x["divergence_score"], reverse=True)[:5]
    top_neg = sorted(rows, key=lambda x: x["divergence_score"])[:5]
    top_levier = sorted(rows, key=lambda x: x["indice_levier_investissement"], reverse=True)[:5]

    return {
        "nb_territoires": len(rows),
        "model_metrics": ml_engine.get_model_metrics(),
        "zones_critiques": [
            {
                "code": t["code"],
                "nom": t["nom"],
                "province": t["province"],
                "score_alerte": t["score_alerte_inegalite"],
                "temps_acces": t["temps_acces_ville_min"],
                "moran_cluster": t["moran_cluster"],
                "moran_pvalue": t["moran_pvalue"],
                "moran_pvalue_fdr": t["moran_pvalue_fdr"],
                "indice_levier_investissement": t["indice_levier_investissement"],
            }
            for t in top_vulnerables
        ],
        "poles_moteurs": [
            {
                "code": t["code"],
                "nom": t["nom"],
                "province": t["province"],
                "indice_activite": t["indice_activite_temps_reel"],
                "pred_p10": t["pred_p10"],
                "pred_p90": t["pred_p90"],
                "shannon_entropy": t["shannon_entropy"],
            }
            for t in top_dynamiques
        ],
        "top_priorites_investissement": [
            {
                "code": t["code"],
                "nom": t["nom"],
                "province": t["province"],
                "indice_levier_investissement": t["indice_levier_investissement"],
                "divergence_score": t["divergence_score"],
                "shannon_entropy": t["shannon_entropy"],
                "moran_cluster": t["moran_cluster"],
            }
            for t in top_levier
        ],
        "top_divergence_positive": [
            {"code": t["code"], "nom": t["nom"], "province": t["province"], "divergence_score": t["divergence_score"], "statut_divergence": t["statut_divergence"]}
            for t in top_pos
        ],
        "top_divergence_negative": [
            {"code": t["code"], "nom": t["nom"], "province": t["province"], "divergence_score": t["divergence_score"], "statut_divergence": t["statut_divergence"]}
            for t in top_neg
        ],
    }


@app.get("/api/refresh-schedule")
def get_refresh_schedule():
    """
    Retourne le protocole opérationnel de mise à jour quasi temps réel des sources
    de TerritoryPulse TTA.
    """
    return {
        "architecture": "Pipeline Hybride Multi-Fréquence (Offline-First avec synchronisation planifiée)",
        "primary_key": "code_geo (8 chiffres HCP)",
        "sources": [
            {
                "source": "VIIRS NASA Black Marble (VNP46A3)",
                "frequence": "Mensuelle",
                "cron_indicatif": "0 3 5 * *",
                "variable_cible": "luminosite_nocturne",
                "licence": "NASA Earthdata Open",
                "latence_operationnelle": "J+5 fin de mois",
            },
            {
                "source": "OpenStreetMap Overpass API",
                "frequence": "Trimestrielle",
                "cron_indicatif": "0 2 1 */3 *",
                "variable_cible": "densite_poi, shannon_entropy",
                "licence": "ODbL 1.0",
                "latence_operationnelle": "Trimestre glissant",
            },
            {
                "source": "Offres d'emploi (Anapec & portails régionaux)",
                "frequence": "Hebdomadaire",
                "cron_indicatif": "0 4 * * 1",
                "variable_cible": "offres_emploi_freq",
                "licence": "Données publiques / agrégation statistique",
                "latence_operationnelle": "7 jours",
            },
            {
                "source": "RGPH Haut-Commissariat au Plan (HCP)",
                "frequence": "Décennale",
                "cron_indicatif": "Référentiel structurel (2014 / 2024 / 2034)",
                "variable_cible": "indice_attractivite_hcp (socle démographique)",
                "licence": "Open Data HCP",
                "latence_operationnelle": "Recensement décennal",
            },
        ],
    }
