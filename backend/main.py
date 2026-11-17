"""
main.py
FastAPI API pour TerritoryPulse TTA - Datathon Data-Territoires 2026.
Fournit les endpoints territoriaux, le flux GeoJSON et la simulation de chocs économiques.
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

# Support import que l'on lance depuis la racine ou depuis backend/
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from seed_data import DB_PATH, init_db
from ml_engine import ml_engine, FEATURE_COLS

app = FastAPI(
    title="TerritoryPulse TTA - API Décisionnelle",
    description="Système d'évaluation de l'activité économique et d'alerte aux inégalités territoriales (Région Tanger-Tétouan-Al Hoceima)",
    version="1.0.0"
)

# Configuration CORS pour autoriser le frontend Next.js en local (ou toute origine)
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
    territory_code: str = Field(..., example="TTA-CHF-02")
    variations: Dict[str, float] = Field(
        default_factory=dict,
        example={"luminosite_nocturne": -30.0, "offres_emploi_freq": -25.0}
    )

@app.get("/")
def read_root():
    return {
        "project": "TerritoryPulse TTA",
        "region": "Tanger-Tétouan-Al Hoceima",
        "status": "online (offline-ready)",
        "models": "Double Random Forest (Urbain/Rural)",
        "endpoints": [
            "/api/territories",
            "/api/simulate",
            "/api/kpis"
        ]
    }

@app.get("/api/territories")
def get_territories(
    province: Optional[str] = Query(None, description="Filtrer par province"),
    strate: Optional[str] = Query(None, description="Filtrer par strate: 'urbain' ou 'rural'")
):
    """
    Retourne l'ensemble des territoires avec leurs géométries GeoJSON
    et leurs scores prédits en temps réel par le double modèle ML.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    query = "SELECT * FROM territories WHERE 1=1"
    params = []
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

    for r in rows:
        row_dict = dict(r)
        geom = json.loads(row_dict.pop("geometry_json"))

        # Inférence ML temps réel
        ml_scores = ml_engine.predict_territory(row_dict)
        row_dict["indice_activite_temps_reel"] = ml_scores["indice_activite_temps_reel"]
        row_dict["score_alerte_inegalite"] = ml_scores["score_alerte_inegalite"]

        # Classification visuelle
        if row_dict["score_alerte_inegalite"] >= 65:
            statut_alerte = "Critique"
        elif row_dict["score_alerte_inegalite"] >= 45:
            statut_alerte = "Vigilance"
        else:
            statut_alerte = "Stable"
        row_dict["statut_alerte"] = statut_alerte

        total_activite += ml_scores["indice_activite_temps_reel"]
        total_alerte += ml_scores["score_alerte_inegalite"]

        if row_dict["strate"] == "urbain":
            scores_urban.append(ml_scores["indice_activite_temps_reel"])
        else:
            scores_rural.append(ml_scores["indice_activite_temps_reel"])

        territories_list.append(row_dict)

        features.append({
            "type": "Feature",
            "id": row_dict["code"],
            "geometry": geom,
            "properties": row_dict
        })

    n = max(1, len(territories_list))
    moyenne_regionale = round(total_activite / n, 1)
    moyenne_alerte = round(total_alerte / n, 1)
    moy_urbain = round(sum(scores_urban) / max(1, len(scores_urban)), 1)
    moy_rural = round(sum(scores_rural) / max(1, len(scores_rural)), 1)

    # Démonstration du Biais de la moyenne (Tanger-Med vs Rural)
    # L'écart entre pôle urbain/portuaire et arrière-pays
    ecart_fracture = round(moy_urbain - moy_rural, 1)

    geojson_collection = {
        "type": "FeatureCollection",
        "features": features
    }

    return {
        "meta": {
            "total_territoires": len(territories_list),
            "moyenne_activite_regionale": moyenne_regionale,
            "moyenne_alerte_regionale": moyenne_alerte,
            "moyenne_urbain": moy_urbain,
            "moyenne_rural": moy_rural,
            "fracture_territoriale_pts": ecart_fracture,
            "avertissement_biais_moyenne": (
                "Attention: La moyenne régionale globale masque une fracture de "
                f"{ecart_fracture} points entre le littoral urbain (Tanger/Tanger-Med) "
                "et l'arrière-pays rural rifain."
            )
        },
        "geojson": geojson_collection,
        "territories": territories_list
    }

@app.post("/api/simulate")
def simulate_economic_shock(payload: SimulationInput):
    """
    Simule un choc économique interactif sur une commune ou province.
    Recalcule immédiatement l'impact avec le moteur Scikit-Learn.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM territories WHERE code = ? OR nom = ?", (payload.territory_code, payload.territory_code))
    row = cursor.fetchone()
    conn.close()

    if not row:
        raise HTTPException(
            status_code=404,
            detail=f"Territoire introuvable avec l'identifiant '{payload.territory_code}'"
        )

    territory_dict = dict(row)
    territory_dict.pop("geometry_json", None)

    # Exécution de la simulation
    result = ml_engine.simulate_shock(territory_dict, payload.variations)
    return result

@app.get("/api/kpis")
def get_kpis():
    """
    Retourne la synthèse macro pour le tableau de bord exécutif.
    """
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

    # Top zones en alerte
    sorted_alertes = sorted(territories, key=lambda x: x["score_alerte_inegalite"], reverse=True)
    top_vulnerables = sorted_alertes[:3]

    # Top dynamiques
    sorted_dynamiques = sorted(territories, key=lambda x: x["indice_activite_temps_reel"], reverse=True)
    top_dynamiques = sorted_dynamiques[:3]

    return {
        "nb_territoires": len(territories),
        "zones_critiques": [
            {"nom": t["nom"], "province": t["province"], "score_alerte": t["score_alerte_inegalite"], "temps_acces": t["temps_acces_ville_min"]}
            for t in top_vulnerables
        ],
        "poles_moteurs": [
            {"nom": t["nom"], "province": t["province"], "indice_activite": t["indice_activite_temps_reel"]}
            for t in top_dynamiques
        ]
    }
