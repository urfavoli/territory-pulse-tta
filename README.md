# TerritoryPulse TTA — Datathon Data-Territoires 2026
**Système Décisionnel d'Évaluation Haute Fréquence & Simulateur de Résilience Territoriale**  
*Région Tanger-Tétouan-Al Hoceima (TTA) — Maroc*

---

## 🎯 Contexte & Problématique Territoriale

La région Tanger-Tétouan-Al Hoceima (TTA) présente une dynamique à double vitesse emblématique :
1. **L'Axe Atlantique & Détroit hyper-connecté :** Métropole de Tanger, mégaport mondial **Tanger Med** (Fahs-Anjra), zones franches automobiles (TFZ / Renault Tanger), pôle balnéaire de Tamuda Bay (M'diq-Fnideq).
2. **L'Arrière-pays Rifain enclavé :** Hautes montagnes de Chefchaouen (Bab Taza, Jebha), collines pré-rifaines d'Ouezzane (Zoumi), et plateaux isolés d'Al Hoceima (Targuist), caractérisés par un relief difficile, un temps d'accès élevé aux services essentiels, et une vulnérabilité accrue aux aléas climatiques.

### Le Piège du « Biais de la Moyenne »
Si un décideur public se fie à la moyenne régionale globale (ex: indice d'activité estimé à **54.2 pts**), les investissements colossaux et l'hyper-activité logistique de Tanger-Med (**84.6 pts**) masquent le décrochage sévère des douars enclavés (**~21 pts**).  
**TerritoryPulse TTA** résout cette asymétrie d'information par la décomposition spatiale fine et l'estimation continue en temps réel.

---

## 🔬 Fondements Méthodologiques (Steele et al., 2017)

Inspiré des travaux de référence sur la cartographie de la pauvreté et de l'activité économique par fusion de données satellites et mobiles (*Steele et al., 2017, Nature/World Bank*), le moteur s'appuie sur 5 signaux non-conventionnels haute fréquence :

| Indicateur | Proxy de Mesure | Rôle dans le Modèle |
| :--- | :--- | :--- |
| `luminosite_nocturne` | Satellite VIIRS / DMSP-OLS ($nW/cm^2/sr$) | Proxy d'électrification, d'activité industrielle et commerciale nocturne |
| `densite_poi` | OpenStreetMap ($POI/km^2$) | Offre de services de proximité (santé, éducation, banques, commerces) |
| `offres_emploi_freq` | Scraping web haute fréquence | Dynamisme immédiat du marché de l'emploi formel |
| `indice_mobilite` | Flux pendulaires et routiers ($0-100$) | Connectivité, attractivité économique et intensité des échanges |
| `temps_acces_ville_min`| Temps de trajet pôle >50k hab ($min$) | Friction géographique, degré d'isolement et d'enclavement |
| `score_hcp_reference` | Baseline officielle HCP ($0-100$) | Ancrage institutionnel (Haut-Commissariat au Plan) |

---

## ⚙️ Architecture Technique (100% Offline-First)

Conformément à la contrainte critique de connectivité mobile limitée :
- **Aucune dépendance à Docker** ni à de lourds modèles deep learning (PyTorch/TensorFlow).
- **Stockage local :** Base relationnelle embarquée SQLite (`backend/territory_pulse.db`).
- **Data Science :** Double modèle `RandomForestRegressor` Scikit-Learn :
  - **Sous-modèle Urbain :** Calibré pour capter la sensibilité à l'emploi formel, aux POI et à la luminosité.
  - **Sous-modèle Rural :** Calibré pour capturer la friction exponentielle de l'enclavement et la mobilité de subsistance.
- **Frontend Next.js App Router (Dark Mode) :**
  - Carte choroplèthe vectorielle SVG/GeoJSON de la région TTA **100% autonome sans connexion internet** (pas de dépendance bloquante envers des tuiles distantes).
  - Simulateur de choc économique avec sliders interactifs en temps réel.
  - Recommandation prescriptive d'allocation budgétaire du **Fonds de Péréquation Territoriale**.

---

## 📁 Arborescence du Projet

```text
nexora/
├── backend/
│   ├── .venv/                   # Environnement virtuel Python local
│   ├── data/
│   │   └── territories.geojson  # GeoJSON des 20 territoires TTA
│   ├── main.py                  # API FastAPI (CORS, /territories, /simulate, /kpis)
│   ├── ml_engine.py             # Double RandomForestRegressor (Urbain/Rural)
│   ├── requirements.txt         # fastapi, uvicorn, pandas, scikit-learn, pydantic
│   ├── run_backend.bat          # Lanceur automatique Windows
│   ├── seed_data.py             # Générateur dataset réaliste + SQLite
│   └── territory_pulse.db       # Base de données locale SQLite
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── globals.css      # Thème sombre, transitions et scrollbars
│   │   │   ├── layout.tsx       # Root layout Next.js
│   │   │   └── page.tsx         # Dashboard 3 colonnes réactif
│   │   ├── components/
│   │   │   ├── DecisionPanel.tsx# Fiche zone, biais Tanger-Med, allocation fonds
│   │   │   ├── Header.tsx       # Barres de stats régionales & statut réseau
│   │   │   ├── SidebarFilters.tsx# Filtres strate/province & Sliders de choc
│   │   │   └── TerritoryMap.tsx # Carte choroplèthe vectorielle 100% Offline
│   │   ├── data/
│   │   │   └── fallbackTerritories.ts # Cache local autonome
│   │   └── types/
│   │       └── index.ts         # Types TypeScript stricts
│   ├── next.config.mjs
│   ├── package.json
│   ├── postcss.config.js
│   ├── run_frontend.bat         # Lanceur automatique Windows
│   ├── tailwind.config.js
│   └── tsconfig.json
├── run_all.bat                  # Lance Backend + Frontend en 1 clic
└── README.md
```

---

## 🚀 Démarrage Rapide

### 1. Démarrage en 1 Clic (Recommandé sous Windows)
Double-cliquez simplement sur :
```bat
run_all.bat
```

### 2. Démarrage Manuel

#### Backend (FastAPI) :
```bash
cd backend
# Si l'environnement virtuel n'est pas encore créé :
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt

# Initialiser la base SQLite & GeoJSON :
.venv\Scripts\python seed_data.py

# Démarrer le serveur API :
.venv\Scripts\uvicorn main:app --host 127.0.0.1 --port 8000 --reload
```
- API Swagger interactive : [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)

#### Frontend (Next.js) :
```bash
cd frontend
npm install --prefer-offline
npm run dev
```
- Dashboard interactif : [http://localhost:3000](http://localhost:3000)

---

## 📡 Spécification de l'API Backend

### `GET /api/territories`
Retourne les 20 territoires des 8 provinces avec polygones GeoJSON et scores ML calculés.
- Paramètres optionnels : `?province=Chefchaouen` ou `?strate=rural`.

### `POST /api/simulate`
Simule en direct un choc territorial.
**Exemple de requête :**
```json
{
  "territory_code": "TTA-CHF-02",
  "variations": {
    "luminosite_nocturne": -30.0,
    "offres_emploi_freq": -35.0,
    "temps_acces_ville_min": 40.0
  }
}
```
**Réponse :**
```json
{
  "territoire_nom": "Bab Taza & Haut Rif",
  "baseline": {
    "scores": { "indice_activite_temps_reel": 21.0, "score_alerte_inegalite": 82.5 }
  },
  "simulation": {
    "delta_activite": -3.8,
    "delta_alerte": +6.2
  },
  "analyse_choc": {
    "severite": "CRITIQUE",
    "recommandation_fonds": "8.8 M MAD",
    "actions_prioritaires": [
      "Déclenchement du Fonds Spécial de Résilience Territoriale TTA",
      "Subvention logistique pour le désenclavement des marchés ruraux hebdomadaires"
    ]
  }
}
```

---

## 🏆 Présentation au Datathon 2026
- **Axe Littoral vs Arrière-pays :** Démontre la rupture entre Tanger (82 pts) et Bab Taza (21 pts).
- **Simulateur Interactif :** Permet aux membres du jury d'ajuster les curseurs en direct pour tester la résilience des politiques publiques.
- **Offline-First :** Démonstration infaillible même en salle blanche sans accès Wi-Fi.
