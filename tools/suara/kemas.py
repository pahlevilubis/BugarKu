"""Kemas hasil rekaman ke dalam app: semua kalimat satu karakter disambung jadi satu berkas.

    python3 kemas.py KERJA [lembut serak ...]

assets/suara/<id>.ogg  = rekaman Ogg Opus yang disambung begitu saja (tiap rekaman tetap utuh)
assets/suara/<id>.json = {kunci: [awal, panjang, lama ms, pola bukaan bibir, pola bentuk bibir]}

    python3 kemas.py --bentuk KERJA [lembut serak ...]

hanya menghitung ulang pola bentuk bibir; berkas .ogg tidak disentuh."""
import json
import os
import subprocess
import sys

import numpy as np
import parselmouth
import scipy.signal as ss
import soundfile as sf

import naskah
from gaya import GAYA

TUJUAN = os.path.join(naskah.AKAR, "app/src/main/assets/suara")
LAJU_BIBIR = 25


def bibir(x, sr):
    """Pola gerak bibir: kekerasan bagian vokal (250-3500 Hz) tiap 1/25 detik, 0 sampai f."""
    y = ss.sosfiltfilt(ss.butter(2, [250, 3500], "bp", fs=sr, output="sos"), x)
    n = sr // LAJU_BIBIR
    y = np.pad(y, (0, -len(y) % n))
    r = np.sqrt(np.mean(y.reshape(-1, n) ** 2, axis=1))
    acuan = max(np.percentile(r, 90), 1e-4)
    v = np.clip((r / acuan - .12) / .95, 0, 1) ** .8
    v[-1] = 0
    return "".join("%x" % int(round(a * 15)) for a in v)


def bentuk(x, sr):
    """Bentuk bibir tiap 1/25 detik: 0 melebar (a, e, i), 2 membulat (o, u). Dilihat dari forman kedua vokalnya."""
    f = parselmouth.Sound(x.astype(np.float64), sr).to_formant_burg(maximum_formant=5500)
    n = -(-len(x) // (sr // LAJU_BIBIR))
    f2 = np.array([f.get_value_at_time(2, (i + .5) / LAJU_BIBIR) for i in range(n)])
    b = np.where(np.isnan(f2), 0, np.clip((1450 - np.nan_to_num(f2)) / 450, 0, 1))
    b = np.convolve(np.pad(b, 1, "edge"), [.25, .5, .25], "valid")
    return "".join("%d" % int(round(a * 2)) for a in b)


def tambah_bentuk(kerja, daftar):
    for g in daftar:
        t = os.path.join(TUJUAN, g + ".json")
        isi = json.load(open(t))
        for k, a in isi.items():
            x, sr = sf.read(os.path.join(kerja, g, k.replace(" ", "_") + ".wav"), dtype="float32")
            assert round(len(x) / sr * 1000) == a[2], (g, k)
            a[4:] = [bentuk(x, sr)]
            assert len(a[4]) == len(a[3]), (g, k)
        json.dump(isi, open(t, "w"), separators=(",", ":"))
        print(f"{g}: {len(isi)} pola bentuk bibir, {np.mean([c != '0' for a in isi.values() for c in a[4]]) * 100:.0f}% membulat")


def main():
    if sys.argv[1] == "--bentuk":
        return tambah_bentuk(sys.argv[2], sys.argv[3:] or list(GAYA))
    kerja, daftar = sys.argv[1], sys.argv[2:] or list(GAYA)
    os.makedirs(TUJUAN, exist_ok=True)
    for g in daftar:
        gabung, isi, detik = b"", {}, 0.0
        for k, _, _ in naskah.semua():
            f = os.path.join(kerja, g, k.replace(" ", "_") + ".wav")
            x, sr = sf.read(f, dtype="float32")
            o = subprocess.run(
                ["ffmpeg", "-loglevel", "error", "-i", f, "-map_metadata", "-1", "-ac", "1", "-ar", "48000", "-c:a", "libopus",
                 "-b:a", "30k" if g == "bisik" else "26k", "-vbr", "on", "-application", "audio", "-frame_duration", "20",
                 "-f", "ogg", "-fflags", "+bitexact", "-flags:a", "+bitexact", "pipe:1"], capture_output=True, check=True).stdout
            assert o[:4] == b"OggS", k
            isi[k] = [len(gabung), len(o), round(len(x) / sr * 1000), bibir(x, sr), bentuk(x, sr)]
            gabung += o
            detik += len(x) / sr
        open(os.path.join(TUJUAN, g + ".ogg"), "wb").write(gabung)
        json.dump(isi, open(os.path.join(TUJUAN, g + ".json"), "w"), separators=(",", ":"))
        print(f"{g}: {len(isi)} rekaman, {detik:.0f} detik, {len(gabung) // 1024} KB")


if __name__ == "__main__":
    main()
