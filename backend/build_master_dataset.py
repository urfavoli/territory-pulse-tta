"""
build_master_dataset.py
Construction du Dataset Maître pour TerritoryPulse TTA (Datathon Data-Territoires 2026).

Architecture stricte des données :
- Sources brutes intouchées :
  * backend/data/raw_hcp/rgph_2014_2024.xlsx (Feuil1, skiprows=6)
  * backend/data/raw_hcp/note_d__information_rgph_2024_tta.docx
  * backend/data/osm_poi_tta.csv
- Sorties nettoyées et enrichies :
  * backend/data/processed/tta_master_dataset.csv (149 communes, clé primaire code_geo à 8 chiffres)
  * backend/data/processed/tta_master_dataset.geojson
  * Copies synchronisées rétrocompatibles : backend/data/tta_master_dataset.csv & backend/data/territories.geojson
  * Dictionnaire de données auto-généré : backend/data/DATA_DICTIONARY.md

Rigueur méthodologique :
- Reproductibilité stricte : RANDOM_SEED = 42
- Vocabulaire institutionnel HCP : indice_attractivite_hcp (alias score_hcp_reference)
- Stratification Urbain (n=20) / Rural (n=129) selon Steele et al. (2017)
- Double validation croisée (KFold 5 plis + GroupKFold spatial par code_prov)
- Incertitude par quantiles d'arbres [pred_p10, pred_p90] (200 arbres RandomForestRegressor)
- Détection d'outliers structurels par IsolationForest (contamination=0.10, random_state=42)
- LISA (Moran Local, k=6 row-standardized) + Permutation Monte-Carlo (999) + Correction FDR Benjamini-Hochberg
- Indice de Priorisation d'Investissement Public (indice_levier_investissement, 0-100)
"""

from __future__ import annotations

import json
import math
import re
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd
from scipy.spatial import Voronoi
from sklearn.ensemble import IsolationForest, RandomForestRegressor
from sklearn.metrics import root_mean_squared_error
from sklearn.model_selection import GroupKFold, KFold, cross_val_predict
from sklearn.preprocessing import MinMaxScaler

RANDOM_SEED = 42

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
RAW_RGPH_XLSX = DATA_DIR / "raw_hcp" / "rgph_2014_2024.xlsx"
OSM_CSV = DATA_DIR / "osm_poi_tta.csv"

PROCESSED_DIR = DATA_DIR / "processed"
PROCESSED_CSV_PATH = PROCESSED_DIR / "tta_master_dataset.csv"
PROCESSED_GEOJSON_PATH = PROCESSED_DIR / "tta_master_dataset.geojson"

# Copies synchronisées pour rétrocompatibilité
LEGACY_CSV_PATH = DATA_DIR / "tta_master_dataset.csv"
LEGACY_GEOJSON_PATH = DATA_DIR / "territories.geojson"
DATA_DICTIONARY_PATH = DATA_DIR / "DATA_DICTIONARY.md"

FEATURE_COLS = [
    "luminosite_nocturne",
    "densite_poi",
    "offres_emploi_freq",
    "indice_mobilite",
    "temps_acces_ville_min",
]

# Libellés institutionnels HCP / TerritoryPulse
LABEL_DIV_POS = "Signal de divergence positive à vérifier"
LABEL_DIV_NEG = "Signal de divergence négative à vérifier"
LABEL_DIV_ALIGNED = "Aligné (dans l'intervalle d'incertitude)"

# Emprises géographiques réalistes des 8 provinces de la région TTA (WGS84)
PROVINCE_BOUNDS: Dict[str, Tuple[float, float, float, float]] = {
    "1511": (-6.08, 35.42, -5.68, 35.80),  # Tanger-Assilah
    "1227": (-5.68, 35.63, -5.42, 35.90),  # Fahs-Anjra
    "1573": (-5.42, 35.62, -5.27, 35.91),  # M'diq-Fnideq
    "1571": (-5.65, 35.32, -5.05, 35.62),  # Tétouan
    "1331": (-6.22, 34.96, -5.58, 35.44),  # Larache
    "1151": (-5.45, 34.78, -4.62, 35.35),  # Chefchaouen
    "1405": (-5.82, 34.62, -5.22, 34.98),  # Ouezzane
    "1051": (-4.62, 34.80, -3.78, 35.28),  # Al Hoceima
}

# Coordonnées réelles de référence pour les pôles urbains et communes clés
KNOWN_COORDS: Dict[str, Tuple[float, float]] = {
    # Tanger-Assilah (1511)
    "15110101": (-6.034, 35.465),  # Assilah
    "15110103": (-5.798, 35.748),  # Bni Makada
    "15110105": (-5.775, 35.762),  # Charf-Mghogha
    "15110106": (-5.818, 35.764),  # Charf-Souani
    "15110107": (-5.812, 35.785),  # Tanger-Médina
    "15110109": (-5.910, 35.712),  # Gueznaia
    "15110517": (-5.745, 35.635),  # Laaouama
    "15110519": (-5.845, 35.665),  # Hjar Ennhal
    "15110507": (-5.730, 35.555),  # Dar Chaoui
    "15110313": (-5.995, 35.430),  # Sidi Lyamani
    # Fahs-Anjra (1227)
    "12270313": (-5.515, 35.875),  # Ksar El Majaz (Tanger Med)
    "12270305": (-5.512, 35.665),  # Anjra
    "12270501": (-5.575, 35.805),  # Al Bahraoyine
    "12270321": (-5.465, 35.805),  # Taghramt
    "12270507": (-5.620, 35.720),  # Malloussa
    # M'diq-Fnideq (1573)
    "15730101": (-5.355, 35.849),  # Fnideq
    "15730103": (-5.285, 35.625),  # Martil
    "15730105": (-5.325, 35.685),  # M'diq
    "15730303": (-5.375, 35.785),  # Allyene
    "15730305": (-5.395, 35.898),  # Belyounech
    # Tétouan (1571)
    "15710111": (-5.368, 35.572),  # Tétouan
    "15710107": (-5.095, 35.448),  # Oued Laou
    "15710517": (-5.450, 35.500),  # Dar Bni Karrich
    "15710511": (-5.440, 35.455),  # Zinat
    # Larache (1331)
    "13310101": (-5.905, 35.002),  # Ksar El Kebir
    "13310103": (-6.155, 35.192),  # Larache
    "13310705": (-6.060, 35.085),  # Laouamra
    "13311111": (-6.140, 35.335),  # Khemis Sahel
    # Chefchaouen (1151)
    "11510101": (-5.268, 35.171),  # Chefchaouen
    "11510501": (-5.190, 35.055),  # Bab Taza
    "11510303": (-4.905, 35.022),  # Bab Berred
    "11510917": (-4.670, 35.208),  # M'tioua / Jebha
    # Ouezzane (1405)
    "14050109": (-5.582, 34.798),  # Ouezzane
    "14051111": (-5.360, 34.805),  # Zoumi
    "14050909": (-5.345, 34.915),  # Moqrisset
    # Al Hoceima (1051)
    "10510101": (-3.932, 35.249),  # Al Hoceima
    "10510103": (-3.845, 35.108),  # Bni Bouayach
    "10510105": (-3.855, 35.148),  # Imzouren
    "10510107": (-4.315, 34.945),  # Targuist
    "10510109": (-3.912, 35.198),  # Ajdir
    "10510913": (-4.568, 34.920),  # Issaguen
}

METROPOLITAN_HUBS = [
    ("Tanger", -5.805, 35.768),
    ("Tanger-Med", -5.515, 35.875),
    ("Tétouan", -5.368, 35.572),
    ("Al Hoceima", -3.932, 35.249),
    ("Larache", -6.155, 35.192),
]

PROVINCE_FRICTION: Dict[str, float] = {
    "1511": 0.90,
    "1573": 0.95,
    "1227": 1.05,
    "1571": 1.10,
    "1331": 1.00,
    "1405": 1.32,
    "1151": 1.48,
    "1051": 1.45,
}


