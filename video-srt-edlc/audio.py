"""Bande-son synthétisée et calée sur l'animation (aucun échantillon externe, donc libre de droits).
Usage : python3 audio.py cues.json sortie.wav
- nappe douce + arpège + basse légère (do majeur, 100 bpm : Do - Lam - Fa - Sol)
- « pop » à chaque épingle (hauteur qui monte avec les étapes), souffle pour les vols,
  petit son quand le personnage sort du logo.
"""
import json, sys
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, sosfilt

SR = 44100
cues = json.load(open(sys.argv[1]))
DUR = cues['duration']
N = int(DUR * SR) + SR
t_all = np.arange(N) / SR
rng = np.random.default_rng(7)

def note(m):  # numéro MIDI -> Hz
    return 440.0 * 2 ** ((m - 69) / 12)

def env(n, a, d, sustain=1.0, r=None):
    e = np.ones(n) * sustain
    na = max(1, int(a * SR)); e[:na] = np.linspace(0, 1, na) * sustain
    if r:
        nr = min(n, int(r * SR)); e[-nr:] *= np.linspace(1, 0, nr)
    return e

def add(buf, start, sig, gain=1.0):
    i = int(start * SR)
    if i >= len(buf): return
    j = min(len(buf), i + len(sig))
    buf[i:j] += sig[: j - i] * gain

def lowpass(x, fc):
    return sosfilt(butter(2, fc, 'low', fs=SR, output='sos'), x)

def highpass(x, fc):
    return sosfilt(butter(2, fc, 'high', fs=SR, output='sos'), x)

BPM = 100; BEAT = 60 / BPM; BAR = 4 * BEAT
CHORDS = [[60, 64, 67], [57, 60, 64], [53, 57, 60], [55, 59, 62]]  # Do, Lam, Fa, Sol
ROOTS = [36, 33, 29, 31]

pad = np.zeros(N); arp = np.zeros(N); bass = np.zeros(N); hats = np.zeros(N); sfx = np.zeros(N)
nbars = int(DUR / BAR) + 2
t_map, t_outro, t_logo = cues['map'], cues['outro'], cues['logo']

for b in range(nbars):
    t0 = b * BAR
    ch = CHORDS[b % 4]
    # nappe : sinus légèrement désaccordés, attaque lente
    n = int(BAR * SR * 1.15); tt = np.arange(n) / SR
    sig = np.zeros(n)
    for m in ch:
        for det in (-0.12, 0.12):
            f = note(m) * 2 ** (det / 12)
            sig += np.sin(2 * np.pi * f * tt) + 0.25 * np.sin(2 * np.pi * 2 * f * tt)
    sig *= env(n, 0.6, 0, 1.0, 0.5)
    add(pad, t0, sig, 0.022)
    # arpège (croches) à partir du logo
    if t0 + BAR > t_logo:
        seq = [ch[0] + 12, ch[1] + 12, ch[2] + 12, ch[1] + 12, ch[0] + 24, ch[2] + 12, ch[1] + 12, ch[2] + 12]
        for k, m in enumerate(seq):
            ts = t0 + k * BEAT / 2
            if ts < t_logo or ts > DUR - 1.5: continue
            n2 = int(0.45 * SR); tt2 = np.arange(n2) / SR; f = note(m)
            s2 = (np.sin(2 * np.pi * f * tt2) + 0.3 * np.sin(2 * np.pi * 2 * f * tt2)) * np.exp(-tt2 * 7)
            s2[:80] *= np.linspace(0, 1, 80)
            add(arp, ts, s2, 0.05)
    # basse + charleston pendant la carte (énergie)
    if t_map - 0.5 < t0 < t_outro + BAR:
        for k in (0, 2):
            ts = t0 + k * BEAT; n3 = int(BEAT * 1.6 * SR); tt3 = np.arange(n3) / SR
            s3 = np.sin(2 * np.pi * note(ROOTS[b % 4]) * tt3) * np.exp(-tt3 * 2.2); s3[:200] *= np.linspace(0, 1, 200)
            add(bass, ts, s3, 0.16)
        for k in range(8):
            ts = t0 + k * BEAT / 2 + BEAT / 4
            if ts > t_outro: continue
            n4 = int(0.06 * SR)
            s4 = rng.standard_normal(n4) * np.exp(-np.arange(n4) / SR * 70)
            add(hats, ts, s4, 0.03 if k % 2 else 0.018)

hats = highpass(hats, 7000)
pad = lowpass(pad, 2200)

# --- effets ---
PENTA = [0, 2, 4, 7, 9]
def pop(ts, idx, gain):
    m = 72 + PENTA[idx % 5] + 12 * ((idx // 5) % 2)
    n = int(0.18 * SR); tt = np.arange(n) / SR; f = note(m)
    s = np.sin(2 * np.pi * f * tt * (1 + 0.15 * np.exp(-tt * 40))) * np.exp(-tt * 22)
    s[:30] *= np.linspace(0, 1, 30)
    add(sfx, ts, s, gain)

for a in cues['arrivals']:
    pop(a['t'], a['n'], 0.11 if a['nouveau'] else 0.07)

for fl in cues['flights']:  # souffle de l'avion
    n = int((fl['d'] + 0.4) * SR); tt = np.arange(n) / SR
    noise = lowpass(rng.standard_normal(n), 900)
    shape = np.sin(np.pi * np.clip(tt / (fl['d'] + 0.4), 0, 1)) ** 2
    add(sfx, fl['t'], noise * shape, 0.05)

for i, th in enumerate(cues['hookLines']):  # accroche : trois notes
    n = int(0.6 * SR); tt = np.arange(n) / SR; f = note([67, 72, 76][i])
    s = (np.sin(2 * np.pi * f * tt) + 0.2 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 5)
    s[:60] *= np.linspace(0, 1, 60)
    add(sfx, th, s, 0.09)

# sortie du logo : petit « bloop » montant, atterrissage : son mat
n = int(0.3 * SR); tt = np.arange(n) / SR
add(sfx, cues['pop'] + 0.45, np.sin(2 * np.pi * (400 + 900 * tt) * tt) * np.exp(-tt * 12), 0.1)
n = int(0.25 * SR); tt = np.arange(n) / SR
add(sfx, cues['land'], np.sin(2 * np.pi * 110 * tt) * np.exp(-tt * 18), 0.25)

for tw in cues.get('wipes', []):  # transitions en cercle : « whoosh » montant
    n = int(0.7 * SR); tt = np.arange(n) / SR
    noise = highpass(lowpass(rng.standard_normal(n), 2500), 300)
    shape = np.sin(np.pi * np.clip(tt / 0.7, 0, 1)) ** 2
    add(sfx, max(0, tw - 0.1), noise * shape, 0.06)
for i, tp in enumerate(cues.get('outroPops', [])):  # cartes et épingle de fin
    pop(tp, 40 + i * 3, 0.1)

mix = pad + arp + bass + hats + sfx
# fondus début / fin
fade_in = np.clip(t_all / 0.3, 0, 1); fade_out = np.clip((DUR - t_all) / 1.8, 0, 1)
mix *= fade_in * fade_out
mix = mix[: int(DUR * SR)]
mix = mix / (np.max(np.abs(mix)) + 1e-9) * 0.7   # crête à environ -3 dBFS
stereo = np.stack([mix, mix], axis=1)
wavfile.write(sys.argv[2], SR, (stereo * 32767).astype(np.int16))
print('audio OK', round(DUR, 1), 's')
