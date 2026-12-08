'use client';

import React, { useState } from 'react';
import { TerritoryGeoJSONFeature } from '../types';

interface SidebarFiltersProps {
  features: TerritoryGeoJSONFeature[];
  selectedCode: string;
  onSelectTerritory: (code: string) => void;
  activeStrate: string;
  onStrateChange: (strate: string) => void;
  activeProvince: string;
  onProvinceChange: (province: string) => void;
  onSimulate: (territoryCode: string, variations: Record<string, number>) => void;
  isSimulating: boolean;
  onResetSimulation: () => void;
  hasActiveSimulation: boolean;
}

const PROVINCES = [
  "Toutes",
  "Tanger-Assilah",
  "Fahs-Anjra",
  "M'diq-Fnideq",
  "Tétouan",
  "Larache",
  "Chefchaouen",
  "Ouezzane",
  "Al Hoceima"
];

export const SidebarFilters: React.FC<SidebarFiltersProps> = ({
  features,
  selectedCode,
  onSelectTerritory,
  activeStrate,
  onStrateChange,
  activeProvince,
  onProvinceChange,
  onSimulate,
  isSimulating,
  onResetSimulation,
  hasActiveSimulation,
}) => {
  const [search, setSearch] = useState('');
  
  // Sliders state
  const [varLuminosite, setVarLuminosite] = useState<number>(0);
  const [varEmploi, setVarEmploi] = useState<number>(0);
  const [varMobilite, setVarMobilite] = useState<number>(0);
  const [varEnclavement, setVarEnclavement] = useState<number>(0);

  const filteredFeatures = features.filter((f) => {
    const props = f.properties;
    const matchStrate = activeStrate === 'all' || props.strate === activeStrate;
    const matchProvince = activeProvince === 'Toutes' || props.province === activeProvince;
    const matchSearch =
      props.nom.toLowerCase().includes(search.toLowerCase()) ||
      props.province.toLowerCase().includes(search.toLowerCase());
    return matchStrate && matchProvince && matchSearch;
  });

  const handleApplySimulation = () => {
    if (!selectedCode) return;
    onSimulate(selectedCode, {
      luminosite_nocturne: varLuminosite,
      offres_emploi_freq: varEmploi,
      indice_mobilite: varMobilite,
      temps_acces_ville_min: varEnclavement,
    });
  };

  const applyPreset = (preset: 'hiver_rif' | 'boom_tanger' | 'crise_saisonniere') => {
    if (preset === 'hiver_rif') {
      setVarLuminosite(-30);
      setVarEmploi(-35);
      setVarMobilite(-40);
      setVarEnclavement(50);
    } else if (preset === 'boom_tanger') {
      setVarLuminosite(35);
      setVarEmploi(45);
      setVarMobilite(25);
      setVarEnclavement(-15);
    } else if (preset === 'crise_saisonniere') {
      setVarLuminosite(-20);
      setVarEmploi(-45);
      setVarMobilite(-35);
      setVarEnclavement(15);
    }
  };

  const resetSliders = () => {
    setVarLuminosite(0);
    setVarEmploi(0);
    setVarMobilite(0);
    setVarEnclavement(0);
    onResetSimulation();
  };

  const selectedFeature = features.find((f) => f.properties.code === selectedCode);

  return (
    <aside className="w-full lg:w-96 bg-panelBg border-r border-gray-800 flex flex-col h-full overflow-y-auto">
      {/* 1. Filtres Territoriaux */}
      <div className="p-4 border-b border-gray-800">
        <h2 className="text-xs font-semibold uppercase tracking-wider text-slate-400 mb-3 flex items-center gap-2">
          <svg className="w-4 h-4 text-cyan-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M3 4a1 1 0 011-1h16a1 1 0 011 1v2.586a1 1 0 01-.293.707l-6.414 6.414a1 1 0 00-.293.707V17l-4 4v-6.586a1 1 0 00-.293-.707L3.293 7.293A1 1 0 013 6.586V4z" />
          </svg>
          Segmentation Territoriale
        </h2>

        {/* Strate Filter */}
        <div className="grid grid-cols-3 gap-1 bg-gray-900 p-1 rounded-lg text-xs font-medium mb-3">
          <button
            onClick={() => onStrateChange('all')}
            className={`py-1.5 rounded-md transition-all text-center ${
              activeStrate === 'all'
                ? 'bg-cyan-600 text-white shadow-sm'
                : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            Toutes ({features.length})
          </button>
          <button
            onClick={() => onStrateChange('urbain')}
            className={`py-1.5 rounded-md transition-all text-center ${
              activeStrate === 'urbain'
                ? 'bg-emerald-600 text-white shadow-sm'
                : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            Littoral Urbain
          </button>
          <button
            onClick={() => onStrateChange('rural')}
            className={`py-1.5 rounded-md transition-all text-center ${
              activeStrate === 'rural'
                ? 'bg-amber-600 text-white shadow-sm'
                : 'text-slate-400 hover:text-slate-200'
            }`}
          >
            Arrière-pays
          </button>
        </div>

        {/* Province Filter */}
        <div className="mb-3">
          <label className="text-[11px] text-slate-400 block mb-1">Province de rattachement :</label>
          <select
            value={activeProvince}
            onChange={(e) => onProvinceChange(e.target.value)}
            className="w-full bg-gray-900 border border-gray-700 text-slate-200 text-xs rounded-lg px-2.5 py-1.5 focus:outline-none focus:border-cyan-500"
          >
            {PROVINCES.map((prov) => (
              <option key={prov} value={prov}>
                {prov}
              </option>
            ))}
          </select>
        </div>

        {/* Search Input */}
        <div className="relative">
          <input
            type="text"
            placeholder="Rechercher une commune, pôle..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full bg-gray-900 border border-gray-700 text-slate-200 text-xs rounded-lg pl-8 pr-3 py-1.5 focus:outline-none focus:border-cyan-500 placeholder-slate-500"
          />
          <svg className="w-3.5 h-3.5 text-slate-500 absolute left-2.5 top-2.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
          </svg>
        </div>
      </div>

      {/* 2. Liste rapide des communes filtrées */}
      <div className="max-h-48 overflow-y-auto border-b border-gray-800 p-2 space-y-1">
        {filteredFeatures.map((f) => {
          const isSelected = f.properties.code === selectedCode;
          const isUrbain = f.properties.strate === 'urbain';
          return (
            <div
              key={f.properties.code}
              onClick={() => onSelectTerritory(f.properties.code)}
              className={`flex items-center justify-between p-2 rounded-lg cursor-pointer text-xs transition-colors ${
                isSelected
                  ? 'bg-cyan-950/80 border border-cyan-500/60 text-white'
                  : 'hover:bg-gray-800/60 text-slate-300'
              }`}
            >
              <div className="truncate mr-2">
                <div className="font-medium truncate">{f.properties.nom}</div>
                <div className="text-[10px] text-slate-500 flex items-center gap-1.5">
                  <span>{f.properties.province}</span>
                  <span>•</span>
                  <span className={isUrbain ? 'text-emerald-400' : 'text-amber-400'}>
                    {f.properties.strate}
                  </span>
                </div>
              </div>
              <div className="text-right shrink-0">
                <span
                  className={`text-[11px] font-bold px-1.5 py-0.5 rounded ${
                    f.properties.score_alerte_inegalite >= 65
                      ? 'bg-rose-950 text-rose-400 border border-rose-800'
                      : f.properties.score_alerte_inegalite >= 45
                      ? 'bg-amber-950 text-amber-400 border border-amber-800'
                      : 'bg-emerald-950 text-emerald-400 border border-emerald-800'
                  }`}
                >
                  {f.properties.indice_activite_temps_reel} pts
                </span>
              </div>
            </div>
          );
        })}
      </div>

      {/* 3. SIMULATEUR DE CHOC ÉCONOMIQUE (Section Stratégique) */}
      <div className="p-4 flex-1 flex flex-col justify-between">
        <div>
          <div className="flex items-center justify-between mb-2">
            <h2 className="text-xs font-semibold uppercase tracking-wider text-cyan-400 flex items-center gap-2">
              <svg className="w-4 h-4 text-cyan-400 animate-pulse" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13 10V3L4 14h7v7l9-11h-7z" />
              </svg>
              Simulateur de Sensibilité (What-If)
            </h2>
            {hasActiveSimulation && (
              <span className="text-[10px] px-2 py-0.5 rounded bg-rose-900 text-rose-200 font-bold animate-pulse">
                SIMULATION ACTIVE
              </span>
            )}
          </div>
          <div className="mb-3 p-2 rounded-lg bg-amber-950/30 border border-amber-800/50 text-[10px] text-amber-200/90 leading-snug">
            Simulation associative exploratoire (Random Forest) — mesure la sensibilité statistique, non un impact causal garanti.
          </div>
          <p className="text-[11px] text-slate-400 mb-3">
            Zone ciblée : <span className="text-white font-semibold">{selectedFeature?.properties.nom || 'Sélectionner une zone'}</span>
          </p>

          {/* Presets rapides de simulation */}
          <div className="mb-4">
            <div className="text-[10px] text-slate-400 uppercase font-semibold mb-1.5">Scénarios types (Datathon 2026) :</div>
            <div className="grid grid-cols-3 gap-1.5 text-[10px]">
              <button
                onClick={() => applyPreset('hiver_rif')}
                className="p-1.5 bg-gray-900 hover:bg-slate-800 border border-gray-700 rounded text-slate-300 text-center transition"
                title="Isolement neigeux, baisse des marchés ruraux"
              >
                ❄️ Isolement Rif
              </button>
              <button
                onClick={() => applyPreset('boom_tanger')}
                className="p-1.5 bg-gray-900 hover:bg-slate-800 border border-gray-700 rounded text-slate-300 text-center transition"
                title="Expansion logistique et emplois automobile"
              >
                🚢 Pôle Tanger Med
              </button>
              <button
                onClick={() => applyPreset('crise_saisonniere')}
                className="p-1.5 bg-gray-900 hover:bg-slate-800 border border-gray-700 rounded text-slate-300 text-center transition"
                title="Ralentissement estival balnéaire"
              >
                📉 Choc Tourisme
              </button>
            </div>
          </div>

          {/* Sliders Interactifs Steele et al. */}
          <div className="space-y-3 bg-gray-900/80 p-3 rounded-xl border border-gray-800">
            {/* Slider 1 : Luminosité nocturne */}
            <div>
              <div className="flex justify-between text-xs mb-1">
                <span className="text-slate-300 flex items-center gap-1.5">
                  <span className="text-amber-400">💡</span> Proxy VIIRS (Lumière nocturne)
                </span>
                <span className={`font-mono font-bold ${varLuminosite >= 0 ? 'text-emerald-400' : 'text-rose-400'}`}>
                  {varLuminosite > 0 ? `+${varLuminosite}%` : `${varLuminosite}%`}
                </span>
              </div>
              <input
                type="range"
                min="-50"
                max="50"
                step="5"
                value={varLuminosite}
                onChange={(e) => setVarLuminosite(Number(e.target.value))}
                className="w-full h-1.5 bg-gray-700 rounded-lg appearance-none cursor-pointer accent-cyan-500"
              />
            </div>

            {/* Slider 2 : Offres d'emploi */}
            <div>
              <div className="flex justify-between text-xs mb-1">
                <span className="text-slate-300 flex items-center gap-1.5">
                  <span className="text-cyan-400">💼</span> Scraping Offres d'Emploi
                </span>
                <span className={`font-mono font-bold ${varEmploi >= 0 ? 'text-emerald-400' : 'text-rose-400'}`}>
                  {varEmploi > 0 ? `+${varEmploi}%` : `${varEmploi}%`}
                </span>
              </div>
              <input
                type="range"
                min="-50"
                max="50"
                step="5"
                value={varEmploi}
                onChange={(e) => setVarEmploi(Number(e.target.value))}
                className="w-full h-1.5 bg-gray-700 rounded-lg appearance-none cursor-pointer accent-cyan-500"
              />
            </div>

            {/* Slider 3 : Mobilité routière */}
            <div>
              <div className="flex justify-between text-xs mb-1">
                <span className="text-slate-300 flex items-center gap-1.5">
                  <span className="text-blue-400">🚗</span> Flux Routier / Mobilité
                </span>
                <span className={`font-mono font-bold ${varMobilite >= 0 ? 'text-emerald-400' : 'text-rose-400'}`}>
                  {varMobilite > 0 ? `+${varMobilite}%` : `${varMobilite}%`}
                </span>
              </div>
              <input
                type="range"
                min="-50"
                max="50"
                step="5"
                value={varMobilite}
                onChange={(e) => setVarMobilite(Number(e.target.value))}
                className="w-full h-1.5 bg-gray-700 rounded-lg appearance-none cursor-pointer accent-cyan-500"
              />
            </div>

            {/* Slider 4 : Enclavement / Accès ville */}
            <div>
              <div className="flex justify-between text-xs mb-1">
                <span className="text-slate-300 flex items-center gap-1.5">
                  <span className="text-orange-400">⏳</span> Enclavement (Temps d'accès)
                </span>
                <span className={`font-mono font-bold ${varEnclavement <= 0 ? 'text-emerald-400' : 'text-rose-400'}`}>
                  {varEnclavement > 0 ? `+${varEnclavement}%` : `${varEnclavement}%`}
                </span>
              </div>
              <input
                type="range"
                min="-30"
                max="60"
                step="5"
                value={varEnclavement}
                onChange={(e) => setVarEnclavement(Number(e.target.value))}
                className="w-full h-1.5 bg-gray-700 rounded-lg appearance-none cursor-pointer accent-cyan-500"
              />
            </div>
          </div>
        </div>

        {/* Boutons d'Action Simulation */}
        <div className="pt-4 space-y-2">
          <button
            onClick={handleApplySimulation}
            disabled={isSimulating}
            className="w-full py-2.5 px-4 rounded-xl bg-gradient-to-r from-cyan-600 via-blue-600 to-indigo-600 hover:from-cyan-500 hover:to-indigo-500 text-white font-semibold text-xs tracking-wide shadow-lg shadow-cyan-600/30 transition-all flex items-center justify-center gap-2 disabled:opacity-50"
          >
            {isSimulating ? (
              <>
                <svg className="animate-spin w-4 h-4 text-white" fill="none" viewBox="0 0 24 24">
                  <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                  <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                </svg>
                Calcul Scikit-Learn en cours...
              </>
            ) : (
              <>
                <svg className="w-4 h-4" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 7h6m0 10v-3m-3 3h.01M9 17h.01M9 14h.01M12 14h.01M15 11h.01M12 11h.01M9 11h.01M7 21h10a2 2 0 002-2V5a2 2 0 00-2-2H7a2 2 0 00-2 2v14a2 2 0 002 2z" />
                </svg>
                Calculer l'Impact en Direct
              </>
            )}
          </button>

          {(hasActiveSimulation || varLuminosite !== 0 || varEmploi !== 0 || varMobilite !== 0 || varEnclavement !== 0) && (
            <button
              onClick={resetSliders}
              className="w-full py-1.5 px-3 rounded-lg bg-gray-800 hover:bg-gray-700 text-slate-300 text-xs transition"
            >
              Réinitialiser les paramètres
            </button>
          )}
        </div>
      </div>
    </aside>
  );
};
