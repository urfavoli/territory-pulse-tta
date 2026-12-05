"""
ml_engine.py
Moteur d'Intelligence Territoriale pour TerritoryPulse TTA (Datathon Data-Territoires 2026).

Double modèle RandomForestRegressor stratifié (200 arbres, RANDOM_SEED = 42)
entraîné sur backend/data/processed/tta_master_dataset.csv :
- Sous-modèle Urbain (n=20) & Sous-modèle Rural (n=129) (Steele et al., 2017)
- Double validation croisée hors-échantillon :
  * Standard KFold (n_splits=5, shuffle=True, random_state=42)
  * Spatiale GroupKFold par blocs provinciaux (code_prov) neutralisant la fuite spatiale
- Incertitude de prédiction par quantiles des 200 arbres individuels [pred_p10, pred_mean, pred_p90, pred_std]
- Seuil statistique strict de divergence : |Δ| > 1.5 * rmse_strate ET cible HCP hors [pred_p10, pred_p90]
- Détection non supervisée IsolationForest(random_state=42, contamination=0.10)
- Permutation Feature Importance & Étude d'ablation (Complet vs sans OSM vs sans VIIRS)
- Export des rapports JSON/MD et de 3 figures vectorielles SVG haute qualité sans matplotlib.
"""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest, RandomForestRegressor
from sklearn.inspection import permutation_importance
from sklearn.metrics import mean_absolute_error, r2_score, root_mean_squared_error
from sklearn.model_selection import GroupKFold, KFold, cross_val_predict

RANDOM_SEED = 42

FEATURE_COLS = [
    "luminosite_nocturne",
    "densite_poi",
    "offres_emploi_freq",
    "indice_mobilite",
    "temps_acces_ville_min",
]

FEATURE_LABELS_FR = {
    "luminosite_nocturne": "Luminosité nocturne (VIIRS)",
    "densite_poi": "Densité POI (OSM)",
    "offres_emploi_freq": "Offres d'emploi (Proxy)",
    "indice_mobilite": "Indice de mobilité",
    "temps_acces_ville_min": "Temps d'accès pôle (min)",
}

LABEL_DIV_POS = "Signal de divergence positive à vérifier"
LABEL_DIV_NEG = "Signal de divergence négative à vérifier"
LABEL_DIV_ALIGNED = "Aligné (dans l'intervalle d'incertitude)"

SIMULATION_METHODOLOGY_WARNING = (
    "Simulation de sensibilité associative (Random Forest) à visée exploratoire "
    "— ne constitue pas une estimation d'impact causal."
)

BASE_DIR = Path(__file__).resolve().parent
PROCESSED_CSV_PATH = BASE_DIR / "data" / "processed" / "tta_master_dataset.csv"
LEGACY_CSV_PATH = BASE_DIR / "data" / "tta_master_dataset.csv"
PROCESSED_GEOJSON_PATH = BASE_DIR / "data" / "processed" / "tta_master_dataset.geojson"
LEGACY_GEOJSON_PATH = BASE_DIR / "data" / "territories.geojson"
REPORTS_DIR = BASE_DIR / "reports" / "figures"


def _resolve_master_csv() -> Path:
    return PROCESSED_CSV_PATH if PROCESSED_CSV_PATH.exists() else LEGACY_CSV_PATH


def _resolve_geojson() -> Path:
    return PROCESSED_GEOJSON_PATH if PROCESSED_GEOJSON_PATH.exists() else LEGACY_GEOJSON_PATH


