import type { Metadata, Viewport } from 'next';
import localFont from 'next/font/local';
import './globals.css';

const pixel = localFont({ src: '../fonts/PressStart2P-Regular.ttf', variable: '--font-pixel', display: 'swap' });

export const metadata: Metadata = {
  title: '@fixmylifenyc · Nomad Reels',
  description: 'Bilingual (English / Español) pixel-art travel and moving-abroad explainers by your favorite Dominican digital nomad.',
  icons: { icon: '/brand/avatar-360.png' },
  openGraph: { images: ['/brand/avatar-360.png'] },
};

export const viewport: Viewport = { themeColor: '#0b0f1e', width: 'device-width', initialScale: 1, viewportFit: 'cover' };

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className={pixel.variable}>
      <body>{children}</body>
    </html>
  );
}