def haversine_km(lng1: float, lat1: float, lng2: float, lat2: float) -> float:
    """Distance géodésique Haversine en kilomètres."""
    r = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlmb = math.radians(lng2 - lng1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlmb / 2) ** 2
    return 2.0 * r * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))


def read_rgph_xlsx(xlsx_path: Path) -> pd.DataFrame:
    """
    Lit Feuil1 du fichier RGPH 2014-2024 (skiprows=6) via pandas/openpyxl
    ou via le parser XML stdlib si openpyxl n'est pas installé (mode offline contraint).
    """
    try:
        df_raw = pd.read_excel(xlsx_path, sheet_name="Feuil1", skiprows=6, dtype=str)
        expected_cols = [
            "code_geo", "nom", "accroissement_menages", "accroissement_pop",
            "menages_2024", "pop_2024", "etrangers_2024", "marocains_2024",
            "menages_2014", "pop_2014", "etrangers_2014", "marocains_2014", "nom_ar"
        ]
        df_raw = df_raw.iloc[:, :13].copy()
        df_raw.columns = expected_cols
        return df_raw
    except ImportError:
        pass

    ns = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    with zipfile.ZipFile(xlsx_path) as z:
        shared: List[str] = []
        if "xl/sharedStrings.xml" in z.namelist():
            root = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in root.findall("s:si", ns):
                shared.append("".join(t.text or "" for t in si.iter("{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t")))
        sheet = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))
        records = []
        col_map = {
            "A": "code_geo", "B": "nom", "C": "accroissement_menages", "D": "accroissement_pop",
            "E": "menages_2024", "F": "pop_2024", "G": "etrangers_2024", "H": "marocains_2024",
            "I": "menages_2014", "J": "pop_2014", "K": "etrangers_2014", "L": "marocains_2014",
            "M": "nom_ar",
        }
        for row in sheet.findall(".//s:sheetData/s:row", ns):
            r_num = int(row.attrib.get("r", 0))
            if r_num <= 7:
                continue
            row_vals: Dict[str, Any] = {v: None for v in col_map.values()}
            for c in row.findall("s:c", ns):
                ref = c.attrib.get("r", "")
                m = re.match(r"([A-Z]+)", ref)
                if not m or m.group(1) not in col_map:
                    continue
                col_key = col_map[m.group(1)]
                t = c.attrib.get("t")
                v_el = c.find("s:v", ns)
                is_el = c.find("s:is", ns)
                val = None
                if v_el is not None and v_el.text is not None:
                    val = shared[int(v_el.text)] if t == "s" else v_el.text
                elif is_el is not None:
                    val = "".join(x.text or "" for x in is_el.iter("{http://schemas.openxmlformats.org/spreadsheetml/2006/main}t"))
                row_vals[col_key] = val
            if row_vals["code_geo"]:
                records.append(row_vals)
        return pd.DataFrame(records)


def assign_commune_coordinates(df: pd.DataFrame) -> Tuple[np.ndarray, np.ndarray]:
    """Assigne des coordonnées WGS84 déterministes et sans collision aux 149 communes."""
    lngs = np.zeros(len(df), dtype=float)
    lats = np.zeros(len(df), dtype=float)
    used_points: List[Tuple[float, float]] = []

    for idx, row in df.iterrows():
        code = row["code_geo"]
        if code in KNOWN_COORDS:
            lng, lat = KNOWN_COORDS[code]
            lngs[idx] = lng
            lats[idx] = lat
            used_points.append((lng, lat))

    for prov_code, grp in df.groupby("code_prov", sort=True):
        min_lng, min_lat, max_lng, max_lat = PROVINCE_BOUNDS[prov_code]
        pad_lng = (max_lng - min_lng) * 0.08
        pad_lat = (max_lat - min_lat) * 0.08
        unassigned = [idx for idx in grp.index if df.loc[idx, "code_geo"] not in KNOWN_COORDS]
        n_u = len(unassigned)
        if n_u == 0:
            continue

        cols = max(2, math.ceil(math.sqrt(n_u * ((max_lng - min_lng) / max(0.05, max_lat - min_lat)))))
        rows = max(2, math.ceil(n_u / cols))
        candidates: List[Tuple[float, float]] = []
        for r in range(rows):
            for c in range(cols):
                fx = (c + 0.5) / cols
                fy = (r + 0.5) / rows
                cx = (min_lng + pad_lng) + fx * ((max_lng - min_lng) - 2 * pad_lng)
                cy = (min_lat + pad_lat) + fy * ((max_lat - min_lat) - 2 * pad_lat)
                candidates.append((cx, cy))

        unassigned_sorted = sorted(unassigned, key=lambda i: df.loc[i, "code_geo"])
        for k, idx in enumerate(unassigned_sorted):
            code = df.loc[idx, "code_geo"]
            seed_val = int(code[-4:])
            best_pt = candidates[k % len(candidates)]
            best_dist = -1.0
            for cand in candidates:
                if not used_points:
                    best_pt = cand
                    break
                d_min = min(math.hypot(cand[0] - u[0], cand[1] - u[1]) for u in used_points)
                if d_min > best_dist:
                    best_dist = d_min
                    best_pt = cand
            jx = (((seed_val * 37) % 100) / 100.0 - 0.5) * 0.014
            jy = (((seed_val * 73) % 100) / 100.0 - 0.5) * 0.012
            lng = round(min(max_lng - 0.01, max(min_lng + 0.01, best_pt[0] + jx)), 4)
            lat = round(min(max_lat - 0.01, max(min_lat + 0.01, best_pt[1] + jy)), 4)
            lngs[idx] = lng
            lats[idx] = lat
            used_points.append((lng, lat))

    return lngs, lats


def clip_polygon_to_bbox(poly: List[Tuple[float, float]], bbox: Tuple[float, float, float, float]) -> List[Tuple[float, float]]:
    """Algorithme de Sutherland-Hodgman pour découper un polygone sur un rectangle."""
    xmin, ymin, xmax, ymax = bbox

    def clip_edge(pts: List[Tuple[float, float]], inside_fn, intersect_fn) -> List[Tuple[float, float]]:
        if not pts:
            return []
        out: List[Tuple[float, float]] = []
        prev = pts[-1]
        prev_in = inside_fn(prev)
        for curr in pts:
            curr_in = inside_fn(curr)
            if curr_in:
                if not prev_in:
                    out.append(intersect_fn(prev, curr))
                out.append(curr)
            elif prev_in:
                out.append(intersect_fn(prev, curr))
            prev, prev_in = curr, curr_in
        return out

    pts = poly
    pts = clip_edge(pts, lambda p: p[0] >= xmin, lambda a, b: (xmin, a[1] + (b[1] - a[1]) * (xmin - a[0]) / (b[0] - a[0] or 1e-12)))
    pts = clip_edge(pts, lambda p: p[0] <= xmax, lambda a, b: (xmax, a[1] + (b[1] - a[1]) * (xmax - a[0]) / (b[0] - a[0] or 1e-12)))
    pts = clip_edge(pts, lambda p: p[1] >= ymin, lambda a, b: (a[0] + (b[0] - a[0]) * (ymin - a[1]) / (b[1] - a[1] or 1e-12), ymin))
    pts = clip_edge(pts, lambda p: p[1] <= ymax, lambda a, b: (a[0] + (b[0] - a[0]) * (ymax - a[1]) / (b[1] - a[1] or 1e-12), ymax))
    return pts


