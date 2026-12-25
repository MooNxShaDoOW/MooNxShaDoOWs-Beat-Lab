"""Studio-built melodic instruments: FM electric pianos (DX7 method), tonewheel organ, supersaw, choir pads and
lo-fi textures. Pure maths - nothing recorded from anyone - so every sound is 100% MooNxShaDoOW's to release and sell.
build(out_dir) writes them into samples/studio_built/ (only what is missing; about 30 s the first time)."""
import os
import numpy as np
import soundfile as sf

SR = 44100
NAMES = ['C','Cs','D','Ds','E','F','Fs','G','Gs','A','As','B']
def hz(m): return 440.0 * 2 ** ((m - 69) / 12)
def nn(m): return NAMES[m % 12] + str(m // 12 - 1)
rng = np.random.default_rng(11)

def env_adsr(n, a, d, s, r_start, r):
    t = np.arange(n) / SR
    e = np.where(t < a, t / max(a, 1e-4), s + (1 - s) * np.exp(-(t - a) / max(d, 1e-4)))
    rel = np.clip((t - r_start) / max(r, 1e-4), 0, 1)
    return e * np.exp(-5 * rel) * (t < r_start + r * 1.2)

def fm_ep(m, dur=3.5, bark=1.0, bell=1.0, drive=0.0, vel=0.85):
    """DX7-style electric piano: tine pair (1:1, index decays fast = the 'bark') + bell pair (1:14, very short)."""
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    ks = 2 ** ((60 - m) / 24)                      # higher notes decay faster (key scaling)
    amp = np.exp(-t / (1.6 * ks)) * (1 - np.exp(-t / 0.002))
    i1 = vel * bark * (0.35 + 2.2 * np.exp(-t / (0.18 * ks)))
    tine = np.sin(2 * np.pi * f * t + i1 * np.sin(2 * np.pi * f * t))
    i2 = vel * bell * 1.6 * np.exp(-t / 0.035)
    belly = np.sin(2 * np.pi * f * 1.003 * t + i2 * np.sin(2 * np.pi * 14 * f * t)) * np.exp(-t / (0.5 * ks))
    y = (tine * 0.8 + belly * 0.35 * vel) * amp
    if drive: y = np.tanh(y * (1 + drive)) / np.tanh(1 + drive)
    tr = 1 + 0.08 * np.sin(2 * np.pi * 4.8 * t)    # gentle stereo tremolo (suitcase feel)
    return np.stack([y * tr, y * (2 - tr)], 1)

def organ(m, dur=3.0, bars=(8, 8, 8, 0, 0, 0, 0, 0, 0), perc=True, leslie=6.2):
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    ratios = [0.5, 1.5, 1, 2, 3, 4, 5, 6, 8]       # Hammond drawbar footages
    vib = 0.0025 * np.sin(2 * np.pi * leslie * t)
    y = np.zeros(n)
    for r, b in zip(ratios, bars):
        if b and f * r < SR / 2.2:
            y += (b / 8) * 10 ** ((b - 8) * 3 / 20) * np.sin(2 * np.pi * f * r * t * (1 + vib))
    if perc: y += 0.7 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t / 0.25)
    click = rng.standard_normal(int(0.004 * SR)) * np.linspace(1, 0, int(0.004 * SR)) * 0.25
    y[:len(click)] += click
    e = env_adsr(n, 0.004, 1, 1, dur - 0.25, 0.08)
    y = np.tanh(y * 0.6) * e
    l = y * (1 + 0.25 * np.sin(2 * np.pi * leslie * t)); r = y * (1 + 0.25 * np.sin(2 * np.pi * leslie * t + 2.1))
    return np.stack([l, r], 1)

def saw_bl(f, t, bright=1.0):
    y = np.zeros_like(t); k = 1
    while f * k < min(SR / 2.2, 16000 * bright) and k < 80:
        y += np.sin(2 * np.pi * f * k * t + rng.uniform(0, 6.28)) / k * (1.0 / (1 + (f * k / (6000 * bright)) ** 2))
        k += 1
    return y

def supersaw(m, dur=3.0, voices=7, detune=0.22, bright=1.0, a=0.005, rel=0.3, sus=0.85):
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    L = np.zeros(n); R = np.zeros(n)
    for v in range(voices):
        d = (v - (voices - 1) / 2) / ((voices - 1) / 2) * detune      # semitones spread
        s = saw_bl(f * 2 ** (d / 12), t, bright)
        pan = 0.5 + 0.45 * (v - (voices - 1) / 2) / ((voices - 1) / 2)
        L += s * (1 - pan); R += s * pan
    e = env_adsr(n, a, 0.4, sus, dur - rel - 0.05, rel)
    return np.stack([L, R], 1) * e[:, None] / voices

FORM = {'aah': [(800, 90, 1.0), (1150, 100, 0.45), (2900, 140, 0.12), (3900, 150, 0.04)],
        'ooh': [(350, 70, 1.0), (600, 80, 0.35), (2400, 120, 0.05), (3300, 140, 0.02)]}
def choir(m, vowel='aah', dur=3.5, singers=6):
    f0 = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    L = np.zeros(n); R = np.zeros(n)
    for s in range(singers):
        det = 2 ** (rng.normal(0, 0.08) / 12)
        vr = rng.uniform(4.8, 5.8); vd = 0.012 * (1 - np.exp(-t / 0.6))
        inst = f0 * det * (1 + vd * np.sin(2 * np.pi * vr * t + rng.uniform(0, 6.28)))
        ph = 2 * np.pi * np.cumsum(inst) / SR
        y = np.zeros(n); k = 1
        while f0 * k < 6000:
            fk = f0 * k
            a = (sum(g * np.exp(-0.5 * ((fk - F) / B) ** 2) for F, B, g in FORM[vowel]) + 0.02 / k) / (1 + (fk / 3500) ** 2)   # soft top: less buzz
            y += a * np.sin(k * ph); k += 1
        pan = s / (singers - 1)
        L += y * (1 - 0.7 * pan); R += y * (0.3 + 0.7 * pan)
    br = np.convolve(rng.standard_normal(n), np.ones(8) / 8, 'same') * 0.015   # breath
    e = env_adsr(n, 0.35, 1, 1, dur - 0.6, 0.45)
    return (np.stack([L + br, R + br], 1) / singers) * e[:, None]

# ---- v2 (MooNxShaDoOW 18 Dec: 'missing instruments with high quality, for all genres') - modelled on how the real
# instruments make sound, not generic FM. Rendered into NEW folders; the old ones are left as they were.
def _hp(x, fc=25.0):
    from scipy.signal import lfilter
    a = np.exp(-2 * np.pi * fc / SR)
    return lfilter([(1 + a) / 2, -(1 + a) / 2], [1, -a], x)

def _lp(x, fc):
    from scipy.signal import butter, lfilter
    b, a = butter(2, min(fc, SR * 0.45) / (SR / 2))
    return lfilter(b, a, x, axis=0)

def rhodes(m, vel=0.8, bark=1.0, bell=1.0, dur=4.0, trem=0.0):
    """Rhodes Mark I: a tine vibrating almost as a pure sine in front of a magnetic pickup. The pickup is NOT linear,
    so loud notes grow 2nd/3rd harmonics - the 'bark' - that fade as the tine settles. A short inharmonic tine
    'ping' on the attack, the tone bar's slow beat, a soft hammer thump."""
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    ks = 2 ** ((60 - m) / 20)
    A = (0.55 * np.exp(-t / (0.35 * ks)) + 0.45 * np.exp(-t / (2.6 * ks))) * (1 - np.exp(-t / 0.0015))
    x = A * (np.sin(2 * np.pi * f * t) + 0.012 * np.sin(2 * np.pi * f * 1.0007 * t + 1.0))
    c2, c3 = (0.02 + 1.0 * vel ** 2) * bark, (0.01 + 0.4 * vel ** 2) * bark
    y = x + c2 * x ** 2 + c3 * x ** 3
    y += bell * vel * 0.12 * np.sin(2 * np.pi * f * 7.08 * t) * np.exp(-t / 0.045) * (f * 7.08 < 16000)
    th = int(0.006 * SR)
    y[:th] += rng.standard_normal(th) * np.exp(-np.arange(th) / (0.0015 * SR)) * 0.06 * vel
    y = _lp(_hp(y), 7500 + 3000 * vel)
    if trem:
        tr = 1 + trem * np.sin(2 * np.pi * 4.6 * t)
        return np.stack([y * tr, y * (2 - tr)], 1)
    return np.stack([y, np.roll(y, 9)], 1)

def wurli(m, vel=0.8, dur=3.0, trem=0.14):
    """Wurlitzer 200A: a struck steel reed (bright harmonics that die fast) read by an electrostatic pickup,
    which squashes one side of the wave - the nasal 'bark' - then the amp's tremolo and a small speaker."""
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    ks = 2 ** ((60 - m) / 22)
    x = np.zeros(n); k = 1
    while f * k < 12000 and k <= 14:
        x += (1.0 / k ** 1.4) * np.exp(-t * (1 / (1.3 * ks) + (k - 1) * 1.6)) * np.sin(2 * np.pi * f * k * t + 0.3 * k)
        k += 1
    x *= (1 - np.exp(-t / 0.001)) / 1.6
    g = 0.25 + 0.45 * vel
    y = x / (1 - g * np.clip(x, -0.9, 0.9))
    tk = int(0.003 * SR)
    y[:tk] += rng.standard_normal(tk) * np.linspace(1, 0, tk) * 0.05 * vel
    y = _lp(_hp(y, 60), 5200)
    tr = 1 + trem * np.sin(2 * np.pi * 5.6 * t)
    return np.stack([y * tr, y * (2 - tr * 0.5 - 0.5)], 1)

