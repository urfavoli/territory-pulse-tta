"""
ml_engine.py
Moteur d'Intelligence Territoriale pour TerritoryPulse TTA (Datathon Data-Territoires 2026).
Double modèle RandomForestRegressor :
- Sous-modèle calibré pour les zones urbaines (sensibilité aux flux économiques et tertiaires)
- Sous-modèle calibré pour les zones rurales (sensibilité à l'enclavement et aux accès essentiels)
Inspiré par les méthodologies de Steele et al. (2017) pour l'estimation haute fréquence de l'activité.
Supporte Scikit-Learn avec fallback embarqué ultra-léger 100% hors-ligne.
"""

import math
from typing import Dict, Any, Tuple, List

FEATURE_COLS = [
    "luminosite_nocturne",
    "densite_poi",
    "offres_emploi_freq",
    "indice_mobilite",
    "temps_acces_ville_min"
]

# Essai d'import Scikit-Learn / Pandas
try:
    import numpy as np
    import pandas as pd
    from sklearn.ensemble import RandomForestRegressor
    HAS_SKLEARN = True
except ImportError:
    HAS_SKLEARN = False

class FallbackDecisionTree:
    """Arbre de régression décisionnelle calibré pour environnement contraint sans dépendance externe."""
    def __init__(self, mode: str = "urbain"):
        self.mode = mode

    def predict_one(self, feats: Dict[str, float]) -> float:
        lum = feats.get("luminosite_nocturne", 10.0)
        poi = feats.get("densite_poi", 5.0)
        emp = feats.get("offres_emploi_freq", 10.0)
        mob = feats.get("indice_mobilite", 30.0)
        acc = feats.get("temps_acces_ville_min", 40.0)

        if self.mode == "urbain":
            # Poids fort sur l'emploi, la luminosité industrielle/commerciale et la mobilité
            score = (
                0.28 * lum +
                0.35 * (poi * 1.5) +
                0.32 * emp +
                0.22 * mob -
                0.12 * acc
            ) * 0.72
        else:
            # Poids fort sur la pénalité d'enclavement et la mobilité de base (Steele et al. 2017)
            friction_enclavement = 0.35 * acc
            score = (
                0.30 * (lum * 2.2) +
                0.28 * (poi * 3.5) +
                0.20 * (emp * 2.0) +
                0.38 * mob -
                friction_enclavement
            ) * 0.74

        return max(5.0, min(98.5, score))