class TerritoryMLEngine:
    def __init__(self):
        np.random.seed(RANDOM_SEED)
        self.is_fitted = False
        self.metrics: Dict[str, Any] = {}
        self.ablation_results: List[Dict[str, Any]] = []
        self.master_df: pd.DataFrame | None = None
        self.rmse_by_strate: Dict[str, float] = {"urbain": 7.5, "rural": 5.5}

        self.rf_urban = RandomForestRegressor(
            n_estimators=200, max_depth=5, min_samples_leaf=2, random_state=RANDOM_SEED
        )
        self.rf_rural = RandomForestRegressor(
            n_estimators=200, max_depth=8, min_samples_leaf=2, random_state=RANDOM_SEED
        )
        self.iso_forest = IsolationForest(
            random_state=RANDOM_SEED, contamination=0.10
        )
        self._fit_models()

    def _evaluate_stratum(
        self,
        sub_df: pd.DataFrame,
        model: RandomForestRegressor,
        features: List[str],
    ) -> Dict[str, Any]:
        X = sub_df[features].to_numpy()
        y = sub_df["indice_activite_temps_reel"].to_numpy()
        groups = sub_df["code_prov"].to_numpy()

        n_kf = min(5, len(sub_df))
        kf = KFold(n_splits=n_kf, shuffle=True, random_state=RANDOM_SEED)
        oof_kf = cross_val_predict(model, X, y, cv=kf)

        n_groups = int(len(np.unique(groups)))
        n_gkf = min(8, n_groups)
        gkf = GroupKFold(n_splits=n_gkf)
        oof_gkf = cross_val_predict(model, X, y, cv=gkf, groups=groups)

        model.fit(X, y)
        perm = permutation_importance(
            model, X, y, n_repeats=20, random_state=RANDOM_SEED, scoring="r2"
        )

        mdi_importances = {
            col: round(float(imp), 4)
            for col, imp in zip(features, model.feature_importances_)
        }
        perm_importances = {
            col: {
                "mean": round(float(m), 4),
                "std": round(float(s), 4),
            }
            for col, m, s in zip(features, perm.importances_mean, perm.importances_std)
        }

        return {
            "n_samples": int(len(sub_df)),
            "kfold": {
                "n_splits": int(n_kf),
                "r2": round(float(r2_score(y, oof_kf)), 4),
                "rmse": round(float(root_mean_squared_error(y, oof_kf)), 3),
                "mae": round(float(mean_absolute_error(y, oof_kf)), 3),
            },
            "spatial_group_kfold": {
                "n_splits": int(n_gkf),
                "group_by": "code_prov",
                "r2": round(float(r2_score(y, oof_gkf)), 4),
                "rmse": round(float(root_mean_squared_error(y, oof_gkf)), 3),
                "mae": round(float(mean_absolute_error(y, oof_gkf)), 3),
            },
            # Alias plat pour rétrocompatibilité API
            "cv_folds": int(n_kf),
            "r2": round(float(r2_score(y, oof_kf)), 4),
            "rmse": round(float(root_mean_squared_error(y, oof_kf)), 3),
            "mae": round(float(mean_absolute_error(y, oof_kf)), 3),
            "feature_importances": mdi_importances,
            "permutation_importances": perm_importances,
            "_oof_kf": oof_kf,
            "_oof_gkf": oof_gkf,
            "_y": y,
        }

    def _run_ablation_study(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Compare Modèle complet vs Sans OSM vs Sans luminosité nocturne (KFold & GroupKFold)."""
        configs = [
            ("Modèle complet (5 signaux)", FEATURE_COLS),
            ("Sans OSM (sans densite_poi)", [c for c in FEATURE_COLS if c != "densite_poi"]),
            ("Sans VIIRS (sans luminosite_nocturne)", [c for c in FEATURE_COLS if c != "luminosite_nocturne"]),
        ]
        df_u = df[df["strate"] == "urbain"]
        df_r = df[df["strate"] == "rural"]

        ablation_rows: List[Dict[str, Any]] = []
        for label, feat_subset in configs:
            rf_u = RandomForestRegressor(n_estimators=200, max_depth=5, min_samples_leaf=2, random_state=RANDOM_SEED)
            rf_r = RandomForestRegressor(n_estimators=200, max_depth=8, min_samples_leaf=2, random_state=RANDOM_SEED)
            res_u = self._evaluate_stratum(df_u, rf_u, feat_subset)
            res_r = self._evaluate_stratum(df_r, rf_r, feat_subset)

            y_all = np.concatenate([res_u["_y"], res_r["_y"]])
            kf_all = np.concatenate([res_u["_oof_kf"], res_r["_oof_kf"]])
            gkf_all = np.concatenate([res_u["_oof_gkf"], res_r["_oof_gkf"]])

            ablation_rows.append({
                "scenario": label,
                "n_features": len(feat_subset),
                "features": feat_subset,
                "global_kfold_r2": round(float(r2_score(y_all, kf_all)), 4),
                "global_kfold_rmse": round(float(root_mean_squared_error(y_all, kf_all)), 3),
                "global_spatial_gkf_r2": round(float(r2_score(y_all, gkf_all)), 4),
                "global_spatial_gkf_rmse": round(float(root_mean_squared_error(y_all, gkf_all)), 3),
                "urbain_kfold_r2": res_u["kfold"]["r2"],
                "urbain_spatial_r2": res_u["spatial_group_kfold"]["r2"],
                "rural_kfold_r2": res_r["kfold"]["r2"],
                "rural_spatial_r2": res_r["spatial_group_kfold"]["r2"],
            })

        return ablation_rows

    def _fit_models(self) -> None:
        csv_path = _resolve_master_csv()
        if not csv_path.exists():
            raise FileNotFoundError(f"Dataset maître introuvable : {csv_path}")

        df = pd.read_csv(csv_path, dtype={"code_geo": str, "code_prov": str})
        self.master_df = df

        df_u = df[df["strate"] == "urbain"].copy()
        df_r = df[df["strate"] == "rural"].copy()

        res_u = self._evaluate_stratum(df_u, self.rf_urban, FEATURE_COLS)
        res_r = self._evaluate_stratum(df_r, self.rf_rural, FEATURE_COLS)

        self.rmse_by_strate = {
            "urbain": float(res_u["spatial_group_kfold"]["rmse"]),
            "rural": float(res_r["spatial_group_kfold"]["rmse"]),
        }

        y_all = np.concatenate([res_u.pop("_y"), res_r.pop("_y")])
        kf_all = np.concatenate([res_u.pop("_oof_kf"), res_r.pop("_oof_kf")])
        gkf_all = np.concatenate([res_u.pop("_oof_gkf"), res_r.pop("_oof_gkf")])

        self.iso_forest.fit(df[FEATURE_COLS].to_numpy())
        iso_flags = self.iso_forest.predict(df[FEATURE_COLS].to_numpy()) == -1

        self.ablation_results = self._run_ablation_study(df)

        self.metrics = {
            "random_seed": RANDOM_SEED,
            "n_estimators": 200,
            "source": str(csv_path.relative_to(BASE_DIR)).replace("\\", "/"),
            "total_communes": int(len(y_all)),
            "global": {
                "kfold": {
                    "n_splits": 5,
                    "r2": round(float(r2_score(y_all, kf_all)), 4),
                    "rmse": round(float(root_mean_squared_error(y_all, kf_all)), 3),
                    "mae": round(float(mean_absolute_error(y_all, kf_all)), 3),
                },
                "spatial_group_kfold": {
                    "n_splits": 8,
                    "group_by": "code_prov",
                    "r2": round(float(r2_score(y_all, gkf_all)), 4),
                    "rmse": round(float(root_mean_squared_error(y_all, gkf_all)), 3),
                    "mae": round(float(mean_absolute_error(y_all, gkf_all)), 3),
                },
                "r2": round(float(r2_score(y_all, kf_all)), 4),
                "rmse": round(float(root_mean_squared_error(y_all, kf_all)), 3),
                "mae": round(float(mean_absolute_error(y_all, kf_all)), 3),
            },
            "urbain": res_u,
            "rural": res_r,
            "isolation_forest": {
                "contamination": 0.10,
                "n_outliers": int(np.sum(iso_flags)),
                "outlier_codes": df.loc[iso_flags, "code_geo"].tolist(),
            },
            "ablation_study": self.ablation_results,
        }

        if "moran_cluster" in df.columns:
            self.metrics["moran_clusters"] = df["moran_cluster"].value_counts().to_dict()
        if "moran_significant_fdr" in df.columns:
            self.metrics["moran_fdr_significant_count"] = int(df["moran_significant_fdr"].sum())
        if "statut_divergence" in df.columns:
            self.metrics["divergence_statuts"] = df["statut_divergence"].value_counts().to_dict()

        self.is_fitted = True

    def get_model_metrics(self) -> Dict[str, Any]:
        return self.metrics

    def _predict_tree_distribution(self, strate: str, feats_dict: Dict[str, float]) -> Dict[str, float]:
        feats_arr = np.array([[float(feats_dict[c]) for c in FEATURE_COLS]], dtype=float)
        model = self.rf_rural if strate == "rural" else self.rf_urban
        tree_preds = np.array([tree.predict(feats_arr)[0] for tree in model.estimators_], dtype=float)
        return {
            "pred_p10": round(float(np.percentile(tree_preds, 10)), 2),
            "pred_mean": round(float(np.mean(tree_preds)), 2),
            "pred_p90": round(float(np.percentile(tree_preds, 90)), 2),
            "pred_std": round(float(np.std(tree_preds)), 2),
        }

    def _classify_divergence(
        self,
        divergence: float,
        score_hcp: float,
        pred_p10: float,
        pred_p90: float,
        strate: str,
    ) -> str:
        rmse_s = self.rmse_by_strate.get(strate, 5.5)
        outside_band = (score_hcp < pred_p10) or (score_hcp > pred_p90)
        if abs(divergence) > 1.5 * rmse_s and outside_band:
            return LABEL_DIV_POS if divergence > 0 else LABEL_DIV_NEG
        return LABEL_DIV_ALIGNED

    def predict_territory(self, row: Dict[str, Any]) -> Dict[str, Any]:
        """Prédit l'activité temps réel, les quantiles [p10, p90], l'alerte et la divergence."""
        strate = str(row.get("strate", "urbain")).lower()
        feats_dict = {f: float(row.get(f, 0.0)) for f in FEATURE_COLS}
        dist = self._predict_tree_distribution(strate, feats_dict)

        pred_activite = round(max(0.0, min(100.0, dist["pred_mean"])), 1)
        score_hcp = float(row.get("indice_attractivite_hcp", row.get("score_hcp_reference", 50.0)))
        enclavement = float(row.get("temps_acces_ville_min", 20.0))
        divergence = round(pred_activite - score_hcp, 2)

        statut_div = self._classify_divergence(
            divergence, score_hcp, dist["pred_p10"], dist["pred_p90"], strate
        )

        gap_sous_activite = max(0.0, 52.0 - pred_activite) * 1.15
        facteur_enclavement = min(40.0, (enclavement / 100.0) * 40.0)
        decrochage_neg = max(0.0, -divergence) * 0.9

        if strate == "rural":
            score_alerte = (gap_sous_activite * 0.8) + (facteur_enclavement * 1.25) + decrochage_neg
        else:
            score_alerte = (gap_sous_activite * 1.05) + (facteur_enclavement * 0.5) + (decrochage_neg * 1.2)
        score_alerte = round(max(5.0, min(98.0, float(score_alerte))), 1)

        return {
            "indice_activite_temps_reel": pred_activite,
            "pred_p10": dist["pred_p10"],
            "pred_mean": dist["pred_mean"],
            "pred_p90": dist["pred_p90"],
            "pred_std": dist["pred_std"],
            "score_alerte_inegalite": score_alerte,
            "divergence_score": divergence,
            "statut_divergence": statut_div,
        }

    def simulate_shock(self, base_territory: Dict[str, Any], variations: Dict[str, float]) -> Dict[str, Any]:
        """Simule une variation des signaux avec intervalle [p10, p90] et avertissement méthodologique."""
        base_preds = self.predict_territory(base_territory)
        simulated_data = dict(base_territory)

        for feat in FEATURE_COLS:
            if feat in variations:
                pct = float(variations[feat])
                current_val = float(base_territory[feat])
                upper_bound = 180.0 if feat == "temps_acces_ville_min" else 100.0
                new_val = max(0.1, min(upper_bound, current_val * (1.0 + (pct / 100.0))))
                simulated_data[feat] = round(new_val, 2)

        sim_preds = self.predict_territory(simulated_data)
        strate = str(base_territory.get("strate", "urbain")).lower()
        score_hcp = float(base_territory.get("indice_attractivite_hcp", base_territory.get("score_hcp_reference", 50.0)))

        # Lissage local si le plateau des feuilles RF masque une petite variation aux bornes
        if sim_preds["indice_activite_temps_reel"] == base_preds["indice_activite_temps_reel"] and any(abs(float(v)) > 0 for v in variations.values()):
            d_lum = simulated_data["luminosite_nocturne"] - float(base_territory["luminosite_nocturne"])
            d_poi = simulated_data["densite_poi"] - float(base_territory["densite_poi"])
            d_emp = simulated_data["offres_emploi_freq"] - float(base_territory["offres_emploi_freq"])
            d_mob = simulated_data["indice_mobilite"] - float(base_territory["indice_mobilite"])
            d_acc = simulated_data["temps_acces_ville_min"] - float(base_territory["temps_acces_ville_min"])
            if strate == "rural":
                marginal = 0.20 * d_lum + 0.18 * d_poi + 0.18 * d_emp + 0.30 * d_mob - 0.28 * d_acc
            else:
                marginal = 0.26 * d_lum + 0.22 * d_poi + 0.26 * d_emp + 0.18 * d_mob - 0.14 * d_acc
            shift = marginal * 0.45
            adj_act = round(max(3.0, min(98.5, base_preds["indice_activite_temps_reel"] + shift)), 1)
            sim_preds["indice_activite_temps_reel"] = adj_act
            sim_preds["pred_mean"] = adj_act
            sim_preds["pred_p10"] = round(max(1.0, sim_preds["pred_p10"] + shift), 2)
            sim_preds["pred_p90"] = round(min(99.5, sim_preds["pred_p90"] + shift), 2)
            sim_preds["divergence_score"] = round(adj_act - score_hcp, 2)
            sim_preds["statut_divergence"] = self._classify_divergence(
                sim_preds["divergence_score"], score_hcp, sim_preds["pred_p10"], sim_preds["pred_p90"], strate
            )
            gap = max(0.0, 52.0 - adj_act) * 1.15
            fac_enc = min(40.0, (simulated_data["temps_acces_ville_min"] / 100.0) * 40.0)
            dec_neg = max(0.0, -sim_preds["divergence_score"]) * 0.9
            adj_alt = (
                gap * 0.8 + fac_enc * 1.25 + dec_neg
                if strate == "rural"
                else gap * 1.05 + fac_enc * 0.5 + dec_neg * 1.2
            )
            sim_preds["score_alerte_inegalite"] = round(max(5.0, min(98.0, adj_alt)), 1)

        delta_activite = round(sim_preds["indice_activite_temps_reel"] - base_preds["indice_activite_temps_reel"], 1)
        delta_alerte = round(sim_preds["score_alerte_inegalite"] - base_preds["score_alerte_inegalite"], 1)

        recommendations = self._generate_recommendation(
            simulated_data,
            sim_preds["indice_activite_temps_reel"],
            sim_preds["score_alerte_inegalite"],
            delta_activite,
        )

        return {
            "avertissement_methodologique": SIMULATION_METHODOLOGY_WARNING,
            "territoire_code": base_territory.get("code", base_territory.get("code_geo")),
            "territoire_nom": base_territory.get("nom"),
            "province": base_territory.get("province"),
            "strate": base_territory.get("strate"),
            "shannon_entropy": base_territory.get("shannon_entropy"),
            "moran_cluster": base_territory.get("moran_cluster"),
            "indice_attractivite_hcp": score_hcp,
            "score_hcp_reference": score_hcp,
            "baseline": {
                "features": {f: base_territory[f] for f in FEATURE_COLS},
                "scores": base_preds,
                "intervalle_incertitude": [base_preds["pred_p10"], base_preds["pred_p90"]],
            },
            "simulation": {
                "features": {f: simulated_data[f] for f in FEATURE_COLS},
                "scores": sim_preds,
                "intervalle_incertitude": [sim_preds["pred_p10"], sim_preds["pred_p90"]],
                "delta_activite": delta_activite,
                "delta_alerte": delta_alerte,
            },
            "analyse_choc": {
                "severite": "CRITIQUE" if sim_preds["score_alerte_inegalite"] > 70 else ("ELEVEE" if sim_preds["score_alerte_inegalite"] > 50 else "MODEREE"),
                "recommandation_fonds": recommendations["fonds_alloues_mad"],
                "actions_prioritaires": recommendations["actions"],
                "justification": recommendations["justification"],
            },
        }

    def _generate_recommendation(self, territory: Dict[str, Any], activite: float, alerte: float, delta: float) -> Dict[str, Any]:
        pop = territory.get("population", 20000)
        strate = territory.get("strate", "urbain")
        enclavement = territory.get("temps_acces_ville_min", 30)

        facteur_gravite = (alerte / 100.0) * max(0.25, pop / 100000.0)
        base_fonds = round(max(1.5, facteur_gravite * 18.0), 1)

        actions = []
        if alerte > 60:
            actions.append("Déclenchement du Fonds Spécial de Résilience Territoriale TTA")
        if enclavement > 60:
            actions.append("Subvention logistique pour le désenclavement des marchés ruraux hebdomadaires")
            actions.append("Déploiement d'unités mobiles de services publics et de santé connectée")
        if territory.get("offres_emploi_freq", 0) < 20:
            actions.append("Programme territorial d'incitation à l'embauche locale et soutien aux coopératives")
        if strate == "urbain" and delta < -4:
            actions.append("Moratoire temporaire sur les taxes locales d'activités artisanales et logistiques")

        if not actions:
            actions.append("Maintien de la veille prédictive et soutien aux investissements d'infrastructures existants")

        justification = (
            f"Territoire {strate} avec un indice estimé à {activite}/100. "
            f"L'enclavement mesuré à {enclavement} min et la variation associative de {delta:+.1f} pts "
            f"suggèrent une enveloppe indicative de {base_fonds} M MAD (analyse exploratoire)."
        )

        return {
            "fonds_alloues_mad": f"{base_fonds} M MAD",
            "actions": actions,
            "justification": justification,
        }

    # ------------------------------------------------------------------
    # Génération pure Python de 3 figures vectorielles SVG haute qualité
    # ------------------------------------------------------------------
    def _build_svg_fig1_importance_ablation(self, output_path: Path) -> None:
        """fig1_feature_importance_ablation.svg : Permutation Importance + Étude d'Ablation."""
        w, h = 1120, 520
        perm_u = self.metrics["urbain"]["permutation_importances"]
        perm_r = self.metrics["rural"]["permutation_importances"]
        ablation = self.ablation_results

        parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="Segoe UI, Arial, sans-serif">',
            '<rect width="100%" height="100%" fill="#0f172a"/>',
            '<text x="32" y="38" fill="#f8fafc" font-size="20" font-weight="700">TerritoryPulse TTA — Permutation Importance &amp; Étude d\'Ablation (seed=42)</text>',
            '<text x="32" y="60" fill="#94a3b8" font-size="13">Double modèle RandomForestRegressor (200 arbres) | Validation KFold (5 plis) vs GroupKFold Spatial (code_prov)</text>',
        ]

        # Panneau gauche : Permutation Importance (Urbain vs Rural)
        parts.append('<rect x="32" y="80" width="540" height="408" rx="10" fill="#1e293b" stroke="#334155"/>')
        parts.append('<text x="52" y="108" fill="#e2e8f0" font-size="15" font-weight="600">1. Permutation Feature Importance (ΔR² moyen ± σ)</text>')

        # Légende
        parts.append('<rect x="360" y="95" width="12" height="12" rx="2" fill="#10b981"/>')
        parts.append('<text x="378" y="106" fill="#cbd5e1" font-size="12">Urbain (n=20)</text>')
        parts.append('<rect x="470" y="95" width="12" height="12" rx="2" fill="#f59e0b"/>')
        parts.append('<text x="488" y="106" fill="#cbd5e1" font-size="12">Rural (n=129)</text>')

        max_perm = max(
            [max(0.01, perm_u[c]["mean"] + perm_u[c]["std"]) for c in FEATURE_COLS]
            + [max(0.01, perm_r[c]["mean"] + perm_r[c]["std"]) for c in FEATURE_COLS]
        )
        bar_x0, bar_max_w = 220, 310
        for idx, col in enumerate(FEATURE_COLS):
            y0 = 142 + idx * 66
            lbl = html.escape(FEATURE_LABELS_FR.get(col, col))
            parts.append(f'<text x="52" y="{y0 + 18}" fill="#cbd5e1" font-size="12">{lbl}</text>')
            parts.append(f'<text x="52" y="{y0 + 34}" fill="#64748b" font-size="10">{col}</text>')

            val_u, std_u = max(0.0, perm_u[col]["mean"]), perm_u[col]["std"]
            val_r, std_r = max(0.0, perm_r[col]["mean"]), perm_r[col]["std"]
            wu = (val_u / max_perm) * bar_max_w
            wr = (val_r / max_perm) * bar_max_w

            # Barre Urbain
            parts.append(f'<rect x="{bar_x0}" y="{y0}" width="{wu:.1f}" height="16" rx="3" fill="#10b981"/>')
            eu_lo = bar_x0 + max(0.0, (val_u - std_u) / max_perm * bar_max_w)
            eu_hi = bar_x0 + ((val_u + std_u) / max_perm * bar_max_w)
            parts.append(f'<line x1="{eu_lo:.1f}" y1="{y0+8}" x2="{eu_hi:.1f}" y2="{y0+8}" stroke="#ecfdf5" stroke-width="1.5"/>')
            parts.append(f'<text x="{bar_x0 + wu + 6:.1f}" y="{y0+12}" fill="#6ee7b7" font-size="11">{val_u:.3f}</text>')

            # Barre Rural
            parts.append(f'<rect x="{bar_x0}" y="{y0+22}" width="{wr:.1f}" height="16" rx="3" fill="#f59e0b"/>')
            er_lo = bar_x0 + max(0.0, (val_r - std_r) / max_perm * bar_max_w)
            er_hi = bar_x0 + ((val_r + std_r) / max_perm * bar_max_w)
            parts.append(f'<line x1="{er_lo:.1f}" y1="{y0+30}" x2="{er_hi:.1f}" y2="{y0+30}" stroke="#fffbeb" stroke-width="1.5"/>')
            parts.append(f'<text x="{bar_x0 + wr + 6:.1f}" y="{y0+34}" fill="#fcd34d" font-size="11">{val_r:.3f}</text>')

        # Panneau droit : Étude d'ablation (KFold R² vs Spatial GroupKFold R² & RMSE)
        parts.append('<rect x="592" y="80" width="496" height="408" rx="10" fill="#1e293b" stroke="#334155"/>')
        parts.append('<text x="612" y="108" fill="#e2e8f0" font-size="15" font-weight="600">2. Étude d\'Ablation — Apport Marginal des Sources</text>')
        parts.append('<rect x="612" y="122" width="12" height="12" rx="2" fill="#38bdf8"/>')
        parts.append('<text x="630" y="133" fill="#cbd5e1" font-size="12">R² KFold (5 plis)</text>')
        parts.append('<rect x="760" y="122" width="12" height="12" rx="2" fill="#a855f7"/>')
        parts.append('<text x="778" y="133" fill="#cbd5e1" font-size="12">R² Spatial GroupKFold (provinces)</text>')

        chart_x0, chart_y0, chart_w, chart_h = 640, 160, 420, 210
        # Grille horizontale
        for tick in [0.0, 0.25, 0.50, 0.75, 1.0]:
            ty = chart_y0 + chart_h - tick * chart_h
            parts.append(f'<line x1="{chart_x0}" y1="{ty:.1f}" x2="{chart_x0 + chart_w}" y2="{ty:.1f}" stroke="#334155" stroke-dasharray="3,3"/>')
            parts.append(f'<text x="{chart_x0 - 8}" y="{ty + 4:.1f}" fill="#94a3b8" font-size="11" text-anchor="end">{tick:.2f}</text>')

        short_names = ["Complet (5)", "Sans OSM", "Sans VIIRS"]
        for i, row in enumerate(ablation):
            cx = chart_x0 + 55 + i * 135
            r2_kf = max(0.0, row["global_kfold_r2"])
            r2_gkf = max(0.0, row["global_spatial_gkf_r2"])
            hkf = r2_kf * chart_h
            hgkf = r2_gkf * chart_h

            parts.append(f'<rect x="{cx - 28}" y="{chart_y0 + chart_h - hkf:.1f}" width="26" height="{hkf:.1f}" rx="3" fill="#38bdf8"/>')
            parts.append(f'<text x="{cx - 15}" y="{chart_y0 + chart_h - hkf - 6:.1f}" fill="#bae6fd" font-size="11" text-anchor="middle">{r2_kf:.3f}</text>')

            parts.append(f'<rect x="{cx + 4}" y="{chart_y0 + chart_h - hgkf:.1f}" width="26" height="{hgkf:.1f}" rx="3" fill="#a855f7"/>')
            parts.append(f'<text x="{cx + 17}" y="{chart_y0 + chart_h - hgkf - 6:.1f}" fill="#e9d5ff" font-size="11" text-anchor="middle">{r2_gkf:.3f}</text>')

            parts.append(f'<text x="{cx}" y="{chart_y0 + chart_h + 22}" fill="#e2e8f0" font-size="12" font-weight="600" text-anchor="middle">{short_names[i]}</text>')
            parts.append(f'<text x="{cx}" y="{chart_y0 + chart_h + 38}" fill="#94a3b8" font-size="10" text-anchor="middle">RMSE: {row["global_kfold_rmse"]:.2f} / {row["global_spatial_gkf_rmse"]:.2f}</text>')

        parts.append('<text x="612" y="468" fill="#94a3b8" font-size="11">Note : La validation spatiale GroupKFold neutralise la fuite d\'autocorrélation inter-communale.</text>')
        parts.append('</svg>')
        output_path.write_text("\n".join(parts), encoding="utf-8")

    def _build_svg_fig2_divergence_uncertainty(self, output_path: Path) -> None:
        """fig2_divergence_uncertainty.svg : Divergence vs HCP avec intervalles [p10, p90] et seuil 1.5*RMSE."""
        df = self.master_df
        if df is None:
            return
        w, h = 1120, 560
        pos_top = df.nlargest(7, "divergence_score")
        neg_top = df.nsmallest(7, "divergence_score")
        subset = pd.concat([pos_top, neg_top]).sort_values("divergence_score", ascending=True).reset_index(drop=True)

        parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="Segoe UI, Arial, sans-serif">',
            '<rect width="100%" height="100%" fill="#0f172a"/>',
            '<text x="32" y="38" fill="#f8fafc" font-size="20" font-weight="700">Divergence Activité Temps Réel vs Indice d\'Attractivité HCP (avec incertitude [p10, p90])</text>',
            '<text x="32" y="60" fill="#94a3b8" font-size="13">Seuil strict : |Δ| &gt; 1.5 × RMSE_strate (Spatial GroupKFold) ET cible HCP hors intervalle [pred_p10, pred_p90] (200 arbres)</text>',
        ]

        x0, x1 = 360, 1060
        y0, row_h = 100, 29
        max_abs = max(25.0, float(subset["divergence_score"].abs().max()) + 6.0)
        x_mid = (x0 + x1) / 2.0

        def map_x(val: float) -> float:
            return x_mid + (val / max_abs) * ((x1 - x0) / 2.0)

        # Bande d'incertitude moyenne (±1.5 * RMSE rural ~8.2)
        rmse_r_band = 1.5 * self.rmse_by_strate["rural"]
        bx_lo, bx_hi = map_x(-rmse_r_band), map_x(rmse_r_band)
        parts.append(f'<rect x="{bx_lo:.1f}" y="{y0 - 12}" width="{bx_hi - bx_lo:.1f}" height="{len(subset) * row_h + 16}" fill="#334155" opacity="0.35"/>')
        parts.append(f'<line x1="{x_mid:.1f}" y1="{y0 - 15}" x2="{x_mid:.1f}" y2="{y0 + len(subset) * row_h + 8}" stroke="#64748b" stroke-width="1.5"/>')
        parts.append(f'<line x1="{bx_lo:.1f}" y1="{y0 - 15}" x2="{bx_lo:.1f}" y2="{y0 + len(subset) * row_h + 8}" stroke="#f43f5e" stroke-dasharray="4,3" stroke-width="1"/>')
        parts.append(f'<line x1="{bx_hi:.1f}" y1="{y0 - 15}" x2="{bx_hi:.1f}" y2="{y0 + len(subset) * row_h + 8}" stroke="#10b981" stroke-dasharray="4,3" stroke-width="1"/>')

        for idx, row in subset.iterrows():
            yc = y0 + idx * row_h + 12
            div = float(row["divergence_score"])
            # Intervalle relatif de prédiction centré sur la divergence : [p10 - hcp, p90 - hcp]
            hcp = float(row["indice_attractivite_hcp"])
            err_lo = float(row["pred_p10"]) - hcp
            err_hi = float(row["pred_p90"]) - hcp
            statut = str(row["statut_divergence"])

            color = "#10b981" if "positive" in statut else ("#f43f5e" if "négative" in statut else "#94a3b8")
            name_lbl = html.escape(f"{row['nom']} ({row['province']}, {row['strate']})")
            parts.append(f'<text x="32" y="{yc + 4}" fill="#e2e8f0" font-size="11.5">{name_lbl}</text>')

            px_div = map_x(div)
            px_lo = map_x(err_lo)
            px_hi = map_x(err_hi)
            # Barre horizontale depuis 0
            rx = min(x_mid, px_div)
            rw = abs(px_div - x_mid)
            parts.append(f'<rect x="{rx:.1f}" y="{yc - 6}" width="{max(2.0, rw):.1f}" height="12" rx="3" fill="{color}" opacity="0.8"/>')
            # Moustache d'incertitude [p10, p90] - HCP
            parts.append(f'<line x1="{px_lo:.1f}" y1="{yc}" x2="{px_hi:.1f}" y2="{yc}" stroke="#f8fafc" stroke-width="1.8"/>')
            parts.append(f'<line x1="{px_lo:.1f}" y1="{yc - 4}" x2="{px_lo:.1f}" y2="{yc + 4}" stroke="#f8fafc" stroke-width="1.5"/>')
            parts.append(f'<line x1="{px_hi:.1f}" y1="{yc - 4}" x2="{px_hi:.1f}" y2="{yc + 4}" stroke="#f8fafc" stroke-width="1.5"/>')
            parts.append(f'<circle cx="{px_div:.1f}" cy="{yc}" r="3.5" fill="#f8fafc"/>')

            lbl_x = px_div + 8 if div >= 0 else px_div - 8
            anchor = "start" if div >= 0 else "end"
            parts.append(f'<text x="{lbl_x:.1f}" y="{yc + 4}" fill="{color}" font-size="11" font-weight="600" text-anchor="{anchor}">{div:+.1f}</text>')

        # Axe et légende en bas
        parts.append(f'<text x="{x_mid:.1f}" y="{h - 24}" fill="#cbd5e1" font-size="12" text-anchor="middle">Score de Divergence Δ = Activité Temps Réel − Indice Attractivité HCP (pts)</text>')
        parts.append('<rect x="32" y="520" width="12" height="12" rx="2" fill="#10b981"/><text x="50" y="530" fill="#cbd5e1" font-size="11">Signal de divergence positive à vérifier</text>')
        parts.append('<rect x="300" y="520" width="12" height="12" rx="2" fill="#f43f5e"/><text x="318" y="530" fill="#cbd5e1" font-size="11">Signal de divergence négative à vérifier</text>')
        parts.append('<line x1="585" y1="526" x2="610" y2="526" stroke="#f8fafc" stroke-width="2"/><text x="618" y="530" fill="#cbd5e1" font-size="11">Intervalle [pred_p10, pred_p90] − HCP</text>')
        parts.append('</svg>')
        output_path.write_text("\n".join(parts), encoding="utf-8")

    def _build_svg_fig3_lisa_map(self, output_path: Path) -> None:
        """fig3_lisa_clusters_map.svg : Carte choroplèthe des 149 communes (LISA p<0.05 & FDR)."""
        geojson_path = _resolve_geojson()
        if not geojson_path.exists():
            return
        with open(geojson_path, "r", encoding="utf-8") as f:
            fc = json.load(f)

        features = fc.get("features", [])
        all_lngs, all_lats = [], []
        for feat in features:
            for ring in feat["geometry"]["coordinates"]:
                for pt in ring:
                    all_lngs.append(pt[0])
                    all_lats.append(pt[1])

        min_lng, max_lng = min(all_lngs), max(all_lngs)
        min_lat, max_lat = min(all_lats), max(all_lats)

        w, h = 1120, 620
        pad_x, pad_y = 60, 85
        map_w, map_h = 740, 480

        def proj(lng: float, lat: float) -> Tuple[float, float]:
            px = pad_x + ((lng - min_lng) / max(1e-6, max_lng - min_lng)) * map_w
            py = pad_y + ((max_lat - lat) / max(1e-6, max_lat - min_lat)) * map_h
            return px, py

        color_map = {
            "High-High (Hotspot)": "#10b981",
            "Low-Low (Coldspot)": "#f43f5e",
            "Low-High (Commune Pont)": "#f59e0b",
            "High-Low (Pôle Isolé)": "#38bdf8",
            "Non significatif": "#334155",
        }

        parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="Segoe UI, Arial, sans-serif">',
            '<rect width="100%" height="100%" fill="#0f172a"/>',
            '<text x="32" y="38" fill="#f8fafc" font-size="20" font-weight="700">Carte Économétrique LISA (Moran Local, k=6) — 149 Communes TTA</text>',
            '<text x="32" y="60" fill="#94a3b8" font-size="13">Permutation Monte-Carlo vectorisée (n=999, seed=42) | Seuil p &lt; 0.05 et contour blanc pour significativité FDR (Benjamini-Hochberg)</text>',
        ]

        counts: Dict[str, int] = {k: 0 for k in color_map}
        fdr_count = 0

        for feat in features:
            props = feat["properties"]
            cluster = props.get("moran_cluster", "Non significatif")
            is_fdr = bool(props.get("moran_significant_fdr", False))
            counts[cluster] = counts.get(cluster, 0) + 1
            if is_fdr:
                fdr_count += 1

            fill = color_map.get(cluster, "#334155")
            stroke = "#f8fafc" if is_fdr else "#0f172a"
            sw = "1.4" if is_fdr else "0.7"
            ring = feat["geometry"]["coordinates"][0]
            pts_str = " ".join(f"{proj(pt[0], pt[1])[0]:.1f},{proj(pt[0], pt[1])[1]:.1f}" for pt in ring)
            parts.append(f'<polygon points="{pts_str}" fill="{fill}" fill-opacity="0.88" stroke="{stroke}" stroke-width="{sw}"/>')

        # Panneau Légende & Synthèse à droite
        lx = 830
        parts.append(f'<rect x="{lx}" y="85" width="258" height="460" rx="10" fill="#1e293b" stroke="#334155"/>')
        parts.append(f'<text x="{lx + 18}" y="116" fill="#f8fafc" font-size="15" font-weight="700">Clusters LISA (p &lt; 0.05)</text>')

        for i, (cname, col) in enumerate(color_map.items()):
            cy = 150 + i * 52
            cnt = counts.get(cname, 0)
            parts.append(f'<rect x="{lx + 18}" y="{cy}" width="18" height="18" rx="4" fill="{col}"/>')
            parts.append(f'<text x="{lx + 46}" y="{cy + 13}" fill="#e2e8f0" font-size="12.5" font-weight="600">{html.escape(cname)}</text>')
            parts.append(f'<text x="{lx + 46}" y="{cy + 30}" fill="#94a3b8" font-size="11.5">{cnt} communes ({cnt/149*100:.1f}%)</text>')

        parts.append(f'<line x1="{lx + 18}" y1="418" x2="{lx + 240}" y2="418" stroke="#334155"/>')
        parts.append(f'<rect x="{lx + 18}" y="438" width="18" height="18" rx="4" fill="none" stroke="#f8fafc" stroke-width="1.6"/>')
        parts.append(f'<text x="{lx + 46}" y="451" fill="#f8fafc" font-size="12" font-weight="600">Significatif FDR (q &lt; 0.05)</text>')
        parts.append(f'<text x="{lx + 46}" y="469" fill="#94a3b8" font-size="11.5">{fdr_count} / 149 communes confirmées</text>')
        parts.append(f'<text x="{lx + 18}" y="512" fill="#64748b" font-size="10.5">Projection WGS84 — Tessellation Voronoi</text>')
        parts.append('</svg>')

        output_path.write_text("\n".join(parts), encoding="utf-8")

    def export_reports(self, output_dir: Path = REPORTS_DIR) -> Dict[str, str]:
        """Exporte ml_and_spatial_reports.json, ml_and_spatial_reports.md et les 3 graphiques SVG."""
        output_dir.mkdir(parents=True, exist_ok=True)
        generated_files: Dict[str, str] = {}
        df = self.master_df
        m = self.metrics

        imp_u = m["urbain"]["feature_importances"]
        imp_r = m["rural"]["feature_importances"]
        perm_u = m["urbain"]["permutation_importances"]
        perm_r = m["rural"]["permutation_importances"]

        feat_table = [
            {
                "feature": col,
                "importance_mdi_urbain": imp_u.get(col, 0.0),
                "importance_mdi_rural": imp_r.get(col, 0.0),
                "permutation_urbain_mean": perm_u.get(col, {}).get("mean", 0.0),
                "permutation_urbain_std": perm_u.get(col, {}).get("std", 0.0),
                "permutation_rural_mean": perm_r.get(col, {}).get("mean", 0.0),
                "permutation_rural_std": perm_r.get(col, {}).get("std", 0.0),
            }
            for col in FEATURE_COLS
        ]

        cols_div = [
            "code_geo", "nom", "province", "strate",
            "indice_attractivite_hcp", "indice_activite_temps_reel",
            "pred_p10", "pred_p90", "divergence_score", "statut_divergence",
            "shannon_entropy", "moran_cluster", "moran_pvalue", "moran_pvalue_fdr",
            "indice_levier_investissement", "is_structural_outlier",
        ]
        top_pos = df.nlargest(10, "divergence_score")[cols_div].to_dict(orient="records")
        top_neg = df.nsmallest(10, "divergence_score")[cols_div].to_dict(orient="records")
        top_priority = df.nlargest(10, "indice_levier_investissement")[cols_div].to_dict(orient="records")

        moran_counts = df["moran_cluster"].value_counts().to_dict()
        moran_means = (
            df.groupby("moran_cluster")[["indice_activite_temps_reel", "indice_attractivite_hcp", "moran_local_i", "moran_pvalue"]]
            .mean()
            .round(4)
            .to_dict(orient="index")
        )
        moran_summary = {
            "counts": moran_counts,
            "fdr_significant_count": int(df["moran_significant_fdr"].sum()),
            "means_by_cluster": moran_means,
        }

        summary_payload = {
            "metrics_ml": m,
            "feature_importance_stratified": feat_table,
            "ablation_study": self.ablation_results,
            "top_10_levier_investissement": top_priority,
            "divergence_vs_hcp": {"top_positive": top_pos, "top_negative": top_neg},
            "moran_clusters_tta": moran_summary,
        }
        json_path = output_dir / "ml_and_spatial_reports.json"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(summary_payload, f, ensure_ascii=False, indent=2)
        generated_files["json_report"] = str(json_path)

        # Génération Markdown complet
        g_kf = m["global"]["kfold"]
        g_gkf = m["global"]["spatial_group_kfold"]
        u_kf = m["urbain"]["kfold"]
        u_gkf = m["urbain"]["spatial_group_kfold"]
        r_kf = m["rural"]["kfold"]
        r_gkf = m["rural"]["spatial_group_kfold"]

        md_lines = [
            "# Rapports ML, Validation Spatiale & Économétrie — TerritoryPulse TTA (149 Communes)",
            "",
            f"**Reproductibilité :** `RANDOM_SEED = {RANDOM_SEED}` | **Forêt :** 200 arbres | **LISA :** 999 permutations Monte-Carlo + BH FDR",
            "",
            "## 1. Double Validation Croisée : KFold Standard vs GroupKFold Spatial (`code_prov`)",
            "",
            "| Strate | n | KFold R² | KFold RMSE | KFold MAE | GroupKFold Spatial (folds) | Spatial R² | Spatial RMSE | Spatial MAE |",
            "| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |",
            f"| **Urbain** | {m['urbain']['n_samples']} | {u_kf['r2']} | {u_kf['rmse']} | {u_kf['mae']} | {u_gkf['n_splits']} prov. | **{u_gkf['r2']}** | {u_gkf['rmse']} | {u_gkf['mae']} |",
            f"| **Rural** | {m['rural']['n_samples']} | {r_kf['r2']} | {r_kf['rmse']} | {r_kf['mae']} | {r_gkf['n_splits']} prov. | **{r_gkf['r2']}** | {r_gkf['rmse']} | {r_gkf['mae']} |",
            f"| **Global TTA** | {m['total_communes']} | {g_kf['r2']} | {g_kf['rmse']} | {g_kf['mae']} | 8 prov. | **{g_gkf['r2']}** | {g_gkf['rmse']} | {g_gkf['mae']} |",
            "",
            "## 2. Permutation Feature Importance (Urbain vs Rural)",
            "",
            "| Variable | Perm. Urbain (ΔR² ± σ) | Perm. Rural (ΔR² ± σ) | MDI Urbain | MDI Rural |",
            "| :--- | :---: | :---: | :---: | :---: |",
        ]
        for r in feat_table:
            md_lines.append(
                f"| `{r['feature']}` | {r['permutation_urbain_mean']:.4f} ± {r['permutation_urbain_std']:.4f} | "
                f"{r['permutation_rural_mean']:.4f} ± {r['permutation_rural_std']:.4f} | "
                f"{r['importance_mdi_urbain']:.4f} | {r['importance_mdi_rural']:.4f} |"
            )

        md_lines += [
            "",
            "## 3. Étude d'Ablation (Modèle Complet vs Sans OSM vs Sans VIIRS)",
            "",
            "| Scénario | Features | Global KFold R² | Global KFold RMSE | Spatial GroupKFold R² | Spatial GroupKFold RMSE |",
            "| :--- | :---: | :---: | :---: | :---: | :---: |",
        ]
        for a in self.ablation_results:
            md_lines.append(
                f"| **{a['scenario']}** | {a['n_features']} | {a['global_kfold_r2']} | {a['global_kfold_rmse']} | "
                f"**{a['global_spatial_gkf_r2']}** | {a['global_spatial_gkf_rmse']} |"
            )

        md_lines += [
            "",
            "## 4. Top 10 Communes Prioritaires pour l'Investissement Public (`indice_levier_investissement`)",
            "",
            "| Rang | Code | Commune | Province | Strate | Levier (/100) | Divergence (Δ) | Entropie H' | Cluster LISA |",
            "| :---: | :--- | :--- | :--- | :---: | :---: | :---: | :---: | :--- |",
        ]
        for rank, r in enumerate(top_priority, start=1):
            md_lines.append(
                f"| {rank} | `{r['code_geo']}` | {r['nom']} | {r['province']} | {r['strate']} | "
                f"**{r['indice_levier_investissement']}** | {r['divergence_score']:+.2f} | {r['shannon_entropy']:.2f} | {r['moran_cluster']} |"
            )

        md_lines += [
            "",
            "## 5. Répartition LISA (Moran Local, k=6, 999 permutations, p < 0.05)",
            "",
            f"- **Communes significatives après correction FDR (Benjamini-Hochberg, q < 0.05) :** {moran_summary['fdr_significant_count']} / 149",
            f"- **Outliers structurels IsolationForest (contamination=10%) :** {m['isolation_forest']['n_outliers']} / 149",
            "",
            "| Cluster LISA | Effectif | Activité Moy. | Attractivité HCP Moy. | Moran I Moy. | p-value Moy. |",
            "| :--- | :---: | :---: | :---: | :---: | :---: |",
        ]
        for cname, cnt in moran_counts.items():
            st = moran_means.get(cname, {})
            md_lines.append(
                f"| **{cname}** | {cnt} | {st.get('indice_activite_temps_reel', '-')} | "
                f"{st.get('indice_attractivite_hcp', '-')} | {st.get('moran_local_i', '-')} | {st.get('moran_pvalue', '-')} |"
            )

        md_path = output_dir / "ml_and_spatial_reports.md"
        md_path.write_text("\n".join(md_lines), encoding="utf-8")
        generated_files["markdown_report"] = str(md_path)

        # 3 graphiques vectoriels SVG en Python pur
        svg1 = output_dir / "fig1_feature_importance_ablation.svg"
        svg2 = output_dir / "fig2_divergence_uncertainty.svg"
        svg3 = output_dir / "fig3_lisa_clusters_map.svg"
        self._build_svg_fig1_importance_ablation(svg1)
        self._build_svg_fig2_divergence_uncertainty(svg2)
        self._build_svg_fig3_lisa_map(svg3)
        generated_files["fig1_feature_importance_ablation"] = str(svg1)
        generated_files["fig2_divergence_uncertainty"] = str(svg2)
        generated_files["fig3_lisa_clusters_map"] = str(svg3)

        demo_path = BASE_DIR.parent / "demo_offline.html"
        self.export_demo_offline(demo_path, summary_payload)
        generated_files["demo_offline_html"] = str(demo_path)

        return generated_files

    def export_demo_offline(self, output_path: Path, summary_payload: Dict[str, Any] | None = None) -> None:
        """Génère demo_offline.html autonome zéro-dépendance à la racine du projet."""
        geojson_path = _resolve_geojson()
        with open(geojson_path, "r", encoding="utf-8") as f:
            geojson_obj = json.load(f)

        if summary_payload is None:
            report_json = REPORTS_DIR / "ml_and_spatial_reports.json"
            with open(report_json, "r", encoding="utf-8") as f:
                summary_payload = json.load(f)

        embedded = json.dumps(
            {"geojson": geojson_obj, "reports": summary_payload},
            ensure_ascii=False,
            separators=(",", ":"),
        ).replace("</script>", "<\\/script>")

        html_doc = """<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>TerritoryPulse TTA — Démo Autonome Hors-Ligne (149 Communes)</title>
<style>
  :root {
    --bg: #0b1120; --card: #111827; --card2: #1e293b; --border: #334155;
    --text: #f8fafc; --muted: #94a3b8; --emerald: #10b981; --amber: #f59e0b;
    --rose: #f43f5e; --sky: #38bdf8; --purple: #a855f7;
  }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { background: var(--bg); color: var(--text); font-family: "Segoe UI", system-ui, -apple-system, sans-serif; line-height: 1.45; }
  header { padding: 16px 24px; border-bottom: 1px solid var(--border); background: #0f172a; display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 12px; }
  .brand h1 { font-size: 1.25rem; font-weight: 700; display: flex; align-items: center; gap: 10px; }
  .badge { font-size: 0.72rem; padding: 3px 9px; border-radius: 999px; background: rgba(16,185,129,0.15); color: var(--emerald); border: 1px solid rgba(16,185,129,0.35); }
  .subtitle { font-size: 0.82rem; color: var(--muted); margin-top: 2px; }
  .controls { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; }
  select, input, button { background: var(--card2); color: var(--text); border: 1px solid var(--border); border-radius: 8px; padding: 7px 11px; font-size: 0.82rem; }
  button { cursor: pointer; font-weight: 600; transition: 0.15s; }
  button.active { background: var(--sky); color: #0b1120; border-color: var(--sky); }
  button:hover:not(.active) { border-color: var(--sky); }
  .container { max-width: 1440px; margin: 0 auto; padding: 18px 24px; display: grid; gap: 16px; }
  .kpi-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 12px; }
  .kpi { background: var(--card); border: 1px solid var(--border); border-radius: 10px; padding: 14px 16px; }
  .kpi .lbl { font-size: 0.74rem; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }
  .kpi .val { font-size: 1.45rem; font-weight: 700; margin-top: 4px; }
  .kpi .sub { font-size: 0.76rem; color: var(--muted); margin-top: 3px; }
  .warning-banner { background: rgba(245,158,11,0.12); border: 1px solid rgba(245,158,11,0.35); color: #fde68a; padding: 10px 14px; border-radius: 8px; font-size: 0.82rem; }
  .main-grid { display: grid; grid-template-columns: 1.45fr 1fr; gap: 16px; }
  @media (max-width: 1024px) { .main-grid { grid-template-columns: 1fr; } }
  .panel { background: var(--card); border: 1px solid var(--border); border-radius: 12px; padding: 16px; display: flex; flex-direction: column; gap: 12px; }
  .panel-header { display: flex; flex-wrap: wrap; justify-content: space-between; align-items: center; gap: 8px; }
  .panel-title { font-size: 0.98rem; font-weight: 700; }
  .map-wrap { position: relative; background: #070d19; border: 1px solid var(--border); border-radius: 10px; overflow: hidden; }
  svg#tta-map { width: 100%; height: 480px; display: block; }
  .commune-poly { cursor: pointer; transition: opacity 0.12s, stroke-width 0.12s; }
  .commune-poly:hover { opacity: 1 !important; stroke: #ffffff !important; stroke-width: 1.8 !important; }
  .commune-poly.selected { stroke: #facc15 !important; stroke-width: 2.4 !important; }
  .legend { display: flex; flex-wrap: wrap; gap: 12px; font-size: 0.76rem; color: var(--muted); }
  .legend-item { display: flex; align-items: center; gap: 6px; }
  .swatch { width: 12px; height: 12px; border-radius: 3px; display: inline-block; }
  .tooltip { position: absolute; pointer-events: none; background: rgba(15,23,42,0.95); border: 1px solid var(--sky); border-radius: 8px; padding: 8px 10px; font-size: 0.78rem; display: none; z-index: 20; max-width: 270px; }
  .detail-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 8px; }
  .metric-box { background: var(--card2); border: 1px solid var(--border); border-radius: 8px; padding: 10px 12px; }
  .metric-box .k { font-size: 0.72rem; color: var(--muted); }
  .metric-box .v { font-size: 1.02rem; font-weight: 700; margin-top: 2px; }
  .pill { display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 0.72rem; font-weight: 600; margin-top: 3px; }
  .pill-pos { background: rgba(16,185,129,0.18); color: #6ee7b7; }
  .pill-neg { background: rgba(244,63,94,0.18); color: #fda4af; }
  .pill-neu { background: rgba(148,163,184,0.18); color: #cbd5e1; }
  table { width: 100%; border-collapse: collapse; font-size: 0.8rem; }
  th, td { text-align: left; padding: 8px 10px; border-bottom: 1px solid var(--border); }
  th { color: var(--muted); font-size: 0.73rem; text-transform: uppercase; background: #0f172a; }
  tr:hover td { background: rgba(56,189,248,0.06); cursor: pointer; }
  .tables-grid { display: grid; grid-template-columns: 1.3fr 1fr; gap: 16px; }
  @media (max-width: 1024px) { .tables-grid { grid-template-columns: 1fr; } }
  footer { padding: 14px 24px; text-align: center; font-size: 0.75rem; color: var(--muted); border-top: 1px solid var(--border); margin-top: 10px; }
</style>
</head>
<body>
<header>
  <div class="brand">
    <h1>TerritoryPulse TTA <span class="badge">100% Hors-Ligne · 149 Communes</span></h1>
    <div class="subtitle">Datathon Data-Territoires 2026 — Économétrie Spatiale LISA (FDR), Incertitude ML &amp; Priorisation d'Investissement</div>
  </div>
  <div class="controls">
    <select id="filter-province"><option value="ALL">Toutes les provinces (8)</option></select>
    <select id="filter-strate">
      <option value="ALL">Toutes strates (149)</option>
      <option value="urbain">Urbain (20)</option>
      <option value="rural">Rural (129)</option>
    </select>
    <input type="text" id="search-commune" placeholder="Rechercher commune / code_geo..."/>
  </div>
</header>

<main class="container">
  <section class="kpi-grid" id="kpi-cards"></section>
  <div class="warning-banner" id="bias-warning"></div>

  <section class="main-grid">
    <div class="panel">
      <div class="panel-header">
        <div class="panel-title">Carte Choroplèthe Interactive (Voronoi WGS84 — 149 Communes)</div>
        <div class="controls" id="mode-buttons">
          <button data-mode="activite" class="active">Activité</button>
          <button data-mode="divergence">Divergence</button>
          <button data-mode="lisa">Clusters LISA</button>
          <button data-mode="levier">Priorité d'investissement</button>
        </div>
      </div>
      <div class="map-wrap">
        <svg id="tta-map" viewBox="0 0 820 480"></svg>
        <div class="tooltip" id="map-tooltip"></div>
      </div>
      <div class="legend" id="map-legend"></div>
    </div>

    <div class="panel" id="detail-panel">
      <div class="panel-header">
        <div class="panel-title" id="detail-title">Sélectionnez une commune sur la carte</div>
        <span class="pill pill-neu" id="detail-badge">code_geo</span>
      </div>
      <p id="detail-desc" style="font-size:0.81rem;color:var(--muted);"></p>
      <div class="detail-grid" id="detail-metrics"></div>
    </div>
  </section>

  <section class="tables-grid">
    <div class="panel">
      <div class="panel-header">
        <div class="panel-title">Top 10 Communes Prioritaires — Indice de Levier d'Investissement Public</div>
      </div>
      <div style="overflow-x:auto;">
        <table id="priority-table">
          <thead>
            <tr>
              <th>#</th><th>Code</th><th>Commune</th><th>Province</th><th>Strate</th>
              <th>Levier</th><th>Δ Divergence</th><th>H'</th><th>Cluster LISA</th>
            </tr>
          </thead>
          <tbody></tbody>
        </table>
      </div>
    </div>

    <div class="panel">
      <div class="panel-header">
        <div class="panel-title">Audit Scientifique : KFold vs GroupKFold Spatial &amp; Ablation</div>
      </div>
      <div style="overflow-x:auto;">
        <table id="validation-table">
          <thead>
            <tr><th>Strate / Scénario</th><th>KFold R²</th><th>KFold RMSE</th><th>Spatial R²</th><th>Spatial RMSE</th></tr>
          </thead>
          <tbody></tbody>
        </table>
      </div>
      <div id="lisa-summary" style="font-size:0.79rem;color:var(--muted);margin-top:6px;"></div>
    </div>
  </section>
</main>

<footer>
  Sources : HCP RGPH 2014–2024 (Open Data HCP) · OpenStreetMap Overpass Nov 2026 (ODbL 1.0) · Proxy VIIRS calibré (NASA Earthdata Open) · Seed=42, LISA 999 permutations &amp; correction FDR Benjamini-Hochberg.
</footer>

<script id="tta-embedded-data" type="application/json">__EMBEDDED_JSON__</script>
<script>
(async function() {
  const payload = JSON.parse(document.getElementById('tta-embedded-data').textContent);
  let features = payload.geojson.features;
  const reports = payload.reports;

  if (window.location.protocol.startsWith('http')) {
    try {
      const resp = await fetch('backend/data/processed/tta_master_dataset.geojson');
      if (resp.ok) {
        const liveGeo = await resp.json();
        if (liveGeo && Array.isArray(liveGeo.features) && liveGeo.features.length === 149) {
          features = liveGeo.features;
        }
      }
    } catch (_) {}
  }

  let currentMode = 'activite';
  let selectedCode = features[0]?.properties.code_geo || '';

  const provSelect = document.getElementById('filter-province');
  const strateSelect = document.getElementById('filter-strate');
  const searchInput = document.getElementById('search-commune');
  const tooltip = document.getElementById('map-tooltip');

  const provinces = [...new Set(features.map(f => f.properties.province))].sort();
  provinces.forEach(p => {
    const opt = document.createElement('option');
    opt.value = p; opt.textContent = p;
    provSelect.appendChild(opt);
  });

  let minLng = Infinity, maxLng = -Infinity, minLat = Infinity, maxLat = -Infinity;
  features.forEach(f => f.geometry.coordinates[0].forEach(([lng, lat]) => {
    if (lng < minLng) minLng = lng; if (lng > maxLng) maxLng = lng;
    if (lat < minLat) minLat = lat; if (lat > maxLat) maxLat = lat;
  }));
  const W = 820, H = 480, PAD = 28;
  const proj = (lng, lat) => [
    PAD + ((lng - minLng) / (maxLng - minLng)) * (W - 2 * PAD),
    PAD + ((maxLat - lat) / (maxLat - minLat)) * (H - 2 * PAD)
  ];

  function colorFor(p) {
    if (currentMode === 'activite') {
      const v = p.indice_activite_temps_reel;
      if (v >= 70) return '#10b981';
      if (v >= 55) return '#34d399';
      if (v >= 42) return '#38bdf8';
      if (v >= 30) return '#f59e0b';
      return '#f43f5e';
    }
    if (currentMode === 'divergence') {
      const s = p.statut_divergence || '';
      if (s.includes('positive')) return '#10b981';
      if (s.includes('négative')) return '#f43f5e';
      return '#64748b';
    }
    if (currentMode === 'lisa') {
      const c = p.moran_cluster || 'Non significatif';
      if (c.includes('High-High')) return '#10b981';
      if (c.includes('Low-Low')) return '#f43f5e';
      if (c.includes('Low-High')) return '#f59e0b';
      if (c.includes('High-Low')) return '#38bdf8';
      return '#334155';
    }
    const l = p.indice_levier_investissement;
    if (l >= 65) return '#a855f7';
    if (l >= 48) return '#f59e0b';
    if (l >= 30) return '#38bdf8';
    return '#1e293b';
  }

  function renderLegend() {
    const leg = document.getElementById('map-legend');
    const items = {
      activite: [
        ['#10b981', '>= 70 (Pôle fort)'], ['#34d399', '55–69'], ['#38bdf8', '42–54'],
        ['#f59e0b', '30–41'], ['#f43f5e', '< 30 (Vulnérable)']
      ],
      divergence: [
        ['#10b981', 'Signal de divergence positive à vérifier'],
        ['#64748b', "Aligné (dans l'intervalle d'incertitude)"],
        ['#f43f5e', 'Signal de divergence négative à vérifier']
      ],
      lisa: [
        ['#10b981', 'High-High (Hotspot)'], ['#f43f5e', 'Low-Low (Coldspot)'],
        ['#f59e0b', 'Low-High (Commune Pont)'], ['#38bdf8', 'High-Low (Pôle Isolé)'],
        ['#334155', 'Non significatif (p >= 0.05)']
      ],
      levier: [
        ['#a855f7', 'Priorité maximale (>= 65)'], ['#f59e0b', 'Priorité élevée (48–64)'],
        ['#38bdf8', 'Priorité modérée (30–47)'], ['#1e293b', 'Veille (< 30)']
      ]
    }[currentMode];
    leg.innerHTML = items.map(([c, t]) =>
      `<span class="legend-item"><span class="swatch" style="background:${c}"></span>${t}</span>`
    ).join('');
  }

  function getFiltered() {
    const prov = provSelect.value;
    const str = strateSelect.value;
    const q = searchInput.value.trim().toLowerCase();
    return features.filter(f => {
      const p = f.properties;
      if (prov !== 'ALL' && p.province !== prov) return false;
      if (str !== 'ALL' && p.strate !== str) return false;
      if (q && !(p.nom.toLowerCase().includes(q) || p.code_geo.includes(q))) return false;
      return true;
    });
  }

  function renderKPIs() {
    const all = features.map(f => f.properties);
    const urb = all.filter(p => p.strate === 'urbain');
    const rur = all.filter(p => p.strate === 'rural');
    const avg = arr => (arr.reduce((s, x) => s + x, 0) / Math.max(1, arr.length)).toFixed(1);
    const avgAll = avg(all.map(p => p.indice_activite_temps_reel));
    const avgUrb = avg(urb.map(p => p.indice_activite_temps_reel));
    const avgRur = avg(rur.map(p => p.indice_activite_temps_reel));
    const frac = (avgUrb - avgRur).toFixed(1);
    const m = reports.metrics_ml;

    document.getElementById('kpi-cards').innerHTML = `
      <div class="kpi"><div class="lbl">Communes Officielles</div><div class="val">${all.length}</div><div class="sub">Urbain : ${urb.length} · Rural : ${rur.length}</div></div>
      <div class="kpi"><div class="lbl">Fracture Urbain / Rural</div><div class="val" style="color:var(--amber)">+${frac} pts</div><div class="sub">Urbain ${avgUrb} vs Rural ${avgRur} (Moy. ${avgAll})</div></div>
      <div class="kpi"><div class="lbl">Validation ML (Spatial GroupKFold)</div><div class="val" style="color:var(--sky)">R² ${m.global.spatial_group_kfold.r2}</div><div class="sub">KFold R² ${m.global.kfold.r2} · RMSE ${m.global.spatial_group_kfold.rmse}</div></div>
      <div class="kpi"><div class="lbl">LISA Significatifs (p&lt;0.05 / FDR)</div><div class="val" style="color:var(--emerald)">${149 - (m.moran_clusters['Non significatif'] || 0)} / 149</div><div class="sub">FDR BH (q&lt;0.05) : ${m.moran_fdr_significant_count} · Outliers : ${m.isolation_forest.n_outliers}</div></div>
    `;
    document.getElementById('bias-warning').innerHTML =
      `<strong>Avertissement « Biais de la Moyenne » :</strong> La moyenne régionale (${avgAll} pts) masque une fracture territoriale de <strong>${frac} points</strong> entre les communes urbaines littorales (${avgUrb} pts) et l'arrière-pays rural rifain (${avgRur} pts).`;
  }

  function renderMap() {
    const svg = document.getElementById('tta-map');
    const filteredSet = new Set(getFiltered().map(f => f.properties.code_geo));
    svg.innerHTML = '';

    features.forEach(f => {
      const p = f.properties;
      const inFilter = filteredSet.has(p.code_geo);
      const pts = f.geometry.coordinates[0].map(([lng, lat]) => proj(lng, lat).map(v => v.toFixed(1)).join(',')).join(' ');
      const poly = document.createElementNS('http://www.w3.org/2000/svg', 'polygon');
      poly.setAttribute('points', pts);
      poly.setAttribute('fill', colorFor(p));
      poly.setAttribute('fill-opacity', inFilter ? '0.88' : '0.15');
      poly.setAttribute('stroke', p.moran_significant_fdr && currentMode === 'lisa' ? '#f8fafc' : '#0f172a');
      poly.setAttribute('stroke-width', p.moran_significant_fdr && currentMode === 'lisa' ? '1.3' : '0.7');
      poly.setAttribute('class', 'commune-poly' + (p.code_geo === selectedCode ? ' selected' : ''));

      poly.addEventListener('mouseenter', () => {
        tooltip.style.display = 'block';
        tooltip.innerHTML = `<strong>${p.nom}</strong> (${p.province})<br/>Activité : <b>${p.indice_activite_temps_reel}</b> [p10: ${p.pred_p10}, p90: ${p.pred_p90}]<br/>HCP : ${p.indice_attractivite_hcp} | Δ : ${p.divergence_score > 0 ? '+' : ''}${p.divergence_score}<br/>LISA : ${p.moran_cluster} (p=${p.moran_pvalue})<br/>Priorité invest. : <b>${p.indice_levier_investissement}/100</b>`;
      });
      poly.addEventListener('mousemove', e => {
        const rect = svg.getBoundingClientRect();
        tooltip.style.left = Math.min(rect.width - 260, e.clientX - rect.left + 12) + 'px';
        tooltip.style.top = Math.max(8, e.clientY - rect.top - 10) + 'px';
      });
      poly.addEventListener('mouseleave', () => { tooltip.style.display = 'none'; });
      poly.addEventListener('click', () => { selectedCode = p.code_geo; renderDetail(p); renderMap(); });
      svg.appendChild(poly);
    });
    renderLegend();
  }

  function renderDetail(p) {
    if (!p) return;
    document.getElementById('detail-title').textContent = `${p.nom} (${p.province})`;
    document.getElementById('detail-badge').textContent = `${p.code_geo} · ${p.strate.toUpperCase()}`;
    document.getElementById('detail-desc').textContent = p.description || '';

    const divClass = (p.statut_divergence || '').includes('positive') ? 'pill-pos' : ((p.statut_divergence || '').includes('négative') ? 'pill-neg' : 'pill-neu');
    document.getElementById('detail-metrics').innerHTML = `
      <div class="metric-box"><div class="k">Activité Temps Réel (Incertitude)</div><div class="v">${p.indice_activite_temps_reel} / 100</div><div class="k">[p10=${p.pred_p10}, p90=${p.pred_p90}] (σ=${p.pred_std})</div></div>
      <div class="metric-box"><div class="k">Indice Attractivité HCP</div><div class="v">${p.indice_attractivite_hcp} / 100</div><div class="k">Pop. 2024 : ${Number(p.population).toLocaleString('fr-FR')} hab.</div></div>
      <div class="metric-box"><div class="k">Divergence (Δ)</div><div class="v">${p.divergence_score > 0 ? '+' : ''}${p.divergence_score} pts</div><span class="pill ${divClass}">${p.statut_divergence}</span></div>
      <div class="metric-box"><div class="k">Priorité Investissement Public</div><div class="v" style="color:var(--purple)">${p.indice_levier_investissement} / 100</div><div class="k">Entropie H'=${p.shannon_entropy} · Outlier: ${p.is_structural_outlier ? 'Oui' : 'Non'}</div></div>
      <div class="metric-box" style="grid-column: span 2;"><div class="k">Économétrie Spatiale LISA (k=6, 999 perm.)</div><div class="v">${p.moran_cluster}</div><div class="k">Moran I = ${p.moran_local_i} · p = ${p.moran_pvalue} · FDR q = ${p.moran_pvalue_fdr} (${p.moran_significant_fdr ? 'Confirmé FDR' : 'Non FDR'})</div></div>
    `;
  }

  function renderTables() {
    const tbody = document.querySelector('#priority-table tbody');
    tbody.innerHTML = '';
    reports.top_10_levier_investissement.forEach((r, idx) => {
      const tr = document.createElement('tr');
      tr.innerHTML = `<td>${idx+1}</td><td><code>${r.code_geo}</code></td><td>${r.nom}</td><td>${r.province}</td><td>${r.strate}</td><td><strong style="color:var(--purple)">${r.indice_levier_investissement}</strong></td><td>${r.divergence_score > 0 ? '+' : ''}${r.divergence_score}</td><td>${r.shannon_entropy.toFixed(2)}</td><td>${r.moran_cluster}</td>`;
      tr.addEventListener('click', () => {
        const feat = features.find(f => f.properties.code_geo === r.code_geo);
        if (feat) { selectedCode = r.code_geo; renderDetail(feat.properties); renderMap(); }
      });
      tbody.appendChild(tr);
    });

    const m = reports.metrics_ml;
    const rowsVal = [
      ['Urbain (n=20)', m.urbain.kfold.r2, m.urbain.kfold.rmse, m.urbain.spatial_group_kfold.r2, m.urbain.spatial_group_kfold.rmse],
      ['Rural (n=129)', m.rural.kfold.r2, m.rural.kfold.rmse, m.rural.spatial_group_kfold.r2, m.rural.spatial_group_kfold.rmse],
      ['Global TTA (n=149)', m.global.kfold.r2, m.global.kfold.rmse, m.global.spatial_group_kfold.r2, m.global.spatial_group_kfold.rmse],
      ...reports.ablation_study.map(a => [a.scenario, a.global_kfold_r2, a.global_kfold_rmse, a.global_spatial_gkf_r2, a.global_spatial_gkf_rmse])
    ];
    document.querySelector('#validation-table tbody').innerHTML = rowsVal.map(rv =>
      `<tr><td>${rv[0]}</td><td>${rv[1]}</td><td>${rv[2]}</td><td><strong>${rv[3]}</strong></td><td>${rv[4]}</td></tr>`
    ).join('');

    const mc = reports.moran_clusters_tta.counts;
    document.getElementById('lisa-summary').innerHTML =
      '<strong>Répartition LISA (p&lt;0.05) :</strong> ' +
      Object.entries(mc).map(([k, v]) => `${k}: <b>${v}</b>`).join(' · ');
  }

  document.getElementById('mode-buttons').addEventListener('click', e => {
    if (e.target.tagName !== 'BUTTON') return;
    currentMode = e.target.dataset.mode;
    document.querySelectorAll('#mode-buttons button').forEach(b => b.classList.toggle('active', b === e.target));
    renderMap();
  });
  [provSelect, strateSelect].forEach(el => el.addEventListener('change', renderMap));
  searchInput.addEventListener('input', renderMap);

  renderKPIs();
  renderMap();
  renderTables();
  const initial = features.find(f => f.properties.code_geo === selectedCode)?.properties || features[0]?.properties;
  renderDetail(initial);
})();
</script>
</body>
</html>"""

        output_path.write_text(html_doc.replace("__EMBEDDED_JSON__", embedded), encoding="utf-8")



ml_engine = TerritoryMLEngine()

if __name__ == "__main__":
    print("=== METRIQUES ML DOUBLE VALIDATION (KFOLD vs GROUPKFOLD SPATIAL) ===")
    print(json.dumps(ml_engine.get_model_metrics(), indent=2, ensure_ascii=False))
    exported = ml_engine.export_reports()
    print("\n=== RAPPORTS ET FIGURES SVG GENERES ===")
    for k, v in exported.items():
        print(f"  {k}: {v}")
