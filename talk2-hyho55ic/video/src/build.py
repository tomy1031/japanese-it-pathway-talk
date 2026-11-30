#!/usr/bin/env python3
"""Build the Japanese IT Pathway film for Talk 2, slide 36: ../jitp_highlights.mp4 and ../jitp_poster.jpg.

It goes deeper into the Talk 1 film and shares its look (talk1-*/video/src): real footage with a dark
grade, white captions on a bottom gradient, numbered chapter openers, statement cards with a coral
accent, glass panels, the white NEXT MAKE logo and the same end card. Where the footage has its own
sound (a teacher, a student reading, a Japanese PM), that sound plays with Japanese + English captions.

  python3 build.py            # everything
  python3 build.py --plan     # print the timeline only
  python3 build.py --remix    # keep the rendered picture; redo titles, sound and the final mix

Words: story.py (narration) and SCENES below (real sound, statements, panels).
Inputs: ../../it-talk-2-movie-src/ (clips, photos, the PowerPoint whose pictures are used directly),
../../img/jitp/, narration/*.wav (tts.py), music/Inspired.mp3, cards/final.png (render_card.js), fonts/.
Needs: ffmpeg with libass, python3 with numpy, pillow and fonttools.
"""
import hashlib, io, json, os, subprocess, sys, wave, zipfile
import numpy as np
from PIL import Image, ImageFilter, ImageOps

SRC = os.path.dirname(os.path.abspath(__file__))
VIDEO = os.path.dirname(SRC)
TALK = os.path.dirname(VIDEO)
RAW = f'{TALK}/it-talk-2-movie-src'
PPTX = f'{RAW}/写真素材はこちらから.pptx'
BUILD = f'{SRC}/build'
OUT = f'{VIDEO}/jitp_highlights.mp4'
POSTER = f'{VIDEO}/jitp_poster.jpg'
FF = os.environ.get('FFMPEG', 'ffmpeg')
FP = os.environ.get('FFPROBE', 'ffprobe')
FPS, W, H, SR = 30, 1920, 1080, 48000
XF = 0.5          # crossfade between shots
GAP = 0.6         # pause between lines
LEAD = 1.7        # a chapter title shows this long before the first line
TAIL = 0.9
# BGM 「Recollections」 by GT-K (OpenTracks, formerly DOVA-SYNDROME; credited on the end card). The file may not be
# redistributed on its own, so it is not in git: download it from https://opentracks.com/bgm/detail/3312 into music/.
MUSIC = f'{SRC}/music/Recollections.mp3'
LEVEL = -19.0     # speech level (dBFS RMS while speaking) for narration and real sound alike

sys.path.insert(0, SRC)
from story import NARRATION

for d in ('shots', 'scenes', 'stills', 'audio'):
    os.makedirs(f'{BUILD}/{d}', exist_ok=True)


def run(args):
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode:
        print(' '.join(map(str, args))[:800]); print(r.stderr[-2500:]); sys.exit(1)
    return r.stdout


def dur_of(path):
    return float(run([FP, '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', path]).strip())


# ---------- sources ----------
R = lambda f: f'{RAW}/{f}'
HJ, YM, KK, KI = R('はじめての日本語.MOV'), R('読む.MOV'), R('書く.MOV'), R('聞く.MOV')
A1, A2 = R('アプリでひらがな学習.MOV'), R('アプリで日本語学習.MOV')
AI, SG, IN = R('AIの使い方.mp4'), R('仕事の進め方.mp4'), R('internship.MOV')
U1, U2, KD = R('運動会1.MOV'), R('運動会2.MOV'), R('けん玉.MOV')
CEO1, CEO2 = R('日本の社長のプレゼン.JPG'), R('日本の社長パネルディスカッション.JPG')
# screen recordings of the e-learning (elearning/: nexmax-academy and NEXMAX IT QUEST, played with their own sound)
E = lambda f: f'{RAW}/eラーニング/{f}'
EM, EA, EG = E('AI松井社長と話そう.mp4'), E('朝礼ミーティング.mp4'), E('まんが_連絡.mp4')
EK, EQ = E('空気読み_IT業界編.mp4'), E('ITQuest_定期券.mp4')
MEET = (0.232, 0.014, 0.75)   # the meeting part of the academy page (video tiles and report cards)
P = lambda n: ('pptx', n)            # picture n of the PowerPoint (ppt/media/image<n>.*)
FUJI, TOKYO = f'{SRC}/photos/fuji_chureito.jpg', f'{SRC}/photos/tokyo_night.jpg'   # Wikimedia Commons, see photos/CREDITS.md
CADT_DONE = f'{SRC}/photos/cadt_completion_2026.jpg'   # CADT Japanese Language Completion Ceremony, Jan 2026 (from the Talk 1 film)
FINAL = f'{SRC}/cards/final.png'
HJ_VOICE = f'{SRC}/voice/hajimete_voice.flac'   # the trial-class clip without its added music (voice/README.md)
# parts of a picture to soften (personal details on a certificate)
SOFTEN = {('pptx', 24): [(392, 768, 610, 846)]}
# clips to crop before use (x, y, width as parts of the frame): the trial-class clip has an app watermark bottom right
CROP = {HJ: (0.02, 0.03, 0.82)}