def _leslie(y, t, horn_hz, drum_hz):
    """Rotary speaker: treble through a spinning horn, bass through a spinning drum - each a moving delay
    (Doppler pitch wobble) plus a level sweep, picked up by two mics for width."""
    lo = _lp(y, 800.0); hi = y - lo
    idx = np.arange(len(y), dtype=float)
    out = []
    for ph0 in (0.0, np.pi / 2):
        dh = 0.00055 * SR * (1 + np.sin(2 * np.pi * horn_hz * t + ph0))
        dd = 0.0003 * SR * (1 + np.sin(2 * np.pi * drum_hz * t + ph0 + 0.7))
        h = np.interp(idx - dh, idx, hi) * (1 + 0.32 * np.sin(2 * np.pi * horn_hz * t + ph0))
        d = np.interp(idx - dd, idx, lo) * (1 + 0.14 * np.sin(2 * np.pi * drum_hz * t + ph0 + 0.7))
        out.append(h + d)
    return np.stack(out, 1)

def organ_tonewheel(m, bars=(8, 8, 8, 0, 0, 0, 0, 0, 0), perc=True, fast=True, drive=1.3, dur=3.0):
    """Hammond B3: nine tonewheel sines (drawbars), the faint leak of the other wheels, key click, the 2nd/3rd
    harmonic percussion, a warm tube push - through a real rotary-speaker model (fast for gospel, slow chorale)."""
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    ratios = [0.5, 1.5, 1, 2, 3, 4, 5, 6, 8]
    y = np.zeros(n)
    for r, b in zip(ratios, bars):
        fr = f * r
        if fr < SR / 2.3:
            lvl = (b / 8) * 10 ** ((b - 8) * 3 / 20) if b else 0.004          # unused wheels still leak, very low
            y += lvl * np.sin(2 * np.pi * fr * t + rng.uniform(0, 6.28))
    if perc:
        y += 0.55 * np.sin(2 * np.pi * f * 2 * t) * np.exp(-t / 0.22)
    ck = int(0.005 * SR)
    click = _hp(rng.standard_normal(ck), 1500) * np.exp(-np.arange(ck) / (0.0012 * SR)) * 0.12
    y[:ck] += click
    e = env_adsr(n, 0.003, 1, 1, dur - 0.2, 0.05)
    y = np.tanh(y * drive * 0.55) * e
    return _leslie(y, t, 6.7, 5.9) if fast else _leslie(y, t, 0.85, 0.7)

VOWEL5 = {'aah': [(800, 80, 1.0), (1150, 90, 0.5), (2800, 120, 0.12), (3500, 130, 0.06), (4950, 140, 0.02)],
          'ooh': [(325, 50, 1.0), (700, 60, 0.25), (2530, 170, 0.05), (3500, 180, 0.03), (4950, 200, 0.01)]}
