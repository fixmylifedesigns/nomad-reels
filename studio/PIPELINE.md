# Nomad Reels pipeline

How the @fixmylifenyc 32-bit explainer Reels are made, start to finish. This file is the source for a skill: every rule here came from a real fix on a real video.

## 1. Research and fact-check first

- Check every claim in the brief before writing a word of script. Use official sources first (DGT, INTRANT, government sites), then reputable secondary ones. Keep the URLs, because they become the `sources` list on the site.
- If a claim can't be verified, hedge it in the narration ("todo apunta a…" / "everything points to…") and don't present it as fact.
- Look for the catch the person didn't mention. For example, a Dominican license has to be issued **before** Spanish residency to be exchangeable.
- Add a small "independent explainer" note whenever an official logo appears, so the video isn't mistaken for official communication.

## 2. Script

- About 60 s, 9–12 lines. Each line is 1–4 **chunks**, and each chunk is a caption beat and usually a visual beat.
- Structure: a hook question, the problem walked through as a story, why it happens, the fix or trick, practical tips, then the outro.
- **Outro (always the last line):**
  - EN: "If you like videos like this, follow me. Your favorite Dominican digital nomad."
  - ES: "Si te gustan videos como este, sígueme. Tu nómada digital dominicano favorito."
  - Shown as a winking close-up on a blue sunburst with a "+ FOLLOW / + SEGUIR" button.
- Bilingual: make EN and ES as separate projects under the same slug (`studio/videos/<slug>/en`, `/es`). Translate **all** on-screen text, not just the narration. Dominican Spanish is fine ("carro", "en Dominicana").

## 3. Voice (ElevenLabs via Higgsfield)

- Model `text2speech_v2` with `variant: "elevenlabs"`, `voice_type: "preset"`.
- Narrator: **Holden**, `voice_id 3c9d6053-6334-592c-8997-4e325286af3f`, used for both EN and ES.
  - Alternatives used before: Marisol `75e72cd5-011b-4130-a474-e8b1ab341f04` (ES female) and Brooks `c2acff45-84b2-4974-892d-89fa2d4e5598` (EN male).
- One request per line (all of the line's chunks joined). The concurrency cap is **6 jobs**, so submit 6 and then the rest.
- Cost is about 0.3–0.45 credits per line, roughly 4 credits ($0.20) per video. Higgsfield Plus works out to $0.049 per credit.
- Save the MP3s as `vo/L01.mp3 … L12.mp3`.
- Put the script in `voice.py` as `CH = {1: [chunk, chunk], …}`.
- `python3 voice.py vo` does the following:
  - Tightens pauses to 0.28 s and applies tempo ×1.08.
  - Gaps lines by 0.32 s, with a 0.45 s lead-in.
  - Writes `voice.wav` and `timeline.json` with per-chunk start times.
  - Falls back to character-proportional timing if the pause count doesn't match the chunk count.

## 4. Picture: `vert.py`

- Native canvas is **270×480 at 30 fps**, scaled 4× nearest-neighbour to **1080×1920**.
- Pixel font is Press Start 2P (F8/F16/F24), from `studio/engine`.
- One function per line: `S<i>(t) -> (image, caption_y)`.
  - Use `LN[i]['a']` for the line start and `ch(i, k)` for chunk starts. Time every pop to a chunk.
- **The character is Irving** (`guy('irving', pose, expr)`).
  - Look: fade haircut, full dark beard, blue short-sleeve button-up, olive crossbody bag, forearm tattoos, earbud.
  - Poses: `stand`, `hold`, `handup`, `cross`, `walk`.
  - Expressions: `neutral`, `happy`, `shock`, `sick`, `wink`.
  - `closeup(expr)` gives the 3× bust used for outros and thumbnails.
- Building blocks: `tag()` (pop labels), `chip()`, `card()` (licence cards), `device()` + `form_scr()` (phones), `calendar()`, `bar()`, `stamp()`, `check()`/`xmark()`, backgrounds (`airport`, `spain_bg`, `dr_bg`, `school_bg`, `office`, `outro_bg`).
- **Instagram Reels safe zone** (native px). Check every scene with `SAFE=1 python3 vert.py still …`.
  - Faces, captions and popups stay within **y 52–378**.
  - Below y 250, keep **x ≤ 232**, clear of the like/comment/share column.
  - Character feet at `FT = 370`, scale `K = 1.25` (sprite about 130 px tall).
- **Captions** are burnt in:
  - Word groups of 13 characters or fewer, white with a 2 px ink outline.
  - Words in `KEY` are yellow. Strip `¿¡` and punctuation when matching.
  - The default caption sits at y≈206. Move it per scene so it never covers a face.
- **Watermark**: `@fixmylifenyc` at x 8, y 364, just above where Instagram shows the username.
  - 38% opacity for the whole video, ramping to solid on the "follow" chunk of the outro.
- Check before rendering: render stills at the busiest moment of every scene, put them on a contact sheet and look for overlaps. Text must never cross a face, other text or the safe-zone edges.

## 5. Sound: `audio.py`

- Generated chiptune bed: 104 BPM, C–Am–F–G. Instruments include e-piano, pluck, bass, glock and drums.
- Event SFX come from `events()` in `vert.py`: pop, whoosh, ding, chime, buzz, boom, fanfare, type, spin, poof, blips, crawl and more.
- Mix: music gain 0.3, SFX gain 0.6, with ducking. The voice must sit **12–16 dB above** the bed; the script prints this.
- No ambient crowd noise, because it reads as hiss.
- Master with two-pass loudnorm to **−14 LUFS, true peak −1.5**.

## 6. Render

`studio/tools/render.sh studio/videos/<slug>/<lang> out.mp4` runs, in order: voice → events → mix → scenes in 2 parallel jobs → concat (`-c copy`) → loudnorm → mux (`-c:v copy`). A minute of video renders in roughly 4–6 minutes.

## 7. Cover and profile assets

- `python3 studio/tools/thumbs.py <project> <variant> cover.png` makes a 1080×1920 cover.
  - Variants: `lic_es`, `lic_en`, `et_es`, `et_en`. Add a new one per video.
  - Keep the title and face inside the **centre 3:4 band** (native y 60–420), which is what the profile grid shows.
- Profile photos are in `studio/brand/`. The bio and captions are in `studio/brand/instagram.md`.

## 8. Publish to the library site

```
python3 studio/tools/publish.py --slug <slug> --lang <en|es> --video out.mp4 --cover cover.png \
  --title "…" --caption "…" --hashtags "#… #…" --tags "a,b" --source "Title|https://…"
git add -A && git commit -m "Add <slug> (<lang>)" && git push
```

- Once a slug has both `en` and `es`, the site shows the language switch on its own.
- Search covers both languages, tags and hashtags, and ignores accents.
