'use client';

import React, { useState } from 'react';
import { TerritoryGeoJSONFeature } from '../types';

interface TerritoryMapProps {
  features: TerritoryGeoJSONFeature[];
  selectedCode: string;
  onSelectTerritory: (code: string) => void;
  activeStrate: string;
}

const MAP_BOUNDS = {
  minLng: -6.28,
  maxLng: -3.75,
  minLat: 34.58,
  maxLat: 36.00,
};

const SVG_WIDTH = 920;
const SVG_HEIGHT = 580;

type MapViewMode = 'activite' | 'alerte' | 'divergence' | 'moran';

export const TerritoryMap: React.FC<TerritoryMapProps> = ({
  features,
  selectedCode,
  onSelectTerritory,
  activeStrate,
}) => {
  const [viewMode, setViewMode] = useState<MapViewMode>('activite');
  const [hoveredFeature, setHoveredFeature] = useState<TerritoryGeoJSONFeature | null>(null);
  const [mousePos, setMousePos] = useState<{ x: number; y: number }>({ x: 0, y: 0 });

  const project = (lng: number, lat: number) => {
    const x = ((lng - MAP_BOUNDS.minLng) / (MAP_BOUNDS.maxLng - MAP_BOUNDS.minLng)) * SVG_WIDTH;
    const y = ((MAP_BOUNDS.maxLat - lat) / (MAP_BOUNDS.maxLat - MAP_BOUNDS.minLat)) * SVG_HEIGHT;
    return [Math.round(x * 10) / 10, Math.round(y * 10) / 10];
  };

  const polygonToPath = (coordinates: number[][][]) => {
    if (!coordinates || !coordinates[0]) return '';
    return (
      coordinates[0]
        .map((coord, idx) => {
          const [x, y] = project(coord[0], coord[1]);
          return `${idx === 0 ? 'M' : 'L'} ${x} ${y}`;
        })
        .join(' ') + ' Z'
    );
  };

  const getCenter = (coordinates: number[][][]) => {
    if (!coordinates || !coordinates[0]) return [0, 0];
    const pts = coordinates[0];
    const avgLng = pts.reduce((sum, p) => sum + p[0], 0) / pts.length;
    const avgLat = pts.reduce((sum, p) => sum + p[1], 0) / pts.length;
    return project(avgLng, avgLat);
  };

  const getColor = (f: TerritoryGeoJSONFeature) => {
    const props = f.properties;
    if (viewMode === 'activite') {
      const score = props.indice_activite_temps_reel;
      if (score >= 70) return '#10b981';
      if (score >= 55) return '#059669';
      if (score >= 45) return '#3b82f6';
      if (score >= 35) return '#f59e0b';
      if (score >= 25) return '#f97316';
      return '#f43f5e';
    }
    if (viewMode === 'alerte') {
      const alerte = props.score_alerte_inegalite;
      if (alerte >= 70) return '#f43f5e';
      if (alerte >= 50) return '#f59e0b';
      if (alerte >= 30) return '#3b82f6';
      return '#10b981';
    }
    if (viewMode === 'divergence') {
      const div = props.divergence_score ?? 0;
      if (div >= 6) return '#10b981';
      if (div >= 2) return '#34d399';
      if (div <= -6) return '#f43f5e';
      if (div <= -2) return '#fb923c';
      return '#64748b';
    }
    // viewMode === 'moran'
    const cluster = props.moran_cluster || '';
    if (cluster.includes('High-High')) return '#10b981';
    if (cluster.includes('Low-Low')) return '#f43f5e';
    if (cluster.includes('Low-High')) return '#f59e0b';
    if (cluster.includes('High-Low')) return '#38bdf8';
    return '#64748b';
  };

  const formatShortName = (nom: string) =>
    nom
      .replace(/^Commune (de |d')/i, '')
      .replace(/^Arrondissement (de |d')/i, '')
      .split('&')[0]
      .trim();

  return (
    <div className="relative flex-1 h-full bg-[#090d16] flex flex-col overflow-hidden select-none">
      {/* Top Controls Toolbar */}
      <div className="absolute top-4 left-4 right-4 z-20 flex flex-wrap items-center justify-between gap-2 pointer-events-none">
        {/* Toggle Mode d'Affichage Choroplèthe */}
        <div className="pointer-events-auto bg-panelBg/90 backdrop-blur border border-gray-700/80 p-1 rounded-xl shadow-xl flex flex-wrap items-center gap-1 text-xs">
          <button
            onClick={() => setViewMode('activite')}
            className={`px-2.5 py-1.5 rounded-lg font-medium transition-all flex items-center gap-1.5 ${
              viewMode === 'activite'
                ? 'bg-cyan-600 text-white shadow-md shadow-cyan-600/30'
                : 'text-slate-400 hover:text-white'
            }`}
          >
            <span className="w-2 h-2 rounded-full bg-emerald-400"></span>
            Activité
          </button>
          <button
            onClick={() => setViewMode('alerte')}
            className={`px-2.5 py-1.5 rounded-lg font-medium transition-all flex items-center gap-1.5 ${
              viewMode === 'alerte'
                ? 'bg-rose-600 text-white shadow-md shadow-rose-600/30'
                : 'text-slate-400 hover:text-white'
            }`}
          >
            <span className="w-2 h-2 rounded-full bg-rose-400"></span>
            Alerte
          </button>
          <button
            onClick={() => setViewMode('divergence')}
            className={`px-2.5 py-1.5 rounded-lg font-medium transition-all flex items-center gap-1.5 ${
              viewMode === 'divergence'
                ? 'bg-emerald-600 text-white shadow-md shadow-emerald-600/30'
                : 'text-slate-400 hover:text-white'
            }`}
          >
            <span className="w-2 h-2 rounded-full bg-emerald-300"></span>
            Divergence Δ
          </button>
          <button
            onClick={() => setViewMode('moran')}
            className={`px-2.5 py-1.5 rounded-lg font-medium transition-all flex items-center gap-1.5 ${
              viewMode === 'moran'
                ? 'bg-indigo-600 text-white shadow-md shadow-indigo-600/30'
                : 'text-slate-400 hover:text-white'
            }`}
          >
            <span className="w-2 h-2 rounded-full bg-indigo-300"></span>
            Clusters LISA
          </button>
        </div>

        {/* Légende Choroplèthe */}
        <div className="pointer-events-auto bg-panelBg/90 backdrop-blur border border-gray-700/80 px-3 py-1.5 rounded-xl shadow-xl flex items-center gap-2.5 text-[11px]">
          {viewMode === 'moran' ? (
            <div className="flex items-center gap-2.5 text-[10px]">
              <span className="flex items-center gap-1 text-emerald-400"><span className="w-2 h-2 rounded-sm bg-[#10b981]"></span>Hotspot</span>
              <span className="flex items-center gap-1 text-rose-400"><span className="w-2 h-2 rounded-sm bg-[#f43f5e]"></span>Coldspot</span>
              <span className="flex items-center gap-1 text-amber-400"><span className="w-2 h-2 rounded-sm bg-[#f59e0b]"></span>Pont</span>
              <span className="flex items-center gap-1 text-cyan-400"><span className="w-2 h-2 rounded-sm bg-[#38bdf8]"></span>High-Low</span>
            </div>
          ) : viewMode === 'divergence' ? (
            <div className="flex items-center gap-2 text-[10px]">
              <span className="text-rose-400 font-mono">Décrochage</span>
              <div className="flex h-2 w-24 rounded-full overflow-hidden border border-gray-700">
                <div className="flex-1 bg-[#f43f5e]"></div>
                <div className="flex-1 bg-[#fb923c]"></div>
                <div className="flex-1 bg-[#64748b]"></div>
                <div className="flex-1 bg-[#34d399]"></div>
                <div className="flex-1 bg-[#10b981]"></div>
              </div>
              <span className="text-emerald-400 font-mono">Boom +Δ</span>
            </div>
          ) : (
            <div className="flex items-center gap-2">
              <span className="text-slate-400 font-medium">
                {viewMode === 'activite' ? 'Dynamisme :' : 'Risque :'}
              </span>
              <div className="flex items-center gap-1">
                <span className="text-[10px] text-rose-400 font-mono">
                  {viewMode === 'activite' ? 'Faible' : 'Stable'}
                </span>
                <div className="flex h-2 w-24 rounded-full overflow-hidden border border-gray-700">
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
          )}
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
          <defs>
            <pattern id="grid" width="40" height="40" patternUnits="userSpaceOnUse">
              <path d="M 40 0 L 0 0 0 40" fill="none" stroke="#1f293d" strokeWidth="0.4" strokeDasharray="2,4" />
            </pattern>
            <radialGradient id="oceanGlow" cx="50%" cy="50%" r="50%">
              <stop offset="0%" stopColor="#0c1a2e" stopOpacity="0.8" />
              <stop offset="100%" stopColor="#080c16" stopOpacity="1" />
            </radialGradient>
          </defs>

          <rect width={SVG_WIDTH} height={SVG_HEIGHT} fill="url(#oceanGlow)" />
          <rect width={SVG_WIDTH} height={SVG_HEIGHT} fill="url(#grid)" />

          <g className="text-[11px] font-semibold fill-slate-700/60 uppercase tracking-widest select-none pointer-events-none">
            <text x="60" y="380" transform="rotate(-30 60 380)">Océan Atlantique</text>
            <text x="320" y="45">Détroit de Gibraltar</text>
            <text x="680" y="95">Mer Méditerranée</text>
            <text x="440" y="540">Chaîne du Rif</text>
          </g>

          {/* Rendu des Territoires (Polygones GeoJSON Voronoi) */}
          <g>
            {features.map((feature) => {
              const isSelected = feature.properties.code === selectedCode;
              const isHovered = hoveredFeature?.properties.code === feature.properties.code;
              const pathD = polygonToPath(feature.geometry.coordinates);
              const fillColor = getColor(feature);
              const isMuted =
                activeStrate !== 'all' && feature.properties.strate !== activeStrate;

              const [cx, cy] = getCenter(feature.geometry.coordinates);
              const showLabel =
                isSelected ||
                isHovered ||
                features.length <= 30 ||
                feature.properties.strate === 'urbain' ||
                feature.properties.population >= 45000;

              return (
                <g key={feature.properties.code}>
                  <path
                    d={pathD}
                    fill={fillColor}
                    fillOpacity={isMuted ? 0.18 : isSelected ? 0.95 : 0.78}
                    stroke={isSelected ? '#38bdf8' : isHovered ? '#ffffff' : '#0f172a'}
                    strokeWidth={isSelected ? 2.8 : isHovered ? 2 : 0.9}
                    className="territory-polygon transition-all duration-150 cursor-pointer"
                    onClick={() => onSelectTerritory(feature.properties.code)}
                    onMouseEnter={() => setHoveredFeature(feature)}
                    onMouseLeave={() => setHoveredFeature(null)}
                  />

                  {showLabel && (
                    <g
                      className="pointer-events-none select-none"
                      opacity={isMuted ? 0.25 : 1}
                    >
                      <circle
                        cx={cx}
                        cy={cy}
                        r={isSelected ? 4 : 2.2}
                        fill={isSelected ? '#ffffff' : '#0f172a'}
                        stroke={isSelected ? '#38bdf8' : '#cbd5e1'}
                        strokeWidth={1}
                      />
                      <text
                        x={cx}
                        y={cy - 7}
                        textAnchor="middle"
                        className={`text-[9px] font-medium tracking-tight ${
                          isSelected
                            ? 'fill-white font-bold text-[11px]'
                            : 'fill-slate-100 drop-shadow-[0_1px_2px_rgba(0,0,0,0.95)]'
                        }`}
                      >
                        {formatShortName(feature.properties.nom)}
                      </text>
                    </g>
                  )}
                </g>
              );
            })}
          </g>
        </svg>

        {/* Tooltip interactif au survol */}
        {hoveredFeature && (
          <div
            className="absolute z-30 pointer-events-none bg-panelBg/95 backdrop-blur-md border border-cyan-500/50 p-3 rounded-xl shadow-2xl text-xs text-slate-200 w-72 transform -translate-x-1/2 -translate-y-full mb-2"
            style={{ left: mousePos.x, top: mousePos.y - 12 }}
          >
            <div className="flex items-center justify-between border-b border-gray-700/80 pb-1.5 mb-2">
              <span className="font-bold text-white text-xs truncate pr-2">
                {hoveredFeature.properties.nom}
              </span>
              <span
                className={`text-[10px] px-1.5 py-0.5 rounded font-semibold uppercase shrink-0 ${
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
                <div className="text-[9px] text-slate-400">Divergence Δ / HCP</div>
                <div className={`font-bold text-sm ${
                  (hoveredFeature.properties.divergence_score ?? 0) >= 0 ? 'text-cyan-400' : 'text-rose-400'
                }`}>
                  {(hoveredFeature.properties.divergence_score ?? 0) > 0
                    ? `+${hoveredFeature.properties.divergence_score}`
                    : (hoveredFeature.properties.divergence_score ?? 0)} pts
                </div>
              </div>
            </div>

            <div className="space-y-1 text-[10px] text-slate-300">
              <div className="flex justify-between">
                <span className="text-slate-400">Entropie Shannon H' :</span>
                <span className="font-mono">{(hoveredFeature.properties.shannon_entropy ?? 0).toFixed(3)}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-400">Cluster LISA :</span>
                <span className="font-semibold text-indigo-300">{hoveredFeature.properties.moran_cluster ?? '-'}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-400">Enclavement :</span>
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
            Maillage {features.length} communes WGS84 (Région TTA)
          </span>
          <span className="hidden md:inline text-slate-500">•</span>
          <span className="hidden md:inline">
            Cliquez sur une commune pour inspecter Shannon H', Divergence & LISA
          </span>
        </div>
        <div className="font-mono text-[11px] text-slate-400">
          Source : RGPH 2024 + OSM + Steele et al. (2017)
        </div>
      </div>
    </div>
  );
};
