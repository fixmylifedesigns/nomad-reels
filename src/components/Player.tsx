'use client';
import Link from 'next/link';
import { useSearchParams } from 'next/navigation';
import { useEffect, useState } from 'react';
import { LangToggle } from './Library';
import { available, LANG_NAME, pick, REPO, UI, type Lang, type Profile, type Video } from '@/lib/videos';
import { useLang } from '@/lib/useLang';

export default function Player({ video, profile }: { video: Video; profile: Profile }) {
  const [uiLang, setUiLang] = useLang();
  const params = useSearchParams();
  const fromUrl = params.get('lang');
  const [lang, setLang] = useState<Lang | null>(fromUrl === 'en' || fromUrl === 'es' ? fromUrl : null);
  const langs = available(video);
  const { lang: shown, data } = pick(video, lang ?? uiLang);
  const t = UI[uiLang];

  // keep the URL shareable: ?lang=xx follows the switch without reloading
  useEffect(() => {
    const u = new URL(window.location.href);
    if (u.searchParams.get('lang') !== shown) { u.searchParams.set('lang', shown); window.history.replaceState(null, '', u); }
  }, [shown]);

  const date = new Date(video.date + 'T12:00:00').toLocaleDateString(uiLang === 'es' ? 'es-DO' : 'en-US', { year: 'numeric', month: 'long', day: 'numeric' });

  return (
    <main className="wrap">
      <div className="bar">
        <Link href="/" className="brand pixel">← {t.back.toUpperCase()}</Link>
        <LangToggle lang={uiLang} setLang={(l) => { setUiLang(l); if (video.langs[l]) setLang(l); }} />
      </div>

      <div className="reel">
        <div className="player">
          <video key={shown} src={data.video} poster={data.cover} controls playsInline preload="metadata" />
        </div>

        <div className="side">
          <Link href="/" className="mini-author">
            <img src={profile.avatar} alt="" width={36} height={36} />
            <span className="pixel">{profile.handle}</span>
          </Link>
          <h1>{data.title}</h1>
          <p className="date">{t.posted} {date}</p>

          {langs.length > 1 && (
            <div className="switch">
              <p className="pixel">{t.watchIn.toUpperCase()}</p>
              <div className="seg" role="group" aria-label={t.watchIn}>
                {langs.map((l) => (
                  <button key={l} aria-pressed={shown === l} onClick={() => setLang(l)}>{LANG_NAME[l]}</button>
                ))}
              </div>
            </div>
          )}

          <p className="caption">{data.caption}</p>
          <ul className="tags">{data.hashtags.map((h) => <li key={h}>{h}</li>)}</ul>

          <div className="actions">
            <a className="btn" href={data.video} download>{t.download}</a>
            <a className="btn ghost" href={`${REPO}/raw/main/public${data.video}`} target="_blank" rel="noreferrer">{t.github}</a>
            <a className="btn ghost" href={profile.instagram} target="_blank" rel="noreferrer">{t.follow}</a>
          </div>

          {video.sources?.length ? (
            <section className="sources">
              <h2 className="pixel">{t.sources.toUpperCase()}</h2>
              <ul>{video.sources.map((s) => <li key={s.url}><a href={s.url} target="_blank" rel="noreferrer">{s.title}</a></li>)}</ul>
            </section>
          ) : null}
        </div>
      </div>
    </main>
  );
}
