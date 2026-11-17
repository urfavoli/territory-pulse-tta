'use client';

import React, { useState, useMemo } from 'react';
import { TerritoryGeoJSONFeature } from '../types';

interface TerritoryMapProps {
  features: TerritoryGeoJSONFeature[];
  selectedCode: string;
  onSelectTerritory: (code: string) => void;
  activeStrate: string;
}

// Bounding box géographique de la région Tanger-Tétouan-Al Hoceima
// Longitude: -6.25°W à -3.75°W
// Latitude:  34.65°N à 36.00°N
const MAP_BOUNDS = {
  minLng: -6.28,
  maxLng: -3.75,
  minLat: 34.65,
  maxLat: 36.00,
};

const SVG_WIDTH = 920;
const SVG_HEIGHT = 580;

export const TerritoryMap: React.FC<TerritoryMapProps> = ({
  features,
  selectedCode,
  onSelectTerritory,
  activeStrate,
}) => {
  const [viewMode, setViewMode] = useState<'activite' | 'alerte'>('activite');
  const [hoveredFeature, setHoveredFeature] = useState<TerritoryGeoJSONFeature | null>(null);
  const [mousePos, setMousePos] = useState<{ x: number; y: number }>({ x: 0, y: 0 });

  // Projection Mercator locale vers coordonnées écran SVG
  const project = (lng: number, lat: number) => {
    const x = ((lng - MAP_BOUNDS.minLng) / (MAP_BOUNDS.maxLng - MAP_BOUNDS.minLng)) * SVG_WIDTH;
    // Inversion de l'axe Y car latitude croît vers le nord mais pixels vers le bas
    const y = ((MAP_BOUNDS.maxLat - lat) / (MAP_BOUNDS.maxLat - MAP_BOUNDS.minLat)) * SVG_HEIGHT;
    return [Math.round(x * 10) / 10, Math.round(y * 10) / 10];
  };

  // Convertit les coordonnées du polygone en commande de chemin SVG ("d")
  const polygonToPath = (coordinates: number[][][]) => {
    if (!coordinates || !coordinates[0]) return '';
    return coordinates[0]
      .map((coord, idx) => {
        const [x, y] = project(coord[0], coord[1]);
        return `${idx === 0 ? 'M' : 'L'} ${x} ${y}`;
      })
      .join(' ') + ' Z';
  };

  // Calcule le centre géométrique d'un polygone pour positionner les étiquettes
  const getCenter = (coordinates: number[][][]) => {
    if (!coordinates || !coordinates[0]) return [0, 0];
    const pts = coordinates[0];
    const avgLng = pts.reduce((sum, p) => sum + p[0], 0) / pts.length;
    const avgLat = pts.reduce((sum, p) => sum + p[1], 0) / pts.length;
    return project(avgLng, avgLat);
  };

  // Palette choroplèthe dynamique
  const getColor = (f: TerritoryGeoJSONFeature) => {
    const props = f.properties;
    if (viewMode === 'activite') {
      const score = props.indice_activite_temps_reel;
      if (score >= 70) return '#10b981'; // Vert Émeraude (Pôle très dynamique)
      if (score >= 55) return '#059669'; // Vert Médium
      if (score >= 45) return '#3b82f6'; // Bleu Équilibré
      if (score >= 35) return '#f59e0b'; // Ambre (Vigilance)
      if (score >= 25) return '#f97316'; // Orange vif
      return '#f43f5e';                  // Rouge Cramoisi (Sous-activité forte)
    } else {
      const alerte = props.score_alerte_inegalite;
      if (alerte >= 70) return '#f43f5e'; // Rouge Alerte Critique
      if (alerte >= 50) return '#f59e0b'; // Ambre Risque Modéré
      if (alerte >= 30) return '#3b82f6'; // Bleu Vigilance
      return '#10b981';                  // Émeraude Stable
    }
  };

  return (
    <div className="relative flex-1 h-full bg-[#090d16] flex flex-col overflow-hidden select-none">
      {/* Top Controls Toolbar */}
      <div className="absolute top-4 left-4 right-4 z-20 flex flex-wrap items-center justify-between gap-3 pointer-events-none">
        {/* Toggle Mode d'Affichage Choroplèthe */}
        <div className="pointer-events-auto bg-panelBg/90 backdrop-blur border border-gray-700/80 p-1 rounded-xl shadow-xl flex items-center gap-1 text-xs">
          <button
            onClick={() => setViewMode('activite')}
            className={`px-3 py-1.5 rounded-lg font-medium transition-all flex items-center gap-1.5 ${
              viewMode === 'activite'
                ? 'bg-cyan-600 text-white shadow-md shadow-cyan-600/30'
                : 'text-slate-400 hover:text-white'
            }`}
          >
            <span className="w-2 h-2 rounded-full bg-emerald-400"></span>
            Indice d'Activité Temps Réel
          </button>
          <button
            onClick={() => setViewMode('alerte')}
            className={`px-3 py-1.5 rounded-lg font-medium transition-all flex items-center gap-1.5 ${
              viewMode === 'alerte'
                ? 'bg-rose-600 text-white shadow-md shadow-rose-600/30'
                : 'text-slate-400 hover:text-white'
            }`}
          >
            <span className="w-2 h-2 rounded-full bg-rose-400"></span>
            Alerte Décrochage & Inégalités
          </button>
        </div>

        {/* Légende Choroplèthe */}
        <div className="pointer-events-auto bg-panelBg/90 backdrop-blur border border-gray-700/80 px-3.5 py-2 rounded-xl shadow-xl flex items-center gap-3 text-xs">
          <span className="text-[11px] text-slate-400 font-medium">
            {viewMode === 'activite' ? 'Dynamisme :' : 'Niveau de Risque :'}
          </span>
          <div className="flex items-center gap-1">
            <span className="text-[10px] text-rose-400 font-mono">
              {viewMode === 'activite' ? 'Faible' : 'Faible'}
            </span>
            <div className="flex h-2.5 w-32 rounded-full overflow-hidden border border-gray-700">
              {viewMode === 'activite' ? (
                <>
                  <div className="flex-1 bg-[#f43f5e]"></div>
                  <div className="flex-1 bg-[#f97316]"></div>
                  <div className="flex-1 bg-[#f59e0b]"></div>
                  <div className="flex-1 bg-[#3b82f6]"></div>
                  <div className="flex-1 bg-[#10b981]"></div>
                </>
              ) : (
                <>
                  <div className="flex-1 bg-[#10b981]"></div>
                  <div className="flex-1 bg-[#3b82f6]"></div>
                  <div className="flex-1 bg-[#f59e0b]"></div>
                  <div className="flex-1 bg-[#f43f5e]"></div>
                </>
              )}
            </div>
            <span className="text-[10px] text-emerald-400 font-mono">
              {viewMode === 'activite' ? 'Élevé' : 'Critique'}
            </span>
          </div>
        </div>
      </div>

      {/* SVG Canvas Map Container */}
      <div
        className="w-full h-full flex items-center justify-center p-4"
        onMouseMove={(e) => {
          const rect = e.currentTarget.getBoundingClientRect();
          setMousePos({ x: e.clientX - rect.left, y: e.clientY - rect.top });
        }}
      >
        <svg
          viewBox={`0 0 ${SVG_WIDTH} ${SVG_HEIGHT}`}
          className="w-full h-full max-h-[82vh] object-contain drop-shadow-2xl"
        >
          {/* Grille de fond cartographique stylisée */}
          <defs>
            <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
              <path d="M 40 0 L 0 0 0 40" fill="none" stroke="#1f293d" strokeWidth="0.4" strokeDasharray="2,4" />
            </pattern>
            {/* Dégradés d'accentuation */}
            <radialGradient id="oceanGlow" cx="50%" cy="50%" r="50%">
              <stop offset="0%" stopColor="#0c1a2e" stopOpacity="0.8" />
              <stop offset="100%" stopColor="#080c16" stopOpacity="1" />
            </radialGradient>
          </defs>

          {/* Fond Mer / Espace régional */}
          <rect width={SVG_WIDTH} height={SVG_HEIGHT} fill="url(#oceanGlow)" />
          <rect width={SVG_WIDTH} height={SVG_HEIGHT} fill="url(#grid)" />

          {/* Repères Géographiques Maritimes du Nord Marocain */}
          <g className="text-[11px] font-semibold fill-slate-700/60 uppercase tracking-widest select-none pointer-events-none">
            <text x="70" y="380" transform="rotate(-30 70 380)">Océan Atlantique</text>
            <text x="320" y="45">Détroit de Gibraltar (Strait of Gibraltar)</text>
            <text x="680" y="100">Mer Méditerranée</text>
            <text x="440" y="490">Rif Occidental & Central</text>
          </g>

          {/* Ligne schématique côtière de guidage TTA */}
          <path
            d="M 50 560 L 90 400 L 120 310 L 160 160 L 220 90 L 320 60 L 400 90 L 520 180 L 700 240 L 850 250 L 880 290"
            fill="none"
            stroke="#1e293b"
            strokeWidth="1.5"
            strokeDasharray="4,6"
            className="pointer-events-none"
          />

          {/* Rendu des Territoires (Polygones GeoJSON) */}
          <g>
            {features.map((feature) => {
              const isSelected = feature.properties.code === selectedCode;
              const isHovered = hoveredFeature?.properties.code === feature.properties.code;
              const pathD = polygonToPath(feature.geometry.coordinates);
              const fillColor = getColor(feature);
              const isMuted =
                activeStrate !== 'all' && feature.properties.strate !== activeStrate;

              const [cx, cy] = getCenter(feature.geometry.coordinates);

              return (
                <g key={feature.properties.code}>
                  <path
                    d={pathD}
                    fill={fillColor}
                    fillOpacity={isMuted ? 0.2 : isSelected ? 0.95 : 0.75}
                    stroke={isSelected ? '#38bdf8' : isHovered ? '#ffffff' : '#0f172a'}
                    strokeWidth={isSelected ? 3 : isHovered ? 2 : 1.2}
                    className="territory-polygon transition-all duration-200"
                    onClick={() => onSelectTerritory(feature.properties.code)}
                    onMouseEnter={() => setHoveredFeature(feature)}
                    onMouseLeave={() => setHoveredFeature(null)}
                  />

                  {/* Label du territoire */}
                  <g
                    className="pointer-events-none select-none"
                    opacity={isMuted ? 0.25 : 1}
                  >
                    <circle
                      cx={cx}
                      cy={cy}
                      r={isSelected ? 4 : 2.5}
                      fill={isSelected ? '#ffffff' : '#0f172a'}
                      stroke={isSelected ? '#38bdf8' : '#cbd5e1'}
                      strokeWidth={1}
                    />
                    <text
                      x={cx}
                      y={cy - 8}
                      textAnchor="middle"
                      className={`text-[9.5px] font-medium tracking-tight ${
                        isSelected
                          ? 'fill-white font-bold text-[11px]'
                          : 'fill-slate-200 drop-shadow-[0_1px_2px_rgba(0,0,0,0.9)]'
                      }`}
                    >
                      {feature.properties.nom.split('&')[0].trim()}
                    </text>
                    <text
                      x={cx}
                      y={cy + 13}
                      textAnchor="middle"
                      className="text-[8.5px] font-mono fill-slate-400 font-semibold drop-shadow"
                    >
                      {viewMode === 'activite'
                        ? `${feature.properties.indice_activite_temps_reel} pts`
                        : `Alt: ${feature.properties.score_alerte_inegalite}`}
                    </text>
                  </g>
                </g>
              );
            })}
          </g>
        </svg>

        {/* Tooltip interactif au survol */}
        {hoveredFeature && (
          <div
            className="absolute z-30 pointer-events-none bg-panelBg/95 backdrop-blur-md border border-cyan-500/50 p-3 rounded-xl shadow-2xl text-xs text-slate-200 w-64 transform -translate-x-1/2 -translate-y-full mb-2"
            style={{ left: mousePos.x, top: mousePos.y - 12 }}
          >
            <div className="flex items-center justify-between border-b border-gray-700/80 pb-1.5 mb-2">
              <span className="font-bold text-white text-sm">
                {hoveredFeature.properties.nom}
              </span>
              <span
                className={`text-[10px] px-1.5 py-0.5 rounded font-semibold uppercase ${
                  hoveredFeature.properties.strate === 'urbain'
                    ? 'bg-emerald-950 text-emerald-300 border border-emerald-800'
                    : 'bg-amber-950 text-amber-300 border border-amber-800'
                }`}
              >
                {hoveredFeature.properties.strate}
              </span>
            </div>

            <div className="text-[11px] text-slate-400 mb-2">
              Province : <span className="text-slate-200 font-medium">{hoveredFeature.properties.province}</span>
            </div>

            <div className="grid grid-cols-2 gap-2 mb-2 bg-gray-900/80 p-2 rounded-lg font-mono">
              <div>
                <div className="text-[9px] text-slate-400">Activité Temps Réel</div>
                <div className="text-emerald-400 font-bold text-sm">
                  {hoveredFeature.properties.indice_activite_temps_reel} / 100
                </div>
              </div>
              <div>
                <div className="text-[9px] text-slate-400">Alerte Inégalité</div>
                <div className={`font-bold text-sm ${
                  hoveredFeature.properties.score_alerte_inegalite >= 65 ? 'text-rose-400' : 'text-amber-400'
                }`}>
                  {hoveredFeature.properties.score_alerte_inegalite} / 100
                </div>
              </div>
            </div>

            <div className="space-y-1 text-[10px] text-slate-300">
              <div className="flex justify-between">
                <span className="text-slate-400">💡 Luminosité VIIRS :</span>
                <span>{hoveredFeature.properties.luminosite_nocturne} nW</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-400">⏳ Enclavement accès :</span>
                <span>{hoveredFeature.properties.temps_acces_ville_min} min</span>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Bottom Infobar */}
      <div className="px-6 py-2.5 bg-panelBg/80 border-t border-gray-800/80 flex items-center justify-between text-xs text-slate-400 z-10">
        <div className="flex items-center gap-4">
          <span className="flex items-center gap-1.5">
            <span className="w-2 h-2 rounded-full bg-cyan-400"></span>
            Coordonnées WGS84 intégrées (Région TTA)
          </span>
          <span className="hidden md:inline text-slate-500">•</span>
          <span className="hidden md:inline">
            Cliquez sur un polygone pour inspecter la commune ou simuler un choc
          </span>
        </div>
        <div className="font-mono text-[11px] text-slate-400">
          Source : Proxy Steele et al. (2017) & HCP 2024
        </div>
      </div>
    </div>
  );
};
