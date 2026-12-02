#!/usr/bin/env python3
"""Add (or replace) one language version of a video on the library site.

  python3 studio/tools/publish.py --slug license-loophole --lang es \
      --video studio/videos/license-loophole/es/out.mp4 --cover cover-es.png \
      --title "¿Licencia americana en España?" --caption "..." --hashtags "#españa #nómadadigital" \
      --tags "spain,licencia" --source "DGT — canje|https://www.dgt.es/..."

Copies the MP4 to public/videos/<slug>/<lang>.mp4, saves the cover as <lang>.jpg, reads the
duration with ffprobe and upserts content/videos.json. If the slug already has the other
language, the site shows the EN/ES switch automatically.
"""
import argparse, datetime, json, os, shutil, subprocess
from PIL import Image

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
DB = os.path.join(ROOT, 'content', 'videos.json')

ap = argparse.ArgumentParser()
ap.add_argument('--slug', required=True); ap.add_argument('--lang', required=True, choices=['en', 'es'])
ap.add_argument('--video', required=True); ap.add_argument('--cover', required=True)
ap.add_argument('--title', required=True); ap.add_argument('--caption', required=True)
ap.add_argument('--hashtags', default=''); ap.add_argument('--tags', default='')
ap.add_argument('--date', default=datetime.date.today().isoformat())
ap.add_argument('--source', action='append', default=[], help='"Title|https://url" (repeatable)')
a = ap.parse_args()

dst = os.path.join(ROOT, 'public', 'videos', a.slug); os.makedirs(dst, exist_ok=True)
shutil.copyfile(a.video, os.path.join(dst, f'{a.lang}.mp4'))
Image.open(a.cover).convert('RGB').resize((1080, 1920), Image.NEAREST).save(os.path.join(dst, f'{a.lang}.jpg'), quality=88)
dur = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', a.video], capture_output=True, text=True, check=True).stdout)

videos = json.load(open(DB, encoding='utf-8')) if os.path.exists(DB) else []
v = next((x for x in videos if x['slug'] == a.slug), None)
if v is None:
    v = {'slug': a.slug, 'date': a.date, 'tags': [], 'langs': {}, 'sources': []}; videos.append(v)
v['langs'][a.lang] = {'title': a.title, 'caption': a.caption, 'hashtags': a.hashtags.split(),
                      'video': f'/videos/{a.slug}/{a.lang}.mp4', 'cover': f'/videos/{a.slug}/{a.lang}.jpg', 'duration': round(dur, 1)}
v['tags'] = sorted(set(v['tags']) | {t.strip() for t in a.tags.split(',') if t.strip()})
for s in a.source:
    title, url = s.split('|', 1)
    if all(x['url'] != url for x in v['sources']): v['sources'].append({'title': title.strip(), 'url': url.strip()})
json.dump(videos, open(DB, 'w', encoding='utf-8'), ensure_ascii=False, indent=2); open(DB, 'a').write('\n')
print(f"published {a.slug}/{a.lang} ({dur:.1f}s) — languages now: {', '.join(sorted(v['langs']))}")
