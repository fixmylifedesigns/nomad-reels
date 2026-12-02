import videosData from '../../content/videos.json';
import profileData from '../../content/profile.json';

export type Lang = 'en' | 'es';
export const LANGS: Lang[] = ['en', 'es'];

export interface LangVersion {
  title: string;
  caption: string;
  hashtags: string[];
  video: string;
  cover: string;
  duration: number;
}

export interface Video {
  slug: string;
  date: string;
  tags: string[];
  langs: Partial<Record<Lang, LangVersion>>;
  sources?: { title: string; url: string }[];
}

export interface Profile {
  handle: string;
  name: string;
  instagram: string;
  website?: string;
  avatar: string;
  bio: Record<Lang, string[]>;
}

export const REPO = 'https://github.com/fixmylifedesigns/nomad-reels';

/** Newest first; on the same date, the one added later to videos.json comes first. */
export const videos: Video[] = (videosData as Video[])
  .map((v, i) => ({ v, i }))
  .sort((a, b) => b.v.date.localeCompare(a.v.date) || b.i - a.i)
  .map(({ v }) => v);
export const profile = profileData as Profile;

export const available = (v: Video): Lang[] => LANGS.filter((l) => v.langs[l]);

/** The version to show for a preferred language, falling back to whatever exists. */
export function pick(v: Video, pref: Lang): { lang: Lang; data: LangVersion } {
  const lang = v.langs[pref] ? pref : available(v)[0];
  return { lang, data: v.langs[lang]! };
}

export const fold = (s: string) => s.normalize('NFD').replace(/[̀-ͯ]/g, '').toLowerCase();

/** Accent-insensitive search across every language version, tags and hashtags. */
export function matches(v: Video, q: string): boolean {
  const words = fold(q).split(/\s+/).filter(Boolean);
  if (!words.length) return true;
  const hay = fold([v.slug, ...v.tags, ...available(v).flatMap((l) => [v.langs[l]!.title, v.langs[l]!.caption, ...v.langs[l]!.hashtags])].join(' '));
  return words.every((w) => hay.includes(w));
}

export const mmss = (s: number) => `${Math.floor(s / 60)}:${String(Math.round(s % 60)).padStart(2, '0')}`;

export const UI = {
  en: { reels: 'reels', languages: 'languages', years: 'years abroad', follow: 'Follow on Instagram', search: 'Search videos in English or Spanish', all: 'All', none: 'No videos match', back: 'Back to profile', download: 'Download MP4', github: 'Get it on GitHub', sources: 'Sources', watchIn: 'Watch in', posted: 'Posted', library: 'Video library' },
  es: { reels: 'reels', languages: 'idiomas', years: 'años afuera', follow: 'Seguir en Instagram', search: 'Busca videos en inglés o español', all: 'Todos', none: 'Ningún video coincide', back: 'Volver al perfil', download: 'Descargar MP4', github: 'Bajar en GitHub', sources: 'Fuentes', watchIn: 'Ver en', posted: 'Publicado', library: 'Videoteca' },
} as const;

export const LANG_NAME: Record<Lang, string> = { en: 'English', es: 'Español' };
