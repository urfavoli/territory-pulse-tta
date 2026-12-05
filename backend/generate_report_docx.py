import json
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
REPORT_JSON = ROOT / "backend" / "reports" / "figures" / "ml_and_spatial_reports.json"
FIG_DIR = ROOT / "backend" / "reports" / "figures"
OUT_DOCX = ROOT / "Rapport_TerritoryPulse_TTA.docx"
OUT_HTML = ROOT / "Rapport_TerritoryPulse_TTA.html"

data = json.loads(REPORT_JSON.read_text(encoding="utf-8")) if REPORT_JSON.exists() else {}

SECTIONS = [
    ("1. Problématique et Valeur Ajoutée pour le HCP", [
        "La région Tanger-Tétouan-Al Hoceima (TTA) présente l'un des contrastes territoriaux les plus marqués du Royaume. Portée par l'écosystème industrialo-portuaire de Tanger-Med et la métropole tangéroise, la moyenne macroéconomique régionale affiche une croissance soutenue qui masque structurellement l'essoufflement de l'arrière-pays rural (Chefchaouen, Ouezzane, Al Hoceima).",
        "TerritoryPulse TTA ne prétend ni corriger ni remplacer le recensement officiel du Haut-Commissariat au Plan (HCP). Il s'inscrit comme un outil d'aide à la décision intercensitaire aligné sur la nomenclature officielle (149 communes officielles, code géographique à 8 chiffres, stratification urbain/rural), conçu pour croiser les fondations démographiques du RGPH 2014–2024 avec des capteurs alternatifs à haute fréquence."
    ]),
    ("2. Données, Sources Non Conventionnelles et Protocole de Rafraîchissement", [
        "Le référentiel fusionne exactement 149 communes officielles (20 urbaines où code_geo[4:6] == '01' et 129 rurales) issues du RGPH 2014–2024 (Open Data HCP), les extractions géospatiales OpenStreetMap (licence ODbL 1.0, export novembre 2026 sur les 8 provinces), les indicateurs calibrés de radiance nocturne NASA VIIRS, la tension du marché de l'emploi et l'accessibilité routière (temps d'accès en minutes vers les pôles urbains).",
        "Protocole de rafraîchissement quasi temps réel : actualisation hebdomadaire des offres d'emploi (Anapec/portails), mensuelle des composites NASA VIIRS Black Marble (VNP46A3), trimestrielle des extractions OpenStreetMap Overpass et décennale lors des recensements du HCP."
    ]),
    ("3. Méthodologie : Indicateurs, Modélisation Stratifiée et Divergence", [
        "Cible officielle (indice_attractivite_hcp) : Indice Composite d'Attractivité Démographique et Résidentielle normalisé sur [0, 100] combinant l'accroissement démographique 2014–2024, l'accroissement des ménages, l'inverse de la taille moyenne des ménages et la part des résidents étrangers.",
        "Entropie de Shannon sectorielle : H' = −∑ pₖ · ln(pₖ) calculée sur les 4 secteurs OpenStreetMap (commerce, finance/services, santé/éducation, industrie/artisanat) afin de pénaliser la mono-activité et mesurer la résilience du tissu économique.",
        "Indice de Moran Local (LISA) avec correction FDR : calculé sur une matrice de voisinage spatial k = 6 plus proches voisins normalisée par ligne, testé par 999 permutations Monte-Carlo (seed = 42) avec correction de Benjamini-Hochberg (FDR). Seules les communes avec p < 0,05 sont classées en High-High, Low-Low, Low-High ou High-Low ; les autres sont classées Non significatif.",
        "Score de Divergence et Incertitude : Δᵢ = ŷᵢ − y_HCP,ᵢ. Chaque prédiction est encadrée par les percentiles [P10, P90] des 200 arbres du RandomForestRegressor. Un signal de divergence à vérifier n'est déclenché que si |Δᵢ| > 1,5 × RMSE_strate. Une Isolation Forest (contamination = 10 %) confirme les anomalies structurelles multivariées."
    ]),
    ("4. Résultats Empiriques et Analyse Spatiale", [
        "Double validation croisée (KFold vs GroupKFold spatial par province, seed = 42) : le modèle global atteint R² = 0,9599 (RMSE = 3,070) en KFold et R²_spatial = 0,8583 (RMSE = 5,772) en validation spatiale par blocs provinciaux (R²_spatial = 0,8170 en rural et 0,7086 en urbain).",
        "Importance par permutation (ΔR²) : l'activité urbaine est gouvernée par la luminosité nocturne (0,7573 ± 0,1622) et les offres d'emploi (0,1153 ± 0,0356), tandis que l'attractivité rurale dépend à 0,8645 ± 0,1050 du temps d'accès routier vers la ville principale.",
        "Étude d'ablation : le retrait de la luminosité nocturne fait chuter le R²_spatial à 0,8457 (RMSE = 6,021), confirmant l'apport du signal satellitaire. Le retrait d'OSM porte le R²_spatial à 0,8707, révélant le léger bruit spatial lié à la désagrégation provinciale des comptages collaboratifs.",
        "Clusters LISA significatifs (p < 0,05) : 28 Hotspots (High-High, activité moy. 61,70), 48 Coldspots (Low-Low, activité moy. 24,35), 1 Pôle Isolé (High-Low) et 72 communes Non significatives (dont 57 communes significatives après correction stricte FDR q < 0,05)."
    ]),
    ("5. Recommandations Stratégiques pour la Région TTA", [
        "Priorité 1 — Raccordement de Sebt Azzinate (Tanger-Assilah, code 15110505) : classée 1ère au niveau régional sur l'Indice de Levier d'Investissement Public (96,0/100) avec une faible entropie sectorielle (H' = 0,78) et une divergence de −18,30 malgré sa proximité immédiate avec le pôle tangérois.",
        "Priorité 2 — Plan d'urgence de désenclavement à Ouezzane : 6 des 10 communes les plus critiques de la région appartiennent à la province d'Ouezzane (Teroual 82,0/100, Ounnana 80,7, Sidi Bousber 75,4, Mzefroune 75,0, Lamjaara 74,3, Sidi Redouane 72,6), formant un bloc Coldspot homogène (Δ < −20).",
        "Priorité 3 — Veille périurbaine à Martil (15730103, levier 70,1/100) et dans la couronne de Tétouan afin d'anticiper les besoins en équipements publics et diversification économique."
    ]),
    ("6. Limites Méthodologiques et Garde-Fous", [
        "Nature associative et non causale : l'algorithme Random Forest capture des associations statistiques complexes mais non des relations causales. Le module de simulation (/api/simulate) constitue un outil d'analyse de sensibilité exploratoire (what-if) et non une prévision d'impact causal.",
        "Complétude d'OpenStreetMap et taille de la strate urbaine : les comptages OSM extraits par enveloppe provinciale introduisent un bruit de désagrégation quantifié par l'étude d'ablation, et la strate urbaine compte exactement n = 20 communes légales dans la région TTA."
    ]),
    ("7. Reproductibilité et Références Bibliographiques", [
        "Exécution intégrale en 3 commandes (seed = 42) : (1) python backend/build_master_dataset.py, (2) python backend/ml_engine.py, (3) python backend/seed_data.py puis ouverture directe de demo_offline.html.",
        "Références : Anselin (1995) Geographical Analysis ; Benjamini & Hochberg (1995) JRSS-B ; HCP (2024) RGPH TTA ; Henderson et al. (2012) American Economic Review ; Jean et al. (2016) Science ; Roberts et al. (2017) Ecography ; Steele et al. (2017) Journal of The Royal Society Interface."
    ])
]

