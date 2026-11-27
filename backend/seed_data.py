"""
seed_data.py
Peuple la base SQLite locale (backend/territory_pulse.db) avec les 149 communes officielles
de la région Tanger-Tétouan-Al Hoceima issues de backend/data/tta_master_dataset.csv
et backend/data/territories.geojson.
"""

import json
import os
import sqlite3
from pathlib import Path

import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = str(BASE_DIR / "territory_pulse.db")
MASTER_CSV_PATH = DATA_DIR / "tta_master_dataset.csv"
GEOJSON_PATH = DATA_DIR / "territories.geojson"


def init_db(db_path: str = DB_PATH) -> None:
    """Initialise le schéma SQLite et insère les 149 communes du dataset maître."""
    if not MASTER_CSV_PATH.exists() or not GEOJSON_PATH.exists():
        from build_master_dataset import build_master_dataset
        build_master_dataset()

    df = pd.read_csv(MASTER_CSV_PATH, dtype={"code_geo": str, "code_prov": str})
    with open(GEOJSON_PATH, "r", encoding="utf-8") as f:
        geojson_fc = json.load(f)

    geom_by_code = {
        feat["id"]: json.dumps(feat["geometry"])
        for feat in geojson_fc.get("features", [])
    }

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("DROP TABLE IF EXISTS territories;")
    cursor.execute("""
    CREATE TABLE territories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        code TEXT UNIQUE NOT NULL,
        code_geo TEXT NOT NULL,
        code_prov TEXT NOT NULL,
        nom TEXT NOT NULL,
        province TEXT NOT NULL,
        strate TEXT NOT NULL,
        population INTEGER NOT NULL,
        menages_2024 INTEGER NOT NULL,
        accroissement_pop REAL NOT NULL,
        luminosite_nocturne REAL NOT NULL,
        densite_poi REAL NOT NULL,
        offres_emploi_freq REAL NOT NULL,
        indice_mobilite REAL NOT NULL,
        temps_acces_ville_min REAL NOT NULL,
        score_hcp_reference REAL NOT NULL,
        indice_activite_temps_reel REAL NOT NULL,
        score_alerte_inegalite REAL NOT NULL,
        statut_alerte TEXT NOT NULL,
        shannon_entropy REAL NOT NULL,
        divergence_score REAL NOT NULL,
        statut_divergence TEXT NOT NULL,
        moran_local_i REAL NOT NULL,
        moran_cluster TEXT NOT NULL,
        longitude REAL NOT NULL,
        latitude REAL NOT NULL,
        description TEXT,
        geometry_json TEXT NOT NULL
    );
    """)

    rows_to_insert = []
    for _, r in df.iterrows():
        code = str(r["code_geo"])
        geom_json = geom_by_code.get(code)
        if not geom_json:
            raise KeyError(f"Géométrie GeoJSON manquante pour la commune {code}")
        rows_to_insert.append((
            code,
            code,
            str(r["code_prov"]),
            str(r["nom"]),
            str(r["province"]),
            str(r["strate"]),
            int(r["pop_2024"]),
            int(r["menages_2024"]),
            float(r["accroissement_pop"]),
            float(r["luminosite_nocturne"]),
            float(r["densite_poi"]),
            float(r["offres_emploi_freq"]),
            float(r["indice_mobilite"]),
            float(r["temps_acces_ville_min"]),
            float(r["score_hcp_reference"]),
            float(r["indice_activite_temps_reel"]),
            float(r["score_alerte_inegalite"]),
            str(r["statut_alerte"]),
            float(r["shannon_entropy"]),
            float(r["divergence_score"]),
            str(r["statut_divergence"]),
            float(r["moran_local_i"]),
            str(r["moran_cluster"]),
            float(r["longitude"]),
            float(r["latitude"]),
            str(r["description"]),
            geom_json,
        ))

    cursor.executemany("""
    INSERT INTO territories (
        code, code_geo, code_prov, nom, province, strate,
        population, menages_2024, accroissement_pop,
        luminosite_nocturne, densite_poi, offres_emploi_freq,
        indice_mobilite, temps_acces_ville_min, score_hcp_reference,
        indice_activite_temps_reel, score_alerte_inegalite, statut_alerte,
        shannon_entropy, divergence_score, statut_divergence,
        moran_local_i, moran_cluster, longitude, latitude,
        description, geometry_json
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
    """, rows_to_insert)

    conn.commit()
    conn.close()

    print(f"[OK] Database initialisee : {db_path} ({len(rows_to_insert)} communes)")


if __name__ == "__main__":
    init_db()
