import type { Metadata } from 'next';
import './globals.css';

export const metadata: Metadata = {
  title: 'TerritoryPulse TTA | Datathon Data-Territoires 2026',
  description: 'Observatoire décisionnel temps réel & simulateur de chocs économiques pour la région Tanger-Tétouan-Al Hoceima',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="fr" className="dark">
      <body className="bg-darkBg text-slate-100 min-h-screen selection:bg-cyan-500 selection:text-white">
        {children}
      </body>
    </html>
  );
}
