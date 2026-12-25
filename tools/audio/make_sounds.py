"""Synthesises every sound in the game. No samples, nothing to license.

    python make_sounds.py <project>/assets/audio [name ...]

Guns are layered like a real recording: supersonic crack, muzzle blast, low thump,
action noise, then echoes coming back off the canyon walls. AudioManager picks files
up by cue name, so replacing one is just dropping in another .wav.
"""
import sys
import wave
from pathlib import Path

import numpy as np

RATE = 32000
OUT = Path(sys.argv[1])
ONLY = set(sys.argv[2:])
SOUNDS = {}


def sound(name):
    def register(fn):
        SOUNDS[name] = fn
        return fn
    return register


def seconds(n):
    return np.arange(int(RATE * n)) / RATE


def band(x, low=0.0, high=1e9, soft=0.35):
    """Zero-phase band filter with gentle log-frequency skirts."""
    spectrum = np.fft.rfft(x)
    f = np.maximum(np.fft.rfftfreq(len(x), 1 / RATE), 1.0)
    gain = 1 / (1 + (low / f) ** (2 / soft)) if low > 0 else 1.0
    gain = gain / (1 + (f / high) ** (2 / soft))
    return np.fft.irfft(spectrum * gain, len(x))


def noise(n, seed):
    return np.random.default_rng(seed).standard_normal(int(RATE * n))


def decay(t, tau, attack=0.0008):
    return np.exp(-t / tau) * np.minimum(1, t / attack)


def sweep(t, start, end, tau):
    f = end + (start - end) * np.exp(-t / tau)
    return np.sin(2 * np.pi * np.cumsum(f) / RATE)


def put(base, x, at, gain=1.0):
    i = int(at * RATE)
    n = min(len(x), len(base) - i)
    if n > 0:
        base[i:i + n] += x[:n] * gain
    return base


def echo(x, taps, high=1400):
    out = x.copy()
    wet = band(x, 60, high)
    for at, gain in taps:
        put(out, wet, at, gain)
    return out


def drive(x, amount):
    return np.tanh(x * amount) / np.tanh(amount)


def finish(x, peak=0.92, fade=0.02):
    x = x - np.mean(x)
    n = int(fade * RATE)
    x[-n:] *= np.linspace(1, 0, n)
    return x / (np.max(np.abs(x)) + 1e-9) * peak


def click(freq, tau, seed, tone=0.5):
    t = seconds(tau * 8)
    return band(noise(tau * 8, seed)[:len(t)], freq * 0.6, freq * 2.2) * decay(t, tau, 0.0003) + tone * np.sin(2 * np.pi * freq * 0.7 * t) * decay(t, tau * 0.7, 0.0003)


# ----------------------------------------------------------------------- guns --
# name: calibre weight 0..1, brightness Hz, blast seconds, tail seconds, action click Hz (0 = manual)
GUNS = {
    "pistol_scav": (0.22, 5200, 0.030, 0.20, 2600), "pistol_warden": (0.36, 3900, 0.038, 0.26, 2100),
    "pistol_talon": (0.58, 3600, 0.052, 0.38, 1800), "pistol_crest": (0.62, 4300, 0.055, 0.45, 0),
    "pistol_dart": (0.20, 5600, 0.026, 0.16, 2900),
    "smg_swarm": (0.24, 4700, 0.028, 0.16, 2700), "smg_needler": (0.34, 3700, 0.034, 0.18, 2200),
    "smg_hornet": (0.26, 6200, 0.024, 0.16, 3300),
    "rifle_ranger": (0.46, 5600, 0.040, 0.36, 2500), "rifle_ridgeback": (0.60, 4100, 0.050, 0.42, 1700),
    "rifle_apex": (0.42, 5900, 0.036, 0.32, 2800), "rifle_bulwark": (0.44, 6300, 0.034, 0.32, 3000),
    "rifle_aviary": (0.45, 5300, 0.040, 0.36, 2300), "rifle_tricera": (0.72, 4400, 0.060, 0.58, 1600),
    "sniper_longneck": (0.92, 4200, 0.085, 0.95, 0), "sniper_skimmer": (0.66, 5000, 0.055, 0.70, 0),
    "sniper_horizon": (0.76, 4600, 0.062, 0.70, 1700), "sniper_quetzal": (1.0, 3300, 0.110, 1.15, 1300),
    "shotgun_maw": (0.80, 3000, 0.080, 0.50, 0), "shotgun_fang": (0.95, 2600, 0.095, 0.60, 0),
    "shotgun_stampede": (0.76, 3200, 0.072, 0.44, 1700),
    "lmg_thunder": (0.52, 4900, 0.042, 0.34, 1900), "lmg_brachio": (0.68, 3900, 0.054, 0.42, 1500),
}


