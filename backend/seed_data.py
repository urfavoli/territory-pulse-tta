"""
seed_data.py
Génération du dataset réaliste et des polygones GeoJSON pour le Datathon Data-Territoires 2026.
Région : Tanger-Tétouan-Al Hoceima (8 provinces, 20 territoires représentatifs).
Features inspirées de Steele et al. (2017) : proxy VIIRS, OSM, flux haute fréquence, enclavement.
"""

import json
import os
import sqlite3
from typing import Dict, List, Any

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(BASE_DIR, "territory_pulse.db")
GEOJSON_PATH = os.path.join(DATA_DIR, "territories.geojson")

os.makedirs(DATA_DIR, exist_ok=True)

# 20 territoires représentatifs des 8 provinces de Tanger-Tétouan-Al Hoceima
TERRITORIES_RAW = [
    # 1. Tanger-Assilah
    {
        "code": "TTA-TNG-01",
        "nom": "Tanger-Médina & Baie",
        "province": "Tanger-Assilah",
        "strate": "urbain",
        "population": 680000,
        "luminosite_nocturne": 64.5,
        "densite_poi": 46.8,
        "offres_emploi_freq": 98.4,
        "indice_mobilite": 94.2,
        "temps_acces_ville_min": 0,
        "score_hcp_reference": 76.5,
        "description": "Hyper-centre métropolitain, tertiaire supérieur, tourisme d'affaires et services financiers.",
        "bbox": [-5.85, 35.74, -5.76, 35.81]
    },
    {
        "code": "TTA-TNG-02",
        "nom": "Gzenaya & TFZ Hub",
        "province": "Tanger-Assilah",
        "strate": "urbain",
        "population": 145000,
        "luminosite_nocturne": 56.2,
        "densite_poi": 28.4,
        "offres_emploi_freq": 92.1,
        "indice_mobilite": 89.0,
        "temps_acces_ville_min": 15,
        "score_hcp_reference": 71.0,
        "description": "Tanger Free Zone, pôle industriel aéronautique, équipementiers automobiles et logistique aéroportuaire.",
        "bbox": [-5.95, 35.68, -5.87, 35.74]
    },
    {
        "code": "TTA-TNG-03",
        "nom": "Assilah Littoral",
        "province": "Tanger-Assilah",
        "strate": "urbain",
        "population": 42000,
        "luminosite_nocturne": 32.4,
        "densite_poi": 19.5,
        "offres_emploi_freq": 34.0,
        "indice_mobilite": 61.2,
        "temps_acces_ville_min": 35,
        "score_hcp_reference": 58.2,
        "description": "Pôle culturel, tourisme balnéaire estival, économie artisanale et pêche côtière.",
        "bbox": [-6.07, 35.43, -5.99, 35.49]
    },

    # 2. Fahs-Anjra
    {
        "code": "TTA-FAH-01",
        "nom": "Ksar El Majaz (Tanger Med)",
        "province": "Fahs-Anjra",
        "strate": "urbain",
        "population": 28000,
        "luminosite_nocturne": 68.0,
        "densite_poi": 26.2,
        "offres_emploi_freq": 86.5,
        "indice_mobilite": 96.5,
        "temps_acces_ville_min": 28,
        "score_hcp_reference": 69.4,
        "description": "Port mondial Tanger Med 1 & 2, TC3, hub de transbordement maritime n°1 en Méditerranée.",
        "bbox": [-5.56, 35.85, -5.48, 35.91]
    },
    {
        "code": "TTA-FAH-02",
        "nom": "Anjra Rural & Relief",
        "province": "Fahs-Anjra",
        "strate": "rural",
        "population": 36000,
        "luminosite_nocturne": 9.8,
        "densite_poi": 5.4,
        "offres_emploi_freq": 14.2,
        "indice_mobilite": 42.0,
        "temps_acces_ville_min": 52,
        "score_hcp_reference": 43.8,
        "description": "Territoire de transition rifaine, contraste immédiat à 12 km de la super-infrastructure portuaire.",
        "bbox": [-5.62, 35.73, -5.52, 35.81]
    },

    # 3. M'diq-Fnideq
    {
        "code": "TTA-MDF-01",
        "nom": "Fnideq Frontière",
        "province": "M'diq-Fnideq",
        "strate": "urbain",
        "population": 78000,
        "luminosite_nocturne": 41.5,
        "densite_poi": 22.8,
        "offres_emploi_freq": 39.5,
        "indice_mobilite": 68.4,
        "temps_acces_ville_min": 30,
        "score_hcp_reference": 54.0,
        "description": "Reconversion post-contrebande, zone d'activité économique de Fnideq, commerce frontalier.",
        "bbox": [-5.40, 35.81, -5.31, 35.87]
    },
    {
        "code": "TTA-MDF-02",
        "nom": "M'diq Marina & Martil",
        "province": "M'diq-Fnideq",
        "strate": "urbain",
        "population": 125000,
        "luminosite_nocturne": 48.0,
        "densite_poi": 32.1,
        "offres_emploi_freq": 47.8,
        "indice_mobilite": 74.0,
        "temps_acces_ville_min": 18,
        "score_hcp_reference": 63.5,
        "description": "Pôle balnéaire Tamuda Bay, université Abdelmalek Essaâdi, services et tourisme résidentiel.",
        "bbox": [-5.35, 35.61, -5.26, 35.71]
    },

    # 4. Tétouan
    {
        "code": "TTA-TET-01",
        "nom": "Tétouan Agglomération",
        "province": "Tétouan",
        "strate": "urbain",
        "population": 395000,
        "luminosite_nocturne": 52.8,
        "densite_poi": 38.6,
        "offres_emploi_freq": 65.2,
        "indice_mobilite": 81.3,
        "temps_acces_ville_min": 5,
        "score_hcp_reference": 68.8,
        "description": "Capitale historique et culturelle de la colombe blanche, administration, négoce et éducation.",
        "bbox": [-5.42, 35.53, -5.32, 35.61]
    },
    {
        "code": "TTA-TET-02",
        "nom": "Oued Laou Côtier",
        "province": "Tétouan",
        "strate": "rural",
        "population": 31000,
        "luminosite_nocturne": 14.5,
        "densite_poi": 8.7,
        "offres_emploi_freq": 16.5,
        "indice_mobilite": 46.2,
        "temps_acces_ville_min": 65,
        "score_hcp_reference": 45.2,
        "description": "Estuaire et côte rocheuse, forte saisonnalité estivale, vulnérabilité hivernale et pêche artisanale.",
        "bbox": [-5.16, 35.40, -5.04, 35.48]
    },
    {
        "code": "TTA-TET-03",
        "nom": "Zinat & Bassin Martil Rural",
        "province": "Tétouan",
        "strate": "rural",
        "population": 29000,
        "luminosite_nocturne": 8.4,
        "densite_poi": 4.9,
        "offres_emploi_freq": 11.0,
        "indice_mobilite": 38.5,
        "temps_acces_ville_min": 48,
        "score_hcp_reference": 42.0,
        "description": "Contreforts du Rif, polyculture vivrière, élevage caprin et habitat dispersé.",
        "bbox": [-5.49, 35.43, -5.38, 35.51]
    },

    # 5. Larache
    {
        "code": "TTA-LAR-01",
        "nom": "Larache Ville & Port",
        "province": "Larache",
        "strate": "urbain",
        "population": 132000,
        "luminosite_nocturne": 44.0,
        "densite_poi": 25.4,
        "offres_emploi_freq": 48.0,
        "indice_mobilite": 70.5,
        "temps_acces_ville_min": 10,
        "score_hcp_reference": 61.2,
        "description": "Port de pêche atlantique, conserveries, patrimoine historique de Lixus et services.",
        "bbox": [-6.21, 35.15, -6.11, 35.22]
    },
    {
        "code": "TTA-LAR-02",
        "nom": "Ksar El Kébir",
        "province": "Larache",
        "strate": "urbain",
        "population": 128000,
        "luminosite_nocturne": 39.2,
        "densite_poi": 23.0,
        "offres_emploi_freq": 42.1,
        "indice_mobilite": 67.0,
        "temps_acces_ville_min": 12,
        "score_hcp_reference": 57.5,
        "description": "Pôle commercial agricole historique du bassin Loukkos, agro-industrie et marché hebdomadaire géant.",
        "bbox": [-5.96, 34.96, -5.86, 35.05]
    },
    {
        "code": "TTA-LAR-03",
        "nom": "Laouamra & Loukkos Rural",
        "province": "Larache",
        "strate": "rural",
        "population": 52000,
        "luminosite_nocturne": 16.8,
        "densite_poi": 8.2,
        "offres_emploi_freq": 22.4,
        "indice_mobilite": 54.0,
        "temps_acces_ville_min": 42,
        "score_hcp_reference": 47.0,
        "description": "Périmètre irrigué de haute productivité (fruits rouges, avocat), main-d'œuvre agricole saisonnière.",
        "bbox": [-6.12, 35.03, -6.00, 35.13]
    },

    # 6. Chefchaouen
    {
        "code": "TTA-CHF-01",
        "nom": "Chefchaouen Ville",
        "province": "Chefchaouen",
        "strate": "urbain",
        "population": 46000,
        "luminosite_nocturne": 31.0,
        "densite_poi": 24.5,
        "offres_emploi_freq": 31.2,
        "indice_mobilite": 52.0,
        "temps_acces_ville_min": 25,
        "score_hcp_reference": 53.4,
        "description": "Perle bleue du Rif, pôle touristique international éco-responsable, artisanat textile et cuir.",
        "bbox": [-5.31, 35.14, -5.22, 35.20]
    },
    {
        "code": "TTA-CHF-02",
        "nom": "Bab Taza & Haut Rif",
        "province": "Chefchaouen",
        "strate": "rural",
        "population": 48000,
        "luminosite_nocturne": 4.2,
        "densite_poi": 2.5,
        "offres_emploi_freq": 4.1,
        "indice_mobilite": 23.5,
        "temps_acces_ville_min": 95,
        "score_hcp_reference": 34.2,
        "description": "Haute montagne accidentée, relief extrême, vulnérabilité climatique hivernale, déficit routier.",
        "bbox": [-5.26, 35.00, -5.13, 35.10]
    },
    {
        "code": "TTA-CHF-03",
        "nom": "El Jebha & Côte Isolée",
        "province": "Chefchaouen",
        "strate": "rural",
        "population": 34000,
        "luminosite_nocturne": 8.1,
        "densite_poi": 4.2,
        "offres_emploi_freq": 7.8,
        "indice_mobilite": 29.0,
        "temps_acces_ville_min": 115,
        "score_hcp_reference": 36.8,
        "description": "Falaises maritimes rifaines, port artisanal enclavé, accès terrestre difficile par la rocade méditerranéenne.",
        "bbox": [-4.72, 35.16, -4.61, 35.25]
    },

    # 7. Ouezzane
    {
        "code": "TTA-OUE-01",
        "nom": "Ouezzane Ville",
        "province": "Ouezzane",
        "strate": "urbain",
        "population": 62000,
        "luminosite_nocturne": 30.5,
        "densite_poi": 18.2,
        "offres_emploi_freq": 28.0,
        "indice_mobilite": 53.2,
        "temps_acces_ville_min": 20,
        "score_hcp_reference": 52.8,
        "description": "Cité spirituelle (Dar Dmana), centre d'oléiculture, filature de laine traditionnelle.",
        "bbox": [-5.62, 34.76, -5.53, 34.84]
    },
    {
        "code": "TTA-OUE-02",
        "nom": "Zoumi & Collines Pré-Rifaines",
        "province": "Ouezzane",
        "strate": "rural",
        "population": 55000,
        "luminosite_nocturne": 4.5,
        "densite_poi": 2.8,
        "offres_emploi_freq": 4.5,
        "indice_mobilite": 25.1,
        "temps_acces_ville_min": 85,
        "score_hcp_reference": 36.0,
        "description": "Collines marno-gréseuses, érosion des sols, enclavement des douars et arboriculture sèche (oliviers, figues).",
        "bbox": [-5.42, 34.74, -5.29, 34.86]
    },

    # 8. Al Hoceima
    {
        "code": "TTA-HOC-01",
        "nom": "Al Hoceima & Imzouren",
        "province": "Al Hoceima",
        "strate": "urbain",
        "population": 115000,
        "luminosite_nocturne": 42.8,
        "densite_poi": 27.0,
        "offres_emploi_freq": 44.2,
        "indice_mobilite": 66.8,
        "temps_acces_ville_min": 15,
        "score_hcp_reference": 62.0,
        "description": "Baie d'Al Hoceima, port de pêche et de commerce, plaine de Nekor, pôle de services de l'est de la région.",
        "bbox": [-3.98, 35.10, -3.83, 35.28]
    },
    {
        "code": "TTA-HOC-02",
        "nom": "Targuist & Rif Central",
        "province": "Al Hoceima",
        "strate": "rural",
        "population": 46000,
        "luminosite_nocturne": 5.8,
        "densite_poi": 3.7,
        "offres_emploi_freq": 5.8,
        "indice_mobilite": 24.0,
        "temps_acces_ville_min": 110,
        "score_hcp_reference": 35.5,
        "description": "Haut plateau du Rif central (>1000m d'altitude), carrefour montagnard très enclavé vers Ketama et Taounate.",
        "bbox": [-4.40, 34.89, -4.26, 35.01]
    }
]

