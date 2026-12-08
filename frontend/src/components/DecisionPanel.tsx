'use client';

import React, { useState } from 'react';
import { TerritoryGeoJSONFeature, RegionMeta, SimulationResult } from '../types';

interface DecisionPanelProps {
  selectedFeature: TerritoryGeoJSONFeature | null;
  meta: RegionMeta | null;
  simulationResult: SimulationResult | null;
  onClearSimulation: () => void;
}

export const DecisionPanel: React.FC<DecisionPanelProps> = ({
  selectedFeature,
  meta,
  simulationResult,
  onClearSimulation,
}) => {
  const [copied, setCopied] = useState(false);

  if (!selectedFeature) {
    return (
      <aside className="w-full lg:w-[420px] bg-panelBg border-l border-gray-800 p-6 flex flex-col items-center justify-center text-center text-slate-500">
        <div className="w-16 h-16 rounded-2xl bg-gray-900 border border-gray-800 flex items-center justify-center mb-4 text-slate-600">
          <svg className="w-8 h-8" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={1.5} d="M15 15l-2 5L9 9l11 4-5 2zm0 0l5 5M7.188 2.239l.777 2.897M5.136 7.965l-2.898-.777M13.95 4.05l-2.122 2.122m-5.657 5.656l-2.12 2.122" />
          </svg>
        </div>
        <h3 className="text-sm font-semibold text-slate-300 mb-1">Aucun territoire sélectionné</h3>
        <p className="text-xs text-slate-500 max-w-xs">
          Cliquez sur un polygone de la carte ou sur la liste latérale pour inspecter les indicateurs et lancer une simulation.
        </p>
      </aside>
    );
  }

  const p = selectedFeature.properties;
  const isUrbain = p.strate === 'urbain';

  const currentActivite = simulationResult
    ? simulationResult.simulation.scores.indice_activite_temps_reel
    : p.indice_activite_temps_reel;

  const currentAlerte = simulationResult
    ? simulationResult.simulation.scores.score_alerte_inegalite
    : p.score_alerte_inegalite;

  const currentDivergence =
    simulationResult?.simulation.scores.divergence_score ??
    p.divergence_score ??
    Math.round((currentActivite - p.score_hcp_reference) * 100) / 100;

  const currentDivStatut =
    simulationResult?.simulation.scores.statut_divergence ??
    p.statut_divergence ??
    (currentDivergence >= 6
      ? 'Signal de divergence positive à vérifier'
      : currentDivergence <= -6
      ? 'Signal de divergence négative à vérifier'
      : "Aligné (dans l'intervalle d'incertitude ±1,5 RMSE)");

  const shannon = p.shannon_entropy ?? 0;
  const shannonPct = Math.min(100, Math.round((shannon / 1.3863) * 100));
  const moranCluster = p.moran_cluster ?? 'Non classé';
  const moranI = p.moran_local_i ?? 0;

  const poleLeaderNom = meta?.pole_leader_nom || 'Pôle Tanger-Tétouan';
  const poleLeaderScore = meta?.pole_leader_score || 87.3;

  const isSevere = currentAlerte >= 65;

  const handleCopyReport = () => {
    const reportText = `=== NOTE DÉCISIONNELLE TERRITORYPULSE TTA ===
Territoire : ${p.nom} (${p.province}) - Strate : ${p.strate.toUpperCase()}
Population RGPH 2024 : ${p.population.toLocaleString('fr-FR')} habitants
Indice d'activité temps réel : ${currentActivite} / 100 (HCP Ref: ${p.score_hcp_reference})
Score de divergence (Δ) : ${currentDivergence > 0 ? `+${currentDivergence}` : currentDivergence} (${currentDivStatut})
Entropie de Shannon (H') : ${shannon.toFixed(3)} / 1.386
Cluster Moran Local (LISA) : ${moranCluster} (I=${moranI.toFixed(3)})
Score d'alerte inégalité : ${currentAlerte} / 100
Temps d'accès pôle urbain (enclavement) : ${p.temps_acces_ville_min} min
${simulationResult ? `Choc simulé : Delta Activité ${simulationResult.simulation.delta_activite} pts | Delta Alerte ${simulationResult.simulation.delta_alerte} pts` : ''}
${simulationResult ? `Fonds alloués recommandés : ${simulationResult.analyse_choc.recommandation_fonds}` : ''}
Généré par TerritoryPulse TTA (Datathon Data-Territoires 2026)`;

    navigator.clipboard.writeText(reportText);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <aside className="w-full lg:w-[420px] bg-panelBg border-l border-gray-800 flex flex-col h-full overflow-y-auto">
      {/* 1. Entête Fiche Territoire */}
      <div className="p-5 border-b border-gray-800">
        <div className="flex items-start justify-between gap-3 mb-2">
          <div>
            <div className="flex items-center gap-2 mb-1">
              <span className="text-[10px] font-mono uppercase tracking-wider px-2 py-0.5 rounded bg-gray-800 text-slate-300 border border-gray-700">
                {p.code}
              </span>
              <span
                className={`text-[10px] font-semibold uppercase px-2 py-0.5 rounded ${
                  isUrbain
                    ? 'bg-emerald-950 text-emerald-300 border border-emerald-800'
                    : 'bg-amber-950 text-amber-300 border border-amber-800'
                }`}
              >
                {p.strate}
              </span>
            </div>
            <h2 className="text-lg font-bold text-white tracking-tight leading-snug">
              {p.nom}
            </h2>
            <p className="text-xs text-slate-400">
              Province de {p.province} • {p.population.toLocaleString('fr-FR')} hab.
            </p>
          </div>

          <button
            onClick={handleCopyReport}
            className="p-2 rounded-lg bg-gray-800 hover:bg-gray-700 text-slate-300 transition"
            title="Copier la note décisionnelle"
          >
            {copied ? (
              <span className="text-[10px] text-emerald-400 font-bold">Copié !</span>
            ) : (
              <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" />
              </svg>
            )}
          </button>
        </div>

        <p className="text-xs text-slate-300/80 leading-relaxed bg-gray-900/60 p-2.5 rounded-lg border border-gray-800">
          {p.description}
        </p>
      </div>

      <div className="p-5 space-y-5 flex-1">
        {/* 2. Jauges Temps Réel & Alerte Inégalité */}
        <div className="grid grid-cols-2 gap-3">
          <div className="bg-gray-900/80 border border-gray-800 p-3 rounded-xl">
            <div className="text-[10px] uppercase font-semibold text-slate-400 mb-1 flex items-center justify-between">
              <span>Activité Temps Réel</span>
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-400"></span>
            </div>
            <div className="flex items-baseline gap-1.5 mb-2">
              <span className="text-2xl font-black text-white font-mono">{currentActivite}</span>
              <span className="text-xs text-slate-500">/ 100</span>
            </div>
            <div className="w-full bg-gray-800 h-2 rounded-full overflow-hidden">
              <div
                className="h-full bg-gradient-to-r from-cyan-500 to-emerald-400 transition-all duration-500"
                style={{ width: `${currentActivite}%` }}
              ></div>
            </div>
            <p className="text-[10px] text-slate-400 mt-1.5 leading-snug">
              <strong>Estimation Temps Réel [P10 – P90] :</strong> Prédiction du Random Forest stratifié (200 arbres) et intervalle de confiance à 80 %. (Réf. HCP : {p.score_hcp_reference}/100)
            </p>
          </div>

          <div className="bg-gray-900/80 border border-gray-800 p-3 rounded-xl">
            <div className="text-[10px] uppercase font-semibold text-slate-400 mb-1 flex items-center justify-between">
              <span>Indice Levier d'Investissement</span>
              <span className={`w-1.5 h-1.5 rounded-full ${isSevere ? 'bg-rose-400 animate-ping' : 'bg-amber-400'}`}></span>
            </div>
            <div className="flex items-baseline gap-1.5 mb-2">
              <span className={`text-2xl font-black font-mono ${isSevere ? 'text-rose-400' : 'text-amber-400'}`}>
                {currentAlerte}
              </span>
              <span className="text-xs text-slate-500">/ 100</span>
            </div>
            <div className="w-full bg-gray-800 h-2 rounded-full overflow-hidden">
              <div
                className={`h-full transition-all duration-500 ${
                  isSevere ? 'bg-rose-500' : 'bg-amber-500'
                }`}
                style={{ width: `${currentAlerte}%` }}
              ></div>
            </div>
            <p className="text-[10px] text-slate-400 mt-1.5 leading-snug">
              <strong>Indice Levier d'Investissement (/100) :</strong> Score de priorité combinant déficit de divergence, sous-diversification et effet d'entraînement spatial.
            </p>
          </div>
        </div>

        {/* 2b. ÉCONOMÉTRIE SPATIALE & DIVERGENCE (NOUVEAU MODULE) */}
        <div className="bg-slate-900/90 border border-indigo-900/60 p-4 rounded-xl shadow-md space-y-3">
          <div className="flex items-center justify-between">
            <h3 className="text-xs font-bold uppercase tracking-wider text-indigo-300">
              Économétrie Spatiale & LISA
            </h3>
            {meta?.model_metrics?.global?.r2 !== undefined && meta?.model_metrics?.global?.r2 !== null && (
              <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-indigo-950 text-indigo-300 border border-indigo-800/70">
                RF R²={meta.model_metrics.global.r2} | RMSE={meta.model_metrics.global.rmse}
              </span>
            )}
          </div>

          {/* Score de Divergence */}
          <div className="bg-gray-950/60 p-2.5 rounded-lg border border-gray-800/80 space-y-1.5">
            <div className="flex items-center justify-between">
              <div>
                <div className="text-[10px] text-slate-400 uppercase">Divergence (Δᵢ) Temps Réel vs HCP</div>
                <div className="text-sm font-mono font-bold text-white">
                  {currentDivergence > 0 ? `+${currentDivergence}` : currentDivergence} pts
                </div>
              </div>
              <span
                className={`text-[10px] font-bold px-2 py-1 rounded-md border ${
                  currentDivStatut.includes('positive') || currentDivStatut === 'Boom non détecté'
                    ? 'bg-emerald-950 text-emerald-300 border-emerald-700'
                    : currentDivStatut.includes('négative') || currentDivStatut === 'Alerte décrochage'
                    ? 'bg-rose-950 text-rose-300 border-rose-700'
                    : 'bg-slate-800 text-slate-300 border-slate-700'
                }`}
              >
                {currentDivStatut}
              </span>
            </div>
            <p className="text-[10px] text-slate-400 leading-snug">
              <strong>Divergence (Δᵢ) :</strong> Écart entre l'activité captée aujourd'hui et le recensement officiel (<strong>Indice Attractivité HCP (0-100) :</strong> Référence officielle RGPH 2014–2024, démographie &amp; ménages).
            </p>
          </div>

          {/* Entropie de Shannon */}
          <div className="bg-gray-950/60 p-2.5 rounded-lg border border-gray-800/80">
            <div className="flex justify-between items-center text-[11px] mb-1.5">
              <span className="text-slate-400">Entropie de Shannon (H')</span>
              <span className="font-mono font-bold text-cyan-300">
                {shannon.toFixed(3)} <span className="text-[10px] text-slate-500 font-normal">/ 1.386</span>
              </span>
            </div>
            <div className="w-full bg-gray-800 h-1.5 rounded-full overflow-hidden">
              <div
                className="h-full bg-gradient-to-r from-indigo-500 to-cyan-400"
                style={{ width: `${shannonPct}%` }}
              ></div>
            </div>
            <p className="text-[10px] text-slate-400 mt-1.5 leading-snug">
              <strong>Entropie de Shannon (H') :</strong> Diversité économique sectorielle (plus H' est élevé, plus le tissu local est résilient).
            </p>
          </div>

          {/* Cluster de Moran Local (LISA) */}
          <div className="bg-gray-950/60 p-2.5 rounded-lg border border-gray-800/80 space-y-1.5">
            <div className="flex items-center justify-between">
              <div>
                <div className="text-[10px] text-slate-400 uppercase">Cluster LISA (p-value FDR)</div>
                <div className="text-xs font-semibold text-slate-200 mt-0.5">{moranCluster}</div>
              </div>
              <span
                className={`text-[10px] font-mono font-bold px-2 py-0.5 rounded border ${
                  moranCluster.includes('High-High')
                    ? 'bg-emerald-950 text-emerald-300 border-emerald-800'
                    : moranCluster.includes('Low-Low')
                    ? 'bg-rose-950 text-rose-300 border-rose-800'
                    : moranCluster.includes('Low-High')
                    ? 'bg-amber-950 text-amber-300 border-amber-800'
                    : 'bg-cyan-950 text-cyan-300 border-cyan-800'
                }`}
              >
                I = {moranI.toFixed(2)}
              </span>
            </div>
            <p className="text-[10px] text-slate-400 leading-snug">
              <strong>Cluster LISA (p-value FDR) :</strong> Autocorrélation spatiale sur k=6 voisins après 999 permutations Monte-Carlo et correction Benjamini-Hochberg.
            </p>
          </div>
        </div>

        {/* 3. DÉMONSTRATEUR : LE BIAIS DE LA MOYENNE */}
        <div className="bg-gradient-to-br from-slate-900 via-gray-900 to-slate-950 border border-cyan-900/60 p-4 rounded-xl shadow-lg relative overflow-hidden">
          <div className="absolute top-0 right-0 w-24 h-24 bg-cyan-500/5 rounded-full blur-2xl"></div>

          <div className="flex items-center gap-2 mb-2.5">
            <div className="p-1 rounded bg-cyan-950 text-cyan-400 border border-cyan-800">
              <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
            </div>
            <h3 className="text-xs font-bold uppercase tracking-wider text-cyan-300">
              Démonstrateur : Biais de la Moyenne
            </h3>
          </div>

          <p className="text-[11px] text-slate-400 mb-3 leading-relaxed">
            Comparaison entre cette commune, la moyenne des 149 communes TTA et le pôle leader :
          </p>

          <div className="space-y-2 text-xs font-mono">
            <div>
              <div className="flex justify-between text-[11px] mb-1">
                <span className="text-white font-semibold truncate">{p.nom} :</span>
                <span className="text-cyan-400 font-bold">{currentActivite} pts</span>
              </div>
              <div className="w-full bg-gray-800 h-2 rounded-full overflow-hidden">
                <div
                  className="h-full bg-cyan-400 transition-all duration-500"
                  style={{ width: `${Math.min(100, currentActivite)}%` }}
                ></div>
              </div>
            </div>

            <div>
              <div className="flex justify-between text-[11px] mb-1">
                <span className="text-slate-400">Moyenne Régionale TTA :</span>
                <span className="text-slate-300">{meta?.moyenne_activite_regionale || 40.3} pts</span>
              </div>
              <div className="w-full bg-gray-800 h-2 rounded-full overflow-hidden">
                <div
                  className="h-full bg-slate-400"
                  style={{ width: `${meta?.moyenne_activite_regionale || 40.3}%` }}
                ></div>
              </div>
            </div>

            <div>
              <div className="flex justify-between text-[11px] mb-1">
                <span className="text-emerald-400 truncate max-w-[220px]">{poleLeaderNom} :</span>
                <span className="text-emerald-400 font-bold">{poleLeaderScore} pts</span>
              </div>
              <div className="w-full bg-gray-800 h-2 rounded-full overflow-hidden">
                <div className="h-full bg-emerald-500" style={{ width: `${Math.min(100, poleLeaderScore)}%` }}></div>
              </div>
            </div>
          </div>

          <div className="mt-3 pt-2.5 border-t border-gray-800/80 text-[10.5px] text-slate-400 leading-normal">
            <span className="text-rose-400 font-semibold">Insight Datathon : </span>
            {p.strate === 'rural' ? (
              <span>
                Cette commune rurale présente un écart de <strong className="text-white">-{Math.max(0, Math.round(poleLeaderScore - currentActivite))} points</strong> par rapport au pôle leader régional.
              </span>
            ) : (
              <span>
                Commune urbaine contribuant à tirer la statistique régionale globale vers le haut par rapport aux 129 communes rurales.
              </span>
            )}
          </div>
        </div>

        {/* 4. Résultat de Simulation (Si active) */}
        {simulationResult && (
          <div className="bg-rose-950/40 border border-rose-800/60 p-4 rounded-xl">
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs font-bold text-rose-300 uppercase tracking-wide flex items-center gap-1.5">
                <span className="w-2 h-2 rounded-full bg-rose-500 animate-ping"></span>
                Impact du Choc Simulé
              </span>
              <button
                onClick={onClearSimulation}
                className="text-[10px] text-rose-300 hover:text-white underline"
              >
                Fermer
              </button>
            </div>

            <div className="grid grid-cols-2 gap-2 font-mono text-xs mb-3">
              <div className="bg-black/30 p-2 rounded-lg">
                <div className="text-[10px] text-slate-400">Variation Activité</div>
                <div className={`text-base font-bold ${
                  simulationResult.simulation.delta_activite >= 0 ? 'text-emerald-400' : 'text-rose-400'
                }`}>
                  {simulationResult.simulation.delta_activite > 0
                    ? `+${simulationResult.simulation.delta_activite}`
                    : simulationResult.simulation.delta_activite} pts
                </div>
              </div>
              <div className="bg-black/30 p-2 rounded-lg">
                <div className="text-[10px] text-slate-400">Variation Alerte</div>
                <div className={`text-base font-bold ${
                  simulationResult.simulation.delta_alerte >= 0 ? 'text-rose-400' : 'text-emerald-400'
                }`}>
                  {simulationResult.simulation.delta_alerte > 0
                    ? `+${simulationResult.simulation.delta_alerte}`
                    : simulationResult.simulation.delta_alerte} pts
                </div>
              </div>
            </div>

            <div className="text-xs text-slate-200">
              <div className="font-semibold text-rose-300 mb-1">
                Sévérité : {simulationResult.analyse_choc.severite}
              </div>
              <p className="text-[11px] text-slate-300 leading-relaxed mb-3">
                {simulationResult.analyse_choc.justification}
              </p>
            </div>
          </div>
        )}

        {/* 5. Features Steele et al. (2017) */}
        <div>
          <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-3">
            Signaux Non-Conventionnels (Steele et al. 2017)
          </h3>
          <div className="space-y-2 text-xs">
            <div className="flex justify-between items-center p-2 rounded-lg bg-gray-900/60 border border-gray-800/80">
              <span className="text-slate-400 flex items-center gap-1.5">
                <span>💡</span> Proxy VIIRS (Luminosité nocturne)
              </span>
              <span className="font-mono font-bold text-slate-200">
                {p.luminosite_nocturne} <span className="text-[10px] text-slate-500 font-normal">/ 100</span>
              </span>
            </div>

            <div className="flex justify-between items-center p-2 rounded-lg bg-gray-900/60 border border-gray-800/80">
              <span className="text-slate-400 flex items-center gap-1.5">
                <span>📍</span> Densité POI OpenStreetMap
              </span>
              <span className="font-mono font-bold text-slate-200">
                {p.densite_poi} <span className="text-[10px] text-slate-500 font-normal">/ 100</span>
              </span>
            </div>

            <div className="flex justify-between items-center p-2 rounded-lg bg-gray-900/60 border border-gray-800/80">
              <span className="text-slate-400 flex items-center gap-1.5">
                <span>💼</span> Tension Offres d'Emploi
              </span>
              <span className="font-mono font-bold text-slate-200">
                {p.offres_emploi_freq} <span className="text-[10px] text-slate-500 font-normal">/ 100</span>
              </span>
            </div>

            <div className="flex justify-between items-center p-2 rounded-lg bg-gray-900/60 border border-gray-800/80">
              <span className="text-slate-400 flex items-center gap-1.5">
                <span>🚗</span> Indice Flux & Mobilité
              </span>
              <span className="font-mono font-bold text-slate-200">
                {p.indice_mobilite} <span className="text-[10px] text-slate-500 font-normal">/ 100</span>
              </span>
            </div>

            <div className="flex justify-between items-center p-2 rounded-lg bg-gray-900/60 border border-gray-800/80">
              <span className="text-slate-400 flex items-center gap-1.5">
                <span>⏳</span> Enclavement (Temps d'accès ville)
              </span>
              <span className={`font-mono font-bold ${p.temps_acces_ville_min > 60 ? 'text-rose-400' : 'text-emerald-400'}`}>
                {p.temps_acces_ville_min} <span className="text-[10px] text-slate-500 font-normal">minutes</span>
              </span>
            </div>

            <div className="flex justify-between items-center p-2 rounded-lg bg-gray-900/60 border border-gray-800/80">
              <span className="text-slate-400 flex items-center gap-1.5">
                <span>🏛️</span> Baseline Officielle HCP
              </span>
              <span className="font-mono font-bold text-slate-200">
                {p.score_hcp_reference} <span className="text-[10px] text-slate-500 font-normal">pts</span>
              </span>
            </div>
          </div>
        </div>

        {/* 6. RECOMMANDATION D'AIDE À LA DÉCISION & ALLOCATION DE FONDS */}
        <div className="bg-panelBg border border-emerald-900/60 p-4 rounded-xl shadow-md">
          <div className="flex items-center justify-between mb-2">
            <h3 className="text-xs font-bold uppercase tracking-wider text-emerald-400 flex items-center gap-1.5">
              <svg className="w-4 h-4 text-emerald-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 8c-1.657 0-3 .895-3 2s1.343 2 3 2 3 .895 3 2-1.343 2-3 2m0-8c1.11 0 2.08.402 2.599 1M12 8V7m0 1v8m0 0v1m0-1c-1.11 0-2.08-.402-2.599-1M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
              </svg>
              Allocation Recommandée
            </h3>
            <span className="text-sm font-bold font-mono text-emerald-400">
              {simulationResult
                ? simulationResult.analyse_choc.recommandation_fonds
                : `${roundFonds(p.score_alerte_inegalite, p.population)} M MAD`}
            </span>
          </div>

          <div className="text-[10px] text-slate-400 uppercase font-semibold mb-1.5">
            Actions Prioritaires d'Atténuation (IA Prescriptive) :
          </div>
          <ul className="space-y-1.5 text-[11px] text-slate-300">
            {simulationResult ? (
              simulationResult.analyse_choc.actions_prioritaires.map((act, i) => (
                <li key={i} className="flex items-start gap-1.5">
                  <span className="text-emerald-400 font-bold">•</span>
                  <span>{act}</span>
                </li>
              ))
            ) : (
              getDefaultActions(p.strate, p.score_alerte_inegalite, p.temps_acces_ville_min).map((act, i) => (
                <li key={i} className="flex items-start gap-1.5">
                  <span className="text-emerald-400 font-bold">•</span>
                  <span>{act}</span>
                </li>
              ))
            )}
          </ul>
        </div>
      </div>
    </aside>
  );
};

function roundFonds(alerte: number, pop: number): string {
  const facteur = (alerte / 100.0) * Math.max(0.25, pop / 100000.0);
  const v = Math.max(1.5, facteur * 18.0);
  return v.toFixed(1);
}

function getDefaultActions(strate: string, alerte: number, enclavement: number): string[] {
  const actions: string[] = [];
  if (enclavement > 60) {
    actions.push("Désenclavement routier prioritaire et entretien des pistes de montagne");
    actions.push("Déploiement régulier de caravanes médicales et points relais mobiles");
  }
  if (alerte > 50) {
    actions.push("Activation du mécanisme de péréquation inter-territoriale TTA");
  }
  if (strate === 'rural') {
    actions.push("Valorisation des filières locales et coopératives féminines rifaines");
  } else {
    actions.push("Maintien des infrastructures logistiques et soutien aux pôles d'innovation");
  }
  return actions;
}