def gun(name, weight, bright, blast, tail, action):
    def build():
        seed = sum(map(ord, name))
        t = seconds(0.18 + tail * 1.5)
        n = len(t) / RATE
        crack = band(noise(n, seed)[:len(t)], 1800, bright * 2.2) * decay(t, 0.0045 + 0.004 * weight, 0.0002)
        blow = band(noise(n, seed + 1)[:len(t)], 140, bright * 0.55) * decay(t, blast)
        thump = sweep(t, 190 - 70 * weight, 58 - 20 * weight, 0.03) * decay(t, 0.05 + 0.09 * weight, 0.0015)
        x = drive(1.5 * crack + 2.6 * blow + (0.7 + 1.5 * weight) * thump, 2.4)
        rumble = band(noise(n, seed + 2)[:len(t)], 70, 900 - 300 * weight) * decay(t, tail * 0.45, 0.02)
        x = x + rumble * (0.30 + 0.35 * weight)
        if action:
            put(x, click(action, 0.007, seed + 3), 0.045 + 0.02 * weight, 0.16)
        return echo(x, [(0.085, 0.22 * weight + 0.04), (0.190, 0.16 * weight + 0.02), (0.33, 0.11 * weight)])
    return build


def suppressed(name, weight, action):
    def build():
        seed = sum(map(ord, name))
        t = seconds(0.26)
        puff = band(noise(0.26, seed)[:len(t)], 220, 1900) * decay(t, 0.030, 0.002)
        thump = sweep(t, 150, 62, 0.02) * decay(t, 0.05, 0.002)
        x = drive(1.6 * puff + (0.5 + weight) * thump, 1.4)
        return put(x, click(action, 0.008, seed + 3), 0.030, 0.42)
    return build


for _name, _spec in GUNS.items():
    SOUNDS["weapon.fire." + _name] = gun(_name, *_spec)
SOUNDS["weapon.fire.pistol_hush"] = suppressed("pistol_hush", 0.3, 2300)
SOUNDS["weapon.fire.smg_gecko"] = suppressed("smg_gecko", 0.4, 1900)


@sound("weapon.fire.melee_claws")
def claws():
    t = seconds(0.24)
    env = np.exp(-((t - 0.07) / 0.035) ** 2)
    x = band(noise(0.24, 5)[:len(t)], 900, 5200) * env
    return x + 0.5 * band(noise(0.24, 6)[:len(t)], 2500, 9000) * np.exp(-((t - 0.10) / 0.02) ** 2)


@sound("weapon.dryfire")
def dryfire():
    x = np.zeros(int(RATE * 0.12))
    put(x, click(2400, 0.004, 1), 0.0)
    return put(x, click(3300, 0.003, 2), 0.035, 0.5)


@sound("weapon.reload")
def reload_out():
    x = np.zeros(int(RATE * 0.5))
    put(x, click(1500, 0.010, 11), 0.0, 0.6)
    slide = band(noise(0.16, 12), 700, 3800)
    put(x, slide * np.hanning(len(slide)), 0.05, 0.10)
    return put(x, click(820, 0.018, 13), 0.24, 0.9)


@sound("weapon.reload_done")
def reload_done():
    x = np.zeros(int(RATE * 0.42))
    put(x, click(900, 0.014, 14), 0.0, 0.9)
    put(x, click(2100, 0.008, 15), 0.13, 0.7)
    return put(x, click(1300, 0.012, 16), 0.21, 1.0)


@sound("weapon.shell")
def shell():
    x = np.zeros(int(RATE * 0.22))
    put(x, click(1100, 0.010, 17), 0.0, 0.8)
    return put(x, click(1900, 0.007, 18), 0.06, 0.6)


@sound("weapon.switch")
def switch():
    x = np.zeros(int(RATE * 0.26))
    cloth = band(noise(0.16, 21), 500, 4200)
    put(x, cloth * np.hanning(len(cloth)), 0.0, 0.16)
    return put(x, click(1500, 0.008, 22), 0.10, 0.7)


# ----------------------------------------------------------------- characters --
def growl(length, start, end, rough, seed, breath=0.35):
    t = seconds(length)
    f = start + (end - start) * (t / length) ** 0.7
    wobble = 1 + rough * band(noise(length, seed)[:len(t)], 0, 38) * 5
    phase = 2 * np.pi * np.cumsum(f * wobble) / RATE
    voice = sum(np.sin(phase * k) / k ** 0.8 for k in (1, 2, 3, 4, 6))
    voice *= 0.65 + 0.35 * np.sign(np.sin(phase * 0.5))
    voice = band(voice, 60, 1900) + breath * band(noise(length, seed + 1)[:len(t)], 300, 3200)
    return drive(voice * np.minimum(1, t / (length * 0.12)) * np.clip((length - t) / (length * 0.45), 0, 1), 1.6)


