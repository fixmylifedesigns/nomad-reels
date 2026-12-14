# nomad-reels

32-bit pixel-art educational Reels in English and Spanish for **[@fixmylifenyc](https://www.instagram.com/fixmylifenyc/)**, your favorite Dominican digital nomad.

**Live library:** https://fixmylifenyc-reels.netlify.app

The repo has two parts:

- **`studio/`** is the render pipeline: script, ElevenLabs voice, pixel scenes, chiptune mix, cover art and brand assets. Read **[studio/PIPELINE.md](studio/PIPELINE.md)** for the full process and its rules.
- **The website** is a Next.js app (`src/`, static export) laid out like an Instagram profile. It has a reels grid, search across both languages, a language filter, and an EN/ES switch on every reel that has both versions.

## Videos

| Slug | Languages | Download |
|---|---|---|
| `apec-card-japan` | EN · ES | [EN mp4](https://github.com/fixmylifedesigns/nomad-reels/raw/main/public/videos/apec-card-japan/en.mp4) · [ES mp4](https://github.com/fixmylifedesigns/nomad-reels/raw/main/public/videos/apec-card-japan/es.mp4) |
| `kfc-christmas-japan` | EN · ES | [EN mp4](https://github.com/fixmylifedesigns/nomad-reels/raw/main/public/videos/kfc-christmas-japan/en.mp4) · [ES mp4](https://github.com/fixmylifedesigns/nomad-reels/raw/main/public/videos/kfc-christmas-japan/es.mp4) |
| `eu-passport-2-years` | EN · ES | [EN mp4](https://github.com/fixmylifedesigns/nomad-reels/raw/main/public/videos/eu-passport-2-years/en.mp4) · [ES mp4](https://github.com/fixmylifedesigns/nomad-reels/raw/main/public/videos/eu-passport-2-years/es.mp4) |
| `license-loophole` | EN · ES | [EN mp4](https://github.com/fixmylifedesigns/nomad-reels/raw/main/public/videos/license-loophole/en.mp4) · [ES mp4](https://github.com/fixmylifedesigns/nomad-reels/raw/main/public/videos/license-loophole/es.mp4) |
| `eticket-reconnecting` | EN · ES | [EN mp4](https://github.com/fixmylifedesigns/nomad-reels/raw/main/public/videos/eticket-reconnecting/en.mp4) · [ES mp4](https://github.com/fixmylifedesigns/nomad-reels/raw/main/public/videos/eticket-reconnecting/es.mp4) |

Covers are saved next to each video as `en.jpg` and `es.jpg`. Profile photos: [smile](studio/brand/profile-smile.png) · [wink](studio/brand/profile-wink.png).

## Layout

```
content/videos.json         ← the library (one entry per slug, one block per language)
content/profile.json        ← handle, name, bio (EN/ES)
public/videos/<slug>/       ← <lang>.mp4 + <lang>.jpg
src/                        ← Next.js site (App Router, static export)
studio/engine/              ← shared pixel helpers + fonts
studio/videos/<slug>/<lang> ← vert.py (scenes; eu-passport shares ../scenes.py), voice.py (script), audio.py, vo/*.mp3, timeline.json
studio/tools/               ← render.sh, thumbs.py, publish.py
studio/brand/               ← profile photos, Instagram bio + captions
```

## Making a new video

1. Fact-check the brief, then write the script into `voice.py` as `CH = {…}`.
2. Generate the voice lines with Holden on Higgsfield ElevenLabs and save them to `vo/L01.mp3…`.
3. Build the scenes in `vert.py`, starting from the closest existing project, and check stills with `SAFE=1`.
4. Render: `studio/tools/render.sh studio/videos/<slug>/<lang> out.mp4`
5. Make the cover: `python3 studio/tools/thumbs.py …`
6. Publish to the site: `python3 studio/tools/publish.py …`, then push.

## Website

```
npm install
npm run dev      # http://localhost:3000
npm run build    # static site in out/
```

Netlify project `fixmylifenyc-reels` builds it with `netlify.toml` (`npm run build`, publish `out`).