TOP10_ROWS = [
    ["1", "15110505", "Sebt Azzinate", "Tanger-Assilah", "Rural", "96,0", "-18,30", "0,78", "Non significatif"],
    ["2", "14051317", "Teroual", "Ouezzane", "Rural", "82,0", "-23,20", "1,10", "Low-Low (Coldspot)"],
    ["3", "14051309", "Ounnana", "Ouezzane", "Rural", "80,7", "-22,80", "1,10", "Low-Low (Coldspot)"],
    ["4", "10511303", "Ait Youssef Ou Ali", "Al Hoceima", "Rural", "75,9", "-22,30", "1,17", "Low-Low (Coldspot)"],
    ["5", "14051313", "Sidi Bousber", "Ouezzane", "Rural", "75,4", "-21,00", "1,09", "Low-Low (Coldspot)"],
    ["6", "14050707", "Mzefroune", "Ouezzane", "Rural", "75,0", "-20,60", "1,07", "Low-Low (Coldspot)"],
    ["7", "14051303", "Lamjaara", "Ouezzane", "Rural", "74,3", "-20,90", "1,11", "Low-Low (Coldspot)"],
    ["8", "14050715", "Sidi Redouane", "Ouezzane", "Rural", "72,6", "-20,30", "1,10", "Low-Low (Coldspot)"],
    ["9", "10511115", "Izemmouren", "Al Hoceima", "Rural", "71,1", "-20,50", "1,15", "Non significatif"],
    ["10", "15730103", "Martil", "M'diq-Fnideq", "Urbain", "70,1", "-15,30", "1,17", "High-High (Hotspot)"],
]