@sound("character.death")
def death():
    return echo(growl(0.75, 240, 70, 0.10, 31, 0.5), [(0.12, 0.2), (0.26, 0.12)])


@sound("character.hurt")
def hurt():
    return growl(0.22, 260, 170, 0.12, 33, 0.6)


@sound("ability.use")
def ability():
    return echo(growl(0.95, 105, 62, 0.16, 35, 0.35), [(0.14, 0.3), (0.30, 0.2)])


def step(seed):
    def build():
        t = seconds(0.17)
        grit = band(noise(0.17, seed)[:len(t)], 700, 4200) * decay(t, 0.022, 0.004)
        return 1.0 * sweep(t, 125, 55, 0.02) * decay(t, 0.030, 0.002) + 0.5 * grit + 0.35 * np.roll(grit, 900)
    return build


for _i in range(4):
    SOUNDS[f"character.step{_i + 1}"] = step(41 + _i * 3)


@sound("hit.flesh")
def flesh():
    t = seconds(0.16)
    return band(noise(0.16, 51)[:len(t)], 150, 1500) * decay(t, 0.022) + 0.8 * sweep(t, 170, 70, 0.02) * decay(t, 0.03)


@sound("hit.marker")
def marker():
    t = seconds(0.09)
    return np.sin(2 * np.pi * 1850 * t) * decay(t, 0.012, 0.0005) + 0.3 * click(4200, 0.005, 52)[:len(t)].sum() * 0


@sound("hit.headshot")
def headshot():
    t = seconds(0.34)
    ring = sum(np.sin(2 * np.pi * f * t) * decay(t, tau, 0.0004) * g for f, tau, g in ((2350, .08, 1), (3910, .05, .6), (6120, .03, .4)))
    return put(ring, click(3100, 0.006, 53), 0, 0.9)


@sound("hit.world")
def world():
    t = seconds(0.18)
    return band(noise(0.18, 54)[:len(t)], 900, 6500) * decay(t, 0.016, 0.0003) + 0.25 * band(noise(0.18, 55)[:len(t)], 300, 1500) * decay(t, 0.05)


# ------------------------------------------------------------------ explosives --
def blast(length, weight, seed):
    t = seconds(length)
    x = band(noise(length, seed)[:len(t)], 40, 2600 - 900 * weight) * decay(t, 0.09 + 0.14 * weight, 0.001) * 2.6
    x += sweep(t, 120, 28, 0.09) * decay(t, 0.28 + 0.4 * weight, 0.002) * 2.4
    x = drive(x, 2.2) + band(noise(length, seed + 1)[:len(t)], 30, 420) * decay(t, length * 0.28, 0.05) * 0.9
    for k in range(int(14 * weight) + 8):
        put(x, click(700 + 220 * (k % 7), 0.010, seed + 5 + k), 0.18 + 0.05 * k + 0.02 * (k % 3), 0.05)
    return echo(x, [(0.16, 0.3), (0.34, 0.2), (0.62, 0.12)], 700)


@sound("grenade.explode")
def grenade():
    return blast(1.6, 0.45, 61)


@sound("bomb.explode")
def bomb():
    return blast(3.4, 1.0, 67)


@sound("bomb.beep")
def beep():
    t = seconds(0.12)
    return (np.sin(2 * np.pi * 1480 * t) + 0.35 * np.sin(2 * np.pi * 2960 * t)) * np.minimum(1, t / 0.003) * np.clip((0.09 - t) / 0.02, 0, 1)


def tones(notes, length, tau=0.22, spacing=0.11, timbre=(1, .4, .2, .1)):
    x = np.zeros(int(RATE * length))
    for i, f in enumerate(notes):
        t = seconds(length - i * spacing)
        put(x, sum(g * np.sin(2 * np.pi * f * (k + 1) * t) for k, g in enumerate(timbre)) * decay(t, tau, 0.005), i * spacing)
    return x


@sound("bomb.plant")
def plant():
    return put(tones([392, 392, 523], 0.7, 0.12, 0.13), click(900, 0.02, 71), 0.0, 1.2)


@sound("bomb.defused")
def defused():
    return tones([523, 659, 784, 1046], 1.1, 0.26, 0.10)


# ------------------------------------------------------------- stings and menus --
def drum(freq, length, seed):
    t = seconds(length)
    return sweep(t, freq * 2.1, freq, 0.025) * decay(t, length * 0.28, 0.001) + 0.25 * band(noise(length, seed)[:len(t)], 200, 2200) * decay(t, 0.02)


