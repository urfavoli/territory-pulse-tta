import csv
import json
import ssl
import time
import urllib.parse
import urllib.request
from pathlib import Path

OVERPASS_MIRRORS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://maps.mail.ru/osm/tools/overpass/api/interpreter",
]
OUTPUT_CSV = Path(__file__).resolve().parent.parent / "data" / "osm_poi_tta.csv"
FIELDNAMES = [
    "code_prov",
    "province",
    "poi_commerce",
    "poi_finance_services",
    "poi_sante_edu",
    "poi_industrie",
    "total_poi",
]

PROVINCES_TTA = [
    {"code_prov": "1511", "nom": "Tanger-Assilah", "bbox": "35.45,-6.05,35.85,-5.65"},
    {"code_prov": "1573", "nom": "M'diq-Fnideq", "bbox": "35.65,-5.45,35.92,-5.28"},
    {"code_prov": "1571", "nom": "Tétouan", "bbox": "35.30,-5.70,35.68,-5.20"},
    {"code_prov": "1227", "nom": "Fahs-Anjra", "bbox": "35.60,-5.70,35.92,-5.40"},
    {"code_prov": "1331", "nom": "Larache", "bbox": "34.95,-6.25,35.48,-5.55"},
    {"code_prov": "1151", "nom": "Chefchaouen", "bbox": "34.75,-5.55,35.45,-4.65"},
    {"code_prov": "1405", "nom": "Ouezzane", "bbox": "34.55,-5.85,35.05,-5.25"},
    {"code_prov": "1051", "nom": "Al Hoceima", "bbox": "34.75,-4.65,35.30,-3.75"},
]

SSL_CTX = ssl._create_unverified_context()


def load_existing() -> dict:
    if not OUTPUT_CSV.exists():
        return {}
    with open(OUTPUT_CSV, "r", encoding="utf-8") as f:
        return {row["code_prov"]: row for row in csv.DictReader(f)}


def save_rows(rows_by_code: dict) -> None:
    OUTPUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    ordered = [rows_by_code[p["code_prov"]] for p in PROVINCES_TTA if p["code_prov"] in rows_by_code]
    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDNAMES)
        writer.writeheader()
        writer.writerows(ordered)


def fetch_province_pois(bbox: str) -> dict:
    q = f"""
    [out:json][timeout:60];
    (
      node["shop"]({bbox});
      node["amenity"~"bank|atm|post_office|restaurant|cafe|pharmacy|hospital|clinic|school|university"]({bbox});
      node["craft"]({bbox});
      way["landuse"="industrial"]({bbox});
    );
    out tags;
    """
    data = urllib.parse.urlencode({"data": q}).encode("utf-8")

    for attempt in range(4):
        for url in OVERPASS_MIRRORS:
            try:
                req = urllib.request.Request(
                    url,
                    data=data,
                    headers={"User-Agent": "TerritoryPulseTTA/1.0"},
                )
                with urllib.request.urlopen(req, timeout=65, context=SSL_CTX) as resp:
                    payload = json.loads(resp.read().decode("utf-8"))

                counts = {
                    "poi_commerce": 0,
                    "poi_finance_services": 0,
                    "poi_sante_edu": 0,
                    "poi_industrie": 0,
                }
                for el in payload.get("elements", []):
                    tags = el.get("tags", {})
                    amenity = tags.get("amenity", "")
                    if "shop" in tags:
                        counts["poi_commerce"] += 1
                    elif amenity in {"bank", "atm", "post_office", "restaurant", "cafe"}:
                        counts["poi_finance_services"] += 1
                    elif amenity in {"pharmacy", "hospital", "clinic", "school", "university"}:
                        counts["poi_sante_edu"] += 1
                    elif tags.get("landuse") == "industrial" or "craft" in tags:
                        counts["poi_industrie"] += 1
                counts["total_poi"] = sum(counts.values())
                return counts
            except Exception as e:
                print(f"  [Tentative {attempt + 1} - {url.split('/')[2]}] Erreur: {e}")
                time.sleep(2)

    raise RuntimeError(f"Impossible de joindre Overpass apres 4 tentatives pour bbox={bbox}")


def main():
    rows_by_code = load_existing()
    for prov in PROVINCES_TTA:
        if prov["code_prov"] in rows_by_code:
            print(f"[CACHE] {prov['nom']} deja present.")
            continue
        print(f"Extraction OSM pour {prov['nom']}...")
        stats = fetch_province_pois(prov["bbox"])
        rows_by_code[prov["code_prov"]] = {
            "code_prov": prov["code_prov"],
            "province": prov["nom"],
            **stats,
        }
        save_rows(rows_by_code)
        print(f"  -> Sauvegarde immediate : {stats}")
        time.sleep(2)

    print(f"[OK] Toutes les 8 provinces sont dans : {OUTPUT_CSV}")


if __name__ == "__main__":
    main()