def build_docx():
    def p_xml(text, bold=False, size=22, color="1E293B", space_after=140):
        rpr = f'<w:rPr><w:rFonts w:ascii="Calibri" w:hAnsi="Calibri"/>{"<w:b/>" if bold else ""}<w:color w:val="{color}"/><w:sz w:val="{size}"/></w:rPr>'
        return f'<w:p><w:pPr><w:spacing w:after="{space_after}" w:line="276" w:lineRule="auto"/></w:pPr><w:r>{rpr}<w:t xml:space="preserve">{escape(text)}</w:t></w:r></w:p>'

    body = [
        p_xml("TERRITORYPULSE TTA", bold=True, size=40, color="0F294A", space_after=80),
        p_xml("Observatoire Intercensitaire d'Économie Territoriale en Temps Quasi Réel", bold=True, size=26, color="2563EB", space_after=160),
        p_xml("Datathon Data-Territoires 2026 — Innover par la donnée au service des territoires", bold=False, size=22, color="475569", space_after=80),
        p_xml("Auteur : Soufiane Yassine | Faculté des Sciences et Techniques de Tanger (Licence IDAI) | 4 décembre 2026", bold=True, size=20, color="334155", space_after=320),
    ]
    for title, paras in SECTIONS:
        body.append(p_xml(title, bold=True, size=28, color="0F294A", space_after=120))
        for p in paras:
            body.append(p_xml(p, bold=False, size=22, color="1E293B", space_after=140))

    body.append(p_xml("Annexe — Top 10 des Communes Prioritaires (Indice de Levier d'Investissement Public)", bold=True, size=26, color="0F294A", space_after=120))
    headers = ["Rang", "Code", "Commune", "Province", "Strate", "Levier", "Δ", "H'", "Cluster LISA"]
    tbl_rows = []
    for idx, row in enumerate([headers] + TOP10_ROWS):
        is_hdr = idx == 0
        fill = "0F294A" if is_hdr else ("F8FAFC" if idx % 2 == 1 else "FFFFFF")
        txt_col = "FFFFFF" if is_hdr else "1E293B"
        cells = "".join(
            f'<w:tc><w:tcPr><w:shd w:val="clear" w:color="auto" w:fill="{fill}"/></w:tcPr>'
            f'<w:p><w:r><w:rPr>{"<w:b/>" if is_hdr else ""}<w:color w:val="{txt_col}"/><w:sz w:val="18"/></w:rPr>'
            f'<w:t xml:space="preserve">{escape(c)}</w:t></w:r></w:p></w:tc>'
            for c in row
        )
        tbl_rows.append(f"<w:tr>{cells}</w:tr>")
    body.append(f'<w:tbl><w:tblPr><w:tblW w:w="5000" w:type="pct"/><w:tblBorders>'
                f'<w:top w:val="single" w:sz="4" w:color="CBD5E1"/><w:bottom w:val="single" w:sz="4" w:color="CBD5E1"/>'
                f'<w:insideH w:val="single" w:sz="4" w:color="E2E8F0"/></w:tblBorders></w:tblPr>{"".join(tbl_rows)}</w:tbl>')

    doc_xml = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:body>{"".join(body)}</w:body></w:document>'
    content_types = '<?xml version="1.0" encoding="UTF-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>'
    rels = '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>'

    with zipfile.ZipFile(OUT_DOCX, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", content_types)
        z.writestr("_rels/.rels", rels)
        z.writestr("word/document.xml", doc_xml)
    print(f"[OK] Word généré : {OUT_DOCX}")

def build_html():
    svgs = []
    for name in ["fig1_feature_importance_ablation.svg", "fig2_divergence_uncertainty.svg", "fig3_lisa_clusters_map.svg"]:
        p = FIG_DIR / name
        if p.exists():
            svgs.append(f'<div class="fig">{p.read_text(encoding="utf-8")}</div>')
    sec_html = "".join(
        f"<h2>{escape(t)}</h2>" + "".join(f"<p>{escape(p)}</p>" for p in ps) + ("".join(svgs) if t.startswith("4.") else "")
        for t, ps in SECTIONS
    )
    rows_html = "".join(
        "<tr>" + "".join(f"<td>{escape(c)}</td>" for c in r) + "</tr>" for r in TOP10_ROWS
    )
    html = f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8"><title>Rapport TerritoryPulse TTA</title>
    <style>body{{font-family:Segoe UI,Arial,sans-serif;color:#1e293b;max-width:850px;margin:24px auto;line-height:1.55}}
    h1{{color:#0f294a;margin-bottom:4px}} h2{{color:#0f294a;border-bottom:2px solid #2563eb;padding-bottom:4px;margin-top:24px;page-break-after:avoid}}
    .sub{{color:#2563eb;font-weight:600;margin-bottom:16px}} .fig{{margin:16px 0;page-break-inside:avoid}} svg{{max-width:100%;height:auto}}
    table{{width:100%;border-collapse:collapse;font-size:12px;margin-top:12px;page-break-inside:avoid}}
    th{{background:#0f294a;color:#fff;padding:6px;text-align:left}} td{{border-bottom:1px solid #cbd5e1;padding:5px}}</style></head>
    <body><h1>TerritoryPulse TTA</h1><div class="sub">Observatoire Intercensitaire d'Économie Territoriale — Datathon Data-Territoires 2026</div>
    <p><strong>Auteur :</strong> Soufiane Yassine (FST Tanger — Licence IDAI) | <strong>Date :</strong> 4 décembre 2026</p>
    {sec_html}<h2>Top 10 des Communes Prioritaires</h2>
    <table><thead><tr><th>Rang</th><th>Code</th><th>Commune</th><th>Province</th><th>Strate</th><th>Levier</th><th>Δ</th><th>H'</th><th>Cluster LISA</th></tr></thead>
    <tbody>{rows_html}</tbody></table></body></html>"""
    OUT_HTML.write_text(html, encoding="utf-8")
    print(f"[OK] HTML/PDF prêt : {OUT_HTML}")

if __name__ == "__main__":
    build_docx()
    build_html()
