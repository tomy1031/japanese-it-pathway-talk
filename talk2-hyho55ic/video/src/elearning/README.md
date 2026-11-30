# E-learning screen recordings

The clips in `../../../it-talk-2-movie-src/eラーニング/` were recorded from the real e-learning,
played in a browser with their own sound:

| clip | where | what happens |
| --- | --- | --- |
| `AI松井社長と話そう.mp4` | nexmax-academy `/kaisha/meeting-kaisha_matsui` | CEO Matsui greets the learner and asks the first question (recorded voice) |
| `朝礼ミーティング.mp4` | nexmax-academy `/asakai/meeting-asakai_kantan` | Thursday's 報告メモ, then the online morning meeting (Hendy's voice). Mon–Wed are marked done (`lib/seed.js`); the learner's camera shows `camera.png` |
| `まんが_連絡.mp4` | nexmax-academy `/manga/renraku_manga` | the first pages of 「まんが：連絡した つもり？」 |
| `空気読み_IT業界編.mp4` | nexmax-academy `/kuuki/link` | 「🎮 空気読み〜IT業界編〜」, stage 1-5, played the right way with the game's own sample play |
| `ITQuest_定期券.mp4` | nexmax_it_quest `/stage/stage1?from=s06-ticket` | buying the ICOCA commuter pass on the pink machine (real on-screen buttons) |

## Recording again (Linux)

Needs Xvfb, PulseAudio, ffmpeg, node + Playwright, and both apps running locally
(nexmax-academy: `npm run build && npx next start -p 3311` without Supabase keys = demo mode;
nexmax_it_quest: `npx vite --port 5173`).

```bash
Xvfb :99 -screen 0 2560x1440x24 &
pulseaudio -D --exit-idle-time=-1 -n --load="module-null-sink sink_name=rec" --load=module-native-protocol-unix
pactl set-default-sink rec
# the meeting camera (the learner): camera.png as a looping fake webcam
ffmpeg -loop 1 -i camera.png -t 2 -r 30 -pix_fmt yuv420p camera.y4m
node rec_academy.js matsui raw_matsui.mkv     # also: asakai, manga, kuuki
node rec_iq.js raw_iq.mkv
python3 fix.py raw_matsui.mkv matsui.mp4      # lines up sound and picture, cuts the marker off
```

Each recording starts with a magenta flash and a 1 kHz beep; `fix.py` finds both and shifts the sound
so it matches the picture exactly (screen and sound capture start at slightly different moments).
