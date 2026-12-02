'use client';
import Link from 'next/link';
import { useMemo, useState } from 'react';
import { available, LANG_NAME, LANGS, matches, mmss, pick, UI, type Lang, type Profile, type Video } from '@/lib/videos';
import { useLang } from '@/lib/useLang';

export function LangToggle({ lang, setLang }: { lang: Lang; setLang: (l: Lang) => void }) {
  return (
    <div className="seg" role="group" aria-label="Language">
      {LANGS.map((l) => (
        <button key={l} aria-pressed={lang === l} onClick={() => setLang(l)}>{l.toUpperCase()}</button>
      ))}
    </div>
  );
}

const SearchIcon = () => (
  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" aria-hidden="true"><circle cx="11" cy="11" r="7" /><path d="m20 20-3.5-3.5" /></svg>
);
const ReelIcon = () => (
  <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="4" /><path d="M10 9l5 3-5 3z" fill="currentColor" /></svg>
);
const Play = () => (
  <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 4l13 8-13 8z" /></svg>
);

export default function Library({ videos, profile }: { videos: Video[]; profile: Profile }) {
  const [lang, setLang] = useLang();
  const [q, setQ] = useState('');
  const [only, setOnly] = useState<Lang | 'all'>('all');
  const t = UI[lang];

  const list = useMemo(
    () => videos.filter((v) => (only === 'all' || v.langs[only]) && matches(v, q)),
    [videos, q, only],
  );

  return (
    <main className="wrap">
      <div className="bar">
        <Link href="/" className="brand pixel">NOMAD REELS</Link>
        <LangToggle lang={lang} setLang={setLang} />
      </div>

      <header className="profile">
        <div className="ring"><img src={profile.avatar} alt={`@${profile.handle}`} width={150} height={150} /></div>
        <div className="ptop">
          <div className="handle-row">
            <h1 className="handle pixel">{profile.handle}</h1>
            <a className="btn" href={profile.instagram} target="_blank" rel="noreferrer">{t.follow}</a>
          </div>
          <ul className="stats">
            <li><b>{videos.length}</b> {t.reels}</li>
            <li><b>2</b> {t.languages}</li>
            <li><b>7+</b> {t.years}</li>
          </ul>
        </div>
        <div className="bio-block">
          <p className="name">{profile.name}</p>
          <p className="bio">{profile.bio[lang].join('\n')}</p>
          {profile.website && (
            <a className="weblink" href={profile.website} target="_blank" rel="noreferrer">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4" aria-hidden="true"><path d="M10 14a5 5 0 0 0 7 0l3-3a5 5 0 0 0-7-7l-1 1" /><path d="M14 10a5 5 0 0 0-7 0l-3 3a5 5 0 0 0 7 7l1-1" /></svg>
              {profile.website.replace(/^https?:\/\//, '')}
            </a>
          )}
        </div>
      </header>

      <div className="tabs"><span className="pixel"><ReelIcon /> REELS</span></div>

      <div className="tools">
        <label className="search">
          <SearchIcon />
          <input type="search" value={q} onChange={(e) => setQ(e.target.value)} placeholder={t.search} aria-label={t.search} />
        </label>
        <div className="seg" role="group" aria-label="Filter by language">
          <button aria-pressed={only === 'all'} onClick={() => setOnly('all')}>{t.all}</button>
          {LANGS.map((l) => (
            <button key={l} aria-pressed={only === l} onClick={() => setOnly(l)}>{LANG_NAME[l]}</button>
          ))}
        </div>
      </div>

      {list.length ? (
        <section className="grid">
          {list.map((v) => {
            const { lang: shown, data } = pick(v, only === 'all' ? lang : only);
            return (
              <Link key={v.slug} className="tile" href={`/reel/${v.slug}/?lang=${shown}`} title={data.title}>
                <img src={data.cover} alt={data.title} loading="lazy" />
                <div className="meta">
                  <span style={{ display: 'inline-flex', gap: 4, alignItems: 'center' }}><Play /> {mmss(data.duration)}</span>
                  <span className="langs">{available(v).map((l) => <span key={l} className={`badge ${l === shown ? 'on' : ''}`}>{l.toUpperCase()}</span>)}</span>
                </div>
              </Link>
            );
          })}
        </section>
      ) : (
        <p className="empty">{t.none}: “{q}”</p>
      )}
    </main>
  );
}
