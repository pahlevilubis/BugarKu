"""Pengolahan suara Naya: embusan napas, bisikan, rasa dekat ke mikrofon, dan kekerasan yang sama.

Semua fungsi menerima dan mengembalikan float32 mono."""
import numpy as np
import parselmouth
import pyloudnorm as pyln
import pyworld as pw
import scipy.signal as ss
from parselmouth.praat import call
from pedalboard import Compressor, HighpassFilter, HighShelfFilter, LowShelfFilter, Pedalboard, PeakFilter, Reverb
from scipy.ndimage import minimum_filter1d, uniform_filter1d

N = 2048          # panjang jendela spektrum
LANGKAH = 0.005   # detik antar bingkai


def nada(x, sr, semi=0.0, forman=1.0, rentang=1.0):
    """Geser tinggi nada (semitone) dan forman; rentang > 1 = naik-turun nadanya dilebarkan supaya penekanannya terasa."""
    s = parselmouth.Sound(x.astype(np.float64), sr)
    f = s.to_pitch(0.005, 90, 420).selected_array["frequency"]
    f = f[f > 0]
    if len(f) < 4:
        return x
    return call(s, "Change gender", 90, 420, forman, float(np.median(f)) * 2 ** (semi / 12), rentang, 1.0).values[0].astype(np.float32)


def urai(x, sr):
    """Waktu bingkai, selubung spektrum, dan seberapa bersuara (0-1) tiap bingkai."""
    d = x.astype(np.float64)
    f0, t = pw.harvest(d, sr, f0_floor=80, f0_ceil=450, frame_period=LANGKAH * 1000)
    f0 = pw.stonemask(d, f0, t, sr)
    sp = pw.cheaptrick(d, f0, t, sr, fft_size=N)
    w = np.hanning(9)
    v = np.convolve(np.pad((f0 > 0).astype(float), 4, mode="edge"), w / w.sum(), "valid")
    return t, sp, v