def bbox_to_polygon(bbox: List[float]) -> Dict[str, Any]:
    """Convertit une bbox [min_lng, min_lat, max_lng, max_lat] en polygone GeoJSON standard."""
    min_lng, min_lat, max_lng, max_lat = bbox
    return {
        "type": "Polygon",
        "coordinates": [[
            [round(min_lng, 4), round(min_lat, 4)],
            [round(max_lng, 4), round(min_lat, 4)],
            [round(max_lng, 4), round(max_lat, 4)],
            [round(min_lng, 4), round(max_lat, 4)],
            [round(min_lng, 4), round(min_lat, 4)]
        ]]
    }

def generate_geojson(data: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Génère la FeatureCollection GeoJSON complète avec géométries et attributs."""
    features = []
    for item in data:
        geom = bbox_to_polygon(item["bbox"])
        props = {k: v for k, v in item.items() if k not in ["bbox"]}
        features.append({
            "type": "Feature",
            "id": item["code"],
            "geometry": geom,
            "properties": props
        })
    return {
        "type": "FeatureCollection",
        "features": features
    }

def init_db(db_path: str = DB_PATH) -> None:
    """Initialise le schéma SQLite et insère le dataset Territoires."""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS territories (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        code TEXT UNIQUE NOT NULL,
        nom TEXT NOT NULL,
        province TEXT NOT NULL,
        strate TEXT NOT NULL,
        population INTEGER NOT NULL,
        luminosite_nocturne REAL NOT NULL,
        densite_poi REAL NOT NULL,
        offres_emploi_freq REAL NOT NULL,
        indice_mobilite REAL NOT NULL,
        temps_acces_ville_min REAL NOT NULL,
        score_hcp_reference REAL NOT NULL,
        description TEXT,
        geometry_json TEXT NOT NULL
    );
    """)

    cursor.execute("DELETE FROM territories;")

    for item in TERRITORIES_RAW:
        geom = bbox_to_polygon(item["bbox"])
        cursor.execute("""
        INSERT INTO territories (
            code, nom, province, strate, population,
            luminosite_nocturne, densite_poi, offres_emploi_freq,
            indice_mobilite, temps_acces_ville_min, score_hcp_reference,
            description, geometry_json
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        """, (
            item["code"], item["nom"], item["province"], item["strate"], item["population"],
            item["luminosite_nocturne"], item["densite_poi"], item["offres_emploi_freq"],
            item["indice_mobilite"], item["temps_acces_ville_min"], item["score_hcp_reference"],
            item["description"], json.dumps(geom)
        ))

    conn.commit()
    conn.close()

    # Génération du GeoJSON pour usage direct frontend/offline
    fc = generate_geojson(TERRITORIES_RAW)
    with open(GEOJSON_PATH, "w", encoding="utf-8") as f:
        json.dump(fc, f, indent=2, ensure_ascii=False)

    print(f"[OK] Database initialisee : {db_path} ({len(TERRITORIES_RAW)} territoires)")
    print(f"[OK] GeoJSON genere : {GEOJSON_PATH}")

if __name__ == "__main__":
    init_db()