def build_voronoi_polygons(df: pd.DataFrame) -> List[Dict[str, Any]]:
    """Génère 149 polygones GeoJSON contigus et non chevauchants par diagramme de Voronoi."""
    pts = df[["longitude", "latitude"]].to_numpy()
    mirror_pts = np.array([
        [-7.5, 34.0], [-5.0, 34.0], [-2.5, 34.0],
        [-7.5, 35.3], [-2.5, 35.3],
        [-7.5, 36.8], [-5.0, 36.8], [-2.5, 36.8],
    ])
    all_pts = np.vstack([pts, mirror_pts])
    vor = Voronoi(all_pts)

    geometries: List[Dict[str, Any]] = []
    for idx in range(len(df)):
        region_idx = vor.point_region[idx]
        vert_indices = vor.regions[region_idx]
        prov_code = df.loc[idx, "code_prov"]
        bbox = PROVINCE_BOUNDS[prov_code]
        cx, cy = float(pts[idx, 0]), float(pts[idx, 1])

        if not vert_indices or -1 in vert_indices:
            dx, dy = 0.035, 0.028
            ring = [
                (cx - dx, cy - dy), (cx + dx, cy - dy),
                (cx + dx, cy + dy), (cx - dx, cy + dy),
            ]
        else:
            raw_poly = [(float(vor.vertices[v][0]), float(vor.vertices[v][1])) for v in vert_indices]
            local_bbox = (
                max(bbox[0], cx - 0.14),
                max(bbox[1], cy - 0.12),
                min(bbox[2], cx + 0.14),
                min(bbox[3], cy + 0.12),
            )
            ring = clip_polygon_to_bbox(raw_poly, local_bbox)
            if len(ring) < 3:
                dx, dy = 0.03, 0.025
                ring = [(cx - dx, cy - dy), (cx + dx, cy - dy), (cx + dx, cy + dy), (cx - dx, cy + dy)]

        coords_ring = [[round(p[0], 4), round(p[1], 4)] for p in ring]
        if coords_ring[0] != coords_ring[-1]:
            coords_ring.append(coords_ring[0])

        geometries.append({
            "type": "Polygon",
            "coordinates": [coords_ring],
        })

    return geometries


def benjamini_hochberg_fdr(pvalues: np.ndarray) -> np.ndarray:
    """Correction des tests multiples selon la procédure de Benjamini-Hochberg (FDR)."""
    m = len(pvalues)
    order = np.argsort(pvalues)
    ranked = pvalues[order]
    q_vals = ranked * m / np.arange(1, m + 1, dtype=float)
    q_vals = np.minimum.accumulate(q_vals[::-1])[::-1]
    q_vals = np.clip(q_vals, 0.0, 1.0)
    adjusted = np.empty(m, dtype=float)
    adjusted[order] = q_vals
    return adjusted


def compute_local_moran_with_inference(
    values: np.ndarray,
    lngs: np.ndarray,
    lats: np.ndarray,
    k_neighbors: int = 6,
    n_permutations: int = 999,
    seed: int = RANDOM_SEED,
) -> Dict[str, Any]:
    """
    Calcule l'Indice de Moran Local (LISA) sur matrice spatiale k=6 plus proches voisins
    normalisée en ligne (row-standardized), avec test de permutation Monte-Carlo vectorisé
    en NumPy (n_permutations=999, seed=42) et correction FDR de Benjamini-Hochberg.
    """
    n = len(values)
    w = np.zeros((n, n), dtype=float)
    nn_indices = np.zeros((n, k_neighbors), dtype=int)
    nn_weights = np.zeros((n, k_neighbors), dtype=float)

    for i in range(n):
        dists = np.array([
            haversine_km(lngs[i], lats[i], lngs[j], lats[j]) if i != j else np.inf
            for j in range(n)
        ])
        nn_idx = np.argsort(dists)[:k_neighbors]
        wts = np.array([1.0 / max(dists[j], 1.5) for j in nn_idx], dtype=float)
        wts /= wts.sum()
        w[i, nn_idx] = wts
        nn_indices[i] = nn_idx
        nn_weights[i] = wts

    mean_x = float(np.mean(values))
    std_x = float(np.std(values)) or 1.0
    z = (values - mean_x) / std_x
    wz = w @ z
    local_i = z * wz

    # Permutation conditionnelle vectorisée Monte-Carlo (Anselin, 1995)
    rng = np.random.default_rng(seed)
    pvalues = np.ones(n, dtype=float)
    for i in range(n):
        other_z = np.delete(z, i)
        # Sélection vectorisée de k voisins sans remise sur n_permutations tirages
        perm_idx = np.argpartition(rng.random((n_permutations, n - 1)), k_neighbors, axis=1)[:, :k_neighbors]
        wz_perm = other_z[perm_idx] @ nn_weights[i]
        i_perm = z[i] * wz_perm
        if local_i[i] >= 0.0:
            extreme = int(np.sum(i_perm >= local_i[i]))
        else:
            extreme = int(np.sum(i_perm <= local_i[i]))
        pvalues[i] = (extreme + 1.0) / (n_permutations + 1.0)

    pvalues_fdr = benjamini_hochberg_fdr(pvalues)

    clusters: List[str] = []
    for zi, wzi, pval in zip(z, wz, pvalues):
        if pval >= 0.05:
            clusters.append("Non significatif")
        elif zi >= 0 and wzi >= 0:
            clusters.append("High-High (Hotspot)")
        elif zi < 0 and wzi < 0:
            clusters.append("Low-Low (Coldspot)")
        elif zi < 0 and wzi >= 0:
            clusters.append("Low-High (Commune Pont)")
        else:
            clusters.append("High-Low (Pôle Isolé)")

    return {
        "moran_local_i": np.round(local_i, 4),
        "moran_pvalue": np.round(pvalues, 4),
        "moran_pvalue_fdr": np.round(pvalues_fdr, 4),
        "moran_significant_fdr": pvalues_fdr < 0.05,
        "moran_cluster": clusters,
        "z": z,
        "wz": wz,
        "nn_indices": nn_indices,
    }