img = lambda src, kb='in', **o: ('img', src, kb, o)      # still with a slow push in/out or pan
vid = lambda path, ss=0.0, amb=None, crop=None: ('vid', path, ss, amb, crop)   # clip from ss; amb = its own sound in dB under the mix
SYNC = ('sync',)                                          # the clip of a real-sound item, in sync with its sound


def N(key, shots, **o):
    """A narration line (story.py) over shots."""
    return dict(kind='n', key=key, shots=shots, **o)


def RS(key, clip, ss, dur, subs, shots=None, **o):
    """Real sound: the clip's own audio from ss for dur seconds; subs = [(t0, t1, heard, english)] in clip time."""
    return dict(kind='r', key=key, clip=clip, ss=ss, dur=dur, subs=subs, shots=shots or [SYNC], **o)


def HOLD(key, dur, shots, **o):
    """No voice: a title card or a statement over music."""
    return dict(kind='h', key=key, dur=dur, shots=shots, **o)


# ---------- the storyboard ----------
SCENES = [
    dict(id='s0', chapter=False, items=[
        RS('r_hello', HJ, 0.0, 5.4, [(0.0, 2.2, '', 'So, let’s repeat together.'), (3.9, 5.4, 'こんにちは。', 'Hello.')],
           shots=[vid(HJ, 46.0)], audio=HJ_VOICE, duck=-9, extra=0.2),
        N('o1', [vid(KK, 2.0)]),
        HOLD('title', 3.4, [img(CADT_DONE, 'out', fy=0.5)], emph='Two Years.\\N{c}One Journey.{w}', kicker='Japanese IT Pathway Program', size=140),
        N('o2', [img(CADT_DONE, 'left', fy=0.55)], panel=('Your two years', ['Year 1 · Japanese', 'Year 2 · IT in Japanese', 'Internship', 'Career in Japan']), extra=1.4),
    ]),
    dict(id='s1', kicker='Year 1 · Japanese', title='Japanese, From Zero', items=[
        N('y1_1', [vid(HJ, 28.4)]),
        N('y1_2', [vid(KI, 63.0)]),
        RS('r_explain', HJ, 36.1, 9.4, [(36.2, 40.1, '', '“Student of CADT.” “CADT’s student.”'),
                                        (41.1, 45.4, 'CADTの学生です。', 'I’m a CADT student.')], audio=HJ_VOICE,
           lower=('In class', 'Explained in English')),
        N('y1_3', [vid(YM, 1.5), vid(KK, 12.0), vid(KI, 26.0)], tags=['Read · 読む', 'Write · 書く', 'Listen · 聞く']),
        RS('r_listen', KI, 4.0, 7.0, [(4.0, 11.0, '会社で男の人と女の人が話しています。', 'At a company, a man and a woman are talking.')],
           lower=('Listening', 'JLPT-style practice')),
        N('y1_4', [vid(A1, 2.0, amb=-16), vid(A2, 3.0, amb=-16)]),
        RS('r_read', YM, 5.4, 5.6, [(5.45, 11.0, '働くうちに、会社が好きになった。', 'The more I worked there, the more I liked the company.')],
           lower=('Reading aloud', 'N3-level Japanese')),
        N('y1_5', [img(P(25), 'in'), img(P(26), 'right')], emph='Goal: {c}JLPT N3.{w}', kicker='Year 1', extra=0.4),
        N('y1_6', [img(P(24), 'slow')], extra=0.6),
    ]),
    dict(id='s2', kicker='Year 2 · IT', title='IT, the Japanese Way', items=[
        N('y2_1', [vid(SG, 9.0)]),
        # the class plays with no captions: a translation would make it sound easier than it is
        RS('r_ai', AI, 0.0, 9.0, [], lower=('Year 2 · IT class', 'Working with AI')),
        N('y2_3', [vid(AI, 6.0)], emph='The star of your learning\\Nis {c}you.{w}', extra=0.6),
        N('y2_4', [vid(SG, 2.0)], panel=('Japanese work style', ['Business customs & manners', 'Hō-Ren-Sō: report, inform, consult', 'How IT projects run']), extra=0.4),
        RS('r_nuance', SG, 0.0, 7.8, [(0.0, 4.9, '「アップロードは不要」というのは…', '“No upload needed” means…'),
                                      (4.9, 7.8, '「いらないんですか」と聞いています', 'they’re asking: “So it isn’t needed?”')],
           lower=('Business Japanese', 'Every word matters')),
        N('y2_5', [vid(EK, 19.0), vid(EG, 7.4, crop=(0.27, 0.0, 0.70))],
          tags=['Game · Reading the air — Japanese culture', 'Manga · Keeping your team informed'], tag_size=52, extra=0.4),
        # the app shows his words in Japanese (with furigana) in its own box, so only English here, just above that box
        RS('r_mat1', EM, 2.2, 6.2, [(2.28, 8.32, '', 'Hello, I’m Matsui, the CEO. Thank you for researching my company.')],
           shots=[vid(EM, 3.3)], cap_y=780, lower=('E-learning · AI talk', 'Talk with CEO Matsui')),
        RS('r_mat2', EM, 10.7, 4.4, [(10.76, 14.98, '', 'You saw our website. What do you like about NEXT MAKE?')], cap_y=780),
        # the report memo (the task) and then the meeting where it is reported, together
        HOLD('memo', 3.2, [vid(EA, 4.0, crop=(0.13, 0.0, 0.74))],
             cap='Today’s report: yesterday, progress, today’s plan, and a problem.',
             lower=('E-learning · Online meeting', 'Morning report · 朝礼')),
        RS('r_asa1', EA, 8.5, 6.0, [(8.6, 14.36, 'おはよう ございます。木曜日の 朝礼を 始めます。まず、わたしから。',
                                     'Good morning. Let’s start Thursday’s meeting. I’ll go first.')], crop=MEET),
        RS('r_asa2', EA, 23.0, 4.3, [(23.06, 27.2, '今、決済バックエンドの 進捗は 90%です。', 'The payment backend is now 90% done.')], crop=MEET),
        N('y2_life', [vid(EQ, 22.6, amb=-12), vid(EQ, 30.6, amb=-12), vid(EQ, 34.4, amb=-12)],
          lower=('NEXMAX IT QUEST', 'Riding the train in Japan'), extra=0.4),
        N('y2_6', [vid(SG, 4.5)], emph='Not just IT.\\N{c}Japanese IT.{w}', extra=0.8),
    ]),
    dict(id='s3', kicker='Internship', title='Real Work, Real Clients', items=[
        N('in_1', [img(P(30), 'in'), vid(IN, 0.3)]),
        RS('r_review', IN, 5.0, 9.9, [(5.06, 11.4, 'デザインに関しては特に指定はなかったですが、皆さんこれ入れました？', 'There was no set design, but did you all add this?'),
                                      (12.1, 14.9, 'これのCSSとか見てみました？', 'Did you check its CSS?')],
           lower=('Project review', 'Feedback from a Japanese PM')),
        N('in_2', [vid(IN, 15.0), img(P(31), 'in')]),
        N('in_3', [vid(IN, 16.0)], emph='Real clients.\\N{c}Real feedback.{w}', extra=0.8),
    ]),
    dict(id='s4', kicker='Along the way', title='Meet Japan, Make Friends', items=[
        RS('r_undokai', U1, 0.0, 4.2, [(0.0, 2.3, '', 'One, two, three… Undokai!')]),
        N('ev_1', [vid(U2, 0.5, amb=-17), img(P(15), 'in', zoom=1.15), img(P(16), 'left', zoom=1.15)]),
        N('ev_2', [img(P(42), 'in'), img(P(40), 'right', zoom=1.15), img(P(34), 'in'), vid(KD, 12.0, amb=-15)]),
        N('ev_3', [img(P(38), 'out')], emph='The fastest way to learn a language?\\N{c}Make friends.{w}', extra=0.8),
    ]),
    dict(id='s5', kicker='Your future', title='Worth Every Step', items=[
        N('fu_1', [img(TOKYO, 'in')]),
        N('fu_2', [img(CEO2, 'in'), img(P(44), 'in')]),
        N('fu_3', [vid(KK, 24.0), vid(YM, 26.0)]),
        N('fu_4', [img(FUJI, 'in')], emph='But Japan is\\N{c}worth it.{w}', dim=0x88, extra=1.0),
        N('fu_5', [img(CADT_DONE, 'out', fy=0.45)], emph='Two years that\\N{c}change your life.{w}', extra=0.8),
        N('fu_6', [img(FINAL, 'slow')], nocap=True, hold=6.0, final=True),
    ]),
]


