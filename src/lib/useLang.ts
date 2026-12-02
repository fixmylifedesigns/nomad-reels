'use client';
import { useEffect, useState } from 'react';
import type { Lang } from './videos';

const KEY = 'nomad-reels-lang';

/** Site language: remembered per browser, first guess from the browser language. */
export function useLang(): [Lang, (l: Lang) => void] {
  const [lang, setLang] = useState<Lang>('es');
  useEffect(() => {
    try {
      const saved = localStorage.getItem(KEY);
      if (saved === 'en' || saved === 'es') return setLang(saved);
    } catch {}
    setLang(navigator.language?.toLowerCase().startsWith('es') ? 'es' : 'en');
  }, []);
  const set = (l: Lang) => {
    setLang(l);
    try { localStorage.setItem(KEY, l); } catch {}
  };
  return [lang, set];
}