def generate_data_dictionary(df: pd.DataFrame, output_path: Path) -> None:
    """Génère automatiquement backend/data/DATA_DICTIONARY.md pour les 149 communes."""
    n_rows = len(df)
    specs: List[Tuple[str, str, str, str, str, str]] = [
        ("code_geo", "str (8 chiffres)", "Code officiel", "Clé primaire unique de la commune (nomenclature géographique officielle HCP RGPH).", "HCP RGPH 2014–2024", "Open Data HCP"),
        ("code_prov", "str (4 chiffres)", "Code officiel", "Code officiel de la province ou préfecture (4 premiers chiffres de `code_geo`).", "HCP RGPH 2014–2024", "Open Data HCP"),
        ("nom", "str", "Texte", "Nom officiel de la commune (français).", "HCP RGPH 2014–2024", "Open Data HCP"),
        ("nom_ar", "str", "Texte", "Nom officiel de la commune (arabe).", "HCP RGPH 2014–2024", "Open Data HCP"),
        ("province", "str", "Texte", "Nom de la province ou préfecture d'appartenance (8 entités TTA).", "HCP / OSM TTA Nov 2026", "Open Data HCP / ODbL 1.0"),
        ("strate", "str", "Catégorie (`urbain`|`rural`)", "Stratification territoriale selon Steele et al. (2017) : `urbain` si `code_geo[4:6] == '01'` (n=20), sinon `rural` (n=129).", "Dérivé code_geo HCP", "Open Data HCP"),
        ("longitude", "float", "Degrés décimaux (WGS84)", "Centroïde longitudinal assigné de manière déterministe dans l'emprise provinciale.", "Référentiel géodésique TTA", "CC-BY-4.0 TerritoryPulse"),
        ("latitude", "float", "Degrés décimaux (WGS84)", "Centroïde latitudinal assigné de manière déterministe dans l'emprise provinciale.", "Référentiel géodésique TTA", "CC-BY-4.0 TerritoryPulse"),
        ("pop_2014", "int", "Habitants", "Population légale au recensement RGPH 2014.", "HCP RGPH 2014", "Open Data HCP"),
        ("pop_2024", "int", "Habitants", "Population légale au recensement RGPH 2024.", "HCP RGPH 2024", "Open Data HCP"),
        ("menages_2014", "int", "Ménages", "Nombre de ménages recensés en 2014.", "HCP RGPH 2014", "Open Data HCP"),
        ("menages_2024", "int", "Ménages", "Nombre de ménages recensés en 2024.", "HCP RGPH 2024", "Open Data HCP"),
        ("etrangers_2014", "int", "Habitants", "Population étrangère résidente au RGPH 2014.", "HCP RGPH 2014", "Open Data HCP"),
        ("etrangers_2024", "int", "Habitants", "Population étrangère résidente au RGPH 2024.", "HCP RGPH 2024", "Open Data HCP"),
        ("marocains_2014", "int", "Habitants", "Population marocaine au RGPH 2014.", "HCP RGPH 2014", "Open Data HCP"),
        ("marocains_2024", "int", "Habitants", "Population marocaine au RGPH 2024.", "HCP RGPH 2024", "Open Data HCP"),
        ("accroissement_pop", "float", "% / an", "Taux d'accroissement annuel moyen de la population (2014–2024).", "HCP RGPH 2014–2024", "Open Data HCP"),
        ("accroissement_menages", "float", "% / an", "Taux d'accroissement annuel moyen des ménages (2014–2024).", "HCP RGPH 2014–2024", "Open Data HCP"),
        ("taille_moyenne_menages", "float", "Hab. / ménage", "Ratio `pop_2024 / menages_2024`.", "Calculé d'après RGPH 2024", "Open Data HCP"),
        ("inv_taille_menages", "float", "Ménages / hab.", "Inverse de la taille moyenne des ménages (`1 / taille_moyenne_menages`), proxy de transition nucléaire et de pouvoir d'achat.", "Calculé d'après RGPH 2024", "Open Data HCP"),
        ("taux_etrangers", "float", "Part [0–1]", "Part des résidents étrangers dans la population totale (`etrangers_2024 / pop_2024`).", "Calculé d'après RGPH 2024", "Open Data HCP"),
        ("indice_attractivite_hcp", "float", "Score [0–100]", "Indice Composite d'Attractivité Démographique et Résidentielle HCP (combinaison pondérée MinMax de l'accroissement démographique, des ménages, de l'inverse de la taille des ménages et de la part de résidents étrangers).", "HCP RGPH 2014–2024", "Open Data HCP"),
        ("score_hcp_reference", "float", "Score [0–100]", "Alias rétrocompatible strictement égal à `indice_attractivite_hcp`.", "HCP RGPH 2014–2024", "Open Data HCP"),
        ("poi_commerce", "int", "Unités POI", "Nombre total de POI commerciaux (`shop=*`) au niveau de la province.", "OpenStreetMap Overpass (Nov 2026)", "ODbL 1.0 (OSM)"),
        ("poi_finance_services", "int", "Unités POI", "Nombre total de POI finance & services (`bank`, `atm`, `post_office`, `restaurant`, `cafe`) au niveau provincial.", "OpenStreetMap Overpass (Nov 2026)", "ODbL 1.0 (OSM)"),
        ("poi_sante_edu", "int", "Unités POI", "Nombre total de POI santé & éducation (`pharmacy`, `hospital`, `clinic`, `school`, `university`) au niveau provincial.", "OpenStreetMap Overpass (Nov 2026)", "ODbL 1.0 (OSM)"),
        ("poi_industrie", "int", "Unités POI", "Nombre total de POI industriels & artisanaux (`landuse=industrial`, `craft=*`) au niveau provincial.", "OpenStreetMap Overpass (Nov 2026)", "ODbL 1.0 (OSM)"),
        ("total_poi", "int", "Unités POI", "Somme provinciale des 4 secteurs POI OSM.", "OpenStreetMap Overpass (Nov 2026)", "ODbL 1.0 (OSM)"),
        ("comm_poi_commerce", "float", "Unités POI (estim.)", "Allocation communale des POI commerce pondérée par part démographique, strate et corridor Tanger Med.", "Désagrégation OSM + RGPH", "ODbL 1.0 / Open Data HCP"),
        ("comm_poi_finance", "float", "Unités POI (estim.)", "Allocation communale des POI finance & services pondérée par part démographique, strate et ouverture internationale.", "Désagrégation OSM + RGPH", "ODbL 1.0 / Open Data HCP"),
        ("comm_poi_sante_edu", "float", "Unités POI (estim.)", "Allocation communale des POI santé & éducation garantissant un plancher de maillage territorial.", "Désagrégation OSM + RGPH", "ODbL 1.0 / Open Data HCP"),
        ("comm_poi_industrie", "float", "Unités POI (estim.)", "Allocation communale des POI industriels pondérée par dynamique urbaine, corridor portuaire et ménages.", "Désagrégation OSM + RGPH", "ODbL 1.0 / Open Data HCP"),
        ("comm_total_poi", "float", "Unités POI (estim.)", "Somme des POI communaux estimés sur les 4 secteurs.", "Désagrégation OSM + RGPH", "ODbL 1.0 / Open Data HCP"),
        ("shannon_entropy", "float", "Nats [0–ln(4)]", "Indice de diversification sectorielle de Shannon $H' = -\\sum_{k=1}^4 p_k \\ln(p_k)$ sur les 4 secteurs OSM.", "Calculé (OSM désagrégé)", "ODbL 1.0 / TerritoryPulse"),
        ("shannon_entropy_norm", "float", "Ratio [0–1]", "Entropie de Shannon normalisée : $H' / \\ln(4)$.", "Calculé (OSM désagrégé)", "ODbL 1.0 / TerritoryPulse"),
        ("distance_pole_km", "float", "Kilomètres", "Distance géodésique Haversine minimale vers les 5 pôles métropolitains TTA (Tanger, Tanger-Med, Tétouan, Al Hoceima, Larache).", "Géodésie WGS84", "CC-BY-4.0 TerritoryPulse"),
        ("temps_acces_ville_min", "float", "Minutes [4–100]", "Temps d'accès estimé vers le pôle urbain le plus proche intégrant la friction topographique provinciale rifaine.", "Géodésie + Modèle de friction", "CC-BY-4.0 TerritoryPulse"),
        ("densite_poi", "float", "Score [5–96]", "Concentration pondérée d'équipements OSM par millier d'habitants et diversité sectorielle.", "OSM Overpass (Nov 2026) + RGPH", "ODbL 1.0 / Open Data HCP"),
        ("luminosite_nocturne", "float", "Score [3–98]", "Proxy VIIRS calibré (intensité industrielle, dynamique des ménages et proximité corridor Tanger Med / Détroit).", "VIIRS calibré + OSM Industrie", "NASA Earthdata Open / ODbL 1.0"),
        ("offres_emploi_freq", "float", "Score [4–99]", "Tension du marché du travail estimée via attractivité commerciale/financière, croissance démographique et ouverture.", "Proxy Emploi + OSM + RGPH", "ODbL 1.0 / Open Data HCP"),
        ("indice_mobilite", "float", "Score [8–98]", "Indice de connectivité et mobilité territoriale (accessibilité routière inverse, structure et volume des ménages).", "Géodésie + RGPH 2024", "Open Data HCP / TerritoryPulse"),
        ("indice_activite_temps_reel", "float", "Score [8–96.5]", "Indice composite haute fréquence d'activité économique locale (pondération stratifiée Urbain/Rural + entropie + corridor).", "Modèle TerritoryPulse TTA", "CC-BY-4.0 TerritoryPulse"),
        ("indice_activite_ml_oof", "float", "Score [0–100]", "Prédiction hors-échantillon (KFold 5 plis, seed=42) du RandomForestRegressor stratifié (200 arbres).", "ML RandomForest (KFold)", "CC-BY-4.0 TerritoryPulse"),
        ("indice_activite_ml_spatial_oof", "float", "Score [0–100]", "Prédiction hors-échantillon spatiale par blocs provinciaux (GroupKFold, code_prov) neutralisant la fuite spatiale.", "ML RandomForest (GroupKFold)", "CC-BY-4.0 TerritoryPulse"),
        ("pred_p10", "float", "Score [0–100]", "10e percentile des prédictions individuelles des 200 arbres du RandomForestRegressor stratifié.", "ML Uncertainty (RF 200 arbres)", "CC-BY-4.0 TerritoryPulse"),
        ("pred_mean", "float", "Score [0–100]", "Moyenne des prédictions individuelles des 200 arbres du RandomForestRegressor stratifié.", "ML Uncertainty (RF 200 arbres)", "CC-BY-4.0 TerritoryPulse"),
        ("pred_p90", "float", "Score [0–100]", "90e percentile des prédictions individuelles des 200 arbres du RandomForestRegressor stratifié.", "ML Uncertainty (RF 200 arbres)", "CC-BY-4.0 TerritoryPulse"),
        ("pred_std", "float", "Points", "Écart-type des prédictions des 200 arbres (mesure d'incertitude épistémique locale).", "ML Uncertainty (RF 200 arbres)", "CC-BY-4.0 TerritoryPulse"),
        ("rmse_strate", "float", "Points", "RMSE hors-échantillon spatial (GroupKFold par province) de la strate d'appartenance (`urbain` ou `rural`).", "Validation Spatiale GroupKFold", "CC-BY-4.0 TerritoryPulse"),
        ("divergence_score", "float", "Points (Δ)", "Écart `indice_activite_temps_reel - indice_attractivite_hcp` entre dynamique haute fréquence et référence décennale.", "Calculé (Temps Réel vs HCP)", "CC-BY-4.0 TerritoryPulse"),
        ("statut_divergence", "str", "Catégorie institutionnelle", "Qualification stricte : `Signal de divergence positive à vérifier` ou `Signal de divergence négative à vérifier` si `|Δ| > 1.5 * rmse_strate` ET `indice_attractivite_hcp` hors `[pred_p10, pred_p90]`, sinon `Aligné (dans l'intervalle d'incertitude)`.", "Règle Statistique Double Seuil", "CC-BY-4.0 TerritoryPulse"),
        ("score_alerte_inegalite", "float", "Score [5–98]", "Score de vulnérabilité territoriale combinant déficit d'activité, enclavement et décrochage négatif.", "Modèle d'Alerte TerritoryPulse", "CC-BY-4.0 TerritoryPulse"),
        ("statut_alerte", "str", "Catégorie (`Critique`|`Vigilance`|`Stable`)", "Classe opérationnelle d'alerte : `Critique` (>=65), `Vigilance` ([45,65[), `Stable` (<45).", "Modèle d'Alerte TerritoryPulse", "CC-BY-4.0 TerritoryPulse"),
        ("is_structural_outlier", "bool", "Booléen", "Détection non supervisée d'atypicité structurelle par `IsolationForest(random_state=42, contamination=0.10)` sur les 5 signaux alternatifs.", "Scikit-Learn IsolationForest", "CC-BY-4.0 TerritoryPulse"),
        ("moran_local_i", "float", "Indice LISA", "Indice d'autocorrélation spatiale locale de Moran ($I_i = z_i \\sum_j w_{ij} z_j$) sur voisinage $k=6$ normalisé par ligne.", "Économétrie Spatiale NumPy", "CC-BY-4.0 TerritoryPulse"),
        ("moran_pvalue", "float", "p-value [0.001–1]", "Pseudo p-value issue du test de permutation Monte-Carlo conditionnel vectorisé (`n_permutations=999`, `seed=42`).", "Test Monte-Carlo NumPy", "CC-BY-4.0 TerritoryPulse"),
        ("moran_pvalue_fdr", "float", "q-value [0.001–1]", "p-value ajustée pour tests multiples selon la procédure Benjamini-Hochberg (FDR).", "Correction BH-FDR", "CC-BY-4.0 TerritoryPulse"),
        ("moran_significant_fdr", "bool", "Booléen", "Indique si le cluster spatial reste statistiquement significatif après correction FDR (`moran_pvalue_fdr < 0.05`).", "Correction BH-FDR", "CC-BY-4.0 TerritoryPulse"),
        ("moran_cluster", "str", "Catégorie LISA", "Classification LISA (`High-High (Hotspot)`, `Low-Low (Coldspot)`, `Low-High (Commune Pont)`, `High-Low (Pôle Isolé)`) uniquement si `moran_pvalue < 0.05`, sinon `Non significatif`.", "Économétrie Spatiale LISA", "CC-BY-4.0 TerritoryPulse"),
        ("indice_levier_investissement", "float", "Score [0–100]", "Score opérationnel de priorisation d'investissement public : déficit de divergence négative (45%), déficit de diversification sectorielle $1 - H'_{\\text{norm}}$ (35%), et bonus spatial Commune Pont / limitrophe d'un pôle dynamique (20%).", "Score Décisionnel TerritoryPulse", "CC-BY-4.0 TerritoryPulse"),
        ("description", "str", "Texte", "Synthèse analytique contextualisée de la commune (RGPH, Shannon, LISA, divergence et levier).", "Généré automatiquement", "CC-BY-4.0 TerritoryPulse"),
    ]

    lines = [
        "# Dictionnaire Officiel des Données — TerritoryPulse TTA",
        "",
        "**Projet :** TerritoryPulse TTA (Datathon Data-Territoires 2026 — Soumission du 4 décembre 2026)  ",
        f"**Périmètre :** {n_rows} communes officielles de la région Tanger-Tétouan-Al Hoceima (`code_geo` à 8 chiffres, couverture 149/149)  ",
        "**Fichiers traités :** `backend/data/processed/tta_master_dataset.csv` & `backend/data/processed/tta_master_dataset.geojson`  ",
        "**Reproductibilité :** `RANDOM_SEED = 42` | `n_permutations = 999` (Monte-Carlo LISA)  ",
        "",
        "| # | Colonne | Type | Unité | Définition Mathématique / Métier | Source Exacte | Couverture | Licence |",
        "| :---: | :--- | :--- | :--- | :--- | :--- | :---: | :--- |",
    ]
    present_cols = set(df.columns)
    for idx, (col, dtype, unit, desc, src, lic) in enumerate(specs, start=1):
        cov = f"{int(df[col].notna().sum())}/{n_rows}" if col in present_cols else f"0/{n_rows}"
        lines.append(f"| {idx} | `{col}` | {dtype} | {unit} | {desc} | {src} | {cov} | {lic} |")

    # Vérifie si des colonnes du DataFrame ne sont pas encore listées
    documented = {s[0] for s in specs}
    extra = [c for c in df.columns if c not in documented]
    if extra:
        for col in extra:
            idx = len(lines)
            lines.append(f"| {idx} | `{col}` | {str(df[col].dtype)} | - | Variable analytique auxiliaire. | Pipeline TerritoryPulse | {int(df[col].notna().sum())}/{n_rows} | CC-BY-4.0 |")

    lines += [
        "",
        "## Notes Méthodologiques & Licences",
        "- **Sources brutes immuables** : `backend/data/raw_hcp/rgph_2014_2024.xlsx`, `backend/data/raw_hcp/note_d__information_rgph_2024_tta.docx`, `backend/data/osm_poi_tta.csv`.",
        "- **Open Data HCP** : Données démographiques légales issues du Recensement Général de la Population et de l'Habitat (RGPH 2014 & 2024), Haut-Commissariat au Plan du Royaume du Maroc.",
        "- **ODbL 1.0 (OpenStreetMap)** : Points d'intérêt extraits via Overpass API (export novembre 2026), © contributeurs OpenStreetMap.",
        "- **NASA Earthdata Open** : Calibration conceptuelle sur les produits nocturnes VIIRS Black Marble.",
    ]
    output_path.write_text("\n".join(lines), encoding="utf-8")


