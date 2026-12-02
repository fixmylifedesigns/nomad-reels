'use client';
import { useEffect, useRef, useState } from 'react';
import { mmss } from '@/lib/videos';

/**
 * Our own player: tap to play/pause, seek bar, time, mute, fullscreen.
 * No native controls, so there's no download item, no picture-in-picture
 * and no casting; right-click and drag are blocked too. This deters casual
 * saving only — a file served to a browser can always be captured.
 */
export default function ReelVideo({ src, poster }: { src: string; poster: string }) {
  const ref = useRef<HTMLVideoElement>(null);
  const box = useRef<HTMLDivElement>(null);
  const [playing, setPlaying] = useState(false);
  const [muted, setMuted] = useState(false);
  const [time, setTime] = useState(0);
  const [dur, setDur] = useState(0);

  useEffect(() => { setPlaying(false); setTime(0); }, [src]);

  const toggle = () => {
    const v = ref.current; if (!v) return;
    if (v.paused) v.play().catch(() => {}); else v.pause();
  };
  const seek = (e: React.ChangeEvent<HTMLInputElement>) => {
    const v = ref.current; if (!v) return;
    v.currentTime = Number(e.target.value); setTime(v.currentTime);
  };
  const fullscreen = () => {
    const v = ref.current as (HTMLVideoElement & { webkitEnterFullscreen?: () => void }) | null;
    if (document.fullscreenElement) return void document.exitFullscreen().catch(() => {});
    if (box.current?.requestFullscreen) box.current.requestFullscreen().catch(() => v?.webkitEnterFullscreen?.());
    else v?.webkitEnterFullscreen?.(); // iPhone
  };

  return (
    <div ref={box} className="player" onContextMenu={(e) => e.preventDefault()}>
      <video
        ref={ref}
        key={src}
        src={src}
        poster={poster}
        playsInline
        preload="metadata"
        muted={muted}
        controlsList="nodownload noplaybackrate noremoteplayback"
        disablePictureInPicture
        disableRemotePlayback
        draggable={false}
        onClick={toggle}
        onPlay={() => setPlaying(true)}
        onPause={() => setPlaying(false)}
        onEnded={() => setPlaying(false)}
        onTimeUpdate={(e) => setTime(e.currentTarget.currentTime)}
        onLoadedMetadata={(e) => setDur(e.currentTarget.duration)}
      />

      {!playing && (
        <button className="bigplay" onClick={toggle} aria-label="Play">
          <svg width="34" height="34" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 4l13 8-13 8z" /></svg>
        </button>
      )}

      <div className="ctrl">
        <button onClick={toggle} aria-label={playing ? 'Pause' : 'Play'}>
          {playing ? (
            <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M6 4h4v16H6zM14 4h4v16h-4z" /></svg>
          ) : (
            <svg width="18" height="18" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true"><path d="M7 4l13 8-13 8z" /></svg>
          )}
        </button>
        <input type="range" min={0} max={dur || 0} step={0.1} value={time} onChange={seek} aria-label="Seek" />
        <span className="time">{mmss(time)} / {mmss(dur)}</span>
        <button onClick={() => setMuted((m) => !m)} aria-label={muted ? 'Unmute' : 'Mute'}>
          {muted ? (
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" aria-hidden="true"><path d="M4 9v6h4l5 4V5L8 9z" fill="currentColor" /><path d="M17 9l5 6M22 9l-5 6" /></svg>
          ) : (
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" aria-hidden="true"><path d="M4 9v6h4l5 4V5L8 9z" fill="currentColor" /><path d="M16.5 8.5a5 5 0 0 1 0 7M19 6a8.5 8.5 0 0 1 0 12" /></svg>
          )}
        </button>
        <button onClick={fullscreen} aria-label="Fullscreen">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" aria-hidden="true"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5" /></svg>
        </button>
      </div>
    </div>
  );
}
