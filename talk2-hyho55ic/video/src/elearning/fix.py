"""Align sound to picture using the magenta flash + 1 kHz beep, cut the marker off, encode mp4.
   python3 fix.py in.mkv out.mp4 [crop=w:h:x:y]"""
import sys, subprocess, numpy as np
src, out = sys.argv[1], sys.argv[2]
crop = sys.argv[3] if len(sys.argv) > 3 else None
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-t', '20', '-vf', 'scale=16:16', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, 256, 3).mean(1)
mag = np.where((fr[:, 0] > 200) & (fr[:, 1] < 90) & (fr[:, 2] > 200))[0]
vt = mag[0] / 30.0
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-t', '20', '-vn', '-af', 'bandpass=f=1000:width_type=h:w=200', '-ac', '1', '-ar', '8000', '-f', 'f32le', '-'], capture_output=True).stdout
a = np.abs(np.frombuffer(raw, np.float32))
env = np.convolve(a, np.ones(80) / 80, 'same')
lo, hi = int(max(0, vt - 2.5) * 8000), int((vt + 1.0) * 8000)     # the beep is near the flash
win = env[lo:hi]
at = (lo + np.where(win > win.max() * 0.4)[0][0]) / 8000.0
off = vt - at                    # >0: the sound is early -> delay it
start = vt + 0.45                # after the flash
print(f'flash {vt:.3f}s beep {at:.3f}s -> shift sound by {off:+.3f}s, start at {start:.2f}s')
vf = (crop + ',' if crop else '') + 'format=yuv420p'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-itsoffset', f'{off:.3f}', '-i', src, '-map', '0:v', '-map', '1:a',
                '-ss', f'{start:.3f}', '-vf', vf, '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-r', '30',
                '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', out], check=True)
