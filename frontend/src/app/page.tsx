'use client';

import React, { useState, useEffect, useCallback } from 'react';
import { Header } from '../components/Header';
import { SidebarFilters } from '../components/SidebarFilters';
import { TerritoryMap } from '../components/TerritoryMap';
import { DecisionPanel } from '../components/DecisionPanel';
import { TerritoryGeoJSONFeature, RegionMeta, SimulationResult } from '../types';
import { FALLBACK_GEOJSON, FALLBACK_META } from '../data/fallbackTerritories';

export default function Home() {
  const [features, setFeatures] = useState<TerritoryGeoJSONFeature[]>(FALLBACK_GEOJSON.features);
  const [meta, setMeta] = useState<RegionMeta>(FALLBACK_META);
  const [isLiveApi, setIsLiveApi] = useState<boolean>(false);
  const [selectedCode, setSelectedCode] = useState<string>('11510501'); // Commune de Bab Taza (Chefchaouen) par défaut
  const [activeStrate, setActiveStrate] = useState<string>('all');
  const [activeProvince, setActiveProvince] = useState<string>('Toutes');

  // Simulation State
  const [simulationResult, setSimulationResult] = useState<SimulationResult | null>(null);
  const [isSimulating, setIsSimulating] = useState<boolean>(false);

  // Charger les données depuis l'API locale FastAPI
  const fetchTerritories = useCallback(async () => {
    try {
      const res = await fetch('http://127.0.0.1:8000/api/territories', {
        headers: { Accept: 'application/json' },
      });
      if (res.ok) {
        const data = await res.json();
        if (data.geojson && data.geojson.features) {
          setFeatures(data.geojson.features);
          setMeta(data.meta);
          setIsLiveApi(true);
          return;
        }
      }
      setIsLiveApi(false);
    } catch {
      // Backend non démarré : utilisation transparente du fallback offline
      setIsLiveApi(false);
    }
  }, []);

  useEffect(() => {
    fetchTerritories();
  }, [fetchTerritories]);

  // Exécution d'une simulation de choc économique
  const handleSimulate = async (territoryCode: string, variations: Record<string, number>) => {
    setIsSimulating(true);

    if (isLiveApi) {
      try {
        const res = await fetch('http://127.0.0.1:8000/api/simulate', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            territory_code: territoryCode,
            variations: variations,
          }),
        });
        if (res.ok) {
          const result: SimulationResult = await res.json();
          setSimulationResult(result);

          // Met à jour la feature dans l'état local pour rafraîchir la carte
          setFeatures((prev) =>
            prev.map((f) => {
              if (f.properties.code === territoryCode) {
                return {
                  ...f,
                  properties: {
                    ...f.properties,
                    indice_activite_temps_reel: result.simulation.scores.indice_activite_temps_reel,
                    score_alerte_inegalite: result.simulation.scores.score_alerte_inegalite,
                    divergence_score: result.simulation.scores.divergence_score ?? f.properties.divergence_score,
                    statut_divergence: result.simulation.scores.statut_divergence ?? f.properties.statut_divergence,
                    statut_alerte:
                      result.simulation.scores.score_alerte_inegalite >= 65
                        ? 'Critique'
                        : result.simulation.scores.score_alerte_inegalite >= 45
                        ? 'Vigilance'
                        : 'Stable',
                  },
                };
              }
              return f;
            })
          );
          setIsSimulating(false);
          return;
        }
      } catch (err) {
        console.warn('API simulate failed, falling back to local calculation', err);
      }
    }

    // Fallback simulation locale si FastAPI n'est pas actif
    const target = features.find((f) => f.properties.code === territoryCode);
    if (target) {
      const p = target.properties;
      const lumPct = variations.luminosite_nocturne || 0;
      const empPct = variations.offres_emploi_freq || 0;
      const mobPct = variations.indice_mobilite || 0;
      const accPct = variations.temps_acces_ville_min || 0;

      // Calcul local réaliste
      const deltaLum = (p.luminosite_nocturne * (lumPct / 100)) * 0.25;
      const deltaEmp = (p.offres_emploi_freq * (empPct / 100)) * 0.3;
      const deltaMob = (p.indice_mobilite * (mobPct / 100)) * 0.2;
      const deltaAcc = -(p.temps_acces_ville_min * (accPct / 100)) * 0.15;

      const deltaAct = Math.round((deltaLum + deltaEmp + deltaMob + deltaAcc) * 10) / 10;
      const newAct = Math.max(5, Math.min(98, Math.round((p.indice_activite_temps_reel + deltaAct) * 10) / 10));
      const deltaAlt = Math.round(-deltaAct * 1.3 * 10) / 10;
      const newAlt = Math.max(5, Math.min(98, Math.round((p.score_alerte_inegalite + deltaAlt) * 10) / 10));

      const simRes: SimulationResult = {
        territoire_code: p.code,
        territoire_nom: p.nom,
        province: p.province,
        strate: p.strate,
        baseline: {
          features: {
            luminosite_nocturne: p.luminosite_nocturne,
            densite_poi: p.densite_poi,
            offres_emploi_freq: p.offres_emploi_freq,
            indice_mobilite: p.indice_mobilite,
            temps_acces_ville_min: p.temps_acces_ville_min,
          },
          scores: {
            indice_activite_temps_reel: p.indice_activite_temps_reel,
            score_alerte_inegalite: p.score_alerte_inegalite,
          },
        },
        simulation: {
          features: {
            luminosite_nocturne: Math.round(p.luminosite_nocturne * (1 + lumPct / 100) * 10) / 10,
            densite_poi: p.densite_poi,
            offres_emploi_freq: Math.round(p.offres_emploi_freq * (1 + empPct / 100) * 10) / 10,
            indice_mobilite: Math.round(p.indice_mobilite * (1 + mobPct / 100) * 10) / 10,
            temps_acces_ville_min: Math.round(p.temps_acces_ville_min * (1 + accPct / 100) * 10) / 10,
          },
          scores: {
            indice_activite_temps_reel: newAct,
            score_alerte_inegalite: newAlt,
          },
          delta_activite: deltaAct,
          delta_alerte: deltaAlt,
        },
        analyse_choc: {
          severite: newAlt > 70 ? 'CRITIQUE' : newAlt > 50 ? 'ELEVEE' : 'MODEREE',
          recommandation_fonds: `${(Math.max(2.5, (newAlt / 100) * (p.population / 100000) * 18)).toFixed(1)} M MAD`,
          actions_prioritaires: [
            'Déclenchement du Fonds Spécial de Résilience Territoriale TTA',
            'Subvention logistique pour le désenclavement des marchés ruraux hebdomadaires',
            "Déploiement d'unités mobiles de services publics et de santé connectée",
          ],
          justification: `Territoire ${p.strate} avec un indice de résilience tombé à ${newAct}/100. L'enclavement mesuré à ${p.temps_acces_ville_min} min justifie une intervention d'urgence.`,
        },
      };

      setSimulationResult(simRes);
      setFeatures((prev) =>
        prev.map((f) =>
          f.properties.code === territoryCode
            ? {
                ...f,
                properties: {
                  ...f.properties,
                  indice_activite_temps_reel: newAct,
                  score_alerte_inegalite: newAlt,
                },
              }
            : f
        )
      );
    }
    setIsSimulating(false);
  };

  const handleResetSimulation = () => {
    setSimulationResult(null);
    fetchTerritories();
  };

  const selectedFeature = features.find((f) => f.properties.code === selectedCode) || null;

  return (
    <div className="min-h-screen flex flex-col bg-darkBg text-slate-100 overflow-hidden">
      {/* 1. Header Global */}
      <Header meta={meta} isLiveApi={isLiveApi} onRefresh={fetchTerritories} />

      {/* 2. Main 3-Column Layout */}
      <div className="flex-1 flex flex-col lg:flex-row h-[calc(100vh-61px)] overflow-hidden">
        {/* Colonne Gauche : Filtres Territoriaux & Simulateur de Choc */}
        <SidebarFilters
          features={features}
          selectedCode={selectedCode}
          onSelectTerritory={(code) => setSelectedCode(code)}
          activeStrate={activeStrate}
          onStrateChange={(s) => setActiveStrate(s)}
          activeProvince={activeProvince}
          onProvinceChange={(p) => setActiveProvince(p)}
          onSimulate={handleSimulate}
          isSimulating={isSimulating}
          onResetSimulation={handleResetSimulation}
          hasActiveSimulation={simulationResult !== null}
        />

        {/* Colonne Centre : Carte Choroplèthe 100% Hors-Ligne */}
        <main className="flex-1 flex flex-col relative h-full">
          <TerritoryMap
            features={features}
            selectedCode={selectedCode}
            onSelectTerritory={(code) => setSelectedCode(code)}
            activeStrate={activeStrate}
          />
        </main>

        {/* Colonne Droite : Panneau d'Aide à la Décision & Biais de Tanger-Med */}
        <DecisionPanel
          selectedFeature={selectedFeature}
          meta={meta}
          simulationResult={simulationResult}
          onClearSimulation={handleResetSimulation}
        />
      </div>
    </div>
  );
}
