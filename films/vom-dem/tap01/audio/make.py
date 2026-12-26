"""Episode 1 audio, one command:  .venv/bin/python films/vom-dem/tap01/audio/make.py [foley|amb|score|mix ...]
Default: everything -> cues.json, audio.wav, music.wav, sfx.wav, amb.wav, CREDITS.txt. Deterministic. About 3 minutes, one process.
Needs: samples/ (sh fetch_samples.sh) and the library packs vsco2ce, vcsl, freepats (sh tools/fetch.sh instruments <lib>)."""
import os, sys, subprocess, json, time
H = os.path.dirname(os.path.abspath(__file__)); os.makedirs(os.path.join(H, 'work'), exist_ok=True)
if not os.path.exists(os.path.join(H, 'samples', '0962.flac')): subprocess.check_call(['sh', os.path.join(H, 'fetch_samples.sh')])
for s in (sys.argv[1:] or ['foley', 'amb', 'score', 'mix', 'credits']):
    t = time.time()
    if s == 'credits':
        used = json.load(open(os.path.join(H, 'work/insts.json'))); src = ''.join(open(os.path.join(H, f)).read() for f in ('foley.py', 'amb.py'))
        rec = [l.strip() for l in open(os.path.join(H, 'sources_bsb.txt')) if l.strip() and "'" + l.strip().rsplit('-s', 1)[1] + "'" in src]
        open(os.path.join(H, 'CREDITS.txt'), 'w').write("Music, sound design and mix: original, made in code for this film. No existing melody is quoted.\n\n1) Field recordings and foley: BigSoundBank.com, Joseph SARDIN. Licence: CC0 1.0 (each page checked for 'CC0' at download by fetch_samples.sh; commercial use allowed, attribution optional).\n" + ''.join(f'   https://bigsoundbank.com/{r}.html\n' for r in rec) + "\n2) Instruments, all CC0 1.0: VSCO 2 Community Edition and VCSL (Versilian Studios), FreePats.\n   Used: " + ', '.join(used) + "\n\n3) Synthesised here, no source material: greeting taps, bicycle bell (plus the CC0 strike s1042), mother, father and grandparents' voices, yawn, sleep sigh, 'shh', belly resonance, tower bell body, wind chimes, wind, leaves.\n\nNo CC-BY, NC or SA material is used.\n")
    else: subprocess.check_call([sys.executable, os.path.join(H, s + '.py')])
    print(f'[{s}] {time.time() - t:.0f} s', flush=True)
