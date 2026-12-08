 TerritoryPulse TTA

Observatoire intercensitaire d'économie territoriale pour les **149 communes officielles** de la région Tanger-Tétouan-Al Hoceima (20 communes urbaines, 129 communes rurales), indexées sur le code géographique officiel à 8 chiffres du Haut-Commissariat au Plan (HCP).

**Équipe :** Nexora (Soufiane Yassine — FST Tanger, Licence IDAI)  
**Contexte :** Datathon Data-Territoires 2026 (Gel des livrables : 8 décembre 2026)

---

 Les 4 livrables du dépôt

1. **Données & dictionnaire officiel :**
   - `backend/data/processed/tta_master_dataset.csv` et `tta_master_dataset.geojson` (149 communes nettoyées et enrichies)
   - `backend/data/DATA_DICTIONARY.md` (description des 61 variables, unités, sources et licences)
2. **Code source & démo autonome hors-ligne :**
   - `demo_offline.html` : carte interactive des 149 communes ouvrable directement dans un navigateur sans serveur ni installation
   - `backend/` : pipeline ETL, modèles Random Forest stratifiés, économétrie spatiale LISA et API FastAPI
   - `frontend/` : interface web Next.js / TypeScript
3. **Rapport méthodologique et analytique :**
   - Rapport datathon.pdf` + planches vectorielles dans `backend/reports/figures/`
4. **Support de présentation :**
   - `Presentation datathon.pdf`   synthèse en 8 diapositives

---

Démarrage rapide (sans internet ni installation)

 Option A  la plus facile et la plus simple ... Consultation immédiate (1 clic)

Double-cliquez sur **`demo_offline.html`** à la racine du dépôt.

 L'application embarque les 149 polygones communaux et permet de basculer entre l'activité estimée, la divergence par rapport au RGPH 2014–2024, les clusters spatiaux LISA et l'indice de priorité d'investissement.




 Option B — Reproduire le pipeline complet (3 commandes)
Depuis la racine `nexora/` (Python 3.10+ avec `numpy`, `pandas`, `scikit-learn`, `fastapi`, `uvicorn`) :

```powershell
# 1. Fusionner les données RGPH/OSM/VIIRS, calculer Shannon H' et LISA (999 permutations + FDR)
python backend/build_master_dataset.py

# 2. Entraîner les modèles urbain/rural (KFold & GroupKFold spatial) et générer les figures SVG
python backend/ml_engine.py

# 3. Alimenter la base locale SQLite (backend/territory_pulse.db)
python backend/seed_data.py

Option C :
# Terminal 1 : Démarrer le serveur API et le simulateur port 8000
python -m uvicorn --app-dir backend main:app --host 127.0.0.1 --port 8000

# Terminal 2 : Démarrer l'interface Next.js (port 3000, si node_modules est présent)
cd frontend
npm run dev