# ---------- timeline ----------
def item_len(it):
    if it['kind'] == 'n':
        return dur_of(f'{SRC}/narration/{it["key"]}.wav')
    return it['dur']


t = 0.0
for sc in SCENES:
    sc['start'] = t
    t += LEAD if sc.get('chapter', True) else 0.45
    for it in sc['items']:
        it['a0'] = t
        it['len'] = item_len(it)
        it['a1'] = t + it['len']
        t = it['a1'] + GAP + it.get('extra', 0) + it.get('hold', 0)
    sc['end'] = t - GAP + TAIL
    t = sc['end']
TOTAL = SCENES[-1]['end']

for sc in SCENES:
    shots, its = [], sc['items']
    for i, it in enumerate(its):
        s0 = sc['start'] if i == 0 else it['a0'] - GAP / 2
        s1 = sc['end'] if i == len(its) - 1 else its[i + 1]['a0'] - GAP / 2
        it['span'] = (s0, s1)
        n = len(it['shots'])
        for j, sh in enumerate(it['shots']):
            shots.append(dict(spec=sh, t0=s0 + (s1 - s0) * j / n, t1=s0 + (s1 - s0) * (j + 1) / n, item=it))
    sc['shots'] = shots


# ---------- pictures ----------
def load_picture(src):
    if isinstance(src, tuple) and src[0] == 'pptx':
        with zipfile.ZipFile(PPTX) as z:
            name = next(n for n in z.namelist() if n.startswith(f'ppt/media/image{src[1]}.'))
            im = Image.open(io.BytesIO(z.read(name)))
            im.load()
    else:
        im = Image.open(src)
    Image.MAX_IMAGE_PIXELS = None
    im = ImageOps.exif_transpose(im).convert('RGB')
    for box in SOFTEN.get(src, []):
        im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(9)), box[:2])
    return im


