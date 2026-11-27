"""
main.py
FastAPI API pour TerritoryPulse TTA - Datathon Data-Territoires 2026.
Fournit les endpoints territoriaux (149 communes), les métriques ML/spatiales,
le flux GeoJSON et la simulation de chocs économiques.
100% Offline-First avec SQLite local et Scikit-Learn.
"""

import json
import os
import sys
import sqlite3
from typing import Dict, Any, List, Optional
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
    description="Système d'évaluation de l'activité économique, d'économétrie spatiale et d'alerte aux inégalités territoriales (149 communes TTA)",
    version="2.0.0",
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
    """Initialise la base SQLite si nécessaire et vérifie le moteur ML."""
    if not os.path.exists(DB_PATH):
        init_db(DB_PATH)


class SimulationInput(BaseModel):
    territory_code: str = Field(..., example="11510501")
    variations: Dict[str, float] = Field(
        default_factory=dict,
        example={"luminosite_nocturne": -30.0, "offres_emploi_freq": -25.0},
    )


@app.get("/")
def read_root():
    return {
        "project": "TerritoryPulse TTA",
        "region": "Tanger-Tétouan-Al Hoceima",
        "communes": 149,
        "status": "online (offline-ready)",
        "models": "Double Random Forest Stratifié (Urbain/Rural)",
        "endpoints": [
            "/api/territories",
            "/api/metrics",
            "/api/simulate",
            "/api/kpis",
        ],
    }


@app.get("/api/territories")
def get_territories(
    province: Optional[str] = Query(None, description="Filtrer par province"),
    strate: Optional[str] = Query(None, description="Filtrer par strate: 'urbain' ou 'rural'"),
):
    """
    Retourne l'ensemble des 149 communes avec leurs géométries GeoJSON,
    leurs scores ML temps réel et leurs métriques d'économétrie spatiale
    (Entropie de Shannon, Score de Divergence, Cluster Moran LISA).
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
        row_dict = dict(r)
        geom = json.loads(row_dict.pop("geometry_json"))

        # Inférence ML temps réel et calcul dynamique de divergence
        ml_scores = ml_engine.predict_territory(row_dict)
        row_dict["indice_activite_temps_reel"] = ml_scores["indice_activite_temps_reel"]
        row_dict["score_alerte_inegalite"] = ml_scores["score_alerte_inegalite"]
        row_dict["divergence_score"] = ml_scores["divergence_score"]
        row_dict["statut_divergence"] = ml_scores["statut_divergence"]

        if row_dict["score_alerte_inegalite"] >= 65:
            statut_alerte = "Critique"
        elif row_dict["score_alerte_inegalite"] >= 45:
            statut_alerte = "Vigilance"
        else:
            statut_alerte = "Stable"
        row_dict["statut_alerte"] = statut_alerte

        act = ml_scores["indice_activite_temps_reel"]
        total_activite += act
        total_alerte += ml_scores["score_alerte_inegalite"]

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
                "urbain": {k: v for k, v in metrics.get("urbain", {}).items() if k != "feature_importances"},
                "rural": {k: v for k, v in metrics.get("rural", {}).items() if k != "feature_importances"},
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
    Retourne les performances complètes du double modèle RandomForestRegressor (R², RMSE, MAE),
    les importances de variables stratifiées (Urbain vs Rural), et les synthèses spatiales
    (Entropie de Shannon, Divergence Temps Réel vs HCP, Clusters de Moran LISA).
    """
    metrics = ml_engine.get_model_metrics()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT code, nom, province, strate, score_hcp_reference,
               indice_activite_temps_reel, divergence_score, statut_divergence,
               shannon_entropy, moran_local_i, moran_cluster
        FROM territories
    """)
    rows = [dict(r) for r in cursor.fetchall()]
    conn.close()

    top_boom = sorted(rows, key=lambda x: x["divergence_score"], reverse=True)[:5]
    top_decrochage = sorted(rows, key=lambda x: x["divergence_score"])[:5]
    avg_shannon = round(sum(r["shannon_entropy"] for r in rows) / max(1, len(rows)), 4)

    return {
        "model_metrics": metrics,
        "spatial_econometrics": {
            "mean_shannon_entropy": avg_shannon,
            "moran_clusters": metrics.get("moran_clusters", {}),
            "divergence_statuts": metrics.get("divergence_statuts", {}),
            "top_boom_divergence": top_boom,
            "top_decrochage_divergence": top_decrochage,
        },
    }


@app.post("/api/simulate")
def simulate_economic_shock(payload: SimulationInput):
    """
    Simule un choc économique interactif sur une commune.
    Recalcule immédiatement l'impact avec le moteur Scikit-Learn et la divergence HCP.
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

    territory_dict = dict(row)
    territory_dict.pop("geometry_json", None)

    return ml_engine.simulate_shock(territory_dict, payload.variations)


@app.get("/api/kpis")
def get_kpis():
    """Retourne la synthèse macro exécutive sur les 149 communes TTA."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM territories")
    rows = cursor.fetchall()
    conn.close()

    territories = []
    for r in rows:
        d = dict(r)
        d.pop("geometry_json", None)
        scores = ml_engine.predict_territory(d)
        d.update(scores)
        territories.append(d)

    top_vulnerables = sorted(territories, key=lambda x: x["score_alerte_inegalite"], reverse=True)[:5]
    top_dynamiques = sorted(territories, key=lambda x: x["indice_activite_temps_reel"], reverse=True)[:5]
    top_boom = sorted(territories, key=lambda x: x["divergence_score"], reverse=True)[:5]
    top_decrochage = sorted(territories, key=lambda x: x["divergence_score"])[:5]

    return {
        "nb_territoires": len(territories),
        "model_metrics": ml_engine.get_model_metrics(),
        "zones_critiques": [
            {
                "code": t["code"],
                "nom": t["nom"],
                "province": t["province"],
                "score_alerte": t["score_alerte_inegalite"],
                "temps_acces": t["temps_acces_ville_min"],
                "moran_cluster": t["moran_cluster"],
            }
            for t in top_vulnerables
        ],
        "poles_moteurs": [
            {
                "code": t["code"],
                "nom": t["nom"],
                "province": t["province"],
                "indice_activite": t["indice_activite_temps_reel"],
                "shannon_entropy": t["shannon_entropy"],
            }
            for t in top_dynamiques
        ],
        "top_boom_divergence": [
            {"code": t["code"], "nom": t["nom"], "province": t["province"], "divergence_score": t["divergence_score"]}
            for t in top_boom
        ],
        "top_decrochage_divergence": [
            {"code": t["code"], "nom": t["nom"], "province": t["province"], "divergence_score": t["divergence_score"]}
            for t in top_decrochage
        ],
    }