def choir_v2(m, vowel='aah', dur=3.6, singers=10):
    """A section of singers: each with their own small tuning offset, slowly wandering pitch, own vibrato speed,
    breath noise shaped by the same mouth (formants), staggered entries - not one voice copied six times."""
    from scipy.signal import lfilter
    f0 = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    L = np.zeros(n); R = np.zeros(n)
    form = VOWEL5[vowel]
    for s_ in range(singers):
        det = 2 ** (rng.normal(0, 0.09) / 12)
        wander = np.cumsum(rng.standard_normal(n // 512 + 2)) * 0.0009
        wander = np.interp(np.arange(n), np.arange(len(wander)) * 512, wander)
        vr = rng.uniform(4.6, 6.0); vd = rng.uniform(0.006, 0.014) * np.clip((t - 0.25) / 0.6, 0, 1)
        inst = f0 * det * (1 + wander + vd * np.sin(2 * np.pi * vr * t + rng.uniform(0, 6.28)))
        ph = 2 * np.pi * np.cumsum(inst) / SR
        y = np.zeros(n); k = 1
        while f0 * k < 7000:
            fk = f0 * k
            a = sum(g * np.exp(-0.5 * ((fk - F) / B) ** 2) for F, B, g in form) / (1 + (fk / 4000) ** 2)
            y += a * np.sin(k * ph + rng.uniform(0, 6.28)); k += 1
        nz = rng.standard_normal(n)
        br = np.zeros(n)
        for F, B, g in form[:2]:                                          # breath through the same vowel
            w = 2 * np.pi * F / SR; al = np.sin(w) * B / F
            br += g * lfilter([al, 0, -al], [1 + al, -2 * np.cos(w), 1 - al], nz)
        y += br * 0.012
        start = int(rng.uniform(0, 0.06) * SR)
        y = np.concatenate([np.zeros(start), y[:n - start]])
        pan = (s_ + 0.5) / singers
        L += y * np.cos(pan * np.pi / 2); R += y * np.sin(pan * np.pi / 2)
    e = env_adsr(n, 0.3, 1, 1, dur - 0.6, 0.45)
    return np.stack([L, R], 1) / singers * e[:, None]



# ---- v2 synths (MooNxShaDoOW 18 Dec: "rebuild") - the six SoundCraft synths of 16 Dec, remade as code: reproducible on any
# PC, 17 notes instead of 10, soft + hard layers where touch matters. Band-limited (no aliasing), filters that move.
def _bl(f0, n, amp_fn, fmax=15000.0, hop=64, phase=0.0, detune_lfo=None):
    """Band-limited additive oscillator: harmonics of f0 (scalar or per-sample) weighted by amp_fn(k, fk, idx),
    the weights worked out every `hop` samples and ramped between (filters that move without zipper noise)."""
    f = np.full(n, float(f0)) if np.isscalar(f0) else np.asarray(f0, float)
    if detune_lfo is not None:
        f = f * detune_lfo
    nb = -(-n // hop); N = nb * hop
    fp = np.concatenate((f, np.full(N - n, f[-1]))) if N > n else f
    ph = 2 * np.pi * np.cumsum(fp) / SR + phase
    idx = np.minimum(np.arange(nb + 1) * hop, n - 1)
    fc_ = f[idx]
    ramp = (np.arange(hop) / hop)[None, :]
    y = np.zeros((nb, hop)); z = np.exp(1j * ph); zk = np.ones(N, dtype=np.complex128)
    for k in range(1, int(min(fmax, SR / 2.2) / max(f.max(), 20.0)) + 1):
        zk *= z
        w = amp_fn(k, k * fc_, idx)
        if np.isscalar(w):
            if w:
                y += w * zk.imag.reshape(nb, hop)
        else:
            y += (w[:-1, None] + (w[1:] - w[:-1])[:, None] * ramp) * zk.imag.reshape(nb, hop)
    return y.reshape(-1)[:n]

def _lp24(fk, fc):            # a 24 dB/oct low-pass, as a harmonic weight
    return 1.0 / np.sqrt(1.0 + (fk / fc) ** 8)

def _saw_w(k):
    return 1.0 / k

def _sq_w(k):
    return (1.0 / k) if k % 2 else 0.0

def _stereo(y, d_ms=11.0, amt=0.35):
    d = int(d_ms * SR / 1000)
    r = np.concatenate((np.zeros(d), y[:-d])) if d else y
    return np.stack([y + amt * r, y * (1 - amt * 0.3) + amt * np.roll(y, d // 2)], 1)

def synth_pad2(m, vel=0.8, dur=4.0):
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    fc = f * (2.2 + 1.2 * np.sin(2 * np.pi * 0.23 * t + 1.0) ** 2) * (0.6 + 0.4 * np.minimum(1, t / 1.2))   # breathing
    voices = []
    for d_, ph_ in ((-0.11, 0.0), (0.0, 2.1), (0.12, 4.2)):
        drift = 1 + 0.0012 * np.sin(2 * np.pi * (0.17 + 0.05 * d_) * t + ph_)
        voices.append(_bl(f * 2 ** (d_ / 12), n, lambda k, fk, i: _saw_w(k) * _lp24(fk, fc[i]), 9000, phase=ph_, detune_lfo=drift))
    sub = 0.35 * np.sin(2 * np.pi * f / 2 * t)
    L = voices[0] + 0.7 * voices[1] + 0.3 * voices[2] + sub
    R = 0.3 * voices[0] + 0.7 * voices[1] + voices[2] + sub
    e = env_adsr(n, 0.55, 1.0, 1.0, dur - 0.9, 0.8)
    return np.stack([L, R], 1) * e[:, None]

def synth_pluck2(m, vel=0.8, dur=2.2):
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    fc = f * (1.3 + (3.0 + 9.0 * vel) * np.exp(-t / (0.05 + 0.05 * vel)))       # the filter snaps shut: the pluck
    y = _bl(f, n, lambda k, fk, i: (0.7 * _saw_w(k) + 0.5 * _sq_w(k)) * _lp24(fk, fc[i]), 14000)
    y *= np.exp(-t / (0.32 + 0.15 * (60 - m) / 24)) * (1 - np.exp(-t / 0.0015))
    return _stereo(y, 9.0, 0.3)

def synth_bell2(m, vel=0.8, dur=3.0):
    """FM bell (the DX7 way): an inharmonic 1:3.5 pair whose brightness rings away, a quiet 1:1.41 shimmer."""
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    i1 = (1.5 + 3.0 * vel) * np.exp(-t / 0.6)
    y = np.sin(2 * np.pi * f * t + i1 * np.sin(2 * np.pi * f * 3.5 * t)) * np.exp(-t / 1.4)
    y += 0.25 * np.sin(2 * np.pi * f * 1.41 * t + 0.8 * np.sin(2 * np.pi * f * 2 * t)) * np.exp(-t / 0.5)
    y *= (1 - np.exp(-t / 0.001))
    return _stereo(_lp(y, 12000), 13.0, 0.3)

def synth_lead2(m, vel=0.8, dur=2.5):
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.4 * t) * np.clip((t - 0.3) / 0.4, 0, 1)
    fc = f * (1.8 + 3.2 * vel + (2.0 + 3.0 * vel) * np.exp(-t / 0.12))      # harder = brighter
    a = _bl(f, n, lambda k, fk, i: _saw_w(k) * _lp24(fk, fc[i]), 14000, detune_lfo=vib)
    b = _bl(f * 2 ** (0.07 / 12), n, lambda k, fk, i: 0.6 * _sq_w(k) * _lp24(fk, fc[i]), 14000, phase=1.3, detune_lfo=vib)
    y = np.tanh((a + b) * (0.9 + 0.6 * vel)) * env_adsr(n, 0.006, 0.3, 0.85, dur - 0.3, 0.2)
    return _stereo(y, 7.0, 0.25)

def synth_dark_keys2(m, vel=0.8, dur=3.0):
    """Trap 'dark keys': a mellow, slightly detuned triangle + soft saw, low filter, a felt-like attack."""
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    fc = f * (1.6 + (1.2 + 1.8 * vel) * np.exp(-t / 0.25))
    tri = lambda k: ((1.0 / k ** 2) * (1 if k % 4 == 1 else -1)) if k % 2 else 0.0
    y = _bl(f, n, lambda k, fk, i: (tri(k) + 0.25 * _saw_w(k)) * _lp24(fk, fc[i]), 8000)
    y += 0.6 * _bl(f * 2 ** (0.1 / 12), n, lambda k, fk, i: tri(k) * _lp24(fk, fc[i]), 8000, phase=2.0)
    y *= np.exp(-t / (1.1 + 0.4 * (60 - m) / 24)) * (1 - np.exp(-t / 0.004))
    return _stereo(y, 14.0, 0.4)

def synth_brass2(m, vel=0.8, dur=1.6):
    """Synth brass stab: saws whose filter swells open on the attack (the 'blat'), then settles - a short hit."""
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    sw = np.minimum(1, t / 0.04) * (0.55 + 0.45 * np.exp(-t / 0.15))
    fc = f * (1.2 + (3.5 + 3.0 * vel) * sw)
    y = sum(_bl(f * 2 ** (d / 12), n, lambda k, fk, i: _saw_w(k) * _lp24(fk, fc[i]), 12000, phase=p_)
            for d, p_ in ((-0.08, 0.0), (0.0, 1.7), (0.09, 3.3)))
    y = np.tanh(y * 0.8) * env_adsr(n, 0.012, 0.25, 0.6, 0.35, 0.18)
    return _stereo(y, 10.0, 0.3)

def save(x, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".part" + (os.path.splitext(path)[1] or ".wav")   # FLAC stays FLAC (v3: about half the disk space, same sound)
    sf.write(tmp, x.astype(np.float32), SR, subtype="PCM_24")
    os.replace(tmp, path)   # never leaves a half-written sample behind

INSTR = {
  'epiano_classic': lambda m: fm_ep(m, 3.5, 1.0, 1.0),
  'epiano_soft':    lambda m: fm_ep(m, 3.5, 0.55, 0.5, vel=0.7),
  'epiano_bell':    lambda m: fm_ep(m, 3.5, 0.6, 2.2),
  'wurli':          lambda m: fm_ep(m, 3.0, 1.5, 0.3, drive=1.5),
  'organ_gospel':   lambda m: organ(m, 3.0, (8, 8, 8, 0, 0, 0, 0, 0, 0), True),
  'organ_full':     lambda m: organ(m, 3.0, (8, 8, 8, 8, 6, 4, 0, 0, 4), False),
  'organ_soft':     lambda m: organ(m, 3.0, (0, 0, 8, 6, 0, 0, 0, 0, 0), False, 5.0),
  'supersaw_lead':  lambda m: supersaw(m, 2.5, 7, 0.18, 1.0, 0.004, 0.25, 0.9),
  'supersaw_pad':   lambda m: supersaw(m, 3.5, 7, 0.28, 0.45, 0.6, 0.9, 1.0),
  'choir_aah':      lambda m: choir(m, 'aah'),
  'choir_ooh':      lambda m: choir(m, 'ooh'),
}
# v2 voices - two velocity layers (soft vl1 / hard vl2) so playing harder really changes the tone
INSTR_V2 = {
  'rhodes':        lambda m, v: rhodes(m, v, 1.0, 1.0),
  'rhodes_soft':   lambda m, v: rhodes(m, v * 0.8, 0.55, 0.4),
  'rhodes_bell':   lambda m, v: rhodes(m, v, 0.7, 2.4),
  'rhodes_trem':   lambda m, v: rhodes(m, v, 0.9, 1.0, trem=0.22),
  'wurli_reed':    lambda m, v: wurli(m, v),
  'organ_tonewheel':      lambda m, v: organ_tonewheel(m, (8, 8, 8, 0, 0, 0, 0, 0, 0), True, True, 1.2 + 0.6 * v),
  'organ_tonewheel_soft': lambda m, v: organ_tonewheel(m, (0, 0, 8, 6, 0, 0, 0, 0, 0), False, False, 0.9),
  'choir2_aah':  lambda m, v: choir_v2(m, 'aah'),
  'choir2_ooh':  lambda m, v: choir_v2(m, 'ooh'),
}
INSTR_V2.update({
  'synth2_pad':       lambda m, v: synth_pad2(m, v),
  'synth2_pluck':     lambda m, v: synth_pluck2(m, v),
  'synth2_bell':      lambda m, v: synth_bell2(m, v),
  'synth2_lead':      lambda m, v: synth_lead2(m, v),
  'synth2_dark_keys': lambda m, v: synth_dark_keys2(m, v),
  'synth2_brass':     lambda m, v: synth_brass2(m, v),
})

# ---- v3 (MooNxShaDoOW 19 Dec: "make many more instruments ... add out of genres instruments too and many of them so users
# don't need to place us in a gray legal area"). Every sound below is MATHS - modelled on how the real instrument makes its
# sound (a plucked string's partials, a struck bar's modes, a reed's buzz through a body) - nothing recorded, nothing
# copied: free to use, share and sell. Modal synthesis = exact pitch and no aliasing, built note by note like the rest.
def _modes(f, t, parts, fmax=15000.0):
    """Sum of decaying partials: parts = [(ratio, amp, decay_s, phase)] -> mono."""
    y = np.zeros_like(t)
    for r, a, d, ph in parts:
        if a and f * r < min(fmax, SR / 2.2):
            y += a * np.sin(2 * np.pi * f * r * t + ph) * np.exp(-t / max(d, 1e-3))
    return y

def _string(f, t, pos=0.15, t60=2.0, bright=1.0, inharm=0.0, kmax=60, soft=0.002, damp_hi=0.05):
    """A plucked / struck string: harmonic k weighted by where it's plucked (sin(k pi pos)/k), higher partials
    dying faster (damp_hi), a touch of stiffness (inharm) - the physics of Karplus-Strong, without its tuning error."""
    y = np.zeros_like(t)
    for k in range(1, kmax + 1):
        fk = f * k * np.sqrt(1 + inharm * k * k)
        if fk > min(15000.0 * bright, SR / 2.2):
            break
        a = abs(np.sin(k * np.pi * pos)) / k ** (1.0 / max(bright, 0.3))
        d = t60 / 6.9 / (1 + damp_hi * (k - 1) ** 1.6)
        y += a * np.sin(2 * np.pi * fk * t + 0.37 * k) * np.exp(-t / d)
    return y * (1 - np.exp(-t / soft))

def _body(y, peaks):
    """A wooden / skin body: a few resonances [(Hz, Q, gain)] added to the dry string."""
    from scipy.signal import lfilter
    out = y.copy()
    for F, Q, g in peaks:
        w = 2 * np.pi * F / SR; al = np.sin(w) / (2 * Q)
        out += g * lfilter([al, 0, -al], [1 + al, -2 * np.cos(w), 1 - al], y)
    return out

def _thump(n, ms=8.0, fc=900.0, amt=0.05):
    k = int(ms * SR / 1000)
    z = np.zeros(n); z[:k] = _lp(rng.standard_normal(k), fc) * np.exp(-np.arange(k) / (k / 4)) * amt
    return z

def _wide(y, ms=9.0, amt=0.3):
    return _stereo(y, ms, amt)

def nylon_guitar(m, vel=0.8, dur=3.2):
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    ks = 2 ** ((60 - m) / 24)
    y = _string(f, t, pos=0.18, t60=2.6 * ks, bright=0.55 + 0.35 * vel, damp_hi=0.09, soft=0.003)
    y = _body(y, [(105, 3, 0.25), (210, 4, 0.18), (400, 5, 0.06)]) + _thump(n, 10, 600, 0.04 * vel)
    return _wide(_lp(_hp(y, 50), 6500), 8.0, 0.25)

def banjo(m, vel=0.8, dur=1.8):
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    y = _string(f, t, pos=0.07, t60=0.9, bright=0.8 + 0.3 * vel, damp_hi=0.04, soft=0.0022)
    y = _body(y, [(380, 6, 0.6), (1200, 5, 0.25), (2600, 4, 0.12)]) + _thump(n, 5, 2500, 0.05 * vel)
    return _wide(_lp(_hp(y, 120), 6500), 6.0, 0.2)

def harpsichord(m, vel=0.8, dur=2.8):
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    ks = 2 ** ((60 - m) / 24)
    y = _string(f, t, pos=0.09, t60=2.2 * ks, bright=1.0, damp_hi=0.03, soft=0.0018)
    y += 0.35 * _string(f * 2.0015, t, pos=0.11, t60=1.6 * ks, bright=1.0, damp_hi=0.03, soft=0.0018)   # the 4' choir
    y = _body(y, [(300, 3, 0.15), (1800, 4, 0.08)]) + _thump(n, 4, 4000, 0.05)
    return _wide(_lp(_hp(y, 80), 7000), 12.0, 0.35)

def clavinet(m, vel=0.8, dur=1.6):
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    y = _string(f, t, pos=0.12, t60=1.1, bright=1.0 + 0.2 * vel, damp_hi=0.03, soft=0.0012)
    y = y * 0.6 + 0.4 * np.tanh(y * (1.5 + vel))                # the pickup's bite
    y *= env_adsr(n, 0.0005, 0.35, 0.55, dur - 0.25, 0.12)
    return _wide(_lp(_hp(y, 90), 5800), 5.0, 0.15)

def koto(m, vel=0.8, dur=2.8):
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    bend = 2 ** ((0.25 * np.exp(-t / 0.05)) / 12)               # the plectrum pulls the string a touch sharp
    y = _string(f, t, pos=0.21, t60=2.0, bright=0.9, damp_hi=0.05, soft=0.0016)
    idx = np.cumsum(bend) - 1
    y = np.interp(np.minimum(idx, n - 1), np.arange(n), y)
    y = _body(y, [(250, 3, 0.2), (700, 4, 0.12)])
    return _wide(_lp(_hp(y, 70), 6500), 10.0, 0.3)

def sitar(m, vel=0.8, dur=3.2):
    """Sitar: the 'jawari' bridge makes the string buzz - a bright band of partials sweeping down as the note rings -
    and sympathetic strings shimmer behind it."""
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    kc = 4 + 16 * np.exp(-t / 0.9) + 6 * np.clip(t / 0.03, 0, 1) * np.exp(-t / 0.9)   # the buzz band blooms, then moves down
    kc = np.minimum(kc, max(4.0, 4200.0 / f))                   # the buzz stays under ~4 kHz: rich, never tinny
    y = np.zeros(n)
    for k in range(1, 48):
        fk = f * k
        if fk > 14000:
            break
        a = (1.0 / k ** 0.8) * (0.35 + 1.6 * np.exp(-((k - kc) ** 2) / 18.0))
        y += a * np.sin(2 * np.pi * fk * t + 0.4 * k) * np.exp(-t / (1.6 / (1 + 0.02 * k)))
    y *= (1 - np.exp(-t / 0.0022))
    for r in (2.0, 1.5, 3.0):                                     # sympathetic strings
        y += 0.05 * np.sin(2 * np.pi * f * r * t) * (1 - np.exp(-t / 0.4)) * np.exp(-t / 2.0)
    return _wide(_lp(_hp(_body(y, [(300, 3, 0.2), (1100, 3, 0.15)]), 90), 6500), 13.0, 0.35)

def oud(m, vel=0.8, dur=2.2):
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    y = _string(f, t, pos=0.13, t60=1.5, bright=0.8, damp_hi=0.07, soft=0.0012)
    y += 0.8 * _string(f * 1.0019, t, pos=0.13, t60=1.4, bright=0.8, damp_hi=0.07, soft=0.0012)   # a double course
    y = _body(y, [(110, 2.5, 0.35), (230, 3, 0.25), (520, 4, 0.1)]) + _thump(n, 9, 700, 0.06 * vel)
    return _wide(_lp(_hp(y, 60), 5500), 9.0, 0.3)

def qanun(m, vel=0.8, dur=2.6):
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    y = sum(_string(f * d, t, pos=0.1, t60=2.0, bright=0.95, damp_hi=0.05, soft=0.0018) for d in (0.9988, 1.0, 1.0013))
    y = _body(y, [(180, 3, 0.2), (900, 4, 0.12), (2400, 4, 0.06)])
    return _wide(_lp(_hp(y, 90), 7000), 11.0, 0.35)

def balalaika(m, vel=0.8, dur=1.6):
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    y = _string(f, t, pos=0.1, t60=0.9, bright=0.95, damp_hi=0.05, soft=0.0018)
    y += 0.7 * _string(f * 1.0014, t, pos=0.1, t60=0.85, bright=0.95, damp_hi=0.05, soft=0.0018)
    y = _body(y, [(270, 4, 0.3), (850, 5, 0.18)])
    return _wide(_lp(_hp(y, 110), 6500), 7.0, 0.25)

def music_box(m, vel=0.8, dur=2.6):
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    y = _modes(f, t, [(1, 1.0, 1.1, 0), (3.95, 0.22, 0.25, 1), (8.4, 0.08, 0.08, 2)])
    y *= (1 - np.exp(-t / 0.0012)); y += _thump(n, 2, 5000, 0.02)
    return _wide(_hp(y, 200), 14.0, 0.35)

def celesta(m, vel=0.8, dur=2.4):
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    y = _modes(f, t, [(1, 1.0, 0.9, 0), (2.0, 0.18, 0.4, 1), (4.0, 0.06, 0.12, 2)]) * (1 - np.exp(-t / 0.0015))
    return _wide(_hp(_lp(y, 9000), 150), 12.0, 0.3)

def toy_piano(m, vel=0.8, dur=1.8):
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    y = _modes(f, t, [(1, 1.0, 0.8, 0), (2.71, 0.16, 0.18, 1), (5.4, 0.06, 0.08, 2), (8.9, 0.02, 0.04, 0.5)]) * (1 - np.exp(-t / 0.0012))
    return _wide(_hp(y + _thump(n, 3, 3500, 0.04), 180), 6.0, 0.2)

def steel_drum(m, vel=0.8, dur=2.2):
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    drop = 2 ** ((0.18 * np.exp(-t / 0.03)) / 12)
    ph = 2 * np.pi * f * np.cumsum(drop) / SR
    y = (np.sin(ph) * np.exp(-t / 0.9) + 0.55 * np.sin(2 * ph + 0.5) * np.exp(-t / 0.6)
         + 0.25 * np.sin(3 * ph + 1.1) * np.exp(-t / 0.35) + 0.1 * np.sin(4.02 * ph) * np.exp(-t / 0.2))
    y *= (1 - np.exp(-t / 0.001))
    return _wide(_hp(y, 120), 10.0, 0.3)

def hang_drum(m, vel=0.8, dur=3.4):
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    y = _modes(f, t, [(1, 1.0, 1.6, 0), (2.0, 0.45, 1.0, 0.7), (2.98, 0.2, 0.6, 1.4)]) * (1 - np.exp(-t / 0.004))
    y *= 1 + 0.06 * np.sin(2 * np.pi * 3.1 * t)
    return _wide(_hp(_lp(y, 6000), 70), 15.0, 0.4)

def _reed(f, t, bright=1.0, fmax=9000.0, detunes=(0.0,), vib=None):
    out = np.zeros_like(t)
    for i, d in enumerate(detunes):
        ff = f * 2 ** (d / 1200)
        out += _bl(ff, len(t), lambda k, fk, idx: (_saw_w(k) * 0.6 + _sq_w(k) * 0.5) / (1 + (fk / (2200 * bright)) ** 2), fmax,
                   phase=1.7 * i, detune_lfo=vib)
    return out / len(detunes)

def accordion(m, vel=0.8, dur=4.0):
    """Accordion, 'musette' register: three reeds per note - one in tune, one a little flat, one a little sharp -
    the beating that IS the sound of Slavic / French folk; a bellows swell."""
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    y = _reed(f, t, 1.0, 8000, (-9.0, 0.0, 9.0))
    y = _body(y, [(500, 2, 0.4), (1400, 3, 0.25)])
    y *= env_adsr(n, 0.04, 1, 1, dur - 0.25, 0.15) * (1 + 0.05 * np.sin(2 * np.pi * 0.6 * t))
    return _wide(_hp(y, 80), 8.0, 0.25)

def harmonica(m, vel=0.8, dur=3.5):
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    vib = 1 + 0.006 * np.sin(2 * np.pi * 5.2 * t) * np.clip((t - 0.25) / 0.4, 0, 1)
    y = _reed(f, t, 0.8, 7000, (0.0,), vib)
    y = _body(y, [(800, 2.5, 0.5), (1800, 3, 0.3)]) + _lp(rng.standard_normal(n), 3000) * 0.015
    y *= env_adsr(n, 0.03, 1, 1, dur - 0.2, 0.12)
    return _wide(_hp(y, 120), 6.0, 0.15)

def _breath(n, fc, q=2.0, amt=0.1):
    from scipy.signal import lfilter
    w = 2 * np.pi * fc / SR; al = np.sin(w) / (2 * q)
    return amt * lfilter([al, 0, -al], [1 + al, -2 * np.cos(w), 1 - al], rng.standard_normal(n))

def ney(m, vel=0.8, dur=4.0):
    """Ney (end-blown reed flute): a soft, breathy tone - more air than note at the start, a slow vibrato."""
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    vib = 1 + 0.005 * np.sin(2 * np.pi * 4.8 * t) * np.clip((t - 0.4) / 0.6, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    tone = np.sin(ph) + 0.18 * np.sin(2 * ph + 0.4) + 0.06 * np.sin(3 * ph + 1.0)
    air = _breath(n, f * 2.0, 2.5, 0.16) * (0.45 + 0.55 * np.exp(-t / 0.25))
    y = (tone * np.clip(t / 0.18, 0, 1) + air) * env_adsr(n, 0.05, 1, 1, dur - 0.3, 0.2)
    return _wide(_lp(_hp(y, 120), 7000), 14.0, 0.35)

def duduk(m, vel=0.8, dur=4.0):
    """Duduk: a wide double reed through a small wooden bore - warm, nasal, mournful (the dark trap/drill favourite)."""
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.0 * t) * np.clip((t - 0.5) / 0.6, 0, 1)
    y = _bl(f, n, lambda k, fk, i: (1.0 / k ** 1.2) / (1 + (fk / 1500) ** 3), 6000, detune_lfo=vib)
    y = _body(y, [(650, 3, 0.6), (1150, 4, 0.35)]) + _breath(n, 1200, 2.0, 0.04)
    y *= env_adsr(n, 0.12, 1, 1, dur - 0.35, 0.25)
    return _wide(_hp(y, 100), 12.0, 0.3)

def pan_flute(m, vel=0.8, dur=3.5):
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    vib = 1 + 0.003 * np.sin(2 * np.pi * 5.5 * t) * np.clip((t - 0.3) / 0.5, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * vib) / SR
    tone = np.sin(ph) + 0.08 * np.sin(3 * ph)                    # stopped pipes: odd harmonics only
    chiff = _breath(n, f * 3, 3.0, 0.35) * np.exp(-t / 0.05)
    y = (tone * np.clip(t / 0.06, 0, 1) + chiff + _breath(n, f * 1.5, 2.5, 0.035)) * env_adsr(n, 0.02, 1, 1, dur - 0.3, 0.2)
    return _wide(_hp(y, 150), 16.0, 0.4)

def theremin(m, vel=0.8, dur=3.5):
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    glide = 2 ** ((-0.6 * np.exp(-t / 0.08)) / 12)               # it slides up into the note
    vib = 1 + 0.009 * np.sin(2 * np.pi * 6.0 * t) * np.clip((t - 0.2) / 0.4, 0, 1)
    ph = 2 * np.pi * np.cumsum(f * glide * vib) / SR
    y = (np.sin(ph) + 0.12 * np.sin(2 * ph) + 0.04 * np.sin(3 * ph)) * env_adsr(n, 0.08, 1, 1, dur - 0.3, 0.25)
    return _wide(y, 18.0, 0.4)

def square_lead(m, vel=0.8, dur=3.0):
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    fc = f * (2.5 + 3.5 * vel * np.exp(-t / 0.2) + 1.0)
    y = _bl(f, n, lambda k, fk, i: _sq_w(k) * _lp24(fk, fc[i]), 12000)
    y *= env_adsr(n, 0.004, 0.25, 0.8, dur - 0.2, 0.12)
    return _wide(y, 6.0, 0.2)

def analog_pad(m, vel=0.8, dur=5.0):
    """Warm PWM pad: two pulse waves whose width slowly breathes, a gentle low-pass, a slow swell."""
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    pw = 0.5 + 0.35 * np.sin(2 * np.pi * 0.35 * t)
    fc = f * 3.2
    def pulse(ff, ph0):
        return _bl(ff, n, lambda k, fk, i: (2 / (np.pi * k)) * np.sin(np.pi * k * pw[i]) * _lp24(fk, fc), 9000, phase=ph0)
    L = pulse(f * 2 ** (-0.06 / 12), 0.0) + 0.5 * pulse(f * 2 ** (0.07 / 12), 1.3)
    R = 0.5 * pulse(f * 2 ** (-0.06 / 12), 2.1) + pulse(f * 2 ** (0.07 / 12), 0.7)
    e = env_adsr(n, 0.7, 1, 1, dur - 1.0, 0.9)
    return np.stack([L, R], 1) * e[:, None]

def glass_pad(m, vel=0.8, dur=5.0):
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    i1 = 1.2 + 0.4 * np.sin(2 * np.pi * 0.2 * t)
    a = np.sin(2 * np.pi * f * t + i1 * np.sin(2 * np.pi * f * 2 * t))
    b = np.sin(2 * np.pi * f * 1.004 * t + 0.8 * np.sin(2 * np.pi * f * 3 * t + 1.0))
    e = env_adsr(n, 0.9, 1, 1, dur - 1.0, 0.9)
    return np.stack([a + 0.5 * b, 0.5 * a + b], 1) * e[:, None] * 0.6

INSTR_V3 = {   # name: (voice, layer velocities, note range)
    "nylon_guitar": (nylon_guitar, (0.45, 0.9), range(40, 85, 3)), "banjo": (banjo, (0.75,), range(48, 88, 3)),
    "harpsichord": (harpsichord, (0.7,), range(36, 85, 3)), "clavinet": (clavinet, (0.45, 0.9), range(36, 85, 3)),
    "koto": (koto, (0.75,), range(48, 88, 3)), "sitar": (sitar, (0.7,), range(45, 82, 3)),
    "oud": (oud, (0.75,), range(40, 82, 3)), "qanun": (qanun, (0.75,), range(48, 91, 3)),
    "balalaika": (balalaika, (0.75,), range(52, 88, 3)), "music_box": (music_box, (0.7,), range(60, 97, 3)),
    "celesta": (celesta, (0.75,), range(55, 97, 3)), "toy_piano": (toy_piano, (0.7,), range(55, 94, 3)),
    "steel_drum": (steel_drum, (0.75,), range(52, 88, 3)), "hang_drum": (hang_drum, (0.6,), range(45, 82, 3)),
    "accordion": (accordion, (0.8,), range(45, 85, 3)), "harmonica": (harmonica, (0.8,), range(55, 88, 3)),
    "ney": (ney, (0.8,), range(55, 88, 3)), "duduk": (duduk, (0.8,), range(48, 82, 3)),
    "pan_flute": (pan_flute, (0.8,), range(60, 94, 3)), "theremin": (theremin, (0.8,), range(52, 88, 3)),
    "square_lead": (square_lead, (0.75,), range(48, 88, 3)), "analog_pad": (analog_pad, (0.8,), range(36, 85, 3)),
    "glass_pad": (glass_pad, (0.8,), range(48, 88, 3)),
}


# ---- v7 (MooNxShaDoOW 22 Dec: "rebuild coded instruments to a higher quality - look them up online so they sound how
# they are supposed to sound"). Each model now follows how the real instrument makes its sound, from published analyses:
#  * Rhodes: a tine moving almost as a pure sine; the BARK comes from the magnetic pickup, whose output depends on where
#    the tine sits relative to it ("voicing") - Shear, UCSB MAT thesis 2011; NIME 2012 #284; Logic Vintage EP manual.
#  * Wurlitzer 200A: a struck steel reed read by an ELECTROSTATIC pickup (a capacitor whose gap the reed changes) -
#    closer to a sawtooth than the Rhodes (Wikipedia: Wurlitzer electronic piano, Electrostatic pickup).
#  * Hammond B3: nine contacts close one by one (the key click), 2nd/3rd harmonic percussion, tonewheel leakage,
#    high drawbars folding back an octave (electricdruid.net "Hammond sound"; Sound On Sound "Synthesizing Hammond
#    Organ Effects"; Logic Vintage B3 manual).
#  * Music box: each comb tooth is a clamped-free cantilever - partials at 1 : 6.27 : 17.55, far from harmonic: the
#    glassy sparkle (Euler-Bernoulli beam roots); teeth are tuned with lead under the low ones.
#  * Celesta: steel bars (free-free modes 1 : 2.76 : 5.40) over wooden resonators that reinforce the fundamental.
#  * Toy piano: metal rods fixed at one end (cantilever modes) inside a small wooden box that knocks.
#  * Choir: male formants below middle C, female above (with the singer's formant), each singer's own timing.
#  * Accordion / harmonica: free reeds - accordion musette reeds beat at a steady few Hz; harmonica players shake the
#    sound with the throat and hands (level more than pitch).
#  * Steelpan / handpan: each note area tuned to fundamental, octave and twelfth; handpans ring the body's air (Helmholtz).
# New sounds under new names (rhodes7, wurli7 ...): beats made before keep their old sounds and re-play exactly.

def _cant(f, t, amps, decays, ratios=(1.0, 6.27, 17.55, 34.39), lead=0.0):
    """A clamped-free bar (tine, reed, comb tooth, toy-piano rod): its bending modes. 'lead' = tuning mass at the tip,
    which pulls the fundamental down more than the overtones (the overtones sit further up)."""
    y = np.zeros_like(t)
    for i, (r, a, d) in enumerate(zip(ratios, amps, decays)):
        r_ = r * (1 + lead * 0.35) if i else r
        if a and f * r_ < SR / 2.3:
            y += a * np.sin(2 * np.pi * f * r_ * t + 0.7 * i) * np.exp(-t / max(d, 1e-3))
    return y

def rhodes7(m, vel=0.8, voicing=0.35, bell=1.0, dur=4.5, trem=0.0):
    """Rhodes Mark I, modelled: tine displacement (fundamental + its fast-dying cantilever overtone - the 'ding'),
    the tone bar's slight beat, then a MAGNETIC PICKUP: flux falls off with distance, the output is its change in time.
    A tine swinging further (harder hit, lower note) reaches the bent part of that curve - bark, by physics, not by EQ."""
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    ks = 2 ** ((60 - m) / 18)                                                   # low tines ring longer
    amp = (0.2 + 0.62 * vel ** 1.6) * min(1.1, 0.85 + 0.12 * ks)              # tine swing (in pickup widths)
    env = (0.42 * np.exp(-t / (0.45 * ks)) + 0.58 * np.exp(-t / (3.2 * ks)))   # fast settle, then long ring
    tine = env * (np.sin(2 * np.pi * f * t) + 0.02 * np.sin(2 * np.pi * f * 1.0006 * t + 0.4))   # tone-bar beat
    hard = 0.3 + 0.7 * vel                                                      # neoprene tip: soft blows hide the ding
    tine += _cant(f, t, (0, 0.09 * bell * hard ** 2, 0.02 * bell * hard ** 3, 0), (0, 0.05, 0.012, 0), ratios=(1.0, 7.1, 19.5, 34.4))
    x = amp * tine * (1 - np.exp(-t / 0.0012))
    flux = 1.0 / (1.0 + (x - voicing) ** 2)                                     # pickup: tine offset by the voicing
    y = np.gradient(flux) * SR / (2 * np.pi * f)                                # voltage = change of flux (pitch-neutral)
    th = int(0.007 * SR)
    y[:th] += _lp(rng.standard_normal(th), 1200) * np.exp(-np.arange(th) / (0.0015 * SR)) * 0.05 * vel   # hammer
    y = _lp(_hp(y, 35), 5200 + 2600 * vel)                                      # pickup coil + preamp
    y = np.tanh(y * (0.9 + 0.5 * vel)) / (0.9 + 0.5 * vel)
    if trem:                                                                    # suitcase stereo vibrato (a pan)
        tr = 0.5 + 0.5 * np.sin(2 * np.pi * 4.8 * t)
        return np.stack([y * (1 - trem + trem * 2 * tr), y * (1 - trem + trem * 2 * (1 - tr))], 1)
    return _stereo(y, 7.0, 0.18)

def wurli7(m, vel=0.8, dur=3.2, trem=0.12):
    """Wurlitzer 200A, modelled: a felt hammer strikes a steel reed (cantilever: fundamental + a quick 6.3x ping);
    the reed swings between the teeth of a charged comb - an electrostatic pickup whose output is the change of a
    capacitance that grows sharply as the gap closes. Loud notes go nasal and growly; then the amp's tremolo."""
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    ks = 2 ** ((60 - m) / 20)
    x = _cant(f, t, (1.0, 0.05 * (0.4 + vel), 0, 0), (1.5 * ks, 0.03, 1, 1)) * (1 - np.exp(-t / 0.0009))
    g = 0.22 + 0.5 * vel ** 1.2                                                 # how close the reed comes to the comb
    cap = 1.0 / (1.0 - g * np.clip(x, -1.0, 1.0))
    y = np.gradient(cap) * SR / (2 * np.pi * f)
    tk = int(0.004 * SR)
    y[:tk] += rng.standard_normal(tk) * np.linspace(1, 0, tk) * 0.04 * vel
    y = _body(_lp(_hp(y, 90), 4800 + 1200 * vel), [(1000, 1.2, 0.25)])       # the 200A's small speakers
    y = np.tanh(y * 1.3) / 1.3
    tr = 1 + trem * np.sin(2 * np.pi * 5.8 * t)
    return np.stack([y * tr, y * (2 - tr)], 1)

def organ7(m, bars=(8, 8, 8, 0, 0, 0, 0, 0, 0), perc=3, fast=True, drive=1.3, dur=3.0, vel=0.8):
    """Hammond B3, modelled: nine tonewheels (not quite pure sines), drawbars at 2 dB a step, the top wheels
    folding back an octave, leakage from the other wheels, NINE contacts that close a few ms apart (each one switching
    its sine in = the key click), single-trigger percussion on the 2nd or 3rd harmonic (which takes the 1' bar away),
    tube push, then the Leslie."""
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    ratios = [0.5, 1.5, 1, 2, 3, 4, 5, 6, 8]
    bars = list(bars)
    if perc:
        bars[8] = 0                                                             # B3: percussion steals the 1' drawbar
    y = np.zeros(n)
    for i, (r, b) in enumerate(zip(ratios, bars)):
        fr = f * r
        while fr > 5900:                                                        # the wheels stop at ~5.9 kHz: foldback
            fr /= 2
        lvl = (10 ** ((b - 8) * 2 / 20) * (b / 8) ** 0.3) if b else 0.0
        on = int(rng.uniform(0.0005, 0.0065) * SR) if lvl else 0                # this bar's contact closes now
        ph = rng.uniform(0, 6.28)
        w = np.sin(2 * np.pi * fr * t + ph) + 0.02 * np.sin(4 * np.pi * fr * t + ph)   # a wheel's tooth shape
        sw = np.zeros(n); sw[on:] = 1.0
        if lvl and on > 8:                                                      # contact bounce: a few ms of chatter
            b_ = int(0.0012 * SR)
            sw[on:on + b_] = (rng.random(b_) > 0.35).astype(float)
        y += lvl * w * sw
        y += 0.0025 * np.sin(2 * np.pi * fr * 2 * t + ph)                       # leakage from the neighbour wheels
    if perc:
        y += 0.5 * np.sin(2 * np.pi * f * perc * t) * np.exp(-t / 0.2) * np.clip(t / 0.002, 0, 1)
    y += 0.0015 * rng.standard_normal(n) * np.exp(-t / 0.004)                   # contact scratch
    e = env_adsr(n, 0.002, 1, 1, dur - 0.15, 0.04)
    y = (np.tanh((y + 0.06) * drive * 0.55 * (0.8 + 0.4 * vel)) - np.tanh(0.06 * drive * 0.55)) * e   # tube (asymmetric)
    return _leslie(_hp(y, 30), t, 6.8, 5.9) if fast else _leslie(_hp(y, 30), t, 0.83, 0.68)

def music_box7(m, vel=0.8, dur=3.0):
    """Music box: a pin lifts a comb tooth and lets it slip off. The tooth is a clamped-free cantilever - partials at
    1 : 6.27 : 17.55 (the low teeth carry lead, which spreads them further); higher modes die first. Two teeth per note
    a hair apart (real combs double the notes), and the box and the table under it ring along."""
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    low = float(np.clip((84 - m) / 24, 0, 1))
    ks = 2 ** ((72 - m) / 20)
    amps, decs = (1.0, 0.32 + 0.1 * vel, 0.07, 0.015), (1.3 * ks, 0.22 * ks, 0.05, 0.015)
    y = _cant(f, t, amps, decs, lead=low) + 0.55 * _cant(f * 2 ** (2.5 / 1200), t, amps, decs, lead=low)
    y *= (1 - np.exp(-t / 0.0006))
    pk = int(0.002 * SR)
    y[:pk] += _hp(rng.standard_normal(pk), 4000) * np.linspace(1, 0, pk) * 0.08   # the pin slipping off
    y = _body(_hp(y, 180), [(420, 3.0, 0.35), (1250, 4.0, 0.2), (2900, 5.0, 0.08)])   # wooden box + table
    return _wide(_lp(y, 12000), 13.0, 0.35)

def celesta7(m, vel=0.8, dur=2.8):
    """Celesta: felt hammers on steel bars (free-free modes 1 : 2.76 : 5.40) each over a wooden resonator tuned to the
    bar - the resonator adds a soft bloom on the fundamental; a light action knock."""
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    ks = 2 ** ((72 - m) / 22)
    bar = _modes(f, t, [(1, 1.0, 1.1 * ks, 0), (2.756, 0.10 * (0.5 + vel), 0.22 * ks, 1.0), (5.404, 0.035 * vel, 0.07, 2.0)])
    res = _modes(f, t, [(1, 0.35, 0.6 * ks, 0.5)]) * (1 - np.exp(-t / 0.012))  # resonator answering the bar
    y = (bar + res) * (1 - np.exp(-t / 0.0014)) + _thump(n, 6, 700, 0.03 * vel)
    return _wide(_hp(_lp(y, 9500), 140), 11.0, 0.3)

def toy_piano7(m, vel=0.8, dur=2.0):
    """Toy piano: a hammer hits a metal rod fixed at one end (cantilever modes - a bright, slightly bent overtone)
    in a little wooden case that knocks with every note; tuned only roughly, like the real ones."""
    f = hz(m) * 2 ** (rng.uniform(-4, 4) / 1200); n = int(dur * SR); t = np.arange(n) / SR
    ks = 2 ** ((72 - m) / 22)
    y = _cant(f, t, (1.0, 0.28 * (0.5 + vel), 0.05, 0), (0.9 * ks, 0.12, 0.03, 1)) * (1 - np.exp(-t / 0.0008))
    knock = _body(_thump(n, 12, 1800, 0.14 * vel), [(330, 4, 1.2), (780, 5, 0.6)])
    return _wide(_hp(_body(y, [(600, 3, 0.3)]) + knock, 160), 6.0, 0.2)

FORM_M = {'aah': [(700, 80, 1.0), (1100, 90, 0.5), (2450, 110, 0.18), (2900, 200, 0.22), (3300, 140, 0.05)],   # + singer's formant
          'ooh': [(330, 50, 1.0), (750, 60, 0.3), (2400, 150, 0.06), (2900, 220, 0.12), (3300, 180, 0.03)]}
FORM_F = {'aah': [(850, 90, 1.0), (1220, 100, 0.5), (2800, 130, 0.12), (3500, 150, 0.06), (4950, 160, 0.02)],
          'ooh': [(380, 60, 1.0), (800, 70, 0.22), (2700, 180, 0.04), (3500, 200, 0.03), (4950, 220, 0.01)]}

def choir7(m, vowel='aah', dur=3.8, singers=12, vel=0.8):
    """A choir section: men below middle C, women above (their own vowel shapes; the men carry the singer's formant
    near 3 kHz); each singer slightly off in pitch and time, with their own vibrato that arrives after the note
    settles, a little jitter and shimmer, breath at the start that fades as the voice takes over."""
    from scipy.signal import lfilter
    f0 = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    form = (FORM_M if m < 60 else FORM_F)[vowel]
    L = np.zeros(n); R = np.zeros(n)
    for s_ in range(singers):
        det = 2 ** (rng.normal(0, 0.07) / 12)
        scoop = 2 ** ((-0.25 * np.exp(-t / rng.uniform(0.05, 0.12))) / 12)     # a voice lands into its note
        wander = np.cumsum(rng.standard_normal(n // 256 + 2)) * 0.0006
        wander = np.interp(np.arange(n), np.arange(len(wander)) * 256, wander)
        vr = rng.uniform(4.8, 6.2); vd = rng.uniform(0.005, 0.012) * np.clip((t - rng.uniform(0.3, 0.6)) / 0.5, 0, 1)
        inst = f0 * det * scoop * (1 + wander + vd * np.sin(2 * np.pi * vr * t + rng.uniform(0, 6.28)))
        ph = 2 * np.pi * np.cumsum(inst) / SR
        shim = 1 + 0.03 * np.interp(np.arange(n), np.arange(n // 512 + 2) * 512, rng.standard_normal(n // 512 + 2))
        y = np.zeros(n); k = 1
        while f0 * k < 7500:
            fk = f0 * k
            a = sum(g * np.exp(-0.5 * ((fk - F) / B) ** 2) for F, B, g in form) / (1 + (fk / 3500) ** 2) / k ** 0.3
            y += a * np.sin(k * ph + rng.uniform(0, 6.28)); k += 1
        nz = rng.standard_normal(n); br = np.zeros(n)
        for F, B, g in form[:2]:
            w = 2 * np.pi * F / SR; al = np.sin(w) * B / F
            br += g * lfilter([al, 0, -al], [1 + al, -2 * np.cos(w), 1 - al], nz)
        y = y * shim + br * (0.006 + 0.02 * np.exp(-t / 0.15))
        start = int(rng.uniform(0, 0.05) * SR)
        y = np.concatenate([np.zeros(start), y[:n - start]])
        pan = (s_ + 0.5) / singers
        L += y * np.cos(pan * np.pi / 2); R += y * np.sin(pan * np.pi / 2)
    e = env_adsr(n, 0.22, 1, 1, dur - 0.6, 0.45)
    return np.stack([L, R], 1) / singers * e[:, None]

# the mouth as a real one: resonances (Hz, width) with slopes, not separate narrow windows. A window lets nothing through between two
# formants, so a woman's "aah" lost the very note she sang. Section averages for sung vowels; a singer opens the jaw to keep the first
# resonance at or above the note.
MOUTH = {"m": {"aah": [(700, 110), (1100, 120), (2500, 170), (2900, 200), (3400, 250)], "ooh": [(340, 80), (760, 100), (2350, 180), (2850, 220), (3400, 260)]},
         "f": {"aah": [(840, 120), (1230, 130), (2800, 190), (3500, 240), (4500, 320)], "ooh": [(400, 90), (860, 110), (2650, 200), (3500, 260), (4500, 320)]}}

def _mouth(fk, form, f0):
    g = 1.0
    for i, (F, B) in enumerate(form):
        F = max(F, f0 * 1.03) if i == 0 else F
        g = g * F * F / np.sqrt((F * F - fk * fk) ** 2 + (B * fk) ** 2)
    return g

def choir41(m, vowel="aah", dur=3.8, singers=14):
    """A choir section sung through a whole mouth: soft vocal folds (their overtones fall steadily) into resonances with slopes, so the
    note itself is always there and the vowel colours it. Every singer has an own tuning, start, vibrato and a slightly other mouth."""
    from scipy.signal import lfilter
    f0 = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    form = MOUTH["m" if m < 58 else "f"][vowel]
    L = np.zeros(n); R = np.zeros(n)
    for s_ in range(singers):
        det = 2 ** (rng.normal(0, 0.06) / 12)
        scoop = 2 ** ((-0.2 * np.exp(-t / rng.uniform(0.05, 0.12))) / 12)
        wander = np.cumsum(rng.standard_normal(n // 256 + 2)) * 0.0004
        wander = np.interp(np.arange(n), np.arange(len(wander)) * 256, wander - wander.mean())
        vr = rng.uniform(4.9, 6.0); vd = rng.uniform(0.004, 0.009) * np.clip((t - rng.uniform(0.3, 0.7)) / 0.6, 0, 1)
        ph = 2 * np.pi * np.cumsum(f0 * det * scoop * (1 + wander + vd * np.sin(2 * np.pi * vr * t + rng.uniform(0, 6.28)))) / SR
        own = [(F * rng.uniform(0.95, 1.05), B) for F, B in form]
        y = np.zeros(n); k = 1
        while f0 * k < 7500:
            y += _mouth(f0 * k, own, f0) / k ** 1.45 * np.sin(k * ph + rng.uniform(0, 6.28)); k += 1
        y /= np.sqrt(np.mean(y ** 2)) + 1e-9
        nz = rng.standard_normal(n); br = np.zeros(n)
        for F, B in form[:3]:                                                 # breath through the same mouth
            w = 2 * np.pi * F / SR; al = np.sin(w) * 2 * B / F
            br += lfilter([al, 0, -al], [1 + al, -2 * np.cos(w), 1 - al], nz)
        y = y * (1 + 0.03 * np.interp(np.arange(n), np.arange(n // 512 + 2) * 512, rng.standard_normal(n // 512 + 2))) + br * (0.05 + 0.10 * np.exp(-t / 0.15))
        start = int(rng.uniform(0, 0.05) * SR)
        y = np.concatenate([np.zeros(start), y[:n - start]])
        pan = (s_ + 0.5) / singers
        L += y * np.cos(pan * np.pi / 2); R += y * np.sin(pan * np.pi / 2)
    return np.stack([L, R], 1) / singers * env_adsr(n, 0.2, 1, 1, dur - 0.6, 0.45)[:, None]

def accordion7(m, vel=0.8, dur=4.0):
    """Accordion, musette: three free reeds per note - one in tune, one under, one over - beating at a steady ~3.5 Hz
    (the 'wet' tuning keeps the beat rate even up the keyboard); each reed speaks a little flat and late as the
    bellows pressure builds; the reed block's chambers colour it."""
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    y = np.zeros(n)
    for i, beat in enumerate((-3.5, 0.0, 3.4)):
        ff = (f + beat) * (1 - 0.004 * np.exp(-t / 0.05))
        dl = int(rng.uniform(0, 0.012) * SR)
        r_ = _bl(ff.mean(), n, lambda k, fk, idx: (_saw_w(k) * 0.55 + _sq_w(k) * 0.55) / (1 + (fk / 2600) ** 2), 8500, phase=1.3 * i)
        y += np.concatenate([np.zeros(dl), r_[:n - dl]])
    press = np.clip(t / 0.05, 0, 1) ** 1.5 * (1 + 0.03 * np.sin(2 * np.pi * 0.5 * t))
    y = _body(y / 3, [(480, 2.0, 0.35), (1350, 3.0, 0.22), (2700, 4, 0.08)]) * press
    y += _breath(n, 900, 1.5, 0.006)
    y *= env_adsr(n, 0.01, 1, 1, dur - 0.25, 0.12)
    return _wide(_hp(y, 80), 8.0, 0.25)

def harmonica7(m, vel=0.8, dur=3.6):
    """Harmonica: a brass free reed in a comb, the player's mouth and cupped hands as the resonator - a bright, reedy
    tone that leans up into the note, breath around it, and a hand/throat tremolo that moves the level more than the pitch."""
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    lean = 1 - 0.012 * np.exp(-t / 0.06)
    vib_on = np.clip((t - 0.35) / 0.5, 0, 1)
    pitch = lean * (1 + 0.002 * np.sin(2 * np.pi * 5.0 * t) * vib_on)
    y = _bl(f, n, lambda k, fk, idx: (_saw_w(k) * 0.7 + _sq_w(k) * 0.4) / (1 + (fk / 2400) ** 2), 7500, detune_lfo=pitch)
    hands = 1 + 0.22 * np.sin(2 * np.pi * 5.0 * t) * vib_on                    # level tremolo (hands / throat)
    y = _body(y, [(750 + 300 * vib_on.mean(), 2.5, 0.5), (1900, 3, 0.3)]) * hands
    y += _breath(n, 2200, 1.2, 0.02) * (0.5 + 0.5 * np.exp(-t / 0.2))
    y *= env_adsr(n, 0.025, 1, 1, dur - 0.2, 0.12)
    return _wide(_hp(y, 140), 6.0, 0.15)

def steel_drum7(m, vel=0.8, dur=2.4):
    """Steelpan: a rubber-tipped stick on a hammered note area tuned to fundamental, octave and twelfth; the pitch
    settles down a hair after the hit; the neighbouring octave note rings in sympathy; the pan skirt adds body."""
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    drop = 2 ** ((0.12 * np.exp(-t / 0.025)) / 12)
    ph = 2 * np.pi * f * np.cumsum(drop) / SR
    y = (np.sin(ph) * np.exp(-t / 1.0) + 0.5 * np.sin(2 * ph + 0.5) * np.exp(-t / 0.7)
         + 0.22 * np.sin(3 * ph + 1.1) * np.exp(-t / 0.4) + 0.05 * np.sin(4.01 * ph) * np.exp(-t / 0.15))
    y += 0.06 * np.sin(2 * np.pi * f * 2 * 1.002 * t) * (1 - np.exp(-t / 0.08)) * np.exp(-t / 1.2)   # sympathetic note
    y *= (1 - np.exp(-t / 0.0015))
    y += _body(_thump(n, 5, 900, 0.05 * vel), [(240, 3, 0.6)])                  # stick + skirt
    return _wide(_hp(y, 110), 10.0, 0.3)

def hang_drum7(m, vel=0.8, dur=3.8):
    """Handpan: a hand on a tone field tuned fundamental / octave / twelfth, the fields coupled so the overtones swell
    and beat slowly, and the shell's air (its Helmholtz resonance) breathing underneath."""
    f = hz(m); n = int(dur * SR); t = np.arange(n) / SR
    y = _modes(f, t, [(1, 1.0, 1.8, 0), (2.0, 0.4, 1.1, 0.7), (3.0, 0.16, 0.7, 1.4)])
    y += 0.12 * np.sin(2 * np.pi * f * 2.004 * t + 2.0) * (1 - np.exp(-t / 0.15)) * np.exp(-t / 1.4)   # coupled field
    y *= (1 - np.exp(-t / 0.005))
    y += 0.18 * np.sin(2 * np.pi * 92.0 * t) * np.exp(-t / 0.35) * (1 - np.exp(-t / 0.01))   # the shell's air
    y += _lp(_thump(n, 10, 500, 0.06 * vel), 800)
    return _wide(_hp(_lp(y, 6500), 60), 15.0, 0.4)

INSTR_V7 = {   # name: (voice, layer velocities, note range)
    "rhodes7": (lambda m, v: rhodes7(m, v), (0.4, 0.75, 1.0), range(36, 89, 2)),
    "rhodes7_soft": (lambda m, v: rhodes7(m, v * 0.8, voicing=0.25, bell=0.5), (0.45, 0.85), range(36, 89, 3)),
    "rhodes7_bell": (lambda m, v: rhodes7(m, v, voicing=0.55, bell=2.2), (0.45, 0.9), range(36, 89, 3)),
    "rhodes7_trem": (lambda m, v: rhodes7(m, v, voicing=0.32, bell=1.0, trem=0.35), (0.45, 0.9), range(36, 89, 3)),
    "wurli7": (lambda m, v: wurli7(m, v), (0.45, 0.9), range(36, 89, 2)),
    "organ7": (lambda m, v: organ7(m, (8, 8, 8, 0, 0, 0, 0, 0, 0), 3, True, 1.2 + 0.6 * v, vel=v), (0.8,), range(36, 89, 3)),
    "organ7_soft": (lambda m, v: organ7(m, (0, 0, 8, 6, 0, 0, 0, 0, 0), 0, False, 0.9, vel=v), (0.8,), range(36, 89, 3)),
    "music_box7": (lambda m, v: music_box7(m, v), (0.7,), range(60, 99, 2)),
    "celesta7": (lambda m, v: celesta7(m, v), (0.5, 0.9), range(55, 99, 2)),
    "toy_piano7": (lambda m, v: toy_piano7(m, v), (0.5, 0.9), range(55, 96, 3)),
    "choir7_aah": (lambda m, v: choir7(m, 'aah'), (0.8,), range(45, 82, 3)),
    "choir7_ooh": (lambda m, v: choir7(m, 'ooh'), (0.8,), range(45, 82, 3)),
    "accordion7": (lambda m, v: accordion7(m, v), (0.8,), range(45, 86, 3)),
    "harmonica7": (lambda m, v: harmonica7(m, v), (0.8,), range(55, 89, 3)),
    "steel_drum7": (lambda m, v: steel_drum7(m, v), (0.5, 0.9), range(52, 89, 3)),
    "hang_drum7": (lambda m, v: hang_drum7(m, v), (0.6,), range(45, 83, 3)),
    "choir41_aah": (lambda m, v: choir41(m, 'aah'), (0.8,), range(45, 82, 3)),   # (25 Dec; last, so the voices before them are drawn as they always were)
    "choir41_ooh": (lambda m, v: choir41(m, 'ooh'), (0.8,), range(45, 82, 3)),
}


V2_LAYERS = {"choir2_aah": (0.8,), "choir2_ooh": (0.8,), "organ_tonewheel_soft": (0.8,), "synth2_pad": (0.8,)}
RANGE = {'choir_aah': range(45, 81, 3), 'choir_ooh': range(45, 81, 3)}   # A2..G#5 - singable
# the old sounds a v2 voice replaced (tidy_studio.REPLACED lists the same) - never built any more; only the supersaws
# of INSTR are still played
REPLACED_BY_V2 = {"epiano_classic", "epiano_soft", "epiano_bell", "wurli", "organ_gospel", "organ_full", "organ_soft",
                  "choir_aah", "choir_ooh"}

def _finish(x, pk):
    x = x / pk * 10 ** (-1 / 20)                       # one gain per instrument: notes keep their natural balance
    f = int(0.01 * SR)
    x[-f:] *= np.linspace(1, 0, f)[:, None]
    x[:44] *= np.linspace(0, 1, 44)[:, None]           # 1 ms fade-in: no click at the start
    return x


def build(out_dir: str, only_missing: bool = True) -> int:
    """Render every studio-built melodic sound that is not on disk yet. Returns the number of files written."""
    made = 0
    for name, fn in INSTR.items():
        if name in REPLACED_BY_V2:   # 19 Dec: the old keys / organs / choirs - the v2 sounds replaced them. A fresh install
            continue                 # built them anyway, and Health then called them 'unused items' on day one
        notes = list(RANGE.get(name, range(36, 85, 3)))     # C2..C6 every 3 semitones (choir: singable range)
        paths = [os.path.join(out_dir, name, f"{name}_{nn(m)}.wav") for m in notes]
        if only_missing and all(os.path.exists(p) for p in paths):
            continue
        xs = [fn(m) for m in notes]
        pk = max(float(np.abs(x).max()) for x in xs) + 1e-9
        for p, x in zip(paths, xs):
            save(_finish(x, pk), p)
            made += 1
    for name, fn in INSTR_V2.items():
        notes = list(RANGE.get(name.replace("choir2_", "choir_"), range(36, 85, 3)))
        layers = V2_LAYERS.get(name, (0.45, 0.9))
        paths = [(m, v, os.path.join(out_dir, name, f"{name}_{nn(m)}" + (f"_vl{i + 1}" if len(layers) > 1 else "") + ".wav"))
                 for m in notes for i, v in enumerate(layers)]
        if only_missing and all(os.path.exists(p) for _, _, p in paths):
            continue
        xs = [fn(m, v) for m, v, _ in paths]
        pk = max(float(np.abs(x).max()) for x in xs) + 1e-9
        for (_, _, p), x in zip(paths, xs):
            save(_finish(x, pk), p)
            made += 1
    for name, (fn, layers, notes) in list(INSTR_V3.items()) + list(INSTR_V7.items()):   # v3 (19 Dec) + v7 (22 Dec) models
        paths = [(m, v, os.path.join(out_dir, name, f"{name}_{nn(m)}" + (f"_vl{i + 1}" if len(layers) > 1 else "") + ".flac"))
                 for m in notes for i, v in enumerate(layers)]
        if only_missing and all(os.path.exists(p) for _, _, p in paths):
            continue
        xs = [fn(m, v) for m, v, _ in paths]
        pk = max(float(np.abs(x).max()) for x in xs) + 1e-9
        for (_, _, p), x in zip(paths, xs):
            save(_finish(x, pk), p)
            made += 1
    tex = os.path.join(out_dir, "texture")
    if not (only_missing and os.path.exists(os.path.join(tex, "vinyl_crackle_loop.wav"))):
        n = 10 * SR
        f = int(0.05 * SR)
        hiss = np.convolve(rng.standard_normal(n), [0.5, 0.3, 0.2], "same") * 0.02
        crack = np.zeros(n)
        for i in rng.choice(n - 200, 260, replace=False):
            L_ = int(rng.integers(20, 140))
            crack[i:i + L_] += rng.standard_normal(L_) * np.exp(-np.arange(L_) / 15) * rng.uniform(0.05, 0.6)
        vin = hiss * 0.5 + crack + 0.004 * np.sin(2 * np.pi * 50 * np.arange(n) / SR)
        vin = np.stack([vin, np.roll(vin, 37)], 1)
        vin /= np.abs(vin).max() / 0.5
        vin[:f] *= np.linspace(0, 1, f)[:, None]
        vin[-f:] *= np.linspace(1, 0, f)[:, None]
        save(vin, os.path.join(tex, "vinyl_crackle_loop.wav"))
        tape = np.convolve(rng.standard_normal(n), np.ones(4) / 4, "same")
        tape = np.stack([tape, np.roll(tape, 101)], 1)
        tape /= np.abs(tape).max() / 0.3
        tape[:f] *= np.linspace(0, 1, f)[:, None]
        tape[-f:] *= np.linspace(1, 0, f)[:, None]
        save(tape, os.path.join(tex, "tape_hiss_loop.wav"))
        made += 2
    return made


if __name__ == "__main__":
    import sys
    here = os.path.dirname(os.path.abspath(__file__))
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "samples", "studio_built")
    print(f"built {build(out)} new sounds in {out}")