def source_sig(src):
    """Changes when the source file changes, so cached frames and shots are redone."""
    path = PPTX if isinstance(src, tuple) else src
    st = os.stat(path)
    return (st.st_size, int(st.st_mtime))


def still(src, opts):
    """A 2880x1620 frame for the push-in: photos fill the frame; tall photos sit on a blurred copy of themselves."""
    key = hashlib.md5(repr((src, sorted(opts.items()), source_sig(src), SOFTEN.get(src))).encode()).hexdigest()[:10]
    out = f'{BUILD}/stills/{key}.jpg'
    if os.path.exists(out):
        return out
    im = load_picture(src)
    z = opts.get('zoom')
    if z:
        w, h = im.size
        cw, ch = round(w / z), round(h / z)
        im = im.crop(((w - cw) // 2, (h - ch) // 2, (w - cw) // 2 + cw, (h - ch) // 2 + ch))
    BW, BH = 2880, 1620
    w, h = im.size
    if w / h >= 1.3:
        s = max(BW / w, BH / h)
        im = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
        fy = opts.get('fy', 0.5)
        x = (im.width - BW) // 2; y = round((im.height - BH) * fy)
        im = im.crop((x, y, x + BW, y + BH))
    else:
        s = max(BW / w, BH / h)
        bg = im.resize((round(w * s), round(h * s)), Image.LANCZOS)
        bg = bg.crop(((bg.width - BW) // 2, (bg.height - BH) // 2, (bg.width - BW) // 2 + BW, (bg.height - BH) // 2 + BH))
        bg = bg.filter(ImageFilter.GaussianBlur(60)).point(lambda v: int(v * 0.82))
        fh = 1500; fw = round(w * fh / h)
        fg = im.resize((fw, fh), Image.LANCZOS)
        shadow = Image.new('L', (fw + 160, fh + 160), 0)
        shadow.paste(255, (80, 80, 80 + fw, 80 + fh))
        shadow = shadow.filter(ImageFilter.GaussianBlur(40))
        x, y = (BW - fw) // 2, (BH - fh) // 2
        bg.paste((8, 12, 24), (x - 80, y - 60), shadow.point(lambda v: v * 0.6))
        bg.paste(fg, (x, y))
        im = bg
    im.save(out, quality=94)
    return out


# ---------- render one shot ----------
def zoom_expr(kb, n):
    if kb == 'in':    return "1+0.10*on/%d" % n, "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    if kb == 'out':   return "1.10-0.10*on/%d" % n, "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    if kb == 'slow':  return "1+0.035*on/%d" % n, "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    if kb == 'left':  return "1.10", "(iw-iw/zoom)*(1-on/%d)" % n, "ih/2-(ih/zoom/2)"
    if kb == 'right': return "1.10", "(iw-iw/zoom)*on/%d" % n, "ih/2-(ih/zoom/2)"


_DIMS = {}


def clip_dims(src):
    """Width and height as shown (phone clips carry a rotation)."""
    if src not in _DIMS:
        info = json.loads(run([FP, '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:stream_side_data=rotation',
                               '-of', 'json', src]))['streams'][0]
        w, h = info['width'], info['height']
        rot = next((abs(int(sd.get('rotation', 0))) for sd in info.get('side_data_list', []) if 'rotation' in sd), 0)
        _DIMS[src] = (h, w) if rot in (90, 270) else (w, h)
    return _DIMS[src]


def render_shot(path, spec, d, ss=None, crop=None):
    n = max(1, round(d * FPS))
    enc = ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-an']
    if spec[0] == 'img':
        z, x, y = zoom_expr(spec[2], n)
        if spec[1] == FINAL:   # the end card stays sharp: no 1.5x upscale for the push-in
            z, x, y = "1+0.02*on/%d" % n, "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
        vf = f"scale=2880:1620,zoompan=z='{z}':x='{x}':y='{y}':d=1:s={W}x{H}:fps={FPS},format=yuv420p"
        src = FINAL if spec[1] == FINAL else still(spec[1], spec[3])
        run([FF, '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-t', f'{d:.3f}', '-i', src,
             '-vf', vf, '-frames:v', str(n)] + enc + [path])
        return
    src = spec[1]
    vw, vh = clip_dims(src)
    tail = f"fps={FPS},tpad=stop_mode=clone:stop_duration={d:.2f},format=yuv420p"
    sharpen = ',unsharp=5:5:0.6' if max(vw, vh) < 1000 else ''
    crop = crop or CROP.get(src)
    if crop:
        cx, cy, cw = crop
        sharpen = f',crop=iw*{cw}:iw*{cw}*9/16:iw*{cx}:ih*{cy}' + sharpen
    if vh > vw:   # tall clip: sharp clip on a blurred copy of itself
        fc = (f"[0:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=40:6,eq=brightness=-0.06[bg];"
              f"[0:v]scale=-2:1000{sharpen}[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,{tail}[v]")
    else:
        fc = f"[0:v]{sharpen.lstrip(',')}{',' if sharpen else ''}scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},{tail}[v]"
    run([FF, '-v', 'error', '-y', '-ss', f'{ss:.3f}', '-i', src, '-filter_complex', fc, '-map', '[v]', '-frames:v', str(n)] + enc + [path])


AMB = []   # (path, ss, at, d, dB): a clip's own sound laid quietly under the mix


def build_scene(sc, render=True):
    out = f"{BUILD}/scenes/{sc['id']}.mp4"
    files = []
    for k, sh in enumerate(sc['shots']):
        first, last = k == 0, k == len(sc['shots']) - 1
        a = sh['t0'] - (0 if first else XF / 2)
        b = sh['t1'] + (0 if last else XF / 2)
        d = b - a
        spec, it = sh['spec'], sh['item']
        ss = None
        if spec[0] == 'sync':
            spec = ('vid', it['clip'], 0.0, None, it.get('crop'))
            ss = it['ss'] - (it['a0'] - a)
            if ss < 0:   # not enough clip before the sound starts: start the picture a little late instead
                ss = 0.0
        elif spec[0] == 'vid':
            ss = spec[2]
            if spec[3] is not None:
                AMB.append((spec[1], ss, a, d, spec[3]))
        crop = spec[4] if spec[0] == 'vid' else None
        tag = hashlib.md5(repr((spec[:3] if spec[0] == 'vid' else spec, source_sig(spec[1]), round(d, 3),
                               None if ss is None else round(ss, 3), crop or CROP.get(spec[1]))).encode()).hexdigest()[:8]
        p = f"{BUILD}/shots/{sc['id']}_{k:02d}_{tag}.mp4"
        if render and not os.path.exists(p):
            render_shot(p, spec, d, ss, crop)
        files.append(p)
        print(f"  shot {sc['id']}_{k:02d} {spec[0]:4} {d:5.2f}s  {os.path.basename(str(spec[1]))[:46]}")
    if not render:
        return out
    if len(files) == 1:
        fc, last = '[0:v]null[v0]', 'v0'
    else:
        parts, prev = [], '0:v'
        for k in range(1, len(files)):
            off = sc['shots'][k]['t0'] - sc['start'] - XF / 2
            parts.append(f'[{prev}][{k}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}[x{k}]')
            prev = f'x{k}'
        fc, last = ';'.join(parts), prev
    L = sc['end'] - sc['start']
    fc += f';[{last}]fade=t=in:st=0:d=0.35,fade=t=out:st={L - 0.35:.3f}:d=0.35,trim=duration={L:.3f},setpts=PTS-STARTPTS[out]'
    args = [FF, '-v', 'error', '-y']
    for f in files:
        args += ['-i', f]
    run(args + ['-filter_complex', fc, '-map', '[out]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', '-r', str(FPS), out])
    print(f"scene {sc['id']}: {L:.2f}s (rendered {dur_of(out):.2f}s)")
    return out


# ---------- sound ----------
def read_audio(src, ss=None, d=None, af=None):
    args = [FF, '-v', 'error']
    if ss is not None:
        args += ['-ss', f'{ss:.3f}']
    if d is not None:
        args += ['-t', f'{d:.3f}']
    args += ['-i', src, '-vn']
    if af:
        args += ['-af', af]
    args += ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    r = subprocess.run(args, capture_output=True)
    if r.returncode:
        print(r.stderr.decode()[-1500:]); sys.exit(1)
    return np.frombuffer(r.stdout, np.float32).copy()


def speech_rms_db(x):
    """Loudness while someone is speaking (ignores the quiet parts)."""
    fr = int(0.05 * SR)
    if len(x) < fr:
        return -60.0
    rms = np.sqrt(np.mean(x[: len(x) // fr * fr].reshape(-1, fr) ** 2, axis=1)) + 1e-9
    db = 20 * np.log10(rms)
    loud = db[db > db.max() - 18]
    return float(10 * np.log10(np.mean(10 ** (loud / 10))))


def fades(x, fi=0.15, fo=0.3):
    n = len(x); a = min(n, int(fi * SR)); b = min(n, int(fo * SR))
    if a: x[:a] *= np.linspace(0, 1, a)
    if b: x[n - b:] *= np.linspace(1, 0, b)
    return x


def place(buf, x, at):
    o = int(round(at * SR))
    if o < 0:
        x = x[-o:]; o = 0
    e = min(len(buf), o + len(x))
    buf[o:e] += x[: e - o]


def write_wav(path, x, ch=1):
    x = np.clip(x, -1, 1)
    with wave.open(path, 'wb') as w:
        w.setnchannels(ch); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((x * 32767).astype('<i2').tobytes())


def build_sound():
    voice = np.zeros(int((TOTAL + 1) * SR), np.float32)
    amb = np.zeros_like(voice)
    for sc in SCENES:
        for it in sc['items']:
            if it['kind'] == 'n':
                x = read_audio(f"{SRC}/narration/{it['key']}.wav")
            elif it['kind'] == 'r':
                x = read_audio(it.get('audio') or it['clip'], it['ss'], it['dur'], 'highpass=f=90,afftdn=nf=-28')
                fades(x, 0.12, 0.35)
            else:
                continue
            x *= 10 ** ((LEVEL - speech_rms_db(x) + it.get('gain', 0)) / 20)
            place(voice, x, it['a0'])
    for src, ss, at, d, db in AMB:
        x = read_audio(src, ss, d, 'highpass=f=120')
        x *= 10 ** ((LEVEL + db - speech_rms_db(x)) / 20)
        place(amb, fades(x, 0.4, 0.4), at)
    n = int(TOTAL * SR)
    voice, amb = voice[:n], amb[:n]
    # music: full between lines, under the narration -13 dB, under real sound -17 dB (it is quieter and busier);
    # short pauses between lines stay ducked so the music does not pump
    # played twice with a 3 s crossfade, in case the film runs longer than the track
    r = subprocess.run([FF, '-v', 'error', '-i', MUSIC, '-i', MUSIC, '-filter_complex', '[0:a][1:a]acrossfade=d=3[a]', '-map', '[a]',
                        '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True)
    mus = np.frombuffer(r.stdout, np.float32).reshape(-1, 2)[:n].copy()
    if len(mus) < n:
        mus = np.vstack([mus, np.zeros((n - len(mus), 2), np.float32)])
    env = np.ones(n, np.float32)
    for sc in SCENES:
        for it in sc['items']:
            if it['kind'] in 'nr':
                lo = 10 ** (it.get('duck', -13 if it['kind'] == 'n' else -17) / 20)
                nxt = next((x for x in sc['items'] if x['a0'] > it['a0']), None)
                end = it['a1'] + 0.35
                if nxt is not None and nxt['kind'] in 'nr' and nxt['a0'] - it['a1'] < 1.3:
                    end = nxt['a0']
                i0, i1 = max(0, int((it['a0'] - 0.25) * SR)), min(n, int(end * SR))
                env[i0:i1] = np.minimum(env[i0:i1], lo)
    k = int(0.4 * SR)   # 0.4 s moving average = smooth ramps
    c = np.concatenate([[0.0], np.cumsum(np.pad(env.astype(np.float64), (k // 2, k - k // 2), mode='edge'))])
    env = ((c[k:k + n] - c[:n]) / k).astype(np.float32)
    t = np.arange(n) / SR
    env *= np.clip(t / 0.4, 0, 1) * np.clip((TOTAL - t) / 3.2, 0, 1)   # the music is there from the first frame
    mus *= (0.42 * env)[:, None]
    out = mus + voice[:, None] + amb[:, None]
    write_wav(f'{BUILD}/audio/voice.wav', voice)
    write_wav(f'{BUILD}/audio/premix.wav', out.reshape(-1), ch=2)
    mix = f'{BUILD}/audio/mix.wav'
    run([FF, '-v', 'error', '-y', '-i', f'{BUILD}/audio/premix.wav', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11',
         '-ar', str(SR), '-ac', '2', mix])
    return mix


# ---------- titles (ASS) ----------
def parse_accent(txt):
    """'Your future\\Nin {c}the future{w}.' -> plain text with \\N, and the (line, word) pairs to colour."""
    plain, acc = [], set()
    for li, line in enumerate(txt.split('\\N')):
        on, words = False, []
        for wi, w_ in enumerate(line.split(' ')):
            if '{c}' in w_: on = True
            clean = w_.replace('{c}', '').replace('{w}', '')
            if on: acc.add((li, wi))
            if '{w}' in w_: on = False
            words.append(clean)
        plain.append(' '.join(words))
    return '\\N'.join(plain), acc


def titles():
    from titles import Doc, measure
    d = Doc(f'{SRC}/fonts')
    n = 0
    for sc in SCENES:
        chap = sc.get('chapter', True)
        if chap:
            n += 1
            d.chapter(sc['start'] + 0.25, sc['start'] + LEAD + 2.6, f'{n:02d}', sc['kicker'], sc['title'])
        busy_until = sc['start'] + LEAD + 2.9 if chap else 0
        for it in sc['items']:
            s0, s1 = it['span']
            if it['kind'] == 'r':
                for x0, x1, heard, en in it['subs']:
                    d.caption_jp(it['a0'] + x0 - it['ss'], it['a0'] + x1 - it['ss'] + 0.15, heard, en, it.get('cap_y'))
                if it.get('lower'):
                    la = max(it['a0'] + 0.3, busy_until)
                    d.lower_third(la, min(it['a1'] + 0.2, la + 5.6), *it['lower'])
                continue
            if it.get('emph'):
                txt, acc = parse_accent(it['emph'])
                d.statement(it['a0'] - 0.1, s1 - 0.05, txt, acc, size=it.get('size', 150), kicker=it.get('kicker'), dim=it.get('dim', 0x3A))
                continue
            if it['kind'] == 'h':
                if it.get('cap'):
                    d.caption(it['a0'], it['a1'] + 0.2, it['cap'], size=70)
                if it.get('lower'):
                    d.lower_third(max(it['a0'] + 0.2, busy_until), s1 - 0.2, *it['lower'])
                continue
            if it.get('nocap') or it['kind'] != 'n':
                continue
            show = NARRATION[it['key']]['show']
            big = measure(show, 76, 'SemiBold') > 2 * 1470
            d.caption(it['a0'] - 0.05, it['a1'] + 0.25, show, size=66 if big else 76)
            if it.get('tags'):
                d.tags(it['a0'], it['a1'], s1 - 0.1, it['tags'], size=it.get('tag_size', 60))
            if it.get('lower'):
                la = max(it['a0'] + 0.3, busy_until)
                d.lower_third(la, s1 - 0.2, *it['lower'])
            if it.get('panel'):
                hd, rows = it['panel']
                d.panel(it['a0'], it['a1'], s1 - 0.1, hd, rows, size=it.get('panel_size', 60))
    p = f'{BUILD}/titles.ass'
    d.write(p)
    return p


# ---------- final ----------
def final_mix(video, subs, mix):
    endcard = next(it for sc in SCENES for it in sc['items'] if it.get('final'))['span'][0] + 0.2
    on = f"enable='lt(t,{endcard:.2f})'"
    vf = (f"[0:v]eq=contrast=1.05:saturation=1.10:gamma=0.99:{on},vignette=angle=PI/5:{on}[g];"
          f"[g][1:v]overlay=0:0:{on}[g2];[g2][2:v]overlay=W-w-96:66:{on}[g3];"
          f"[g3]subtitles='{subs}':fontsdir='{SRC}/fonts'[v]")
    run([FF, '-v', 'error', '-y', '-i', video,
         '-loop', '1', '-t', f'{TOTAL:.3f}', '-i', f'{SRC}/cards/bottom_grad.png',
         '-loop', '1', '-t', f'{TOTAL:.3f}', '-i', f'{SRC}/cards/logo_white.png',
         '-i', mix, '-filter_complex', vf, '-map', '[v]', '-map', '3:a', '-t', f'{TOTAL:.3f}',
         '-c:v', 'libx264', '-preset', 'slow', '-crf', '23', '-tune', 'film', '-pix_fmt', 'yuv420p', '-r', str(FPS),
         '-c:a', 'aac', '-b:a', '192k', '-ar', str(SR), '-movflags', '+faststart', OUT])
    title = next(it for sc in SCENES for it in sc['items'] if it['key'] == 'title')
    run([FF, '-v', 'error', '-y', '-ss', f"{title['a0'] + 2.4:.2f}", '-i', OUT, '-frames:v', '1', '-q:v', '3', POSTER])


if __name__ == '__main__':
    print(f'total {TOTAL:.1f}s')
    if '--plan' in sys.argv:
        for sc in SCENES:
            print(f"{sc['id']} {sc['start']:6.1f}-{sc['end']:6.1f}")
            for it in sc['items']:
                print(f"    {it['key']:10} {it['a0']:6.1f}-{it['a1']:6.1f}  {len(it['shots'])} shot(s)")
        sys.exit(0)
    render = '--remix' not in sys.argv
    scenes = [build_scene(sc, render) for sc in SCENES]
    if render:
        open(f'{BUILD}/scenes.txt', 'w').write(''.join(f"file '{p}'\n" for p in scenes))
        run([FF, '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{BUILD}/scenes.txt', '-c', 'copy', f'{BUILD}/video.mp4'])
    subs = titles()
    mix = build_sound()
    final_mix(f'{BUILD}/video.mp4', subs, mix)
    print('done', OUT, f'{dur_of(OUT):.2f}s', f'{os.path.getsize(OUT) / 1e6:.1f} MB')