def embus(x, sr, uraian, warna, geser=1.0, benih=7):
    """Embusan napas yang dibentuk oleh mulut yang sama dengan x, hanya di bagian vokal.

    warna = (frekuensi, dB) untuk mewarnai napas; geser = forman pertama dinaikkan sedikit seperti orang berbisik."""
    t, sp, v = uraian
    hop, L, w = int(sr * LANGKAH), len(x), np.hanning(N)
    X, W = np.zeros(L + N), np.zeros(L + N)
    e = np.random.default_rng(benih).standard_normal(L + N)
    fr = np.fft.rfftfreq(N, 1 / sr)
    g = 10 ** (np.interp(fr, *warna) / 20)
    asal = fr / np.interp(fr, [0, 900, 2500, sr / 2], [geser, geser, 1 + (geser - 1) * .4, 1.0])
    for i in range(len(t)):
        c = i * hop
        if c >= L:
            break
        W[c:c + N] += w ** 2
        if v[i] > 1e-3:
            a = np.sqrt(np.maximum(np.interp(asal, fr, sp[i]), 1e-16)) * g
            X[c:c + N] += np.fft.irfft(np.fft.rfft(e[c:c + N] * w) * a * v[i], N) * w
    b = (X / np.maximum(W, 1e-6))[N // 2:N // 2 + L]
    return np.pad(b, (0, L - len(b)))


def _kuat(q, m):
    return np.sqrt(np.mean((q * m) ** 2) / max(1e-9, np.mean(m ** 2)))


def lembutkan(x, sr, napas=-12.0, vokal=0.0, potong=1200.0, denyut=0.75):
    """Tambahkan napas di balik suara asli (dB terhadap vokalnya). Napasnya ikut berdenyut bersama pita suara
    supaya menyatu, bukan terdengar seperti desis terpisah."""
    U = urai(x, sr)
    b = embus(x, sr, U, ([0, 150, 300, 600, 1500, 3500, 6000, 10000, sr / 2], [-40, -26, -12, -4, 0, 3.5, 3, 1, -3]))
    m = np.interp(np.arange(len(x)) / sr, U[0], U[2])
    s = np.abs(ss.hilbert(ss.sosfiltfilt(ss.butter(2, [1200, 5000], "bp", fs=sr, output="sos"), x)))
    s = uniform_filter1d(s, max(1, int(.0012 * sr)))
    b = b * ((1 - denyut) + denyut * np.clip(s / np.maximum(uniform_filter1d(s, int(.022 * sr)), 1e-6), 0, 2.5))
    b = ss.sosfiltfilt(ss.butter(2, potong, "hp", fs=sr, output="sos"), b)
    b *= _kuat(x, m) / max(_kuat(b, m), 1e-9) * 10 ** (napas / 20)
    return (x * (1 - m) + x * m * 10 ** (vokal / 20) + b).astype(np.float32)


def bisikkan(x, sr, turun=-13.0, hp=430.0):
    """Berbisik penuh: semua vokal menjadi embusan napas, konsonan asli dipertahankan."""
    U = urai(x, sr)
    b = embus(x, sr, U, ([0, hp * .5, hp, hp * 2, 1500, 3500, 6000, 10000, sr / 2], [-60, -24, -9, -2, 0, 5, 6, 4, -4]), geser=1.05, benih=3)
    m = np.interp(np.arange(len(x)) / sr, U[0], U[2])
    b *= _kuat(x, m) / max(_kuat(b, m), 1e-9) * 10 ** (turun / 20)
    k = ss.sosfiltfilt(ss.butter(2, hp, "hp", fs=sr, output="sos"), x * (1 - m))
    return (k + b).astype(np.float32)


def serakkan(x, sr, dalam=0.09, laju=55.0):
    """Getaran kecil tak teratur pada kekerasan suara: kesan serak basah."""
    e = np.random.default_rng(5).standard_normal(len(x) + sr)
    e = ss.sosfiltfilt(ss.butter(2, laju, "lp", fs=sr, output="sos"), e)[:len(x)]
    return (x * np.clip(1 + dalam * e / max(1e-9, e.std()), .5, 1.5)).astype(np.float32)


def dekat(x, sr, hangat=3.0, cerah=1.5, udara=3.0, padat=2.5, ruang=.03):
    """Rasa dekat ke mikrofon: bawah hangat, atas berudara, padat, dan sedikit gema ruangan kecil."""
    return Pedalboard([
        HighpassFilter(75), LowShelfFilter(210, hangat, .7), PeakFilter(480, -1.5, .9), PeakFilter(3200, cerah, .8),
        PeakFilter(7200, -2.0, 2.0), HighShelfFilter(10500, udara, .7), Compressor(-26, padat, 6, 120),
        Reverb(room_size=.12, damping=.7, wet_level=ruang, dry_level=1 - ruang, width=0.0),
    ])(np.concatenate([x, np.zeros(int(.12 * sr), np.float32)]).astype(np.float32), sr)


def pembatas(y, sr, puncak=.89):
    """Pembatas puncak yang melihat ke depan 4 milidetik, tanpa memotong gelombang."""
    k = int(.004 * sr)
    g = minimum_filter1d(np.minimum(1.0, puncak / np.maximum(np.abs(y), 1e-9)), 2 * k + 1)
    w = np.hanning(2 * k + 1)
    return (y * np.convolve(np.pad(g, k, mode="edge"), w / w.sum(), "valid")).astype(np.float32)


def keras(y, sr, lufs=-17.0):
    """Samakan kekerasan. Klip pendek diulang dulu supaya cukup panjang untuk diukur."""
    y = np.asarray(y, dtype=np.float64)
    l = pyln.Meter(sr).integrated_loudness(np.tile(y, int(np.ceil(1.2 * sr / len(y)))))
    return pembatas(y * 10 ** ((lufs - l) / 20) if np.isfinite(l) else y, sr)


def pangkas(x, sr, awal=.03, akhir=.08, ambang=-46):
    """Buang hening di kedua ujung, dengan pudar halus."""
    h = int(.01 * sr)
    r = np.sqrt(np.convolve(x ** 2, np.ones(h) / h, "same"))
    i = np.where(r > r.max() * 10 ** (ambang / 20))[0]
    if len(i) == 0:
        return x
    y = x[max(0, i[0] - int(awal * sr)):min(len(x), i[-1] + int(akhir * sr))].copy()
    a, b = min(int(.008 * sr), len(y) // 4), min(int(.04 * sr), len(y) // 4)
    y[:a] *= np.linspace(0, 1, a)
    y[-b:] *= np.linspace(1, 0, b)
    return y