class TerritoryMLEngine:
    def __init__(self):
        self.has_sklearn = HAS_SKLEARN
        self.is_fitted = False

        if self.has_sklearn:
            self.rf_urban = RandomForestRegressor(n_estimators=60, random_state=42, max_depth=6)
            self.rf_rural = RandomForestRegressor(n_estimators=60, random_state=42, max_depth=6)
            self._fit_models()
        else:
            self.tree_urban = FallbackDecisionTree("urbain")
            self.tree_rural = FallbackDecisionTree("rural")
            self.is_fitted = True

    def _generate_synthetic_calibration_data(self):
        """Génère les données de calibration pour Scikit-Learn."""
        rng = np.random.RandomState(42)
        n_samples = 400

        # Sous-espace Urbain
        n_u = n_samples // 2
        lum_u = rng.uniform(25.0, 75.0, n_u)
        poi_u = rng.uniform(15.0, 50.0, n_u)
        emp_u = rng.uniform(30.0, 100.0, n_u)
        mob_u = rng.uniform(55.0, 98.0, n_u)
        acc_u = rng.uniform(0.0, 35.0, n_u)

        y_urban = (
            0.28 * lum_u +
            0.22 * (poi_u * 1.8) +
            0.32 * emp_u +
            0.20 * mob_u -
            0.15 * acc_u
        )
        y_urban = np.clip(y_urban * 0.72 + rng.normal(0, 1.8, n_u), 15.0, 98.5)

        df_urban = pd.DataFrame({
            "luminosite_nocturne": lum_u,
            "densite_poi": poi_u,
            "offres_emploi_freq": emp_u,
            "indice_mobilite": mob_u,
            "temps_acces_ville_min": acc_u,
            "target_activite": y_urban
        })

        # Sous-espace Rural
        n_r = n_samples // 2
        lum_r = rng.uniform(1.5, 20.0, n_r)
        poi_r = rng.uniform(1.0, 12.0, n_r)
        emp_r = rng.uniform(2.0, 25.0, n_r)
        mob_r = rng.uniform(15.0, 60.0, n_r)
        acc_r = rng.uniform(35.0, 130.0, n_r)

        y_rural = (
            0.22 * (lum_r * 2.5) +
            0.25 * (poi_r * 4.0) +
            0.18 * (emp_r * 2.2) +
            0.35 * mob_r -
            0.30 * acc_r
        )
        y_rural = np.clip(y_rural * 0.75 + rng.normal(0, 1.5, n_r), 8.0, 75.0)

        df_rural = pd.DataFrame({
            "luminosite_nocturne": lum_r,
            "densite_poi": poi_r,
            "offres_emploi_freq": emp_r,
            "indice_mobilite": mob_r,
            "temps_acces_ville_min": acc_r,
            "target_activite": y_rural
        })

        return df_urban, df_rural

    def _fit_models(self):
        """Entraîne les modèles Scikit-Learn."""
        df_u, df_r = self._generate_synthetic_calibration_data()
        X_u = df_u[FEATURE_COLS]
        y_u = df_u["target_activite"]
        self.rf_urban.fit(X_u, y_u)

        X_r = df_r[FEATURE_COLS]
        y_r = df_r["target_activite"]
        self.rf_rural.fit(X_r, y_r)
        self.is_fitted = True

    def predict_territory(self, row: Dict[str, Any]) -> Dict[str, float]:
        """Prédit indice_activite_temps_reel et score_alerte_inegalite."""
        strate = str(row.get("strate", "urbain")).lower()
        feats_dict = {f: float(row.get(f, 0.0)) for f in FEATURE_COLS}

        if self.has_sklearn and self.is_fitted:
            feats_df = pd.DataFrame([feats_dict])[FEATURE_COLS]
            if strate == "rural":
                pred_activite = float(self.rf_rural.predict(feats_df)[0])
            else:
                pred_activite = float(self.rf_urban.predict(feats_df)[0])
        else:
            if strate == "rural":
                pred_activite = self.tree_rural.predict_one(feats_dict)
            else:
                pred_activite = self.tree_urban.predict_one(feats_dict)

        pred_activite = round(max(0.0, min(100.0, float(pred_activite))), 1)

        # Calcul du score d'alerte inégalité
        score_hcp = float(row.get("score_hcp_reference", 50.0))
        enclavement = float(row.get("temps_acces_ville_min", 20.0))

        gap_sous_activite = max(0.0, 50.0 - pred_activite) * 1.2
        facteur_enclavement = min(40.0, (enclavement / 120.0) * 40.0)
        divergence_hcp = max(0.0, score_hcp - pred_activite) * 0.6

        if strate == "rural":
            score_alerte = (gap_sous_activite * 0.8) + (facteur_enclavement * 1.3) + divergence_hcp
        else:
            score_alerte = (gap_sous_activite * 1.1) + (facteur_enclavement * 0.5) + (divergence_hcp * 1.2)

        score_alerte = round(max(5.0, min(98.0, float(score_alerte))), 1)

        return {
            "indice_activite_temps_reel": pred_activite,
            "score_alerte_inegalite": score_alerte
        }

    def simulate_shock(self, base_territory: Dict[str, Any], variations: Dict[str, float]) -> Dict[str, Any]:
        """Simule un choc territorial et recalcule immédiatement l'impact."""
        base_preds = self.predict_territory(base_territory)
        simulated_data = dict(base_territory)

        for feat in FEATURE_COLS:
            if feat in variations:
                pct = float(variations[feat])
                current_val = float(base_territory[feat])
                new_val = max(0.1, current_val * (1.0 + (pct / 100.0)))
                simulated_data[feat] = round(new_val, 2)

        sim_preds = self.predict_territory(simulated_data)

        delta_activite = round(sim_preds["indice_activite_temps_reel"] - base_preds["indice_activite_temps_reel"], 1)
        delta_alerte = round(sim_preds["score_alerte_inegalite"] - base_preds["score_alerte_inegalite"], 1)

        recommendations = self._generate_recommendation(
            simulated_data,
            sim_preds["indice_activite_temps_reel"],
            sim_preds["score_alerte_inegalite"],
            delta_activite
        )

        return {
            "territoire_code": base_territory.get("code"),
            "territoire_nom": base_territory.get("nom"),
            "province": base_territory.get("province"),
            "strate": base_territory.get("strate"),
            "baseline": {
                "features": {f: base_territory[f] for f in FEATURE_COLS},
                "scores": base_preds
            },
            "simulation": {
                "features": {f: simulated_data[f] for f in FEATURE_COLS},
                "scores": sim_preds,
                "delta_activite": delta_activite,
                "delta_alerte": delta_alerte
            },
            "analyse_choc": {
                "severite": "CRITIQUE" if sim_preds["score_alerte_inegalite"] > 70 else ("ELEVEE" if sim_preds["score_alerte_inegalite"] > 50 else "MODEREE"),
                "recommandation_fonds": recommendations["fonds_alloues_mad"],
                "actions_prioritaires": recommendations["actions"],
                "justification": recommendations["justification"]
            }
        }

    def _generate_recommendation(self, territory: Dict[str, Any], activite: float, alerte: float, delta: float) -> Dict[str, Any]:
        pop = territory.get("population", 50000)
        strate = territory.get("strate", "urbain")
        enclavement = territory.get("temps_acces_ville_min", 30)

        facteur_gravite = (alerte / 100.0) * (pop / 100000.0)
        base_fonds = round(max(2.5, facteur_gravite * 18.0), 1)

        actions = []
        if alerte > 60:
            actions.append("Déclenchement du Fonds Spécial de Résilience Territoriale TTA")
        if enclavement > 60:
            actions.append("Subvention logistique pour le désenclavement des marchés ruraux hebdomadaires")
            actions.append("Déploiement d'unités mobiles de services publics et de santé connectée")
        if territory.get("offres_emploi_freq", 0) < 15:
            actions.append("Programme territorial d'incitation à l'embauche locale et soutien aux coopératives")
        if strate == "urbain" and delta < -5:
            actions.append("Moratoire temporaire sur les taxes locales d'activités artisanales et logistiques")

        if not actions:
            actions.append("Maintien de la veille prédictive et soutien aux investissements d'infrastructures existants")

        justification = (
            f"Territoire {strate} avec un indice de résilience estimé à {activite}/100. "
            f"L'enclavement mesuré à {enclavement} min et la contraction de {delta} pts "
            f"justifient un mécanisme de péréquation ciblé de {base_fonds} M MAD."
        )

        return {
            "fonds_alloues_mad": f"{base_fonds} M MAD",
            "actions": actions,
            "justification": justification
        }

ml_engine = TerritoryMLEngine()
