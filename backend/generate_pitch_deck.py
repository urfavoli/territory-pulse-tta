"""Generate 8-slide print-ready HTML pitch deck for TerritoryPulse TTA."""

import json
from pathlib import Path


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    figures_dir = root / "backend" / "reports" / "figures"
    reports_path = figures_dir / "ml_and_spatial_reports.json"

    with reports_path.open("r", encoding="utf-8") as f:
        reports = json.load(f)

    fig1_svg = (figures_dir / "fig1_feature_importance_ablation.svg").read_text(encoding="utf-8")
    fig2_svg = (figures_dir / "fig2_divergence_uncertainty.svg").read_text(encoding="utf-8")
    fig3_svg = (figures_dir / "fig3_lisa_clusters_map.svg").read_text(encoding="utf-8")

    ml = reports["metrics_ml"]
    g_kf = ml["global"]["kfold"]
    g_sg = ml["global"]["spatial_group_kfold"]
    u_sg = ml["urbain"]["spatial_group_kfold"]
    r_sg = ml["rural"]["spatial_group_kfold"]
    moran = reports.get("moran_clusters_tta", {})
    counts = moran.get("counts", {})

    html = f"""<!DOCTYPE html>
<html lang="fr">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Pitch TerritoryPulse TTA — Datathon Data-Territoires 2026</title>
  <style>
    @page {{
      size: A4 landscape;
      margin: 0;
    }}
    * {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }}
    body {{
      font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif;
      background: #0f172a;
      color: #f8fafc;
      -webkit-print-color-adjust: exact;
      print-color-adjust: exact;
    }}
    .slide {{
      width: 297mm;
      height: 210mm;
      padding: 14mm 18mm;
      background: linear-gradient(135deg, #0b1120 0%, #0f172a 60%, #111827 100%);
      position: relative;
      overflow: hidden;
      page-break-after: always;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      border-bottom: 1px solid #1e293b;
    }}
    .slide:last-child {{
      page-break-after: auto;
    }}
    .header-bar {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      border-bottom: 1px solid #1e293b;
      padding-bottom: 8px;
      margin-bottom: 12px;
    }}
    .tag {{
      font-size: 10px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.08em;
      color: #22d3ee;
      background: rgba(34, 211, 238, 0.1);
      border: 1px solid rgba(34, 211, 238, 0.3);
      padding: 4px 10px;
      border-radius: 999px;
    }}
    .slide-num {{
      font-size: 11px;
      color: #94a3b8;
      font-weight: 600;
    }}
    h1 {{
      font-size: 34px;
      line-height: 1.15;
      font-weight: 800;
      background: linear-gradient(90deg, #ffffff, #38bdf8);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      margin-bottom: 10px;
    }}
    h2 {{
      font-size: 24px;
      font-weight: 700;
      color: #f8fafc;
      margin-bottom: 10px;
    }}
    h3 {{
      font-size: 14px;
      font-weight: 700;
      color: #38bdf8;
      margin-bottom: 6px;
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }}
    p, li {{
      font-size: 13px;
      line-height: 1.45;
      color: #cbd5e1;
    }}
    .grid-2 {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 16px;
      flex: 1;
      align-items: stretch;
    }}
    .grid-3 {{
      display: grid;
      grid-template-columns: repeat(3, 1fr);
      gap: 14px;
      flex: 1;
    }}
    .card {{
      background: rgba(30, 41, 59, 0.55);
      border: 1px solid #334155;
      border-radius: 12px;
      padding: 14px 16px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
    }}
    .kpi-val {{
      font-size: 28px;
      font-weight: 800;
      color: #22d3ee;
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      margin: 4px 0;
    }}
    .svg-box {{
      background: #ffffff;
      border-radius: 10px;
      padding: 8px;
      display: flex;
      align-items: center;
      justify-content: center;
      height: 100%;
      max-height: 132mm;
      overflow: hidden;
    }}
    .svg-box svg {{
      width: 100%;
      height: auto;
      max-height: 126mm;
    }}
    .footer {{
      display: flex;
      justify-content: space-between;
      font-size: 10px;
      color: #64748b;
      border-top: 1px solid #1e293b;
      padding-top: 8px;
      margin-top: 10px;
    }}
    ul {{
      padding-left: 18px;
    }}
    li {{
      margin-bottom: 6px;
    }}
    .pill {{
      display: inline-block;
      padding: 3px 8px;
      border-radius: 6px;
      font-size: 11px;
      font-weight: 700;
      margin-right: 6px;
    }}
    .pill-em {{ background: rgba(16, 185, 129, 0.15); color: #34d399; border: 1px solid rgba(16, 185, 129, 0.4); }}
    .pill-rose {{ background: rgba(244, 63, 94, 0.15); color: #fb7185; border: 1px solid rgba(244, 63, 94, 0.4); }}
    .pill-amb {{ background: rgba(245, 158, 11, 0.15); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.4); }}
  </style>
</head>
<body>

  <!-- SLIDE 1 : TITRE -->
  <section class="slide">
    <div class="header-bar">
      <span class="tag">Datathon Data-Territoires 2026 · Jury HCP / INSEA</span>
      <span class="slide-num">01 / 08</span>
    </div>
    <div style="my: auto; display: flex; flex-direction: column; justify-content: center; flex: 1;">
      <h1>TerritoryPulse TTA</h1>
      <p style="font-size: 18px; color: #e2e8f0; max-width: 82%; margin-bottom: 22px;">
        Observatoire Intercensitaire Haute Fréquence &amp; Économétrie Spatiale pour les <strong>149 Communes Officielles</strong> de la Région Tanger-Tétouan-Al Hoceima.
      </p>
      <div class="grid-3" style="flex: 0;">
        <div class="card">
          <h3>Couverture Officielle</h3>
          <div class="kpi-val">149</div>
          <p>Communes (Code HCP 8 chiffres) · 8 provinces · Strates Urbain (20) &amp; Rural (129).</p>
        </div>
        <div class="card">
          <h3>Validation Spatiale</h3>
          <div class="kpi-val">R² = {g_sg['r2']}</div>
          <p>GroupKFold par province (RMSE = {g_sg['rmse']}, MAE = {g_sg['mae']}) — zéro fuite spatiale.</p>
        </div>
        <div class="card">
          <h3>Économétrie LISA</h3>
          <div class="kpi-val">999 perm.</div>
          <p>Autocorrélation spatiale (k=6 voisins) avec correction Benjamini-Hochberg (FDR).</p>
        </div>
      </div>
    </div>
    <div class="footer">
      <span>TerritoryPulse TTA — Code Freeze Datathon 2026</span>
      <span>Export PDF : Ctrl + P (A4 Paysage)</span>
    </div>
  </section>

  <!-- SLIDE 2 : PROBLÉMATIQUE & BIAIS DE LA MOYENNE -->
  <section class="slide">
    <div class="header-bar">
      <span class="tag">02 · Problématique Territoriale</span>
      <span class="slide-num">02 / 08</span>
    </div>
    <h2>Le Défi : Sortir de l'Angle Mort Intercensitaire &amp; du Biais de la Moyenne</h2>
    <div class="grid-2">
      <div class="card">
        <h3>Limites du suivi classique</h3>
        <ul>
          <li><strong>Asymétrie temporelle :</strong> Le RGPH (2014–2024) offre la référence démographique officielle, mais les dynamiques économiques évoluent entre deux recensements.</li>
          <li><strong>Biais de la moyenne régionale :</strong> L'effet d'entraînement du pôle Tanger-Med / littoral masque les vulnérabilités structurelles de l'arrière-pays rifain.</li>
          <li><strong>Besoin décisionnel :</strong> Identifier objectivement où l'activité réelle diverge du recensement et où l'investissement public a le plus fort effet de levier.</li>
        </ul>
      </div>
      <div class="card">
        <h3>Réponse TerritoryPulse TTA</h3>
        <ul>
          <li><strong>Fusion multi-sources :</strong> Référentiel HCP RGPH 2014–2024 + signaux haute fréquence (luminosité nocturne, POI OSM, offres d'emploi, mobilité, accessibilité).</li>
          <li><strong>Terminologie rigoureuse :</strong>
            <br/><span class="pill pill-em">Signal de divergence positive à vérifier</span>
            <br/><span class="pill pill-rose">Signal de divergence négative à vérifier</span>
            <br/><span class="pill pill-amb">Aligné (±1,5 RMSE)</span>
          </li>
          <li><strong>100 % reproductible &amp; hors-ligne :</strong> Base SQLite, GeoJSON, rapport et démo autonome.</li>
        </ul>
      </div>
    </div>
    <div class="footer">
      <span>TerritoryPulse TTA — Observatoire Intercensitaire</span>
      <span>02 / 08</span>
    </div>
  </section>

  <!-- SLIDE 3 : ARCHITECTURE & PIPELINE -->
  <section class="slide">
    <div class="header-bar">
      <span class="tag">03 · Architecture &amp; Données</span>
      <span class="slide-num">03 / 08</span>
    </div>
    <h2>Pipeline Data-Science &amp; Architecture Décisionnelle</h2>
    <div class="grid-3">
      <div class="card">
        <h3>1. Couche Données (149 Communes)</h3>
        <p><strong>tta_master_dataset.csv / .geojson</strong> + <strong>territory_pulse.db</strong> (SQLite).</p>
        <ul>
          <li>Clé unique : <code>code_geo</code> (8 chiffres HCP).</li>
          <li>Entropie de Shannon (H') sur la diversité sectorielle OSM.</li>
          <li>Temps d'accès routier vers les pôles urbains.</li>
        </ul>
      </div>
      <div class="card">
        <h3>2. Moteur ML &amp; Spatial</h3>
        <p><strong>Random Forest Stratifié (200 arbres, seed=42)</strong> + <strong>LISA</strong>.</p>
        <ul>
          <li>Intervalles de confiance [P10 – P90] à 80 %.</li>
          <li>K-Fold standard : R² = {g_kf['r2']} (RMSE = {g_kf['rmse']}).</li>
          <li>GroupKFold spatial (8 provinces) : R² = {g_sg['r2']}.</li>
        </ul>
      </div>
      <div class="card">
        <h3>3. Interface &amp; Livrables</h3>
        <p><strong>Next.js + FastAPI</strong> et <strong>demo_offline.html</strong>.</p>
        <ul>
          <li>Carte choroplèthe interactive (Activité, Divergence, LISA).</li>
          <li>Simulateur de Sensibilité (What-If) non-causal.</li>
          <li>Indice Levier d'Investissement (/100).</li>
        </ul>
      </div>
    </div>
    <div class="footer">
      <span>TerritoryPulse TTA — Pipeline Reproductible</span>
      <span>03 / 08</span>
    </div>
  </section>

  <!-- SLIDE 4 : MODÈLE ML & ABLATION -->
  <section class="slide">
    <div class="header-bar">
      <span class="tag">04 · Modélisation ML &amp; Importance des Variables</span>
      <span class="slide-num">04 / 08</span>
    </div>
    <h2>Random Forest Stratifié : Validation Spatiale &amp; Ablation</h2>
    <div class="grid-2" style="grid-template-columns: 1.5fr 1fr;">
      <div class="svg-box">{fig1_svg}</div>
      <div class="card">
        <h3>Performances Exactes</h3>
        <ul>
          <li><strong>Global K-Fold (5-fold) :</strong> R² = {g_kf['r2']} | RMSE = {g_kf['rmse']}</li>
          <li><strong>Global GroupKFold (Spatial) :</strong> R² = {g_sg['r2']} | RMSE = {g_sg['rmse']}</li>
          <li><strong>Strate Urbaine (n=20) :</strong> GroupKFold R² = {u_sg['r2']}</li>
          <li><strong>Strate Rurale (n=129) :</strong> GroupKFold R² = {r_sg['r2']}</li>
        </ul>
        <p style="margin-top: 8px; font-size: 12px; color: #94a3b8;">
          La stratification Urbain/Rural capture des déterminants distincts : luminosité nocturne &amp; emploi en zone urbaine vs accessibilité &amp; désenclavement en zone rurale.
        </p>
      </div>
    </div>
    <div class="footer">
      <span>Source : backend/reports/figures/fig1_feature_importance_ablation.svg</span>
      <span>04 / 08</span>
    </div>
  </section>

  <!-- SLIDE 5 : DIVERGENCE & INCERTITUDE -->
  <section class="slide">
    <div class="header-bar">
      <span class="tag">05 · Divergence Intercensitaire &amp; Incertitude</span>
      <span class="slide-num">05 / 08</span>
    </div>
    <h2>Détection des Signaux de Divergence (Δᵢ) avec Intervalles [P10–P90]</h2>
    <div class="grid-2" style="grid-template-columns: 1.5fr 1fr;">
      <div class="svg-box">{fig2_svg}</div>
      <div class="card">
        <h3>Lecture Méthodologique</h3>
        <ul>
          <li><strong>Divergence (Δᵢ) :</strong> Écart entre l'activité captée aujourd'hui et l'indice d'attractivité HCP (RGPH 2014–2024).</li>
          <li><strong>Zone d'incertitude (±1,5 RMSE) :</strong> Évite les faux positifs statistiques sur les petites communes.</li>
          <li><strong>Signaux à vérifier :</strong> Les communes hors bande signalent soit un dynamisme non encore capté, soit un décrochage nécessitant une priorisation.</li>
        </ul>
      </div>
    </div>
    <div class="footer">
      <span>Source : backend/reports/figures/fig2_divergence_uncertainty.svg</span>
      <span>05 / 08</span>
    </div>
  </section>

  <!-- SLIDE 6 : ÉCONOMÉTRIE SPATIALE LISA -->
  <section class="slide">
    <div class="header-bar">
      <span class="tag">06 · Économétrie Spatiale LISA (FDR)</span>
      <span class="slide-num">06 / 08</span>
    </div>
    <h2>Clusters Locaux de Moran (k=6 voisins, 999 permutations, FDR)</h2>
    <div class="grid-2" style="grid-template-columns: 1.5fr 1fr;">
      <div class="svg-box">{fig3_svg}</div>
      <div class="card">
        <h3>Distribution des Clusters (149 Communes)</h3>
        <ul>
          <li><strong>High-High (Pôles moteurs) :</strong> {counts.get('High-High', 0)} communes</li>
          <li><strong>Low-Low (Poches de fragilité) :</strong> {counts.get('Low-Low', 0)} communes</li>
          <li><strong>Low-High (Enclaves en marge de pôles) :</strong> {counts.get('Low-High', 0)} communes</li>
          <li><strong>High-Low (Pôles isolés) :</strong> {counts.get('High-Low', 0)} communes</li>
          <li><strong>Non significatif (FDR) :</strong> {counts.get('Non significatif', 0)} communes</li>
        </ul>
        <p style="font-size: 12px; color: #94a3b8;">
          La correction Benjamini-Hochberg (FDR) garantit la robustesse face aux tests multiples sur 149 communes.
        </p>
      </div>
    </div>
    <div class="footer">
      <span>Source : backend/reports/figures/fig3_lisa_clusters_map.svg</span>
      <span>06 / 08</span>
    </div>
  </section>

  <!-- SLIDE 7 : SIMULATEUR & INDICE LEVIER -->
  <section class="slide">
    <div class="header-bar">
      <span class="tag">07 · Aide à la Décision &amp; Simulation</span>
      <span class="slide-num">07 / 08</span>
    </div>
    <h2>Indice Levier d'Investissement &amp; Simulateur de Sensibilité (What-If)</h2>
    <div class="grid-2">
      <div class="card">
        <h3>Indice Levier d'Investissement (/100)</h3>
        <ul>
          <li><strong>Composite transparent :</strong> Combine le déficit de divergence (Δᵢ), la sous-diversification sectorielle (H' de Shannon) et l'effet d'entraînement spatial (LISA).</li>
          <li><strong>Usage :</strong> Classer les communes prioritaires pour l'allocation de fonds régionaux et le désenclavement rural.</li>
        </ul>
      </div>
      <div class="card">
        <h3>Simulateur de Sensibilité (What-If)</h3>
        <ul>
          <li><strong>Scénarios préconfigurés :</strong> Isolement hivernal Rif, Choc tourisme, Plan de relance routier.</li>
          <li><strong>Garde-fou scientifique :</strong> <em>Simulation associative exploratoire (Random Forest) — mesure la sensibilité statistique, non un impact causal garanti.</em></li>
        </ul>
      </div>
    </div>
    <div class="footer">
      <span>TerritoryPulse TTA — Transparence &amp; Rigueur Statistique</span>
      <span>07 / 08</span>
    </div>
  </section>

  <!-- SLIDE 8 : CONCLUSION & LIVRABLES -->
  <section class="slide">
    <div class="header-bar">
      <span class="tag">08 · Conclusion &amp; Livrables</span>
      <span class="slide-num">08 / 08</span>
    </div>
    <h2>4 Livrables Prêts pour le Jury (100 % Reproductibles &amp; Hors-Ligne)</h2>
    <div class="grid-2">
      <div class="card">
        <h3>Livrables Techniques</h3>
        <ul>
          <li><strong>1. Application Web Full-Stack :</strong> Frontend Next.js + API FastAPI + SQLite (<code>territory_pulse.db</code>).</li>
          <li><strong>2. Démo Autonome Zéro-Dépendance :</strong> <code>demo_offline.html</code> (149 communes embarquées).</li>
          <li><strong>3. Données &amp; Dictionnaire :</strong> <code>tta_master_dataset.csv</code>, <code>.geojson</code> &amp; <code>DATA_DICTIONARY.md</code>.</li>
          <li><strong>4. Rapports &amp; Pitch :</strong> Figures SVG, <code>Rapport_TerritoryPulse_TTA.pdf</code> &amp; <code>Pitch_TerritoryPulse_TTA.html</code>.</li>
        </ul>
      </div>
      <div class="card" style="justify-content: center; align-items: center; text-align: center;">
        <h3 style="font-size: 16px;">Merci pour votre attention</h3>
        <div class="kpi-val" style="font-size: 24px; margin: 12px 0;">TerritoryPulse TTA</div>
        <p>Datathon Data-Territoires 2026<br/>Région Tanger-Tétouan-Al Hoceima</p>
      </div>
    </div>
    <div class="footer">
      <span>TerritoryPulse TTA — Code Freeze 2026</span>
      <span>08 / 08</span>
    </div>
  </section>

</body>
</html>
"""

    out_path = root / "Pitch_TerritoryPulse_TTA.html"
    out_path.write_text(html, encoding="utf-8")
    print(f"Generated {out_path} ({out_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