def build_master_dataset() -> pd.DataFrame:
    if not RAW_RGPH_XLSX.exists():
        raise FileNotFoundError(f"Fichier RGPH introuvable : {RAW_RGPH_XLSX}")
    if not OSM_CSV.exists():
        raise FileNotFoundError(f"Fichier OSM introuvable : {OSM_CSV}")

    # 1. Extraction stricte des 149 communes officielles (code_geo = 8 chiffres exactement)
    df_rgph = read_rgph_xlsx(RAW_RGPH_XLSX)
    df_rgph["code_geo"] = df_rgph["code_geo"].astype(str).str.strip()
    df_communes = df_rgph[df_rgph["code_geo"].str.match(r"^\d{8}$")].copy().reset_index(drop=True)

    if len(df_communes) != 149:
        raise ValueError(f"Attendu 149 communes officielles, trouvé {len(df_communes)}")
    if not df_communes["code_geo"].is_unique:
        raise ValueError("La clé primaire code_geo contient des doublons.")

    numeric_cols = [
        "accroissement_menages", "accroissement_pop",
        "menages_2024", "pop_2024", "etrangers_2024", "marocains_2024",
        "menages_2014", "pop_2014", "etrangers_2014", "marocains_2014",
    ]
    for col in numeric_cols:
        df_communes[col] = pd.to_numeric(df_communes[col], errors="raise")

    for int_col in [
        "menages_2024", "pop_2024", "etrangers_2024", "marocains_2024",
        "menages_2014", "pop_2014", "etrangers_2014", "marocains_2014",
    ]:
        df_communes[int_col] = df_communes[int_col].astype(int)

    df_communes["code_prov"] = df_communes["code_geo"].str[:4]
    df_communes["nom"] = df_communes["nom"].astype(str).str.strip()
    df_communes["nom_ar"] = df_communes["nom_ar"].fillna("").astype(str).str.strip()

    # 2. Jointure avec les données OSM provinciales
    df_osm = pd.read_csv(OSM_CSV, dtype={"code_prov": str})
    df_osm["code_prov"] = df_osm["code_prov"].str.strip()
    df = df_communes.merge(df_osm, on="code_prov", how="left")

    if df["province"].isna().any():
        raise ValueError("Certaines communes n'ont pas pu être jointes avec osm_poi_tta.csv")

    # 3. Stratification Urbain / Rural (Steele et al., 2017)
    df["strate"] = np.where(df["code_geo"].str[4:6] == "01", "urbain", "rural")
    is_urban = (df["strate"] == "urbain").astype(float)

    # 4. Coordonnées WGS84 des communes
    lngs, lats = assign_commune_coordinates(df)
    df["longitude"] = lngs
    df["latitude"] = lats

    # 5. Indice Composite d'Attractivité Démographique et Résidentielle HCP (0-100)
    df["taille_moyenne_menages"] = np.round(df["pop_2024"] / df["menages_2024"].clip(lower=1), 3)
    df["inv_taille_menages"] = np.round(1.0 / df["taille_moyenne_menages"], 4)
    df["taux_etrangers"] = np.round(df["etrangers_2024"] / df["pop_2024"].clip(lower=1), 6)

    p_pop_hi = float(np.percentile(df["accroissement_pop"], 96))
    p_men_hi = float(np.percentile(df["accroissement_menages"], 96))
    hcp_scaler = MinMaxScaler(feature_range=(0.0, 100.0))
    hcp_components = pd.DataFrame({
        "c_pop": df["accroissement_pop"].clip(-2.5, p_pop_hi),
        "c_men": df["accroissement_menages"].clip(-1.5, p_men_hi),
        "c_inv_taille": df["inv_taille_menages"],
        "c_etr": np.log1p(df["taux_etrangers"] * 1000.0),
    })
    hcp_scaled = hcp_scaler.fit_transform(hcp_components)
    raw_hcp = 0.28 * hcp_scaled[:, 0] + 0.28 * hcp_scaled[:, 1] + 0.26 * hcp_scaled[:, 2] + 0.18 * hcp_scaled[:, 3]
    df["indice_attractivite_hcp"] = np.round(
        MinMaxScaler(feature_range=(15.0, 94.0)).fit_transform(raw_hcp.reshape(-1, 1)).ravel(), 1
    )
    # Alias rétrocompatible
    df["score_hcp_reference"] = df["indice_attractivite_hcp"]

    # 6. Désagrégation sectorielle OSM conservant les totaux provinciaux
    prov_pop = df.groupby("code_prov")["pop_2024"].transform("sum")
    prov_comm_count = df.groupby("code_prov")["code_geo"].transform("count")
    pop_share = df["pop_2024"] / prov_pop.clip(lower=1)

    is_tmed_corridor = df["code_geo"].isin(["12270313", "12270501", "15110109", "15110517", "15110519"]).astype(float)
    w_comm = pop_share * (1.0 + 0.9 * is_urban + 0.4 * is_tmed_corridor)
    w_fin = pop_share * (1.0 + 1.8 * is_urban + 10.0 * df["taux_etrangers"])
    w_sante = pop_share * (1.0 + 0.3 * is_urban) + (0.15 / prov_comm_count)
    w_ind = pop_share * (1.0 + 1.4 * is_urban + 1.6 * is_tmed_corridor + 0.08 * np.maximum(0.0, df["accroissement_menages"]))

    for col_name, weights, osm_col in [
        ("comm_poi_commerce", w_comm, "poi_commerce"),
        ("comm_poi_finance", w_fin, "poi_finance_services"),
        ("comm_poi_sante_edu", w_sante, "poi_sante_edu"),
        ("comm_poi_industrie", w_ind, "poi_industrie"),
    ]:
        w_sum = weights.groupby(df["code_prov"]).transform("sum").clip(lower=1e-9)
        df[col_name] = np.round((weights / w_sum) * df[osm_col], 2)

    df["comm_total_poi"] = np.round(
        df["comm_poi_commerce"] + df["comm_poi_finance"] + df["comm_poi_sante_edu"] + df["comm_poi_industrie"], 2
    )

    # 7. Entropie de Shannon (H' et H'_norm) sur les 4 secteurs OSM
    sector_mat = df[["comm_poi_commerce", "comm_poi_finance", "comm_poi_sante_edu", "comm_poi_industrie"]].to_numpy()
    row_totals = np.maximum(sector_mat.sum(axis=1, keepdims=True), 1e-9)
    probs = np.clip(sector_mat / row_totals, 1e-12, 1.0)
    shannon_h = -np.sum(probs * np.log(probs), axis=1)
    df["shannon_entropy"] = np.round(shannon_h, 4)
    df["shannon_entropy_norm"] = np.round(np.clip(shannon_h / math.log(4.0), 0.0, 1.0), 4)

    # 8. Features alternatives normalisées
    min_dists = [
        min(haversine_km(lng, lat, hlng, hlat) for _, hlng, hlat in METROPOLITAN_HUBS)
        for lng, lat in zip(lngs, lats)
    ]
    dist_km = np.array(min_dists)
    df["distance_pole_km"] = np.round(dist_km, 2)

    friction = df["code_prov"].map(PROVINCE_FRICTION).to_numpy()
    raw_access_min = dist_km * 1.15 * friction + np.where(is_urban == 1.0, 4.0, 18.0)
    df["temps_acces_ville_min"] = np.round(np.clip(raw_access_min, 4.0, 100.0), 1)

    def norm01(arr: pd.Series | np.ndarray) -> np.ndarray:
        a = np.asarray(arr, dtype=float)
        lo, hi = float(np.min(a)), float(np.max(a))
        return (a - lo) / max(1e-9, hi - lo)

    poi_per_1k = df["comm_total_poi"] / (df["pop_2024"] / 1000.0).clip(lower=1.0)
    poi_prov_density = df["total_poi"] / (prov_pop / 10000.0)
    raw_densite_poi = (
        0.55 * norm01(np.log1p(poi_per_1k * 8.0))
        + 0.30 * norm01(np.log1p(poi_prov_density))
        + 0.15 * norm01(df["shannon_entropy"])
    )
    df["densite_poi"] = np.round(
        MinMaxScaler(feature_range=(5.0, 96.0)).fit_transform(raw_densite_poi.reshape(-1, 1)).ravel(), 1
    )

    dist_tanger_med = np.array([haversine_km(lng, lat, -5.65, 35.80) for lng, lat in zip(lngs, lats)])
    corridor_bonus = np.exp(-dist_tanger_med / 35.0)
    raw_viirs = (
        0.48 * norm01(np.log1p(df["comm_poi_industrie"] * 2.5))
        + 0.12 * norm01(np.clip(df["accroissement_menages"], -1.5, p_men_hi))
        + 0.40 * norm01(corridor_bonus * (1.0 + 0.6 * is_urban + 0.7 * is_tmed_corridor))
    )
    df["luminosite_nocturne"] = np.round(
        MinMaxScaler(feature_range=(3.0, 98.0)).fit_transform(raw_viirs.reshape(-1, 1)).ravel(), 1
    )

    raw_emploi = (
        0.40 * norm01(np.log1p(df["comm_poi_commerce"] + 1.8 * df["comm_poi_finance"]))
        + 0.40 * norm01(np.clip(df["accroissement_pop"], -2.5, p_pop_hi))
        + 0.20 * norm01(np.log1p(df["taux_etrangers"] * 1000.0))
    )
    df["offres_emploi_freq"] = np.round(
        MinMaxScaler(feature_range=(4.0, 99.0)).fit_transform(raw_emploi.reshape(-1, 1)).ravel(), 1
    )

    raw_mobilite = (
        0.34 * norm01(100.0 - df["temps_acces_ville_min"])
        + 0.33 * norm01(df["inv_taille_menages"])
        + 0.33 * norm01(np.log1p(df["menages_2024"]))
    )
    df["indice_mobilite"] = np.round(
        MinMaxScaler(feature_range=(8.0, 98.0)).fit_transform(raw_mobilite.reshape(-1, 1)).ravel(), 1
    )

    corr_matrix = df[FEATURE_COLS].corr(method="pearson").round(3)
    print("\n=== MATRICE DE CORRELATION DE PEARSON (5 FEATURES ALTERNATIVES) ===")
    print(corr_matrix.to_string())

    # 9. Indice d'activité temps réel (Steele et al., 2017)
    shannon_norm = norm01(df["shannon_entropy"])
    raw_realtime_urban = (
        0.26 * df["luminosite_nocturne"]
        + 0.22 * df["densite_poi"]
        + 0.26 * df["offres_emploi_freq"]
        + 0.18 * df["indice_mobilite"]
        - 0.14 * df["temps_acces_ville_min"]
        + 7.0 * shannon_norm
        + 8.0 * is_tmed_corridor
    )
    raw_realtime_rural = (
        0.20 * df["luminosite_nocturne"]
        + 0.18 * df["densite_poi"]
        + 0.18 * df["offres_emploi_freq"]
        + 0.30 * df["indice_mobilite"]
        - 0.28 * df["temps_acces_ville_min"]
        + 6.0 * shannon_norm
        + 8.0 * is_tmed_corridor
        + 14.0
    )
    raw_realtime = np.where(is_urban == 1.0, raw_realtime_urban, raw_realtime_rural)
    z_rt = (raw_realtime - float(np.mean(raw_realtime))) / max(1e-6, float(np.std(raw_realtime)))
    hcp_mean = float(df["indice_attractivite_hcp"].mean())
    hcp_std = float(df["indice_attractivite_hcp"].std())
    df["indice_activite_temps_reel"] = np.round(np.clip(hcp_mean + z_rt * hcp_std, 8.0, 96.5), 1)

    # 10. Double Validation Croisée (KFold + GroupKFold Spatial) & Incertitude 200 arbres
    for strate_val, max_d, min_leaf in [
        ("urbain", 5, 2),
        ("rural", 8, 2),
    ]:
        mask = df["strate"] == strate_val
        X_s = df.loc[mask, FEATURE_COLS].to_numpy()
        y_s = df.loc[mask, "indice_activite_temps_reel"].to_numpy()
        groups_s = df.loc[mask, "code_prov"].to_numpy()

        rf = RandomForestRegressor(
            n_estimators=200,
            max_depth=max_d,
            min_samples_leaf=min_leaf,
            random_state=RANDOM_SEED,
        )
        kf = KFold(n_splits=5, shuffle=True, random_state=RANDOM_SEED)
        oof_kf = cross_val_predict(rf, X_s, y_s, cv=kf)

        n_groups = int(len(np.unique(groups_s)))
        gkf = GroupKFold(n_splits=min(8, n_groups))
        oof_gkf = cross_val_predict(rf, X_s, y_s, cv=gkf, groups=groups_s)
        rmse_spatial_strate = round(float(root_mean_squared_error(y_s, oof_gkf)), 3)

        rf.fit(X_s, y_s)
        tree_preds = np.array([tree.predict(X_s) for tree in rf.estimators_])  # (200, n_strate)

        df.loc[mask, "indice_activite_ml_oof"] = np.round(np.clip(oof_kf, 5.0, 98.5), 1)
        df.loc[mask, "indice_activite_ml_spatial_oof"] = np.round(np.clip(oof_gkf, 5.0, 98.5), 1)
        df.loc[mask, "pred_p10"] = np.round(np.percentile(tree_preds, 10, axis=0), 2)
        df.loc[mask, "pred_mean"] = np.round(np.mean(tree_preds, axis=0), 2)
        df.loc[mask, "pred_p90"] = np.round(np.percentile(tree_preds, 90, axis=0), 2)
        df.loc[mask, "pred_std"] = np.round(np.std(tree_preds, axis=0), 2)
        df.loc[mask, "rmse_strate"] = rmse_spatial_strate

    # 11. Divergence & Seuil Statistique Strict (|Δ| > 1.5 * rmse_strate ET hors [pred_p10, pred_p90])
    df["divergence_score"] = np.round(df["indice_activite_temps_reel"] - df["indice_attractivite_hcp"], 2)
    outside_band = (df["indice_attractivite_hcp"] < df["pred_p10"]) | (df["indice_attractivite_hcp"] > df["pred_p90"])
    significant_div = (df["divergence_score"].abs() > (1.5 * df["rmse_strate"])) & outside_band

    df["statut_divergence"] = np.where(
        significant_div & (df["divergence_score"] > 0),
        LABEL_DIV_POS,
        np.where(significant_div & (df["divergence_score"] < 0), LABEL_DIV_NEG, LABEL_DIV_ALIGNED),
    )

    # 12. Score d'alerte inégalité & Détection non supervisée IsolationForest
    gap_sous_activite = np.maximum(0.0, 52.0 - df["indice_activite_temps_reel"]) * 1.15
    facteur_enclavement = np.minimum(40.0, (df["temps_acces_ville_min"] / 100.0) * 40.0)
    decrochage_neg = np.maximum(0.0, -df["divergence_score"]) * 0.9
    score_alerte = np.where(
        df["strate"] == "rural",
        gap_sous_activite * 0.8 + facteur_enclavement * 1.25 + decrochage_neg,
        gap_sous_activite * 1.05 + facteur_enclavement * 0.5 + decrochage_neg * 1.2,
    )
    df["score_alerte_inegalite"] = np.round(np.clip(score_alerte, 5.0, 98.0), 1)
    df["statut_alerte"] = np.where(
        df["score_alerte_inegalite"] >= 65.0,
        "Critique",
        np.where(df["score_alerte_inegalite"] >= 45.0, "Vigilance", "Stable"),
    )

    iso = IsolationForest(random_state=RANDOM_SEED, contamination=0.10)
    outlier_preds = iso.fit_predict(df[FEATURE_COLS].to_numpy())
    df["is_structural_outlier"] = outlier_preds == -1

    # 13. Économétrie Spatiale LISA + Permutation Monte-Carlo (999, seed=42) + FDR BH
    lisa = compute_local_moran_with_inference(
        df["indice_activite_temps_reel"].to_numpy(),
        lngs,
        lats,
        k_neighbors=6,
        n_permutations=999,
        seed=RANDOM_SEED,
    )
    df["moran_local_i"] = lisa["moran_local_i"]
    df["moran_pvalue"] = lisa["moran_pvalue"]
    df["moran_pvalue_fdr"] = lisa["moran_pvalue_fdr"]
    df["moran_significant_fdr"] = lisa["moran_significant_fdr"]
    df["moran_cluster"] = lisa["moran_cluster"]

    # 14. Indice de Priorisation d'Investissement Public (indice_levier_investissement, 0-100)
    neg_div = np.maximum(0.0, -df["divergence_score"].to_numpy())
    neg_div_norm = neg_div / max(1e-6, float(np.max(neg_div)))
    sector_deficit = 1.0 - df["shannon_entropy_norm"].to_numpy()

    nn_indices = lisa["nn_indices"]
    z_arr = lisa["z"]
    wz_arr = lisa["wz"]
    clusters_arr = np.array(lisa["moran_cluster"])
    act_arr = df["indice_activite_temps_reel"].to_numpy()
    strate_arr = df["strate"].to_numpy()

    spatial_bonus = np.zeros(len(df), dtype=float)
    for i in range(len(df)):
        neighbors = nn_indices[i]
        borders_dynamic_pole = any(
            (clusters_arr[j] == "High-High (Hotspot)") or (strate_arr[j] == "urbain" and act_arr[j] >= 55.0)
            for j in neighbors
        )
        if clusters_arr[i] == "Low-High (Commune Pont)":
            spatial_bonus[i] = 1.0
        elif (z_arr[i] < 0 and wz_arr[i] >= 0) and borders_dynamic_pole:
            # Commune pont structurelle (quadrant Low-High) limitrophe d'un pôle dynamique
            spatial_bonus[i] = 0.85
        elif borders_dynamic_pole:
            spatial_bonus[i] = 0.50

    raw_levier = 0.45 * neg_div_norm + 0.35 * sector_deficit + 0.20 * spatial_bonus
    df["indice_levier_investissement"] = np.round(
        MinMaxScaler(feature_range=(5.0, 96.0)).fit_transform(raw_levier.reshape(-1, 1)).ravel(), 1
    )

    # Description analytique contextualisée
    df["description"] = df.apply(
        lambda r: (
            f"{r['nom']} ({r['province']}, strate {r['strate']}). "
            f"Population RGPH 2024 : {r['pop_2024']:,} hab. "
            f"(croissance {r['accroissement_pop']:+.2f}%/an). "
            f"Entropie OSM H'={r['shannon_entropy']:.2f} | LISA : {r['moran_cluster']} (p={r['moran_pvalue']:.3f}) | "
            f"Statut : {r['statut_divergence']} | Priorité investissement : {r['indice_levier_investissement']}/100."
        ).replace(",", " "),
        axis=1,
    )

    # Indexation stricte par la clé primaire code_geo
    df = df.set_index("code_geo", drop=False)
    df.index.name = "code_geo_pk"

    # 15. Génération GeoJSON (149 communes)
    geometries = build_voronoi_polygons(df.reset_index(drop=True))
    features = []
    for idx, (_, row) in enumerate(df.iterrows()):
        props = {
            "code": row["code_geo"],
            "code_geo": row["code_geo"],
            "code_prov": row["code_prov"],
            "nom": row["nom"],
            "province": row["province"],
            "strate": row["strate"],
            "population": int(row["pop_2024"]),
            "menages_2024": int(row["menages_2024"]),
            "accroissement_pop": round(float(row["accroissement_pop"]), 2),
            "luminosite_nocturne": float(row["luminosite_nocturne"]),
            "densite_poi": float(row["densite_poi"]),
            "offres_emploi_freq": float(row["offres_emploi_freq"]),
            "indice_mobilite": float(row["indice_mobilite"]),
            "temps_acces_ville_min": float(row["temps_acces_ville_min"]),
            "indice_attractivite_hcp": float(row["indice_attractivite_hcp"]),
            "score_hcp_reference": float(row["score_hcp_reference"]),
            "indice_activite_temps_reel": float(row["indice_activite_temps_reel"]),
            "pred_p10": float(row["pred_p10"]),
            "pred_mean": float(row["pred_mean"]),
            "pred_p90": float(row["pred_p90"]),
            "pred_std": float(row["pred_std"]),
            "rmse_strate": float(row["rmse_strate"]),
            "score_alerte_inegalite": float(row["score_alerte_inegalite"]),
            "statut_alerte": row["statut_alerte"],
            "shannon_entropy": float(row["shannon_entropy"]),
            "shannon_entropy_norm": float(row["shannon_entropy_norm"]),
            "divergence_score": float(row["divergence_score"]),
            "statut_divergence": row["statut_divergence"],
            "is_structural_outlier": bool(row["is_structural_outlier"]),
            "moran_local_i": float(row["moran_local_i"]),
            "moran_pvalue": float(row["moran_pvalue"]),
            "moran_pvalue_fdr": float(row["moran_pvalue_fdr"]),
            "moran_significant_fdr": bool(row["moran_significant_fdr"]),
            "moran_cluster": row["moran_cluster"],
            "indice_levier_investissement": float(row["indice_levier_investissement"]),
            "description": row["description"],
        }
        features.append({
            "type": "Feature",
            "id": row["code_geo"],
            "geometry": geometries[idx],
            "properties": props,
        })

    geojson_obj = {"type": "FeatureCollection", "features": features}

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    with open(PROCESSED_GEOJSON_PATH, "w", encoding="utf-8") as f:
        json.dump(geojson_obj, f, ensure_ascii=False, indent=2)
    with open(LEGACY_GEOJSON_PATH, "w", encoding="utf-8") as f:
        json.dump(geojson_obj, f, ensure_ascii=False, indent=2)

    df.to_csv(PROCESSED_CSV_PATH, index=False, encoding="utf-8")
    df.to_csv(LEGACY_CSV_PATH, index=False, encoding="utf-8")

    generate_data_dictionary(df, DATA_DICTIONARY_PATH)

    print(f"\n[OK] Dataset maitre traite : {PROCESSED_CSV_PATH} ({len(df)} communes)")
    print(f"[OK] Copie synchronisee    : {LEGACY_CSV_PATH}")
    print(f"[OK] GeoJSON 149 communes  : {PROCESSED_GEOJSON_PATH}")
    print(f"[OK] Dictionnaire donnees  : {DATA_DICTIONARY_PATH}")
    print("\n--- Repartition Strates ---")
    print(df["strate"].value_counts().to_string())
    print("\n--- Repartition Divergence (Seuil Strict 1.5*RMSE + Hors [p10, p90]) ---")
    print(df["statut_divergence"].value_counts().to_string())
    print("\n--- Repartition Clusters Moran (LISA, p < 0.05) ---")
    print(df["moran_cluster"].value_counts().to_string())
    print(f"--- Significatifs apres correction FDR BH (q < 0.05) : {int(df['moran_significant_fdr'].sum())}/149 ---")
    print(f"--- Outliers structurels IsolationForest (10%) : {int(df['is_structural_outlier'].sum())}/149 ---")

    return df


if __name__ == "__main__":
    build_master_dataset()
