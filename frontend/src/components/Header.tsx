'use client';

import React from 'react';
import { RegionMeta } from '../types';

interface HeaderProps {
  meta: RegionMeta | null;
  isLiveApi: boolean;
  onRefresh: () => void;
}

export const Header: React.FC<HeaderProps> = ({ meta, isLiveApi, onRefresh }) => {
  return (
    <header className="border-b border-gray-800 bg-panelBg/95 backdrop-blur px-6 py-3.5 sticky top-0 z-50">
      <div className="flex flex-col md:flex-row items-start md:items-center justify-between gap-4">
        {/* Brand & Project Info */}
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-tr from-cyan-500 via-blue-600 to-indigo-600 flex items-center justify-center shadow-lg shadow-cyan-500/20">
            <svg className="w-5 h-5 text-white" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
            </svg>
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h1 className="text-xl font-bold tracking-tight bg-gradient-to-r from-white via-slate-200 to-cyan-400 bg-clip-text text-transparent">
                TerritoryPulse TTA
              </h1>
              <span className="px-2 py-0.5 text-[11px] font-semibold bg-cyan-950 text-cyan-400 border border-cyan-800/60 rounded-full">
                Datathon 2026
              </span>
            </div>
            <p className="text-xs text-slate-400">
              Observatoire Intercensitaire — 149 Communes Officielles (Code HCP 8 chiffres) | Validation Spatiale GroupKFold R² = 0,8583 | LISA 999 permutations + FDR
            </p>
          </div>
        </div>

        {/* Global Key Stats & Status */}
        <div className="flex flex-wrap items-center gap-3">
          {meta && (
            <>
              {/* Moyenne Urbaine */}
              <div className="bg-cardBg/90 border border-borderMuted/60 px-3 py-1.5 rounded-lg flex items-center gap-2">
                <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse"></span>
                <div>
                  <div className="text-[10px] uppercase tracking-wider text-slate-400">Pôle Littoral</div>
                  <div className="text-sm font-bold text-emerald-400">{meta.moyenne_urbain} <span className="text-[10px] text-slate-500 font-normal">pts</span></div>
                </div>
              </div>

              {/* Moyenne Rurale */}
              <div className="bg-cardBg/90 border border-borderMuted/60 px-3 py-1.5 rounded-lg flex items-center gap-2">
                <span className="w-2 h-2 rounded-full bg-amber-400"></span>
                <div>
                  <div className="text-[10px] uppercase tracking-wider text-slate-400">Arrière-pays Rifain</div>
                  <div className="text-sm font-bold text-amber-400">{meta.moyenne_rural} <span className="text-[10px] text-slate-500 font-normal">pts</span></div>
                </div>
              </div>

              {/* Fracture / Biais de Tanger-Med */}
              <div className="bg-rose-950/40 border border-rose-800/50 px-3 py-1.5 rounded-lg flex items-center gap-2">
                <svg className="w-4 h-4 text-rose-400 shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z" />
                </svg>
                <div>
                  <div className="text-[10px] uppercase tracking-wider text-rose-300 font-semibold">Fracture Inter-Territoriale</div>
                  <div className="text-sm font-bold text-rose-400">+{meta.fracture_territoriale_pts} <span className="text-[10px] text-rose-300/70 font-normal">pts d'écart</span></div>
                </div>
              </div>
            </>
          )}

          {/* Connection Status Badge */}
          <div className="flex items-center gap-1.5 px-2.5 py-1.5 rounded-lg text-xs bg-slate-800/80 border border-slate-700/80">
            <span className={`w-2 h-2 rounded-full ${isLiveApi ? 'bg-cyan-400 shadow-sm shadow-cyan-400' : 'bg-emerald-400'}`}></span>
            <span className="text-slate-300 text-[11px] font-medium">
              {isLiveApi ? 'API FastAPI Local (Live)' : 'Mode 100% Hors-Ligne'}
            </span>
            <button
              onClick={onRefresh}
              title="Rafraîchir les données"
              aria-label="Rafraîchir les données"
              className="ml-1 text-slate-400 hover:text-white transition-colors"
            >
              <svg className="w-3.5 h-3.5" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
              </svg>
            </button>
          </div>
        </div>
      </div>
    </header>
  );
};