def horn(freq, length, swell=0.12):
    t = seconds(length)
    vib = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * t)
    phase = 2 * np.pi * np.cumsum(freq * vib) / RATE
    x = sum(np.sin(phase * k) * a for k, a in ((1, 1), (2, .7), (3, .5), (4, .28), (5, .15)))
    return x * np.minimum(1, t / swell) * np.clip((length - t) / (length * 0.5), 0, 1)


@sound("round.start")
def round_start():
    x = np.zeros(int(RATE * 1.7))
    for i, (at, f) in enumerate(((0, 72), (0.18, 72), (0.30, 96), (0.54, 64))):
        put(x, drum(f, 0.6, 81 + i), at, 1.0)
    put(x, horn(147, 1.0), 0.54, 0.32)
    return put(x, horn(220, 1.0), 0.54, 0.22)


@sound("round.win")
def round_win():
    x = np.zeros(int(RATE * 2.2))
    for at, f in ((0, 196), (0.22, 247), (0.44, 294), (0.66, 392)):
        put(x, horn(f, 1.3, 0.04), at, 0.4)
    put(x, drum(66, 0.9, 85), 0.0)
    return put(x, drum(66, 0.9, 86), 0.66, 1.2)


@sound("round.loss")
def round_loss():
    x = np.zeros(int(RATE * 2.0))
    for at, f in ((0, 196), (0.30, 175), (0.62, 131)):
        put(x, horn(f, 1.2, 0.06), at, 0.4)
    return put(x, drum(52, 1.0, 87), 0.62, 1.1)


@sound("match.win")
def match_win():
    x = np.zeros(int(RATE * 3.6))
    for at, f in ((0, 196), (0.2, 247), (0.4, 294), (0.7, 392), (0.7, 294), (0.7, 494), (1.3, 588)):
        put(x, horn(f, 2.2, 0.04), at, 0.3)
    for i in range(7):
        put(x, drum(70 - i, 0.8, 90 + i), i * 0.2 if i < 4 else 0.7 + (i - 4) * 0.3)
    return x


@sound("ui.hover")
def ui_hover():
    t = seconds(0.05)
    return np.sin(2 * np.pi * 1250 * t) * decay(t, 0.007, 0.001)


@sound("ui.click")
def ui_click():
    return put(np.zeros(int(RATE * 0.09)), click(1500, 0.007, 95), 0)


@sound("ui.buy")
def ui_buy():
    x = np.zeros(int(RATE * 0.35))
    put(x, click(1200, 0.012, 96), 0, 0.8)
    return put(x, click(2600, 0.02, 97, 1.5), 0.07, 0.7)


@sound("ui.error")
def ui_error():
    return tones([165, 156], 0.3, 0.07, 0.09, (1, .6, .5, .3))


@sound("ambience")
def ambience():
    """24 s seamless loop: wind in the canyon, insects, frogs and something large far away."""
    length = 24.0
    t = seconds(length)
    n = len(t)

    def looped(low, high, seed):
        return band(np.random.default_rng(seed).standard_normal(n), low, high)  # FFT noise is periodic already

    gust = 0.65 + 0.35 * np.sin(2 * np.pi * t * 2 / length + 1) * np.sin(2 * np.pi * t * 5 / length)
    x = looped(60, 420, 101) * gust * 0.9 + looped(1400, 4200, 102) * gust ** 2 * 0.10
    chirr = (0.5 + 0.5 * np.sin(2 * np.pi * 26 * t)) ** 3 * (0.5 + 0.5 * np.sin(2 * np.pi * t * 3 / length))
    x += looped(4300, 5600, 103) * chirr * 0.22
    rng = np.random.default_rng(104)
    for _ in range(16):
        f, at = rng.uniform(1500, 3000), rng.uniform(0.2, length - 1.2)
        tt = seconds(rng.uniform(0.10, 0.24))
        for k in range(rng.integers(2, 5)):
            put(x, np.sin(2 * np.pi * (f + 420 * np.sin(2 * np.pi * 14 * tt)) * tt) * np.hanning(len(tt)), at + k * 0.19, 0.05)
    for at, f in ((4.0, 82), (15.5, 64)):
        call = growl(2.6, f, f * 0.72, 0.03, int(f), 0.1)
        put(x, band(call, 40, 420), at, 0.32)
        put(x, band(call, 40, 300), at + 0.4, 0.16)
    return x


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    total = 0
    for name, build in SOUNDS.items():
        if ONLY and name not in ONLY:
            continue
        x = finish(build(), 0.6 if name == "ambience" else 0.92, 0.0005 if name == "ambience" else 0.02)
        path = OUT / (name + ".wav")
        with wave.open(str(path), "wb") as f:
            f.setnchannels(1)
            f.setsampwidth(2)
            f.setframerate(RATE)
            f.writeframes((x * 32767).astype("<i2").tobytes())
        total += path.stat().st_size
    print(f"{len(SOUNDS)} sounds, {total / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
